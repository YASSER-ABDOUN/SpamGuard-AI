import { test, expect } from "@playwright/test";
test("local model, real API, navigation, feedback and batch", async ({
  page,
  request,
}) => {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("console", (m) => {
    if (m.type() === "error") errors.push(m.text());
  });
  const health = await request.get("/api/health");
  expect((await health.json()).ready).toBe(true);
  await page.goto("/");
  await expect(page.getByText("Analysis activity")).toBeVisible();
  await page.screenshot({ path: "test-results/dashboard.png", fullPage: true });
  await page.getByText("Analyze message", { exact: true }).click();
  await page.getByText("SMS 2", { exact: true }).click();
  const text = await page.getByRole("textbox").inputValue();
  const expected = await (
    await request.post("/api/predict", { data: { text } })
  ).json();
  await page.getByRole("button", { name: "Analyze message" }).click();
  await expect(page.locator(".badge")).toHaveText(expected.label.toUpperCase());
  await expect(page.locator("mark").first()).toBeVisible();
  await page.screenshot({ path: "test-results/detector.png", fullPage: true });
  await page.getByText("Correct", { exact: true }).click();
  await expect(page.getByRole("status")).toHaveText("Feedback saved");
  await page.getByText("Feedback Center", { exact: true }).first().click();
  await expect(page.getByText("Mark reviewed")).toBeVisible();
  await page.getByText("Batch Analysis", { exact: true }).first().click();
  await page.locator("[type=file]").setInputFiles({
    name: "messages.csv",
    mimeType: "text/csv",
    buffer: Buffer.from("id,sms\n1,Hello there\n2,\n3,FREE prize now!"),
  });
  await page.getByLabel("Message column").selectOption("sms");
  await page.getByRole("button", { name: "Analyze (3)" }).click();
  await expect(page.getByText("Invalid row")).toBeVisible();
  const download = page.waitForEvent("download");
  await page.getByText("CSV", { exact: true }).click();
  expect((await download).suggestedFilename()).toBe("batch.csv");
  for (const name of [
    "Analysis History",
    "Model Laboratory",
    "Dataset Explorer",
    "Settings",
    "About & Methodology",
    "Dashboard",
  ]) {
    await page.locator("nav").getByText(name, { exact: true }).click();
    await expect(page.getByRole("heading", { level: 1, name })).toBeVisible();
    if (name === "Model Laboratory")
      await expect(page.locator("tbody tr").first()).toBeVisible();
    if (name === "Dataset Explorer")
      await expect(page.locator("tbody tr")).toHaveCount(10);
  }
  await page.getByLabel("Theme", { exact: true }).click();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await page.getByLabel("Language", { exact: true }).click();
  await expect(page.locator("html")).toHaveAttribute("lang", "fr");
  await page.setViewportSize({ width: 390, height: 844 });
  await page.getByRole("status").getByRole("button").click();
  await page.waitForTimeout(500);
  await page.screenshot({ path: "test-results/mobile.png", fullPage: true });
  expect(
    await page.evaluate(() => document.documentElement.scrollWidth),
  ).toBeLessThanOrEqual(390);
  await page.getByLabel("Menu", { exact: true }).click();
  await page.locator("nav").getByText("Détecteur de spam").click();
  await expect(page.getByRole("textbox")).toBeVisible();
  for (const path of [
    "batch",
    "history",
    "dataset",
    "laboratory",
    "feedback",
    "settings",
    "about",
  ]) {
    await page.goto("/" + path);
    await expect(page.locator("h1").first()).toBeVisible();
    await expect(page.locator("[aria-busy]")).toHaveCount(0);
    expect(
      await page.evaluate(() => document.documentElement.scrollWidth),
      path,
    ).toBeLessThanOrEqual(390);
  }
  expect(errors).toEqual([]);
});
