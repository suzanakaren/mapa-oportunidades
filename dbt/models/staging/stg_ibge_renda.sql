{#- Quando o IBGE não publica um valor, V vem com símbolo ("-", "X", "..."); o try_cast vira nulo. -#}
select
    D1C                                                        as municipio_codigo_ibge,
    try_cast(D3C as integer)                                   as renda_ano,
    try_cast(V as decimal(12, 2))                              as renda_per_capita
from {{ source('raw', 'ibge_renda') }}
