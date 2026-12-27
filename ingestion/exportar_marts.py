"""Exporta o mart (só agregados por município) para a pasta powerbi/.

O Power BI lê o arquivo .parquet; o .csv serve para ver os números direto no GitHub.

Uso (a partir da raiz do projeto, depois do dbt build):
    python -m ingestion.exportar_marts
"""
import duckdb

from . import config as cfg

DESTINO = cfg.ROOT / "powerbi"
MART = "marts.mart_oportunidade_municipio"


def main():
    DESTINO.mkdir(exist_ok=True)
    con = duckdb.connect(str(cfg.DB_PATH), read_only=True)
    consulta = f"SELECT * FROM {MART} ORDER BY uf, setor, municipio"
    parquet = DESTINO / "oportunidade_municipio.parquet"
    csv = DESTINO / "oportunidade_municipio.csv"
    con.execute(f"COPY ({consulta}) TO '{parquet.as_posix()}' (FORMAT parquet)")
    con.execute(f"COPY ({consulta}) TO '{csv.as_posix()}' (HEADER, DELIMITER ',')")

    print("== Municípios por classificação")
    print(con.execute(f"""
        SELECT setor, classificacao, count(*) AS municipios,
               count(*) FILTER (classificacao_firme) AS firmes, sum(lojas_ativas)::int AS lojas
        FROM {MART} GROUP BY ALL ORDER BY 1, 3 DESC""").df().to_string(index=False))
    print("\n== 10 maiores potenciais por loja, entre as oportunidades firmes")
    print(con.execute(f"""
        SELECT municipio, populacao, lojas_ativas, habitantes_por_loja, renda_per_capita, renda_mensal_por_loja
        FROM {MART} WHERE classificacao = 'OPORTUNIDADE' AND classificacao_firme
        ORDER BY renda_mensal_por_loja DESC LIMIT 10""").df().to_string(index=False))
    con.close()
    print(f"\nArquivos gravados em {DESTINO}")


if __name__ == "__main__":
    main()
