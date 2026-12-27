{#- Códigos de município da RECEITA (4 dígitos), diferentes dos do IBGE. O de-para fica no intermediate. -#}
select
    codigo                                                     as municipio_codigo_rfb,
    trim(descricao)                                            as municipio_nome,
    upper(strip_accents(trim(descricao)))                      as municipio_nome_normalizado
from {{ source('raw', 'municipios') }}
