{{ config(severity='warn') }}
-- Aviso (não bloqueia): estabelecimento baixado com data de baixa anterior à abertura.
select cnpj, data_inicio_atividade, data_situacao_cadastral
from {{ ref('stg_estabelecimentos') }}
where situacao_cadastral = 'BAIXADA'
  and data_situacao_cadastral < data_inicio_atividade
