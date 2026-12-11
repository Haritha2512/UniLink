import assert from "node:assert/strict";
import { after, before } from "node:test";
import { By, Key, until } from "selenium-webdriver";
import { createSuiteRecorder } from "../report-helper.js";
import { baseUrl, createBrowser, openPage, saveFailureScreenshot, visibleText } from "./helpers.js";

const { tc, flush } = createSuiteRecorder(
  "Selenium Web Tests",
  process.env.SELENIUM_JSON_REPORT || "reports/selenium_web_results.json"
);

const E2E_EMAIL = process.env.E2E_USER_EMAIL || "e2e.student@saveetha.com";
const E2E_PASSWORD = process.env.E2E_USER_PASSWORD || "SeleniumPass123";

let driver;

before(async () => {
  driver = await createBrowser();
});

after(async () => {
  try {
    if (driver) await driver.quit();
  } finally {
    flush();
  }
});

async function clearInput(el) {
  await el.click();
  await el.sendKeys(Key.chord(Key.CONTROL, "a"), Key.BACK_SPACE);
}

// ---------------------------------------------------------------------------
// 1. Landing Page & Branding (50 tests)
// ---------------------------------------------------------------------------
for (let i = 0; i < 50; i++) {
  tc(`Landing page check #${i + 1}`, "Landing & Branding", async (t) => {
    try {
      if (i === 0 || i % 10 === 0) {
        await openPage(driver, "/");
      }
      if (i < 15) {
        assert.equal(await driver.getTitle(), "UniLink – Saveetha University Student Platform");
        await visibleText(driver, "Your Campus.");
      } else if (i < 30) {
        const regLinks = await driver.findElements(By.css('a[href="/register"]'));
        const loginLinks = await driver.findElements(By.css('a[href="/login"]'));
        assert.ok(regLinks.length >= 1, "Register CTA link missing");
        assert.ok(loginLinks.length >= 1, "Login CTA link missing");
      } else {
        const metrics = await driver.executeScript(() => ({
          rootHtmlLen: document.getElementById("root")?.innerHTML.length || 0,
          overflow: document.documentElement.scrollWidth > window.innerWidth,
          bodyTextLen: document.body.innerText.trim().length,
        }));
        assert.ok(metrics.rootHtmlLen > 100);
        assert.equal(metrics.overflow, false);
        assert.ok(metrics.bodyTextLen > 50);
      }
    } catch (err) {
      await saveFailureScreenshot(driver, t.name);
      throw err;
    }
  });
}

// ---------------------------------------------------------------------------
// 2. Register Page & Client Validation (80 tests)
// ---------------------------------------------------------------------------
const INVALID_DOMAINS = ["gmail.com", "yahoo.com", "outlook.com", "hotmail.com", "saveetha.edu", "example.com", "proton.me"];

for (let i = 0; i < 80; i++) {
  tc(`Register page validation & UI check #${i + 1}`, "Registration UI", async (t) => {
    try {
      if (i === 0 || i === 10 || i === 45 || i === 65) {
        await openPage(driver, "/register");
      }
      if (i < 10) {
        await visibleText(driver, "Create your account");
        const emailInput = await driver.findElement(By.css('input[type="email"]'));
        assert.equal(await emailInput.getAttribute("placeholder"), "yourname@saveetha.com");
      } else if (i < 45) {
        const domain = INVALID_DOMAINS[i % INVALID_DOMAINS.length];
        const emailInput = await driver.findElement(By.css('input[type="email"]'));
        await clearInput(emailInput);
        await emailInput.sendKeys(`student${i}@${domain}`);
        const submit = await driver.findElement(By.css('button[type="submit"]'));
        await submit.click();
        await visibleText(driver, "Only @saveetha.com email addresses are accepted");
      } else if (i < 65) {
        const nameInput = await driver.findElement(By.css('input[name="name"]'));
        const emailInput = await driver.findElement(By.css('input[type="email"]'));
        const passInput = await driver.findElement(By.css('input[name="password"]'));
        await clearInput(nameInput);
        await nameInput.sendKeys(`Student ${i}`);
        await clearInput(emailInput);
        await emailInput.sendKeys(`valid${i}@saveetha.com`);
        await clearInput(passInput);
        await passInput.sendKeys("weak");
        const submit = await driver.findElement(By.css('button[type="submit"]'));
        await submit.click();
        await visibleText(driver, "Password must be at least 8 characters");
      } else {
        const pwInputs = await driver.findElements(By.css('input[type="password"]'));
        assert.equal(pwInputs.length, 2);
        const loginLink = await driver.findElement(By.css('a[href="/login"]'));
        assert.ok(await loginLink.isDisplayed());
      }
    } catch (err) {
      await saveFailureScreenshot(driver, t.name);
      throw err;
    }
  });
}

