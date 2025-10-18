const { test, expect } = require('@playwright/test');
const path = require('path');

test('adds a task and finds it', async ({ page }) => {
  const indexPath = path.join(__dirname, '..', 'index.html');
  await page.goto('file://' + indexPath);
  await page.fill("input[data-test='task-input']", 'Buy groceries');
  await page.click("button[data-test='add-task-btn']");
  const el = await page.waitForSelector("ul#taskList li:has-text('Buy groceries')", { timeout: 5000 });
  expect(await el.innerText()).toContain('Buy groceries');
});
