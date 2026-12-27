"""Inspeção da camada raw: mostra como os dados vêm da fonte (formatos, códigos, tamanhos)."""
import duckdb

from . import config as cfg

c = duckdb.connect(str(cfg.DB_PATH), read_only=True)


def mostrar(titulo, sql):
    print(f"\n== {titulo}")
    print(c.execute(sql).df().to_string(index=False))


mostrar("tamanho do arquivo (blocos usados x livres)", "PRAGMA database_size")
mostrar("situacao_cadastral", "SELECT situacao_cadastral, count(*) AS n FROM raw.estabelecimentos GROUP BY 1 ORDER BY 2 DESC")
mostrar("matriz ou filial", "SELECT identificador_matriz_filial, count(*) AS n FROM raw.estabelecimentos GROUP BY 1 ORDER BY 2 DESC")
mostrar("UF (8 maiores)", "SELECT uf, count(*) AS n FROM raw.estabelecimentos GROUP BY 1 ORDER BY 2 DESC LIMIT 8")
mostrar("porte da empresa", "SELECT porte_empresa, count(*) AS n FROM raw.empresas GROUP BY 1 ORDER BY 2 DESC")
mostrar("data_inicio_atividade: tamanho do texto", "SELECT length(data_inicio_atividade) AS tam, min(data_inicio_atividade) AS menor, max(data_inicio_atividade) AS maior, count(*) AS n FROM raw.estabelecimentos GROUP BY 1 ORDER BY 4 DESC")
mostrar("data_situacao_cadastral: tamanho do texto", "SELECT length(data_situacao_cadastral) AS tam, min(data_situacao_cadastral) AS menor, max(data_situacao_cadastral) AS maior, count(*) AS n FROM raw.estabelecimentos GROUP BY 1 ORDER BY 4 DESC")
mostrar("cnae_fiscal_principal: tamanho do texto", "SELECT length(cnae_fiscal_principal) AS tam, min(cnae_fiscal_principal) AS exemplo, count(*) AS n FROM raw.estabelecimentos GROUP BY 1 ORDER BY 3 DESC")
mostrar("municipio: tamanho do texto", "SELECT length(municipio) AS tam, min(municipio) AS exemplo, count(*) AS n FROM raw.estabelecimentos GROUP BY 1 ORDER BY 3 DESC")
mostrar("cnpj_basico nulo ou vazio", "SELECT count(*) AS n FROM raw.estabelecimentos WHERE cnpj_basico IS NULL OR trim(cnpj_basico) = ''")
mostrar("capital_social (5 valores mais comuns)", "SELECT capital_social, count(*) AS n FROM raw.empresas GROUP BY 1 ORDER BY 2 DESC LIMIT 5")
