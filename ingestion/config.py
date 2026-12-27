"""Configuração da carga crua (E + L)."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "warehouse.duckdb"
TMP_DIR = ROOT / "data" / "tmp"          # DuckDB despeja aqui o que não cabe na RAM
MEMORY_LIMIT = "8GB"                      # com 16 GB de RAM sobra espaço para o Windows

# Cópia em Parquet do cadastro de CNPJ (espelho de terceiros; fonte oficial: Receita Federal).
COMPETENCIA = "2026-11"
COMPETENCIA_DIMENSOES = "2026-10"         # tabelas pequenas (CNAEs, municípios) vêm de outro espelho
HF_BASE_CNPJ = os.getenv(
    "CNPJ_BASE", f"hf://datasets/cnpjaberto/cnpj-dados-receita-brasil-{COMPETENCIA}")
HF_BASE_DIM = os.getenv(
    "CNPJ_DIM_BASE", f"hf://datasets/andrelacerda23/cnpj-dados-receita-brasil-{COMPETENCIA_DIMENSOES}")

# Minimização de dados pessoais (LGPD). Não é regra de negócio: são colunas que o projeto
# não usa e que, em MEIs, podem identificar a pessoa física (telefone, e-mail, endereço
# residencial, nome fantasia). A razão social de MEI costuma trazer nome e CPF do titular.
EXCLUIR_ESTABELECIMENTOS = [
    "nome_fantasia", "tipo_logradouro", "logradouro", "numero", "complemento",
    "ddd1", "telefone1", "ddd2", "telefone2", "ddd_fax", "fax", "correio_eletronico",
]
EXCLUIR_EMPRESAS = ["razao_social"]

# Sanidade: o cadastro tem cerca de 73 milhões de estabelecimentos.
MIN_ESTABELECIMENTOS = 60_000_000

# IBGE (API SIDRA). Carrega todos os municípios do Brasil; o recorte por estado é feito no dbt.
SIDRA_BASE = os.getenv("SIDRA_BASE", "https://apisidra.ibge.gov.br/values")
SIDRA_TABELAS = {
    # Tabela 6579, variável 9324: população residente estimada (ano mais recente publicado).
    "ibge_populacao": "/t/6579/n6/all/v/9324/p/last%201",
    # Tabela 10295, variável 13431: rendimento médio mensal domiciliar per capita (Censo 2022).
    # Os códigos finais pedem o total de sexo, cor ou raça e idade.
    "ibge_renda": "/t/10295/n6/all/v/13431/p/2022/c2/6794/c86/95251/c58/95253",
}
MIN_MUNICIPIOS_IBGE = 5_500               # o Brasil tem cerca de 5.570 municípios
