"""Investiga o CNPJ básico duplicado que os testes de qualidade encontraram.
Só lê (read_only). Mostra dados cadastrais de empresa, sem nome, endereço ou contato.
Uso: python -m ingestion.diagnostico_duplicata
"""
import duckdb

from . import config as cfg

c = duckdb.connect(str(cfg.DB_PATH), read_only=True)


def mostrar(titulo, sql):
    print(f"\n== {titulo}")
    print(c.execute(sql).df().to_string(index=False))


DUP_EMP = "SELECT cnpj_basico FROM raw.empresas GROUP BY 1 HAVING count(*) > 1"

mostrar("cnpj_basico duplicado em empresas",
        f"SELECT cnpj_basico, count(*) AS n FROM raw.empresas GROUP BY 1 HAVING count(*) > 1")
mostrar("cnpj_basico com mais de uma matriz",
        "SELECT cnpj_basico, count(*) AS n_matrizes FROM raw.estabelecimentos "
        "WHERE identificador_matriz_filial = '1' GROUP BY 1 HAVING count(*) > 1")
mostrar("linhas dessa(s) empresa(s) em raw.empresas",
        f"SELECT e.* EXCLUDE (_fonte) FROM raw.empresas e WHERE cnpj_basico IN ({DUP_EMP})")
mostrar("estabelecimentos dessa(s) empresa(s) (até 20)",
        "SELECT cnpj_basico, cnpj_ordem, cnpj_dv, identificador_matriz_filial AS matriz_filial, "
        "situacao_cadastral AS situacao, data_inicio_atividade, uf, municipio "
        f"FROM raw.estabelecimentos WHERE cnpj_basico IN ({DUP_EMP}) "
        "ORDER BY cnpj_basico, cnpj_ordem LIMIT 20")
mostrar("as 4 aberturas fora do intervalo plausível",
        "SELECT cnpj_basico, cnpj_ordem, data_inicio_atividade, situacao_cadastral AS situacao "
        "FROM raw.estabelecimentos "
        "WHERE try_strptime(data_inicio_atividade, '%Y%m%d')::date < date '1900-01-01' "
        "   OR try_strptime(data_inicio_atividade, '%Y%m%d')::date > current_date")
