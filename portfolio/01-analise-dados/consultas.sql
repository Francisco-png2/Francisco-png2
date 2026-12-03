-- Consultas de acompanhamento de lançamento (SQLite; compatíveis com Postgres com ajustes mínimos)

-- name: cpl_por_canal
SELECT g.canal,
       ROUND(SUM(g.investimento), 2)                         AS investimento,
       (SELECT COUNT(*) FROM leads l WHERE l.utm_source = g.canal) AS leads,
       ROUND(SUM(g.investimento) * 1.0 /
             NULLIF((SELECT COUNT(*) FROM leads l WHERE l.utm_source = g.canal), 0), 2) AS cpl,
       ROUND(100.0 * SUM(g.cliques) / SUM(g.impressoes), 2)  AS ctr_pct,
       ROUND(SUM(g.investimento) / SUM(g.cliques), 2)        AS cpc
FROM gastos_ads g GROUP BY g.canal ORDER BY cpl;

-- name: cpl_por_campanha
WITH inv AS (SELECT canal, campanha, SUM(investimento) investimento FROM gastos_ads GROUP BY 1, 2),
     ld  AS (SELECT utm_source canal, utm_campaign campanha, COUNT(*) leads FROM leads GROUP BY 1, 2)
SELECT inv.canal, inv.campanha, ROUND(inv.investimento, 2) investimento, ld.leads,
       ROUND(inv.investimento / ld.leads, 2) cpl
FROM inv JOIN ld USING (canal, campanha) ORDER BY cpl;

-- name: leads_por_dia
SELECT DATE(criado_em) dia, COUNT(*) leads,
       SUM(temperatura = 'quente') quentes, SUM(entrou_grupo_wpp) no_grupo
FROM leads GROUP BY 1 ORDER BY 1;

-- name: conversao_por_temperatura
SELECT l.temperatura, COUNT(DISTINCT l.id) leads,
       COUNT(p.id) FILTER (WHERE p.status = 'aprovado') vendas,
       ROUND(100.0 * COUNT(p.id) FILTER (WHERE p.status = 'aprovado') / COUNT(DISTINCT l.id), 2) conv_pct
FROM leads l LEFT JOIN pedidos p ON p.lead_id = l.id GROUP BY 1;

-- name: roas_por_origem
WITH receita AS (SELECT origem_ultimo_clique origem, COUNT(*) vendas, SUM(valor) receita
                 FROM pedidos WHERE status = 'aprovado' GROUP BY 1),
     custo AS (SELECT canal origem, SUM(custo) custo FROM disparos GROUP BY 1
               UNION ALL SELECT 'meta', SUM(investimento) FROM gastos_ads WHERE canal = 'meta')
SELECT r.origem, r.vendas, ROUND(r.receita, 2) receita, ROUND(c.custo, 2) custo,
       ROUND(r.receita / NULLIF(c.custo, 0), 2) roas
FROM receita r LEFT JOIN custo c USING (origem) ORDER BY roas DESC;

-- name: disparos_funil
SELECT canal, SUM(enviados) enviados,
       ROUND(100.0 * SUM(entregues) / SUM(enviados), 1) entrega_pct,
       ROUND(100.0 * SUM(abertos) / SUM(entregues), 1) abertura_pct,
       ROUND(100.0 * SUM(cliques) / SUM(abertos), 1) ctor_pct,
       ROUND(SUM(custo), 2) custo
FROM disparos GROUP BY 1;

-- name: pagina_vendas_por_publico
SELECT s.publico, SUM(s.sessoes) sessoes, SUM(s.checkouts_iniciados) checkouts,
       ROUND(100.0 * SUM(s.checkouts_iniciados) / SUM(s.sessoes), 2) taxa_checkout_pct
FROM sessoes_pagina s GROUP BY 1;

-- name: vendas_por_dia_carrinho
SELECT DATE(criado_em) dia, COUNT(*) FILTER (WHERE status = 'aprovado') aprovadas,
       COUNT(*) FILTER (WHERE status = 'recusado') recusadas,
       ROUND(SUM(valor) FILTER (WHERE status = 'aprovado'), 2) receita
FROM pedidos GROUP BY 1 ORDER BY 1;

-- name: resumo_geral
SELECT (SELECT COUNT(*) FROM leads) leads,
       (SELECT ROUND(SUM(investimento), 2) FROM gastos_ads) investimento_ads,
       (SELECT ROUND(SUM(investimento) / (SELECT COUNT(*) FROM leads WHERE utm_campaign <> 'organico'), 2)
          FROM gastos_ads) cpl_pago,
       (SELECT COUNT(*) FROM pedidos WHERE status = 'aprovado') vendas,
       (SELECT ROUND(SUM(valor), 2) FROM pedidos WHERE status = 'aprovado') faturamento,
       (SELECT ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM leads), 2) FROM pedidos WHERE status = 'aprovado') conv_geral_pct,
       (SELECT ROUND((SELECT SUM(valor) FROM pedidos WHERE status = 'aprovado') /
               ((SELECT SUM(investimento) FROM gastos_ads) + (SELECT SUM(custo) FROM disparos)), 2)) roas_total;
