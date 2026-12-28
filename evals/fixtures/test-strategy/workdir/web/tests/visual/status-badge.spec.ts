import { expect, test } from "@playwright/test";

for (const status of ["pending", "paid", "shipped", "cancelled"]) {
  test(`StatusBadge ${status}`, async ({ page }) => {
    await page.goto(`/iframe.html?id=statusbadge--${status}`);
    await expect(page.locator(".badge")).toHaveScreenshot(`status-badge-${status}.png`);
  });
}
