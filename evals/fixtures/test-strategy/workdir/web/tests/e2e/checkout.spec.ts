import { expect, test } from "@playwright/test";

test("customer pays a pending order", async ({ page }) => {
  await page.goto("/orders/K-1001/pay");
  await page.getByRole("button", { name: "Pay now" }).click();
  await expect(page.getByText("Paid")).toBeVisible();
});