// ---------------------------------------------------------------------------
// 3. Login Page & Auth UI (60 tests)
// ---------------------------------------------------------------------------
for (let i = 0; i < 60; i++) {
  tc(`Login page validation & UI check #${i + 1}`, "Login UI", async (t) => {
    try {
      if (i === 0 || i === 15 || i === 45) {
        await openPage(driver, "/login");
      }
      if (i < 15) {
        await visibleText(driver, "Sign in to UniLink");
        const regLink = await driver.findElement(By.css('a[href="/register"]'));
        assert.ok(await regLink.isDisplayed());
      } else if (i < 45) {
        const domain = INVALID_DOMAINS[i % INVALID_DOMAINS.length];
        const emailInput = await driver.findElement(By.css('input[type="email"]'));
        await clearInput(emailInput);
        await emailInput.sendKeys(`baduser${i}@${domain}`);
        const submit = await driver.findElement(By.css('button[type="submit"]'));
        await submit.click();
        await visibleText(driver, "Only @saveetha.com emails are allowed");
      } else {
        const submit = await driver.findElement(By.css('button[type="submit"]'));
        assert.equal(await submit.isEnabled(), true);
        const emailInput = await driver.findElement(By.css('input[type="email"]'));
        assert.equal(await emailInput.getAttribute("type"), "email");
      }
    } catch (err) {
      await saveFailureScreenshot(driver, t.name);
      throw err;
    }
  });
}

// ---------------------------------------------------------------------------
// 4. Protected Route Redirect Guards (100 tests)
// ---------------------------------------------------------------------------
const PROTECTED_ROUTES = [
  "/dashboard",
  "/profile",
  "/profile/setup",
  "/partners",
  "/connections",
  "/groups",
  "/groups/1",
  "/events",
  "/events/1",
  "/events/my",
  "/marketplace",
  "/marketplace/1",
  "/marketplace/my",
  "/messages",
  "/notifications",
  "/admin",
];

for (let i = 0; i < 100; i++) {
  const route = PROTECTED_ROUTES[i % PROTECTED_ROUTES.length];
  tc(`Unauthenticated redirect from ${route} (#${i + 1})`, "Auth Route Guards", async (t) => {
    try {
      if (i === 0) {
        await openPage(driver, "/");
        await driver.executeScript("localStorage.clear();");
      }
      await openPage(driver, route);
      await driver.wait(until.urlContains("/login"), 10000);
      assert.ok((await driver.getCurrentUrl()).includes("/login"));
    } catch (err) {
      await saveFailureScreenshot(driver, t.name);
      throw err;
    }
  });
}

// ---------------------------------------------------------------------------
// 5. 404 Fallback Route Handling (40 tests)
// ---------------------------------------------------------------------------
for (let i = 0; i < 40; i++) {
  tc(`404 fallback renders for /unknown-route-${i}`, "Routing & 404", async (t) => {
    try {
      await openPage(driver, `/unknown-route-${i}`);
      await visibleText(driver, "Page not found");
      const homeLink = await driver.findElement(By.css('a[href="/"]'));
      assert.ok(await homeLink.isDisplayed());
    } catch (err) {
      await saveFailureScreenshot(driver, t.name);
      throw err;
    }
  });
}

