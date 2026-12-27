{#- Lojas ATIVAS dos setores analisados, no recorte de estados. Conta estabelecimentos, então
    cada filial é uma loja. Só considera a atividade principal (CNAE principal). -#}
select
    e.cnpj,
    s.setor,
    e.cnae_principal,
    s.cnae_apelido,
    e.uf,
    e.municipio_codigo_rfb,
    e.data_inicio_atividade,
    e._competencia
from {{ ref('stg_estabelecimentos') }} e
inner join {{ ref('setores') }} s on e.cnae_principal = s.cnae_codigo
where e.situacao_cadastral = 'ATIVA'
  and e.uf in ('{{ var("ufs") | join("', '") }}')
