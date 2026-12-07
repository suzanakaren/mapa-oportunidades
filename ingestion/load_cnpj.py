"""E + L do cadastro de CNPJ: copia da fonte para o schema RAW do DuckDB, SEM transformar.

Regra do ELT: aqui não se converte tipo, não se renomeia coluna, não se filtra por setor.
Só entram metadados de auditoria (_fonte, _competencia, _carregado_em).
A única exclusão são colunas de dados pessoais (ver config.EXCLUIR_*), por LGPD.

Uso (a partir da raiz do projeto):
    python -m ingestion.load_cnpj --amostra 50000     # teste rápido (dezenas de segundos)
    python -m ingestion.load_cnpj                     # carga completa
    python -m ingestion.load_cnpj --sem-empresas      # só estabelecimentos e dimensões
"""
import argparse
import time

import duckdb

from . import config as cfg


def conectar():
    cfg.DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    cfg.TMP_DIR.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(cfg.DB_PATH))
    con.execute(f"SET temp_directory = '{cfg.TMP_DIR.as_posix()}'")
    con.execute(f"SET memory_limit = '{cfg.MEMORY_LIMIT}'")
    con.execute("SET preserve_insertion_order = false")  # menos memória em cargas grandes
    try:
        con.execute("SET http_retries = 10")              # rede instável na leitura remota
    except duckdb.Error as e:
        print(f"(aviso) http_retries indisponível: {e}")
    con.execute("CREATE SCHEMA IF NOT EXISTS raw")
    return con


def carregar(con, tabela, base, competencia, excluir=None, amostra=None):
    url = f"{base}/{tabela}/*.parquet"
    exclusao = f"EXCLUDE ({', '.join(excluir)})" if excluir else ""
    limite = f"LIMIT {int(amostra)}" if amostra else ""
    print(f"\n>> raw.{tabela}  <-  {url}" + (f"  [amostra {amostra}]" if amostra else ""))
    t0 = time.time()
    # CREATE OR REPLACE é atômico: se a carga falhar, a tabela anterior continua intacta.
    con.execute(f"""
        CREATE OR REPLACE TABLE raw.{tabela} AS
        SELECT * {exclusao},
               '{url}'            AS _fonte,
               '{competencia}'    AS _competencia,
               current_timestamp  AS _carregado_em
        FROM read_parquet('{url}')
        {limite}
    """)
    n = con.execute(f"SELECT count(*) FROM raw.{tabela}").fetchone()[0]
    print(f"   {n:,} linhas em {time.time() - t0:,.0f}s".replace(",", "."))
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--amostra", type=int, help="carrega só N linhas por tabela (teste)")
    ap.add_argument("--sem-empresas", action="store_true", help="pula raw.empresas")
    args = ap.parse_args()

    con = conectar()
    carregar(con, "municipios", cfg.HF_BASE_DIM, cfg.COMPETENCIA_DIMENSOES, amostra=args.amostra)
    carregar(con, "cnaes", cfg.HF_BASE_DIM, cfg.COMPETENCIA_DIMENSOES, amostra=args.amostra)
    n_est = carregar(con, "estabelecimentos", cfg.HF_BASE_CNPJ, cfg.COMPETENCIA,
                     excluir=cfg.EXCLUIR_ESTABELECIMENTOS, amostra=args.amostra)
    if not args.sem_empresas:
        carregar(con, "empresas", cfg.HF_BASE_CNPJ, cfg.COMPETENCIA,
                 excluir=cfg.EXCLUIR_EMPRESAS, amostra=args.amostra)

    if not args.amostra and n_est < cfg.MIN_ESTABELECIMENTOS:
        print(f"\nATENÇÃO: só {n_est:,} estabelecimentos; o esperado é ~73 milhões. "
              "Confira a fonte antes de seguir.".replace(",", "."))
    con.close()
    print("\nCarga crua concluída. Próximo passo: dbt (camada staging).")


if __name__ == "__main__":
    main()