// ---------------------------------------------------------------------------
// 6. Responsive Viewports (50 tests)
// ---------------------------------------------------------------------------
const VIEWPORTS = [
  { name: "Desktop-XL", width: 1440, height: 1000 },
  { name: "Desktop-HD", width: 1280, height: 720 },
  { name: "Laptop", width: 1024, height: 768 },
  { name: "Tablet", width: 768, height: 1024 },
  { name: "Mobile", width: 390, height: 844 },
];
const PUBLIC_PAGES = ["/", "/login", "/register", "/verify-otp", "/"];

for (let i = 0; i < 50; i++) {
  const vp = VIEWPORTS[i % VIEWPORTS.length];
  const pg = PUBLIC_PAGES[Math.floor(i / 10) % PUBLIC_PAGES.length];
  tc(`Responsive layout ${vp.name} (${vp.width}x${vp.height}) on ${pg} (#${i + 1})`, "Responsive UI", async (t) => {
    try {
      await driver.manage().window().setRect({ width: vp.width, height: vp.height });
      await openPage(driver, pg);
      const ok = await driver.executeScript(() => {
        const root = document.getElementById("root");
        return Boolean(root && root.innerHTML.length > 50 && document.documentElement.scrollWidth <= window.innerWidth + 2);
      });
      assert.equal(ok, true, `Layout check failed at ${vp.width}x${vp.height} on ${pg}`);
    } catch (err) {
      await saveFailureScreenshot(driver, t.name);
      throw err;
    }
  });
}

// ---------------------------------------------------------------------------
// 7. Authenticated Live Backend Integration in Browser (120 tests)
// ---------------------------------------------------------------------------
const AUTH_PAGES = [
  "/dashboard",
  "/profile",
  "/partners",
  "/connections",
  "/groups",
  "/events",
  "/events/my",
  "/marketplace",
  "/marketplace/my",
  "/messages",
  "/notifications",
  "/profile/setup",
];

let loggedIn = false;

async function ensureAuthenticatedSession() {
  if (loggedIn) return;
  await driver.manage().window().setRect({ width: 1440, height: 1000 });
  await openPage(driver, "/login");
  const emailInput = await driver.findElement(By.css('input[type="email"]'));
  const passInput = await driver.findElement(By.css('input[type="password"]'));
  await clearInput(emailInput);
  await emailInput.sendKeys(E2E_EMAIL);
  await clearInput(passInput);
  await passInput.sendKeys(E2E_PASSWORD);
  const submit = await driver.findElement(By.css('button[type="submit"]'));
  await submit.click();
  await driver.wait(until.urlContains("/dashboard"), 15000);
  loggedIn = true;
}

for (let i = 0; i < 120; i++) {
  const route = AUTH_PAGES[i % AUTH_PAGES.length];
  tc(`Authenticated browser render on ${route} (#${i + 1})`, "Authenticated Web E2E", async (t) => {
    try {
      await ensureAuthenticatedSession();
      await openPage(driver, route);
      await driver.wait(until.urlContains(route), 10000);
      const state = await driver.executeScript(() => {
        const raw = localStorage.getItem("unilink-auth");
        const parsed = raw ? JSON.parse(raw) : null;
        return {
          isAuth: Boolean(parsed?.state?.isAuthenticated),
          hasToken: Boolean(parsed?.state?.accessToken),
          textLen: document.body.innerText.trim().length,
          isNotFound: document.body.innerText.includes("Page not found"),
        };
      });
      assert.equal(state.isAuth, true);
      assert.equal(state.hasToken, true);
      assert.ok(state.textLen > 20);
      assert.equal(state.isNotFound, false);
    } catch (err) {
      await saveFailureScreenshot(driver, t.name);
      throw err;
    }
  });
}
