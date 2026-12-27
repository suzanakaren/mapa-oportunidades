# Qualidade dos dados: testes, conciliações e achados

**Fonte:** cadastro de CNPJ da Receita Federal, competência 2026-11 (cópia em Parquet de terceiros), carregada em 08/12/2026.
**Camada testada:** `staging` (dbt). Os testes rodam sobre os 74,4 milhões de estabelecimentos e 71,1 milhões de empresas.

## 1. Conciliação da carga (raw)

| Verificação | Resultado |
|---|---|
| Estabelecimentos carregados | 74.373.417 (esperado: ~73 milhões) |
| Empresas carregadas | 71.068.586 |
| Estabelecimentos marcados como matriz | 71.068.586 (igual ao nº de empresas) |
| `cnpj_basico` nulo ou vazio | 0 |
| Datas com formato diferente de `AAAAMMDD` | 0 (todas com 8 caracteres, sem `00000000`) |
| Data mais recente de abertura | 15/11/2026 (coerente com a competência) |

## 2. Testes do dbt (camada staging)

| Teste | Resultado |
|---|---|
| CNPJ de 14 dígitos único e não nulo | passou |
| Tipo de estabelecimento e situação cadastral só com valores esperados | passou |
| Todo CNAE principal existe na tabela de domínio | passou (100%) |
| Todo código de município existe na tabela de domínio | passou (100%) |
| `cnpj_basico` único em empresas | **1 duplicata** (aviso) |
| Uma matriz por empresa | **1 anomalia** (aviso) |
| Abertura entre 1900 e hoje | **4 registros fora** (aviso) |
| Baixa não anterior à abertura | **523 registros** (aviso) |

Os testes que encontraram poucas ocorrências em milhões de linhas usam **tolerância explícita**: avisam a partir de 1 ocorrência e só
bloqueiam o pipeline se passarem de 100. Uma anomalia isolada não impede a construção dos indicadores, mas um salto precisa parar a carga.

## 3. Achados

### 3.1 CNPJ básico duplicado em `empresas` (1 caso)
- O CNPJ básico `08314885` aparece duas vezes: uma linha completa (natureza 4120, porte 05) e uma **linha vazia** (natureza `0000`, qualificação `00`, porte nulo).
- O mesmo CNPJ tem duas matrizes em `estabelecimentos`; os 20 primeiros estabelecimentos listados são filiais já baixadas, abertas entre 2006 e 2016.
- **Impacto:** desprezível (1 em 71 milhões; estabelecimentos baixados).
- **Causa provável:** inconsistência na fonte. Não foi verificado se ela existe na distribuição oficial da Receita ou só na cópia em Parquet.
- **Tratamento:** ao consolidar a dimensão de empresas, manter a linha com natureza diferente de `0000`.

### 3.2 Aberturas anteriores a 1900 (4 casos)
- Datas entre 1891 e 1899, todas com situação ativa. Podem ser datas históricas reais ou erro de cadastro; não há como confirmar.
- **Tratamento:** o estabelecimento continua nas contagens de estoque, mas a data é ignorada nas análises de coorte de abertura e sobrevivência.

### 3.3 Baixa anterior à abertura (523 casos, ~0,0007%)
- A data da situação cadastral é anterior à data de início da atividade.
- **Tratamento:** o estabelecimento continua nas contagens, mas é excluído do cálculo de tempo de vida (sobrevivência), onde a inconsistência distorceria o resultado.

## 4. Limitações conhecidas

- **Situação cadastral, porte e demais campos de status refletem o mês de publicação**, não o histórico. A dinâmica é medida pelas datas de abertura e de baixa.
- **MEI não é identificável** com estas tabelas: a marcação oficial está no arquivo do Simples Nacional, que não é carregado. Usa-se a natureza jurídica 2135 (empresário individual) como aproximação.
- **Fonte de terceiros:** a cópia em Parquet não é a distribuição oficial. Os totais foram conferidos contra o volume publicado, mas anomalias podem ter origem em qualquer das duas.
- **Privacidade (LGPD):** colunas de contato, endereço de logradouro, nome fantasia, razão social e a tabela de sócios não são carregadas.
