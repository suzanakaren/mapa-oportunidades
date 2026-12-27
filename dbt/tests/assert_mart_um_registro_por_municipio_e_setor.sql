-- Cada município aparece uma única vez por setor. Retorna as repetições; passa quando não há nenhuma.
select municipio_codigo_ibge, setor, count(*) as n
from {{ ref('mart_oportunidade_municipio') }}
group by all
having count(*) > 1
