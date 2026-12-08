const {test, expect} = require('@playwright/test');
const AxeBuilder = require('@axe-core/playwright').default;
const pages = ['/', '/engineering.html', '/products.html', '/work.html', '/about.html', '/get-started.html', '/mercanti-one.html', '/mercanti-shop.html', '/ballyclare-medical.html'];
for (const path of pages) {
  test(path + ' rendering and accessibility', async ({page}) => {
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    const response = await page.goto(path);
    expect(response.ok()).toBeTruthy();
    await expect(page.locator('h1')).toHaveCount(1);
    await page.evaluate(() => document.fonts.ready);
    for (const img of await page.locator('img').all()) {
      await img.scrollIntoViewIfNeeded();
      await expect.poll(() => img.evaluate(el => el.complete && el.naturalWidth > 0)).toBe(true);
    }
    await page.evaluate(() => window.scrollTo(0, 0));
    expect(await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth)).toBeLessThanOrEqual(1);
    await page.keyboard.press('Tab');
    await expect(page.locator('.skip')).toBeFocused();
    await page.keyboard.press('Enter');
    await expect(page.locator('main')).toBeFocused();
    const results = await new AxeBuilder({page}).withTags(['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']).analyze();
    expect.soft(results.violations.map(v => ({id:v.id, nodes:v.nodes.map(n=>n.target)}))).toEqual([]);
    expect(errors).toEqual([]);
  });
}
test('internal navigation and anchors', async ({page, request}) => {
  for (const path of pages) {
    await page.goto(path);
    const links = await page.locator('a[href]').evaluateAll(els => els.map(a => a.href));
    for (const href of new Set(links)) {
      const url = new URL(href);
      if (url.origin !== 'http://127.0.0.1:8765') continue;
      const response = await request.get(url.origin + url.pathname + url.search);
      expect(response.ok(), href).toBeTruthy();
      if (url.hash && url.pathname.endsWith('.html') || url.hash && url.pathname === '/') {
        await page.goto(url.href);
        expect(await page.evaluate(id => !!document.getElementById(id), decodeURIComponent(url.hash.slice(1))), href).toBeTruthy();
      }
    }
  }
});
test('enquiry validation and simulated success', async ({page}) => {
  await page.route('https://formspree.io/**', route => route.fulfill({status:200, contentType:'application/json', body:'{"ok":true}'}));
  await page.goto('/get-started.html');
  const form = page.locator('#enquiry');
  expect(await form.evaluate(el => el.checkValidity())).toBe(false);
  await form.locator('[name=name]').fill('QA test');
  await form.locator('[name=email]').fill('qa@example.com');
  await form.locator('[name=message]').fill('Simulated enquiry, not sent.');
  await form.locator('button[type=submit]').click();
  await expect(page.locator('#enquiry-status')).toContainText('Thank you');
});
