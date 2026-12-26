import { defineConfig, devices } from "@playwright/test";

/** The application must already be running, with the demo accounts created (see README.md). */
export default defineConfig({
  testDir: "./e2e",
  fullyParallel: true,
  forbidOnly: Boolean(process.env.CI),
  // No retries: a test that only passes sometimes must be corrected, not repeated
  retries: 0,
  reporter: [["list"], ["html", { open: "never" }], ["junit", { outputFile: "test-results/e2e-results.xml" }]],
  use: {
    baseURL: process.env.BASE_URL ?? "http://localhost:3000",
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
  },
  projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"], channel: process.env.BROWSER_CHANNEL } }],
});
