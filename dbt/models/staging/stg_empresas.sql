with fonte as (
    select * from {{ source('raw', 'empresas') }}
)

select
    cnpj_basico,
    natureza_juridica,
    -- 2135 = empresário individual. Serve de aproximação para MEI; a marcação oficial de MEI
    -- está no arquivo do Simples Nacional, que este projeto não carrega.
    (natureza_juridica = '2135')                               as is_empresario_individual,
    qualificacao_responsavel,
    try_cast(replace(capital_social, ',', '.') as decimal(18, 2)) as capital_social,
    porte_empresa                                              as porte_codigo,
    case porte_empresa
        when '01' then 'MICRO EMPRESA'
        when '03' then 'EMPRESA DE PEQUENO PORTE'
        when '05' then 'DEMAIS'
        else 'NAO INFORMADO'
    end                                                        as porte,
    nullif(trim(ente_federativo), '')                          as ente_federativo,
    _competencia,
    _carregado_em
from fonte
