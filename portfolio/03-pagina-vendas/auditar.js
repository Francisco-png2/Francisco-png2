// Auditoria de performance da página (mobile) com Playwright: peso, nº de requisições, LCP, CLS
// e screenshot de cada variação. Uso: node auditar.js [url-ou-arquivo]
const { chromium, devices } = require('playwright');
const path = require('path');
const alvo = process.argv[2] || 'file://' + path.resolve(__dirname, 'index.html');

(async () => {
  const browser = await chromium.launch();
  for (const publico of ['frio', 'quente']) {
    const ctx = await browser.newContext({ ...devices['iPhone 13'] });
    const page = await ctx.newPage();
    let bytes = 0, reqs = 0;
    page.on('response', async r => { reqs++; try { bytes += (await r.body()).length; } catch {} });
    const sep = alvo.includes('?') ? '&' : '?';
    await page.goto(`${alvo}${sep}publico=${publico}`, { waitUntil: 'load' });
    const m = await page.evaluate(() => new Promise(res => {
      let lcp = 0, cls = 0;
      new PerformanceObserver(l => l.getEntries().forEach(e => lcp = e.startTime)).observe({ type: 'largest-contentful-paint', buffered: true });
      new PerformanceObserver(l => l.getEntries().forEach(e => { if (!e.hadRecentInput) cls += e.value; })).observe({ type: 'layout-shift', buffered: true });
      setTimeout(() => res({ lcp: Math.round(lcp), cls: +cls.toFixed(3), h1: document.querySelector(`[data-publico="${document.body.className}"] h1`)?.innerText }), 1500);
    }));
    await page.screenshot({ path: path.join(__dirname, `screenshot_${publico}.png`) });
    console.log(JSON.stringify({ publico, requisicoes: reqs, kb: +(bytes / 1024).toFixed(1), lcp_ms: m.lcp, cls: m.cls, headline: m.h1 }));
    await ctx.close();
  }
  await browser.close();
})();
