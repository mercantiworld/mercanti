const { defineConfig, devices } = require('@playwright/test');
module.exports = defineConfig({
  testDir: './tests',
  reporter: [['list'], ['html', {open: 'never'}]],
  use: {baseURL: 'http://127.0.0.1:8765', trace: 'retain-on-failure', screenshot: 'only-on-failure'},
  webServer: {command: 'python3 -m http.server 8765 --bind 127.0.0.1 --directory ..', url: 'http://127.0.0.1:8765', reuseExistingServer: !process.env.CI},
  projects: [
    {name: 'Chromium desktop', use: {...devices['Desktop Chrome']}},
    {name: 'Firefox desktop', use: {...devices['Desktop Firefox']}},
    {name: 'WebKit desktop', use: {...devices['Desktop Safari']}},
    {name: 'Mobile Chromium', use: {...devices['Pixel 7']}},
    {name: 'Mobile WebKit', use: {...devices['iPhone 13']}},
    {name: 'Tablet WebKit', use: {...devices['iPad Mini']}}
  ]
});
