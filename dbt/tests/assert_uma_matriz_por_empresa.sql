{{ config(warn_if='>0', error_if='>100') }}
-- Tolerância documentada: avisa com 1+ anomalias e bloqueia só se passar de 100.
-- Conciliação: toda empresa tem exatamente uma matriz, e toda matriz pertence a uma empresa.
-- Retorna as linhas com problema; o teste passa quando não retorna nada.
with matrizes as (
    select cnpj_basico, count(*) as n_matrizes
    from {{ ref('stg_estabelecimentos') }}
    where tipo_estabelecimento = 'MATRIZ'
    group by cnpj_basico
),

empresas as (
    select cnpj_basico from {{ ref('stg_empresas') }}
)

select 'empresa_sem_matriz' as problema, e.cnpj_basico
from empresas e
left join matrizes m using (cnpj_basico)
where m.cnpj_basico is null

union all

select 'matriz_sem_empresa', m.cnpj_basico
from matrizes m
left join empresas e using (cnpj_basico)
where e.cnpj_basico is null

union all

select 'mais_de_uma_matriz', cnpj_basico
from matrizes
where n_matrizes > 1
