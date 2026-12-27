{#- Um registro por município do recorte, com o código da Receita, o do IBGE, população e renda. -#}
select
    m.municipio_codigo_ibge,
    m.municipio_codigo_rfb,
    m.municipio_nome,
    m.uf,
    p.populacao,
    p.populacao_ano,
    r.renda_per_capita,
    r.renda_ano
from {{ ref('municipios_rfb_ibge') }} m
left join {{ ref('stg_ibge_populacao') }} p using (municipio_codigo_ibge)
left join {{ ref('stg_ibge_renda') }} r using (municipio_codigo_ibge)
where m.uf in ('{{ var("ufs") | join("', '") }}')
