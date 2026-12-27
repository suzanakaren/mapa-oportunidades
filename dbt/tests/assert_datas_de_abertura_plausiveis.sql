{{ config(severity='warn') }}
-- Aviso (não bloqueia): aberturas antes de 1900 ou no futuro. Quantifica o problema em vez de supor erro.
select cnpj, data_inicio_atividade
from {{ ref('stg_estabelecimentos') }}
where data_inicio_atividade < date '1900-01-01'
   or data_inicio_atividade > current_date
