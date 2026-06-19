import { expect, test } from "@playwright/test";

async function loadExampleAndRun(page: import("@playwright/test").Page, label: string) {
  await page.locator("select").first().selectOption({ label });
  await expect(page.getByRole("button", { name: "Run review" })).toBeVisible();
  await page.getByRole("button", { name: "Run review" }).click();
  await expect(page.locator(".gauge .grade")).toBeVisible();
}

async function findingCount(page: import("@playwright/test").Page): Promise<number> {
  await page.getByRole("button", { name: /Findings/ }).click();
  await expect(page.locator(".finding").first()).toBeVisible();
  return page.locator(".finding").count();
}

test("homepage renders the workspace", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByText("Tracepack")).toBeVisible();
  await expect(page.getByRole("button", { name: "Run review" })).toBeVisible();
});

test("risky package.json produces a score, findings, severity, and remediation", async ({ page }) => {
  await page.goto("/");
  await loadExampleAndRun(page, "Risky package.json");

  await expect(page.locator(".gauge .score")).toContainText("/ 100");
  await expect(page.getByText("Severity breakdown")).toBeVisible();
  await expect(page.getByText("Top findings")).toBeVisible();
  await expect(page.getByRole("heading", { name: "Remediation" }).first()).toBeVisible();
});

test("hardened package.json produces fewer findings than the risky one", async ({ page }) => {
  await page.goto("/");

  await loadExampleAndRun(page, "Risky package.json");
  const riskyCount = await findingCount(page);

  await loadExampleAndRun(page, "Hardened package.json");
  await page.getByRole("button", { name: /Findings/ }).click();
  const hardenedCount = await page.locator(".finding").count();

  expect(hardenedCount).toBeLessThan(riskyCount);
});

test("risky .env surfaces redacted secret findings", async ({ page }) => {
  await page.goto("/");
  await loadExampleAndRun(page, "Risky .env file");
  await page.getByRole("button", { name: /Findings/ }).click();
  await expect(page.getByText("AWS access key ID detected")).toBeVisible();
  await expect(page.getByText(/AKIAIOSFODNN7EXAMPLE/)).toHaveCount(0);
});

test("requirements.txt surfaces dependency hygiene findings", async ({ page }) => {
  await page.goto("/");
  await loadExampleAndRun(page, "Risky requirements.txt");
  await page.getByRole("button", { name: /Findings/ }).click();
  await expect(page.getByText("Unpinned Python requirement").first()).toBeVisible();
});
