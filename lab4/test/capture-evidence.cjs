const { chromium } = require('../../../.tools/browser/node_modules/playwright');
const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const root = path.resolve(__dirname, '..');
(async () => {
  const browser = await chromium.launch({executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true});
  try {
    const page = await browser.newPage({viewport:{width:1440,height:1000},deviceScaleFactor:1});
    await page.goto(pathToFileURL(path.join(root,'evidence/coverage/edu.market/AccountService.html')).href);
    await page.screenshot({path:path.join(root,'evidence/coverage-password.png'),fullPage:true});
    const url = 'https://github.com/skydreamorzzzz/SE-lab/actions/runs/47521263493/job/145677938443';
    await page.goto(url,{waitUntil:'domcontentloaded',timeout:30000});
    await page.getByText('Checkout repository', {exact:true}).waitFor({timeout:15000}).catch(()=>{});
    const text = await page.locator('body').innerText();
    fs.writeFileSync(path.join(root,'evidence/github-page-status.txt'), 'URL: '+page.url()+'\n'+text.slice(0,12000));
    if (/Lab4 Java CI/.test(text) && /build-and-test/.test(text)) {
      await page.screenshot({path:path.join(root,'evidence/github-actions-success.png'),fullPage:true});
      console.log('GitHub page captured; inspect it for required success steps.');
    } else {
      console.log('GitHub page requires authenticated viewing; no success screenshot was fabricated.');
    }
    await page.goto('https://github.com/skydreamorzzzz/SE-lab/actions/runs/47521263493', {waitUntil:'networkidle',timeout:30000});
    await page.screenshot({path:path.join(root,'evidence/github-actions-overview.png'),fullPage:true});
  } finally { await browser.close(); }
})().catch(e=>{console.error(e);process.exitCode=1;});
