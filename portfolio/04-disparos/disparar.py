"""Disparo segmentado de e-mail (SMTP) e WhatsApp (WhatsApp Cloud API oficial da Meta).

- Por padrão roda em --dry-run: monta tudo e registra no log, mas NÃO envia.
- Só envia para quem tem opt-in (LGPD) e respeita limite de envios por segundo.
- Cada link recebe UTMs próprias, para medir o ROAS de cada disparo na base de pedidos.

Uso:
  python disparar.py --canal email    --segmento quente --campanha abertura_carrinho
  python disparar.py --canal whatsapp --segmento grupo  --campanha ultimas_horas --enviar

Variáveis de ambiente (nunca no código):
  SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASS, EMAIL_REMETENTE
  WPP_TOKEN, WPP_PHONE_ID
"""
import argparse
import csv
import json
import os
import smtplib
import time
import urllib.request
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path
from string import Template
from urllib.parse import urlencode

AQUI = Path(__file__).parent
URL_PAGINA = "https://exemplo.com/oferta"

SEGMENTOS = {
    "todos":  lambda l: True,
    "quente": lambda l: l["temperatura"] == "quente",
    "frio":   lambda l: l["temperatura"] == "frio",
    "grupo":  lambda l: l["entrou_grupo_wpp"] == "1",
    "checkout_abandonado": lambda l: l["iniciou_checkout"] == "1" and l["comprou"] == "0",
}

EMAIL_ASSUNTO = Template("$nome, as inscrições abriram")
EMAIL_CORPO = Template(
    "Oi, $nome!\n\nO carrinho da Turma 3 está aberto e o bônus de ação rápida vale só até hoje, 23h59.\n\n"
    "Garanta sua vaga: $link\n\nSe não quiser mais receber, responda SAIR.\n")


def link_utm(canal: str, campanha: str, lead_id: str) -> str:
    return URL_PAGINA + "?" + urlencode({"utm_source": canal, "utm_medium": "disparo",
                                         "utm_campaign": campanha, "utm_content": lead_id})


def enviar_email(lead: dict, campanha: str, smtp) -> None:
    msg = EmailMessage()
    msg["From"], msg["To"] = os.environ["EMAIL_REMETENTE"], lead["email"]
    msg["Subject"] = EMAIL_ASSUNTO.substitute(nome=lead["nome"])
    msg["List-Unsubscribe"] = f"<mailto:{os.environ['EMAIL_REMETENTE']}?subject=SAIR>"
    msg.set_content(EMAIL_CORPO.substitute(nome=lead["nome"], link=link_utm("email", campanha, lead["id"])))
    smtp.send_message(msg)


def enviar_whatsapp(lead: dict, campanha: str, template: str) -> None:
    # Mensagens de marketing fora da janela de 24h exigem template aprovado pela Meta.
    corpo = {
        "messaging_product": "whatsapp", "to": lead["telefone"], "type": "template",
        "template": {"name": template, "language": {"code": "pt_BR"},
                     "components": [{"type": "body", "parameters": [{"type": "text", "text": lead["nome"]}]},
                                    {"type": "button", "sub_type": "url", "index": "0",
                                     "parameters": [{"type": "text", "text": "?" + link_utm(
                                         "whatsapp", campanha, lead["id"]).split("?", 1)[1]}]}]},
    }
    req = urllib.request.Request(
        f"https://graph.facebook.com/v21.0/{os.environ['WPP_PHONE_ID']}/messages",
        data=json.dumps(corpo).encode(), method="POST",
        headers={"Authorization": f"Bearer {os.environ['WPP_TOKEN']}", "Content-Type": "application/json"})
    urllib.request.urlopen(req, timeout=15).read()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--canal", choices=["email", "whatsapp"], required=True)
    ap.add_argument("--segmento", choices=SEGMENTOS, default="todos")
    ap.add_argument("--campanha", required=True)
    ap.add_argument("--template-wpp", default="abertura_carrinho")
    ap.add_argument("--leads", default=AQUI / "leads_exemplo.csv")
    ap.add_argument("--por-segundo", type=float, default=10)
    ap.add_argument("--enviar", action="store_true", help="sem isso, roda em dry-run")
    a = ap.parse_args()

    with open(a.leads, newline="", encoding="utf-8") as f:
        leads = [l for l in csv.DictReader(f)]
    campo_optin = "optin_email" if a.canal == "email" else "optin_whatsapp"
    alvo = [l for l in leads if l[campo_optin] == "1" and SEGMENTOS[a.segmento](l)]
    print(f"{len(leads)} leads | {len(alvo)} no segmento '{a.segmento}' com opt-in de {a.canal} | "
          f"{'ENVIO REAL' if a.enviar else 'DRY-RUN'}")

    smtp = None
    if a.enviar and a.canal == "email":
        smtp = smtplib.SMTP(os.environ["SMTP_HOST"], int(os.environ.get("SMTP_PORT", 587)))
        smtp.starttls(); smtp.login(os.environ["SMTP_USER"], os.environ["SMTP_PASS"])

    log = AQUI / "log_disparos.csv"
    novo = not log.exists()
    with open(log, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if novo:
            w.writerow(["quando", "canal", "campanha", "lead_id", "status", "detalhe"])
        ok = erro = 0
        for lead in alvo:
            status, det = "dry-run", link_utm(a.canal, a.campanha, lead["id"])
            if a.enviar:
                try:
                    enviar_email(lead, a.campanha, smtp) if a.canal == "email" else \
                        enviar_whatsapp(lead, a.campanha, a.template_wpp)
                    status, ok = "enviado", ok + 1
                except Exception as e:  # registra e segue: um número inválido não derruba o disparo
                    status, det, erro = "erro", str(e)[:200], erro + 1
                time.sleep(1 / a.por_segundo)
            w.writerow([datetime.now().isoformat(timespec="seconds"), a.canal, a.campanha, lead["id"], status, det])
    if smtp:
        smtp.quit()
    print(f"concluído: {len(alvo)} processados, {ok} enviados, {erro} erros → {log.name}")


if __name__ == "__main__":
    main()
