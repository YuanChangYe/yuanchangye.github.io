// Run after building dist/. Only the loopback server is accessible to the test page.
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const http = require('node:http');
const path = require('node:path');
const { once } = require('node:events');
const { chromium } = require('playwright-core');
const papers = require('../content/papers.json');
const { github } = require('../content/profile.json');

const mime = {
  '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript',
  '.svg': 'image/svg+xml', '.jpg': 'image/jpeg', '.png': 'image/png',
  '.woff2': 'font/woff2', '.pdf': 'application/pdf', '.bib': 'application/x-bibtex',
  '.txt': 'text/plain', '.xml': 'application/xml',
};

async function serve() {
  const root = await fs.realpath('dist');
  const server = http.createServer(async (req, res) => {
    try {
      const url = new URL(req.url, 'http://localhost');
      const name = url.pathname === '/' ? 'index.html' : decodeURIComponent(url.pathname.slice(1));
      const file = await fs.realpath(path.join(root, name));
      if (!file.startsWith(root + path.sep)) return res.writeHead(403).end();
      const bytes = await fs.readFile(file);
      res.writeHead(200, { 'Content-Type': mime[path.extname(file)] || 'application/octet-stream' });
      res.end(bytes);
    } catch {
      res.writeHead(404).end();
    }
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  return server;
}

async function checkSearchMetadata(page, origin) {
  const home = 'https://yuanchangye.github.io/';
  assert.equal(await page.locator('link[rel="canonical"]').getAttribute('href'), home);
  assert.equal(await page.locator('meta[property="og:url"]').getAttribute('content'), home);
  const profile = JSON.parse(await page.locator('script[type="application/ld+json"]').textContent());
  assert.equal(profile.url, home);
  assert.equal(profile.mainEntity.url, home);
  assert.ok(profile.mainEntity.sameAs.includes(github));
  assert.ok(profile.mainEntity.alternateName.includes(new URL(github).pathname.slice(1)));

  const robots = await page.request.get(origin + '/robots.txt');
  assert.ok(robots.ok());
  assert.ok((await robots.text()).split('\n').includes('Sitemap: ' + home + 'sitemap.xml'));
  const sitemap = await page.request.get(origin + '/sitemap.xml');
  assert.ok(sitemap.ok());
  const urls = await page.evaluate(xml => {
    const doc = new DOMParser().parseFromString(xml, 'application/xml');
    const entries = doc.getElementsByTagNameNS('http://www.sitemaps.org/schemas/sitemap/0.9', 'loc');
    return Array.from(entries, node => node.textContent);
  }, await sitemap.text());
  assert.deepEqual(urls, [home]);
}

async function checkPapers(page) {
  const visible = page.locator('.paper:visible');
  const count = async n => assert.equal(await visible.count(), n, 'visible paper count');
  const byDate = papers.find(p => p.date);
  assert.ok(byDate, 'Expected at least one dated paper');
  await count(papers.length);
  assert.equal(await page.locator('.paper .actions > .pub-meta:first-child + a').count(), papers.length);
  for (const type of ['venue', 'preprint']) {
    await page.click(`button[data-type="${type}"]`);
    await count(papers.filter(p => Boolean(p.venue) === (type === 'venue')).length);
  }
  await page.click('button[data-type=all]');
  const year = byDate.date.slice(0, 4);
  await page.selectOption('#year', year);
  await count(papers.filter(p => p.date.startsWith(year)).length);
  await page.selectOption('#year', '');
  await page.fill('#search', 'nonexistentpaperxyz');
  await count(0);
  await page.click('#reset');
  await count(papers.length);

  const sample = papers.find(p => p.ax) || byDate;
  await page.fill('#search', sample.ax || sample.title);
  await count(1);
  assert.equal(await visible.getAttribute('id'), sample.id);
  assert.equal(await visible.locator('h3').textContent(), sample.title);
  await visible.locator('.art-open').click();
  const art = page.locator('#overviewbox');
  assert.ok(await art.locator('.big-art .diagram').isVisible());
  assert.equal(await art.locator('h3').textContent(), sample.title);
  assert.ok((await art.locator('.art-note').innerText()).trim());
  await page.click('#close-art');
  await visible.locator('summary').click();
  assert.ok(await visible.locator('.summary').isVisible());
  await visible.locator('summary').click();
  await visible.locator('.cite').click();
  const citation = page.locator('#bibbox code');
  assert.ok(await citation.isVisible());
  assert.ok((await citation.innerText()).includes(sample.title));
  await page.keyboard.press('Escape');
  assert.ok(await citation.isHidden());
  await page.fill('#search', '');
  await count(papers.length);
}

async function checkLayout(page, width) {
  await page.setViewportSize({ width, height: width < 768 ? 844 : 980 });
  const problems = await page.evaluate(async () => {
    await document.fonts.ready;
    const rect = selector => document.querySelector(selector).getBoundingClientRect();
    const issues = [];
    if (document.documentElement.scrollWidth > innerWidth) issues.push('horizontal overflow');
    for (const selector of ['.photo', '.scene']) {
      const frame = rect(selector);
      const image = document.querySelector(selector + ' img');
      const box = image.getBoundingClientRect();
      const expected = box.width * image.naturalHeight / image.naturalWidth;
      if (!image.naturalWidth || !box.width || Math.abs(expected - box.height) > 1 ||
          box.top < frame.top || box.bottom > frame.bottom + 1) issues.push(selector + ' crop or distortion');
    }
    const photo = rect('.photo'), scene = rect('.scene');
    const left = rect('.profile').height ? rect('.profile') : photo;
    if (photo.right > scene.left || Math.abs(photo.top - scene.top) > 1 ||
        Math.abs(left.bottom - scene.bottom) > 1) issues.push('profile and skyline alignment');
    return issues;
  });
  assert.deepEqual(problems, [], `${width}px: ${problems.join(', ')}`);
}

async function main() {
  const server = await serve();
  const origin = `http://127.0.0.1:${server.address().port}`;
  let browser;
  try {
    const chrome = process.env.CHROME_PATH;
    browser = await chromium.launch(chrome ? { executablePath: chrome } : { channel: 'chrome' });
    const page = await browser.newPage({ reducedMotion: 'reduce', viewport: { width: 1440, height: 980 } });
    page.setDefaultTimeout(8000);
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    page.on('requestfailed', req => errors.push(`${req.url()} ${req.failure()?.errorText}`));
    page.on('response', res => { if (res.status() >= 400) errors.push(`${res.status()} ${res.url()}`); });
    await page.route('**/*', route => new URL(route.request().url()).origin === origin
      ? route.continue() : route.abort());
    await page.goto(origin);
    await checkSearchMetadata(page, origin);
    const title = await page.title();
    assert.match(title, /Yuanchang Ye.*Academic Homepage/);
    const cv = new URL(await page.locator('a.btn-cv').getAttribute('href'), origin);
    assert.equal(cv.origin, origin);
    const pdf = await page.request.get(cv.href);
    assert.ok(pdf.ok() && (await pdf.body()).subarray(0, 5).toString() === '%PDF-', 'Invalid CV link');
    await checkPapers(page);
    for (const lang of ['en', 'zh-Hans']) {
      if (lang !== 'en') await page.click('#language');
      assert.equal(await page.getAttribute('html', 'lang'), lang);
      if (lang === 'zh-Hans') {
        assert.match(await page.locator('#count').innerText(), /研究/);
        assert.match(await page.title(), /学术主页/);
      }
      for (const width of [320, 390, 768, 1280, 1440]) await checkLayout(page, width);
    }
    await page.click('#language');
    assert.equal(await page.title(), title);
    assert.deepEqual(errors, []);
    console.log(`Passed: search metadata, sitemap, ${papers.length} papers, filters, overview, BibTeX, CV, two languages, five widths.`);
  } finally {
    server.close();
    await browser?.close();
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
