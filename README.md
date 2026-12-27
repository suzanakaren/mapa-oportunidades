# 🗺️ Mapa de Oportunidades de Mercado

Pipeline **ELT** sobre o cadastro de CNPJ da Receita Federal (≈73 milhões de estabelecimentos) cruzado com
dados de população e renda do IBGE, para responder: **em quais municípios um setor tem demanda alta e pouca
concorrência, e onde o mercado está saturado ou perdendo empresas?**

> Status: primeira versão pronta, da carga ao dashboard em Power BI, para **supermercados e mercearias no Ceará**,
> com 48 testes automáticos ([resultados da camada staging](qualidade_dados.md)).

## Primeiros resultados: supermercados e mercearias no Ceará

![Dashboard em Power BI: 31.091 lojas em 184 municípios, dispersão de renda por habitantes por loja e as 10 oportunidades com mais renda por loja](powerbi/dashboard.png)

Base: 31.091 lojas ativas nos 184 municípios (CNPJ de nov/2026), população estimada de 2026 e renda do Censo 2022.
No município mediano há **273 habitantes por loja** e renda de **R$ 719 por pessoa**.

Cada município é comparado com a mediana do estado:

| | Muitos habitantes por loja | Poucos habitantes por loja |
|---|---|---|
| **Renda maior** | Oportunidade: 49 | Disputado: 43 |
| **Renda menor** | Pouca loja e renda baixa: 43 | Saturado: 49 |

1. **Só 25 das 49 oportunidades são firmes.** As outras 24 estão a menos de 5% da mediana em algum indicador e mudariam de
   grupo com uma variação pequena nos dados. Por isso o modelo separa as duas situações (`classificacao_firme`).
2. **Pacatuba tem a menor concorrência entre as oportunidades firmes:** 457 habitantes por loja, 67% acima da mediana.
3. **Eusébio tem o maior poder de compra por loja,** com renda de R$ 2.513 por pessoa, 3,5 vezes a mediana do estado.
4. **Renda e concorrência quase não andam juntas** (correlação de Spearman de 0,08): município com renda maior não tem,
   em geral, mais nem menos habitantes por loja.

Os números completos estão em [powerbi/oportunidade_municipio.csv](powerbi/oportunidade_municipio.csv).

**Como interpretar:** a classificação indica onde vale investigar, não onde abrir uma loja. Ela conta estabelecimentos, então
uma mercearia de bairro pesa o mesmo que um hipermercado. Em Fortaleza, por exemplo, a concorrência real tende a ser maior
do que o indicador sugere, porque há grandes redes.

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
- **Contagem de lojas:** considera só a atividade principal (CNAE) e o cadastro ativo na Receita. Pode incluir lojas que já
  fecharam sem dar baixa e deixar de fora atacarejos registrados como comércio atacadista.
- **Anos diferentes:** população de 2026 e renda de 2022. A renda por loja serve para comparar municípios, não para
  estimar faturamento.

## Como rodar

```bash
python -m venv venv && venv\Scripts\activate      # Python 3.12
pip install -r requirements.txt
python -m ingestion.load_cnpj --amostra 50000     # teste rápido
python -m ingestion.load_cnpj                     # carga completa
python -m ingestion.resumo                        # confere o que entrou no raw
python -m ingestion.load_ibge                     # população e renda do IBGE
cd dbt && dbt build --profiles-dir . && cd ..     # modelos e testes
python -m ingestion.exportar_marts                # gera os arquivos da pasta powerbi/
```
