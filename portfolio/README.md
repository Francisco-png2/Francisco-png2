# Portfólio — Estrategista Digital com Domínio de IA

Projetos funcionais feitos e operados com **Claude Code**, aplicados à operação de lançamentos digitais.
Os dados dos projetos são **simulados** (marcados como tal); os cases reais ficam em `05-lancamentos/`.

| # | Projeto | O que demonstra | Como rodar |
|---|---|---|---|
| 01 | [Análise de dados do lançamento](01-analise-dados/) | SQL sobre a base da empresa: CPL por canal/campanha, conversão frio x quente, ROAS por origem, funil dos disparos | `python gerar_base.py && python relatorio.py` |
| 02 | [Edição de vídeo](02-edicao-video/) | Jump cut automático, áudio a -14 LUFS, legenda queimada, 16:9 → 9:16, thumbnail | `./demo.sh` |
| 03 | [Página de vendas](03-pagina-vendas/) | Uma página, duas versões (frio/quente por UTM), UTMs repassadas ao checkout, eventos de Pixel/GA4, scroll depth, auditoria de LCP/CLS | abrir `index.html?publico=frio` · `node auditar.js` |
| 04 | [Disparos de e-mail e WhatsApp](04-disparos/) | Segmentação (quente, grupo, checkout abandonado), opt-in LGPD, API oficial do WhatsApp, UTM por disparo para medir ROAS, dry-run | `python disparar.py --canal email --segmento quente --campanha teste` |
| 05 | [Lançamentos](05-lancamentos/) | Playbooks de lançamento clássico e meteórico + template de case | — |
| 06 | [Métricas](06-metricas/guia-de-metricas.md) | Meta Ads, Google Ads, página (frio/quente), YouTube, Instagram, TikTok, e-mail, WhatsApp | — |

Os projetos se conectam: o disparo (04) gera links com UTM → a página (03) repassa as UTMs ao checkout →
a análise (01) calcula o ROAS de cada canal a partir dos pedidos.

## Exemplo de resultado (dados simulados)
| leads | investimento | CPL pago | vendas | faturamento | conversão | ROAS total |
|---|---|---|---|---|---|---|
| 7.196 | R$ 28.033 | R$ 4,72 | 107 | R$ 106.679 | 1,49 % | 3,67 |

Veja o relatório completo em [`01-analise-dados/relatorio.md`](01-analise-dados/relatorio.md).

Requisitos: Python 3.10+, ffmpeg, Node + Playwright (só para a auditoria da página). Sem dependências externas em Python.

Veja também o [plano de ação](PLANO-DE-ACAO.md).
