# Guia de métricas por canal — o que olhar e o que fazer

Valores de referência variam muito por nicho, ticket e temperatura do público. **Compare com o
histórico do próprio expert** antes de qualquer benchmark de mercado.

## Meta Ads
| Métrica | Fórmula | Se estiver ruim, suspeite de… |
|---|---|---|
| CPM | custo ÷ impressões × 1000 | público pequeno/saturado, leilão concorrido |
| CTR (link) | cliques no link ÷ impressões | criativo/gancho fraco |
| CPC | custo ÷ cliques | CTR baixo ou CPM alto |
| Taxa de conversão da página | leads ÷ visualizações da página | página lenta, promessa desalinhada com o anúncio |
| CPL | custo ÷ leads | a soma de tudo acima |
| Frequência | impressões ÷ alcance | fadiga de criativo (acima de ~3 em captação, revise) |
| Hook rate (vídeo) | views de 3s ÷ impressões | primeiros 3 segundos |
| ROAS | receita ÷ investimento | qualidade do lead ou oferta |

## Google Ads (Search e YouTube)
- Search: parcela de impressões, CTR, CPC, índice de qualidade, conversão por palavra-chave, termos de pesquisa negativos.
- YouTube: CPV, taxa de visualização, % assistido (25/50/75/100), cliques na CTA.

## Página de vendas — frio x quente
| | Público frio | Público quente |
|---|---|---|
| Objetivo da página | educar, provar, gerar desejo | remover objeção e dar urgência |
| Métricas | scroll 50/75 %, tempo na página, cliques na CTA | taxa de checkout iniciado, conversão do checkout |
| Diagnóstico | abandono no topo = headline; no meio = prova fraca | checkout alto e venda baixa = preço/pagamento/checkout |
Sempre: LCP < 2,5 s no celular, CLS ≈ 0 (ver `03-pagina-vendas/auditar.js`).

## YouTube (orgânico)
CTR da thumbnail, duração média da visualização, retenção nos 30 primeiros segundos, inscritos por vídeo, cliques em links/cards.

## Instagram
Alcance de não seguidores, retenção de Reels, salvamentos e compartilhamentos (sinal de valor), respostas nos stories,
cliques no link, entradas no grupo de WhatsApp por stories.

## TikTok
Tempo médio assistido, % assistido até o fim, taxa de repetição, compartilhamentos, visitas ao perfil → seguidores.
Em Ads: hook rate (2s/6s), CPC, CPL, desempenho de Spark Ads vs. anúncio comum.

## E-mail e WhatsApp
| | E-mail | WhatsApp |
|---|---|---|
| Entrega | entregues ÷ enviados | entregues ÷ enviados (números inválidos, bloqueios) |
| Engajamento | abertura (pouco confiável desde o Apple MPP) e CTR/CTOR | leitura e cliques no botão |
| Saúde da lista | descadastros, spam, bounce | saídas do grupo, bloqueios, qualidade do número na Meta |
| Resultado | **ROAS = receita com utm_source=email ÷ custo** | **ROAS = receita com utm_source=whatsapp ÷ custo** |
