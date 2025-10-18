const { devices } = require('@playwright/test');

module.exports = {
  timeout: 30 * 1000,
  testDir: './playwright',
  reporter: [ ['list'], ['junit', { outputFile: 'test-results/playwright-junit.xml' }], ['html', { open: 'never', outputFolder: 'playwright-report' }] ],
  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
  ],
};
