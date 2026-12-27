# 🗺️ Mapa de Oportunidades de Mercado

Pipeline **ELT** sobre o cadastro de CNPJ da Receita Federal (≈73 milhões de estabelecimentos) cruzado com
dados de população e renda do IBGE, para responder: **em quais municípios um setor tem demanda alta e pouca
concorrência, e onde o mercado está saturado ou perdendo empresas?**

> Status: em construção. Camadas raw (74,4 milhões de estabelecimentos) e staging prontas, com [21 testes de qualidade documentados](qualidade_dados.md); marts e dashboards em desenvolvimento.

## Arquitetura (ELT)

```mermaid
flowchart LR
    A[Receita Federal<br/>CNPJ] --> L[E + L<br/>ingestion/]
    B[IBGE SIDRA / Malhas] --> L
    L --> R[(DuckDB<br/>schema raw)]
    R --> S[dbt staging]
    S --> I[dbt intermediate]
    I --> M[dbt marts<br/>modelo estrela]
    M --> P[Power BI]
    M --> ST[Streamlit]
    M --> J[Jupyter]
```

- **E + L (Python):** copia os dados da fonte para o schema `raw` **sem transformar**. Só acrescenta metadados de auditoria.
- **T (dbt + SQL):** toda a lógica (tipagem, filtros, de-para de municípios, coortes, métricas) é SQL versionado dentro do warehouse, com testes e documentação.

## Decisões e limitações

- **LGPD / minimização:** a carga exclui telefones, e-mails, endereço de logradouro, nome fantasia e razão social
  (em MEI costuma conter nome e CPF do titular), além da tabela de sócios. Não é regra de negócio: são dados que o
  projeto não usa. O repositório publica apenas **agregados** (município × setor × mês), nunca registros individuais.
- **Fonte:** em desenvolvimento, usa-se uma cópia em Parquet publicada por terceiros (a distribuição oficial da Receita é
  lenta). Os totais são validados contra o volume oficial (~73 milhões de estabelecimentos).
- **Situação cadastral, porte e MEI** refletem o mês de publicação, não o histórico; a dinâmica é medida pelas datas
  de abertura e baixa.
- **CNAE 9492-8/00** (organizações políticas) concentra CNPJs de campanha eleitoral e é excluído das análises.

## Como rodar

```bash
python -m venv venv && venv\Scripts\activate      # Python 3.12
pip install -r requirements.txt
python -m ingestion.load_cnpj --amostra 50000     # teste rápido
python -m ingestion.load_cnpj                     # carga completa
python -m ingestion.resumo                        # confere o que entrou no raw
cd dbt && dbt debug --profiles-dir .
```
