{#-
    Um registro por município e setor.

    Como ler:
      habitantes_por_loja    concorrência: quanto MAIOR, menos lojas para atender as pessoas.
      renda_per_capita       poder de compra: quanto MAIOR, mais cada pessoa pode gastar.
      renda_mensal_por_loja  os dois juntos: renda total do município dividida pelas lojas.

    A classificação compara cada município com a MEDIANA do próprio estado. A mediana foi usada
    no lugar da média porque Fortaleza e Eusébio puxariam a média para cima.

    classificacao_firme: verdadeiro quando os DOIS indicadores estão a pelo menos 5% da mediana.
    Quem está colado na mediana trocaria de grupo com uma variação pequena nos dados.
-#}
with setores as (
    select distinct setor from {{ ref('setores') }}
),

-- Parte de todos os municípios, para que os que não têm nenhuma loja também apareçam.
base as (
    select m.*, s.setor
    from {{ ref('int_municipios') }} m
    cross join setores s
),

lojas as (
    select municipio_codigo_rfb, setor, count(*) as lojas_ativas
    from {{ ref('int_lojas_ativas') }}
    group by all
),

indicadores as (
    select
        b.municipio_codigo_ibge,
        b.municipio_nome                                       as municipio,
        b.uf,
        b.setor,
        b.populacao,
        b.populacao_ano,
        b.renda_per_capita,
        b.renda_ano,
        coalesce(l.lojas_ativas, 0)                            as lojas_ativas,
        round(b.populacao / nullif(l.lojas_ativas, 0), 1)      as habitantes_por_loja,
        round(b.populacao * b.renda_per_capita / nullif(l.lojas_ativas, 0), 2) as renda_mensal_por_loja
    from base b
    left join lojas l
        on b.municipio_codigo_rfb = l.municipio_codigo_rfb and b.setor = l.setor
),

com_mediana as (
    select
        *,
        median(renda_per_capita) over (partition by uf, setor)      as mediana_renda_uf,
        median(habitantes_por_loja) over (partition by uf, setor)   as mediana_habitantes_por_loja_uf
    from indicadores
)

select
    *,
    case
        when lojas_ativas = 0 then 'SEM LOJA CADASTRADA'
        when renda_per_capita is null then 'SEM DADO DE RENDA'
        when renda_per_capita >= mediana_renda_uf
             and habitantes_por_loja >= mediana_habitantes_por_loja_uf then 'OPORTUNIDADE'
        when renda_per_capita >= mediana_renda_uf then 'DISPUTADO'
        when habitantes_por_loja >= mediana_habitantes_por_loja_uf then 'POUCA LOJA E RENDA BAIXA'
        else 'SATURADO'
    end                                                        as classificacao,
    coalesce(
        abs(renda_per_capita / mediana_renda_uf - 1) >= 0.05
        and abs(habitantes_por_loja / mediana_habitantes_por_loja_uf - 1) >= 0.05,
        false
    )                                                          as classificacao_firme
from com_mediana
