// Usage: node render.js [slug]   (renders every entry in interviews.json, or just one)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const list = JSON.parse(fs.readFileSync(path.join(__dirname, 'interviews.json'), 'utf8'));
const only = process.argv[2];
// Camera windows: inside edge of the 6px borders in template.html
const windows = [[202, 174], [978, 174]], W = 740, H = 411, R = 16;

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  for (const it of list.filter(i => !only || i.slug === only)) {
    await page.goto('file://' + path.join(__dirname, 'template.html'));
    await page.evaluate(async it => {
      for (const k of ['interviewer', 'author', 'topic']) {
        const el = document.querySelector(`[data-f=${k}]`);
        el.textContent = it[k];
        if (!it[k] && k !== 'topic') el.parentElement.style.display = 'none';
      }
      await document.fonts.ready;
      // Shrink long text until it fits: names on one line, topic on at most two
      const fit = (el, ok) => { let s = parseFloat(getComputedStyle(el).fontSize); while (!ok() && s > 20) el.style.fontSize = --s + 'px'; };
      for (const k of ['interviewer', 'author']) { const el = document.querySelector(`[data-f=${k}]`); fit(el, () => el.offsetWidth <= 740); }
      const t = document.querySelector('[data-f=topic]');
      fit(t, () => t.offsetHeight <= 150 && t.scrollWidth <= 1280);
    }, it);
    const out = path.join(__dirname, 'png', it.slug);
    await page.screenshot({ path: out + '.png' });
    // Same frame with the two camera windows cut out (alpha 0)
    await page.evaluate(({ windows, W, H, R }) => {
      const hole = ([x, y]) => `M${x + R} ${y}h${W - 2 * R}a${R} ${R} 0 0 1 ${R} ${R}v${H - 2 * R}a${R} ${R} 0 0 1 -${R} ${R}h-${W - 2 * R}a${R} ${R} 0 0 1 -${R} -${R}v-${H - 2 * R}a${R} ${R} 0 0 1 ${R} -${R}z`;
      const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080"><path fill-rule="evenodd" d="M0 0H1920V1080H0z${windows.map(hole).join('')}"/></svg>`;
      document.getElementById('frame').style.mask = `url("data:image/svg+xml,${encodeURIComponent(svg)}")`;
    }, { windows, W, H, R });
    await page.screenshot({ path: out + '-overlay.png', omitBackground: true });
    console.log(it.slug);
  }
  await browser.close();
})();
