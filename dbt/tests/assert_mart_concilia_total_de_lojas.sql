-- Conciliação: a soma das lojas no mart é igual ao total de lojas ativas. Nenhuma se perdeu no caminho.
with mart as (select sum(lojas_ativas) as n from {{ ref('mart_oportunidade_municipio') }}),
lojas as (select count(*) as n from {{ ref('int_lojas_ativas') }})
select mart.n as no_mart, lojas.n as nas_lojas
from mart cross join lojas
where mart.n is distinct from lojas.n
