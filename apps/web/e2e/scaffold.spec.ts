import { test, expect } from "@playwright/test";
import { signIn } from "./auth";

test("browser loads the shell, asks for a sign-in and reaches the local API", async ({
  page,
}) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(
    "Sign in to FloatChat",
  );
  await expect(page.getByText("Local services ready")).toBeVisible();
  await signIn(page, "researcher", "/dashboard");
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(
    "The Indian Ocean, measured by drifting floats.",
  );
});

test("an API call without a token is rejected", async ({ request }) => {
  const response = await request.get("/v1/catalog/parameters");
  expect(response.status()).toBe(401);
  expect((await response.json()).error.code).toBe("unauthenticated");
});
