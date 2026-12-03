"""Gera um banco SQLite SIMULADO de um lançamento (captação + CPL + carrinho).

Os dados são sintéticos (seed fixa) e servem só para demonstrar a análise.
Em produção, troque a conexão por Postgres/MySQL da empresa (ver README).
"""
import random
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

random.seed(42)
DB = Path(__file__).with_name("lancamento.db")
INICIO = datetime(2026, 10, 1)
DIAS_CAPTACAO, DIAS_CPL, DIAS_CARRINHO = 14, 4, 7
TICKET = 997.0

SCHEMA = """
DROP TABLE IF EXISTS gastos_ads; DROP TABLE IF EXISTS leads;
DROP TABLE IF EXISTS disparos; DROP TABLE IF EXISTS pedidos; DROP TABLE IF EXISTS sessoes_pagina;
CREATE TABLE gastos_ads (dia TEXT, canal TEXT, campanha TEXT, investimento REAL,
                         impressoes INT, cliques INT);
CREATE TABLE leads (id INTEGER PRIMARY KEY, criado_em TEXT, utm_source TEXT,
                    utm_campaign TEXT, temperatura TEXT, entrou_grupo_wpp INT);
CREATE TABLE disparos (id INTEGER PRIMARY KEY, canal TEXT, enviado_em TEXT, fase TEXT,
                       enviados INT, entregues INT, abertos INT, cliques INT, custo REAL);
CREATE TABLE pedidos (id INTEGER PRIMARY KEY, lead_id INT, criado_em TEXT, valor REAL,
                      status TEXT, origem_ultimo_clique TEXT);
CREATE TABLE sessoes_pagina (dia TEXT, publico TEXT, sessoes INT, checkouts_iniciados INT);
"""

CAMPANHAS = {
    "meta": [("captacao_frio_interesses", 0.9), ("captacao_lookalike", 1.1), ("remarketing_cpl", 0.5)],
    "google": [("search_marca", 0.4), ("youtube_instream", 0.7)],
    "tiktok": [("captacao_spark_ads", 0.6)],
}
CPL_BASE = {"meta": 4.2, "google": 6.5, "tiktok": 3.8, "organico": None}


def main() -> None:
    con = sqlite3.connect(DB)
    con.executescript(SCHEMA)
    leads = []
    for d in range(DIAS_CAPTACAO + DIAS_CPL):
        dia = INICIO + timedelta(days=d)
        for canal, camps in CAMPANHAS.items():
            for camp, peso in camps:
                invest = round(random.uniform(250, 600) * peso * (0.4 if d >= DIAS_CAPTACAO else 1), 2)
                cpc = random.uniform(0.7, 2.2)
                cliques = int(invest / cpc)
                imp = int(cliques / random.uniform(0.008, 0.02))
                con.execute("INSERT INTO gastos_ads VALUES (?,?,?,?,?,?)",
                            (dia.date().isoformat(), canal, camp, invest, imp, cliques))
                n = int(invest / (CPL_BASE[canal] * random.uniform(0.8, 1.35)))
                for _ in range(n):
                    leads.append((dia + timedelta(minutes=random.randint(0, 1439)), canal, camp))
        for _ in range(random.randint(40, 90)):  # orgânico (Instagram/YouTube)
            leads.append((dia + timedelta(minutes=random.randint(0, 1439)),
                          random.choice(["instagram", "youtube"]), "organico"))

    for i, (ts, src, camp) in enumerate(leads, 1):
        temp = "quente" if src in ("instagram", "youtube") or "remarketing" in camp else "frio"
        grupo = int(random.random() < (0.55 if temp == "quente" else 0.32))
        con.execute("INSERT INTO leads VALUES (?,?,?,?,?,?)",
                    (i, ts.isoformat(), src, camp, temp, grupo))

    carrinho = INICIO + timedelta(days=DIAS_CAPTACAO + DIAS_CPL)
    for d in range(DIAS_CARRINHO):
        dia = carrinho + timedelta(days=d)
        urg = 2.2 if d in (0, DIAS_CARRINHO - 1) else 1.0
        for canal, custo_unit in (("email", 0.0008), ("whatsapp", 0.05)):
            env = len(leads) if canal == "email" else int(len(leads) * 0.38)
            ent = int(env * random.uniform(0.93, 0.99))
            abe = int(ent * (random.uniform(0.18, 0.3) if canal == "email" else random.uniform(0.6, 0.8)))
            cli = int(abe * random.uniform(0.08, 0.18) * urg)
            con.execute("INSERT INTO disparos (canal,enviado_em,fase,enviados,entregues,abertos,cliques,custo)"
                        " VALUES (?,?,?,?,?,?,?,?)",
                        (canal, dia.isoformat(), "carrinho", env, ent, abe, cli, round(env * custo_unit, 2)))
        for pub, base in (("frio", 900), ("quente", 2600)):
            s = int(base * urg * random.uniform(0.8, 1.2))
            con.execute("INSERT INTO sessoes_pagina VALUES (?,?,?,?)",
                        (dia.date().isoformat(), pub, s, int(s * (0.03 if pub == "frio" else 0.09))))

    pid = 0
    for lid, (ts, src, camp) in enumerate(leads, 1):
        temp = "quente" if src in ("instagram", "youtube") or "remarketing" in camp else "frio"
        p = 0.028 if temp == "quente" else 0.011
        if random.random() < p:
            pid += 1
            d = random.choices(range(DIAS_CARRINHO), weights=[30, 10, 8, 7, 8, 12, 35])[0]
            origem = random.choices(["whatsapp", "email", "meta", "organico"], weights=[38, 22, 28, 12])[0]
            status = random.choices(["aprovado", "reembolsado", "recusado"], weights=[86, 5, 9])[0]
            con.execute("INSERT INTO pedidos VALUES (?,?,?,?,?,?)",
                        (pid, lid, (carrinho + timedelta(days=d, hours=random.randint(0, 23))).isoformat(),
                         TICKET, status, origem))
    con.commit()
    print(f"Base gerada em {DB} | leads={len(leads)} pedidos={pid}")


if __name__ == "__main__":
    main()
