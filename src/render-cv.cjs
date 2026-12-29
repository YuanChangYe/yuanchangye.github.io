// Render the same CV locally and in Actions, using only the checked-in fonts.
const assert = require('node:assert/strict');
const { resolve } = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require('playwright-core');

async function main() {
  const chrome = process.env.CHROME_PATH;
  const browser = await chromium.launch(chrome ? { executablePath: chrome } : { channel: 'chrome' });
  try {
    const page = await browser.newPage({ viewport: { width: 680, height: 1010 } });
    const failed = [];
    page.on('requestfailed', req => failed.push(req.url()));
    await page.emulateMedia({ media: 'print' });
    await page.goto(pathToFileURL(resolve('.preview/cv.html')).href);
    await page.evaluate(async () => { await document.fonts.ready; });
    assert.deepEqual(failed, [], 'Missing CV resources');
    const ok = await page.evaluate(() => [...document.fonts].every(f => f.status === 'loaded'));
    assert.ok(ok, 'A local font failed to load');
    const pdf = await page.pdf({
      path: 'dist/assets/Yuanchang-Ye-CV.pdf', format: 'A4',
      preferCSSPageSize: true, tagged: true, printBackground: true,
    });
    assert.ok(pdf.length > 10240);
    const count = pdf.toString('latin1').match(/\/Type\s*\/Page\b/g)?.length;
    console.log('CV rendered:', count || 'unknown', 'page(s).');
    if (count > 1) console.log('The CV is now longer than one page. Review the page breaks.');
  } finally { await browser.close(); }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
