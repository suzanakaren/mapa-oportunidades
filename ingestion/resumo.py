"""Mostra o que há no schema RAW (tabelas, linhas, colunas). Uso: python -m ingestion.resumo"""
import duckdb

from . import config as cfg

con = duckdb.connect(str(cfg.DB_PATH), read_only=True)
tabelas = con.execute(
    "SELECT table_name FROM information_schema.tables WHERE table_schema = 'raw' ORDER BY 1"
).fetchall()
for (t,) in tabelas:
    n = con.execute(f"SELECT count(*) FROM raw.{t}").fetchone()[0]
    cols = [c[0] for c in con.execute(f"DESCRIBE raw.{t}").fetchall()]
    print(f"raw.{t}: {n:,} linhas | {len(cols)} colunas".replace(",", "."))
    print("   ", ", ".join(cols))
tam = cfg.DB_PATH.stat().st_size / 1e9
print(f"\nArquivo do warehouse: {tam:.2f} GB")
