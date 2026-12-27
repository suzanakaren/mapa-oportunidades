with fonte as (
    select * from {{ source('raw', 'cnaes') }}
),

secoes as (
    select * from {{ ref('cnae_secoes') }}
)

select
    f.codigo                                                   as cnae_codigo,
    f.descricao                                                as cnae_descricao,
    substr(f.codigo, 1, 2)                                     as cnae_divisao,
    substr(f.codigo, 1, 3)                                     as cnae_grupo,
    substr(f.codigo, 1, 4)                                     as cnae_classe,
    s.secao                                                    as cnae_secao,
    s.secao_descricao                                          as cnae_secao_descricao
from fonte f
left join secoes s
    on try_cast(substr(f.codigo, 1, 2) as integer) between s.divisao_ini and s.divisao_fim
