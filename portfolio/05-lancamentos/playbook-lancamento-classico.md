# Playbook — Lançamento clássico (captação → CPL → carrinho)

Visão de quem **planeja e executa** a captação e o carrinho, não de uma função isolada.

## Linha do tempo (exemplo de 4 semanas)
| Fase | Duração | O que eu faço | Métrica-chave que acompanho |
|---|---|---|---|
| Planejamento | D-30 a D-21 | Meta de faturamento → engenharia reversa (vendas ÷ conversão = leads; leads × CPL = verba) | Verba x meta, CPL máximo aceitável |
| Aquecimento | D-21 a D-14 | Conteúdo orgânico (IG/YouTube/TikTok), lista de espera | Alcance, salvamentos, inscritos novos |
| Captação | D-14 a D-1 | Campanhas Meta/Google/TikTok, página de captura, grupos de WhatsApp | Leads/dia, CPL, taxa de conversão da captura, % no grupo |
| CPL (aulas) | 3–4 dias | Lembretes por e-mail/WhatsApp, remarketing para quem não assistiu | Taxa de presença, retenção, comentários |
| Carrinho | 5–7 dias | Abertura com urgência, disparos por segmento, recuperação de checkout, fechamento | Vendas/dia, conversão da página (frio x quente), ROAS por canal |
| Pós | 7 dias | Debriefing com números, reembolsos, aprendizados | Faturamento líquido, reembolso %, ROAS total |

## Engenharia reversa (template)
```
Meta de faturamento ............ R$ ______
Ticket médio ................... R$ ______
Vendas necessárias ............. meta ÷ ticket = ______
Conversão lead→venda esperada .. ______ %   (use o histórico do expert, não benchmark de internet)
Leads necessários .............. vendas ÷ conversão = ______
CPL máximo ..................... (meta × margem para mídia) ÷ leads = R$ ______
```

## Rotina diária na captação
1. `01-analise-dados/relatorio.py` contra a base → CPL por campanha/criativo.
2. Pausar criativos com CPL > teto por 2 dias seguidos; escalar os que estão abaixo.
3. Checar taxa de conversão da página de captura (queda = problema de página, não de anúncio).

## Rotina no carrinho
- Manhã: vendas da noite por origem (`roas_por_origem`), checkouts abandonados → disparo de recuperação (`04-disparos`).
- Tarde: conversão da página por público; se o frio não converte, mandar o frio para a versão com mais prova.
- Noite: disparos de urgência segmentados (quem viu as aulas ≠ quem não viu).
