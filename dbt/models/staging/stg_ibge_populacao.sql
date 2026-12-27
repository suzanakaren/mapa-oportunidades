{#- D1C, D3C e V são os nomes que a API do IBGE usa para código do município, ano e valor. -#}
select
    D1C                                                        as municipio_codigo_ibge,
    try_cast(D3C as integer)                                   as populacao_ano,
    try_cast(V as bigint)                                      as populacao
from {{ source('raw', 'ibge_populacao') }}
