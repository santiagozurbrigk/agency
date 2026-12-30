// Exporta que-incluye-genesis.html a PDF: node generar-pdf-oferta.js
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + __dirname + '/que-incluye-genesis.html', { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.pdf({ path: __dirname + '/Genesis-OS-y-Lite-que-incluye.pdf', preferCSSPageSize: true, printBackground: true });
  await b.close();
})();
