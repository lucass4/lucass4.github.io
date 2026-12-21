// Serve a Hugo build on localhost, then run:
// node tests/diagram-reflow.cjs <public-directory> <server-origin>
// Requires playwright-core and its Chromium browser in the test environment.
const assert = require('node:assert/strict');
const { readdir } = require('node:fs/promises');
const path = require('node:path');
const { chromium } = require('playwright-core');

async function test(output, origin) {
  const figures = path.join(output, 'figures');
  const files = (await readdir(figures, { recursive: true }))
    .filter(file => path.basename(file) === 'index.html');
  assert.ok(files.length, 'expected standalone diagrams in the production build');

  const browser = await chromium.launch({ channel: 'chromium' });
  try {
    const page = await browser.newPage();
    for (const [width, height] of [[320, 844], [390, 844], [1440, 900], [3440, 1440]]) {
      await page.setViewportSize({ width, height });
      for (const colorScheme of ['light', 'dark']) {
        await page.emulateMedia({ colorScheme });
        for (const file of files) {
          const url = new URL('figures/' + file.split(path.sep).join('/'), origin);
          await page.goto(url.href);
          const result = await page.locator('.drawing').evaluate(drawing => {
            const root = document.documentElement;
            drawing.scrollLeft = 100;
            return {
              pageFits: root.scrollWidth <= root.clientWidth,
              canPan: drawing.scrollLeft > 0,
              needsPan: drawing.scrollWidth > drawing.clientWidth,
            };
          });
          const label = [file, width, colorScheme].join(' · ');
          assert.ok(result.pageFits, 'page overflows: ' + label);
          assert.equal(result.canPan, result.needsPan, label);
          if (width <= 390) assert.ok(result.canPan, 'mobile drawing must pan: ' + label);
        }
      }
    }
    console.log(files.length + ' standalone diagram pages passed at four widths in both themes');
  } finally {
    await browser.close();
  }
}

test(...process.argv.slice(2)).catch(error => { console.error(error); process.exitCode = 1; });
