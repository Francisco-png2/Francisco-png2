"""Roda as consultas de consultas.sql e gera relatorio.md com as métricas do lançamento.

Uso:  python relatorio.py [caminho_do_banco.db]
"""
import re
import sqlite3
import sys
from pathlib import Path

AQUI = Path(__file__).parent


def carregar_consultas() -> dict[str, str]:
    texto = (AQUI / "consultas.sql").read_text(encoding="utf-8")
    blocos = re.split(r"^-- name: (\w+)\s*$", texto, flags=re.M)[1:]
    return {blocos[i]: blocos[i + 1].strip() for i in range(0, len(blocos), 2)}


def tabela_md(cur: sqlite3.Cursor) -> str:
    cols = [c[0] for c in cur.description]
    linhas = cur.fetchall()
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    out += ["| " + " | ".join("" if v is None else str(v) for v in r) + " |" for r in linhas]
    return "\n".join(out)


def main() -> None:
    db = Path(sys.argv[1]) if len(sys.argv) > 1 else AQUI / "lancamento.db"
    con = sqlite3.connect(db)
    partes = ["# Relatório do lançamento (dados SIMULADOS)\n"]
    for nome, sql in carregar_consultas().items():
        partes.append(f"## {nome.replace('_', ' ').capitalize()}\n\n{tabela_md(con.execute(sql))}\n")
    (AQUI / "relatorio.md").write_text("\n".join(partes), encoding="utf-8")
    print("relatorio.md gerado")


if __name__ == "__main__":
    main()
