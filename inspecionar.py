import duckdb

FONTES = [
    ("cnpjaberto/cnpj-dados-receita-brasil-2026-11", ["estabelecimentos", "empresas"]),
    ("andrelacerda23/cnpj-dados-receita-brasil-2026-10", ["cnaes", "municipios"]),
]
con = duckdb.connect()
for repo, tabelas in FONTES:
    for t in tabelas:
        url = f"hf://datasets/{repo}/{t}/*.parquet"
        print(f"\n===== {repo} :: {t}")
        try:
            print(con.sql(f"DESCRIBE SELECT * FROM '{url}'").df()[["column_name", "column_type"]].to_string(index=False))
            if t in ("cnaes", "municipios"):
                print(con.sql(f"SELECT * FROM '{url}' LIMIT 3").df().to_string(index=False))
            else:
                print("linhas:", con.sql(f"SELECT count(*) FROM '{url}'").fetchone()[0])
        except Exception as e:
            print("ERRO:", e)
