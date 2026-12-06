import { expect, type Page } from "@playwright/test";

// Stage 7 (ADR-0087): the integration stack signs in through the local Dex issuer. The
// login page sends the browser to Dex, whose password form takes the static development user,
// and Dex sends it back to the app with the code.
export const USERS = {
  researcher: {
    login: "researcher@floatchat.local",
    password: "floatchat-researcher",
  },
  admin: { login: "admin@floatchat.local", password: "floatchat-admin" },
} as const;

export async function signIn(
  page: Page,
  who: keyof typeof USERS = "researcher",
  next = "/dashboard",
): Promise<void> {
  await page.goto(`/login?next=${encodeURIComponent(next)}`);
  await page.getByRole("button", { name: "Sign in" }).click();
  await page.waitForURL(/\/dex\/auth/, { timeout: 30000 });
  await page.locator("#login").fill(USERS[who].login);
  await page.locator("#password").fill(USERS[who].password);
  await page.locator("#submit-login").click();
  await page.waitForURL((url) => !url.pathname.startsWith("/dex"), {
    timeout: 30000,
  });
  await expect(page.getByRole("button", { name: /^Account:/ })).toBeVisible({
    timeout: 30000,
  });
}
