{#- Camada staging: renomeia, converte tipos e dá rótulos. Nenhuma regra de negócio aqui. -#}
with fonte as (
    select * from {{ source('raw', 'estabelecimentos') }}
)

select
    cnpj_basico || cnpj_ordem || cnpj_dv                       as cnpj,
    cnpj_basico,
    case identificador_matriz_filial
        when '1' then 'MATRIZ'
        when '2' then 'FILIAL'
    end                                                        as tipo_estabelecimento,
    situacao_cadastral                                         as situacao_cadastral_codigo,
    case situacao_cadastral
        when '01' then 'NULA'
        when '02' then 'ATIVA'
        when '03' then 'SUSPENSA'
        when '04' then 'INAPTA'
        when '08' then 'BAIXADA'
    end                                                        as situacao_cadastral,
    try_strptime(data_situacao_cadastral, '%Y%m%d')::date      as data_situacao_cadastral,
    motivo_situacao_cadastral                                  as motivo_situacao_codigo,
    try_strptime(data_inicio_atividade, '%Y%m%d')::date        as data_inicio_atividade,
    cnae_fiscal_principal                                      as cnae_principal,
    nullif(trim(bairro), '')                                   as bairro,
    nullif(trim(cep), '')                                      as cep,
    nullif(trim(uf), '')                                       as uf,
    municipio                                                  as municipio_codigo_rfb,
    coalesce(trim(uf) = 'EX', false)                           as is_exterior,
    _competencia,
    _carregado_em
from fonte
