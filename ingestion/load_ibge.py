"""E + L dos dados do IBGE: copia população e renda por município para o schema RAW, SEM transformar.

Mesma regra da carga de CNPJ: tudo entra como texto, do jeito que a API devolve.
A conversão para número e a escolha de nomes acontecem no dbt (camada staging).

Uso (a partir da raiz do projeto):
    python -m ingestion.load_ibge
"""
import time

import pandas as pd
import requests

from . import config as cfg
from .load_cnpj import conectar


def buscar(url, tentativas=4):
    """Baixa uma consulta do SIDRA. Tenta de novo se a API falhar, esperando mais a cada vez."""
    for i in range(1, tentativas + 1):
        try:
            r = requests.get(url, headers={"Accept": "application/json"}, timeout=120)
            r.raise_for_status()
            return r.json()
        except (requests.RequestException, ValueError) as e:
            if i == tentativas:
                raise SystemExit(f"O IBGE não respondeu depois de {tentativas} tentativas: {e}")
            espera = 5 * 2 ** (i - 1)
            print(f"   tentativa {i} falhou; nova tentativa em {espera}s")
            time.sleep(espera)


def carregar(con, tabela, caminho):
    url = cfg.SIDRA_BASE + caminho
    print(f"\n>> raw.{tabela}  <-  {url}")
    dados = buscar(url)
    # O primeiro item da resposta é o cabeçalho com a descrição das colunas, não é dado.
    df = pd.DataFrame(dados[1:], dtype="string")
    if len(df) < cfg.MIN_MUNICIPIOS_IBGE:
        raise SystemExit(f"Só vieram {len(df)} municípios em {tabela}. A tabela anterior foi mantida.")
    con.register("df_ibge", df)
    con.execute(f"""
        CREATE OR REPLACE TABLE raw.{tabela} AS
        SELECT *, ? AS _fonte, current_timestamp AS _carregado_em
        FROM df_ibge
    """, [url])
    con.unregister("df_ibge")
    print(f"   {len(df)} linhas, ano {df['D3C'].iloc[0]}")


def main():
    con = conectar()
    for tabela, caminho in cfg.SIDRA_TABELAS.items():
        carregar(con, tabela, caminho)
    con.close()
    print("\nCarga do IBGE concluída.")


if __name__ == "__main__":
    main()
