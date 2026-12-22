// Renders posters.html to PNGs: node render.js <out dir>. Convert to WebP into assets/images/posters/.
const { chromium } = require("playwright");
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1100, height: 1300 } });
  await page.goto("file://" + __dirname + "/posters.html");
  await page.waitForSelector("body[data-ready]");
  for (const p of await page.$$(".p")) await p.screenshot({ path: `${process.argv[2]}/${await p.getAttribute("id")}.png` });
  await browser.close();
})();
