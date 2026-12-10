import test from "node:test";
import assert from "node:assert/strict";
import { By, until } from "selenium-webdriver";
import { createBrowser, openPage, saveFailureScreenshot, visibleText } from "./helpers.js";

let driver;

test("WEB-001 landing page loads and shows UniLink branding", async (t) => {
  driver = await createBrowser();
  try {
    await openPage(driver, "/");
    await visibleText(driver, "Your Campus.");
    assert.equal(await driver.getTitle(), "UniLink – Saveetha University Student Platform");
  } catch (error) {
    await saveFailureScreenshot(driver, t.name);
    throw error;
  } finally {
    await driver.quit();
  }
});

test("WEB-002 landing page Join button opens registration", async (t) => {
  driver = await createBrowser();
  try {
    await openPage(driver, "/");
    const join = await driver.wait(
      until.elementLocated(By.xpath("//a[contains(@href,'/register')]")),
      10000
    );
    await join.click();
    await driver.wait(until.urlContains("/register"), 10000);
    await visibleText(driver, "Create your account");
  } catch (error) {
    await saveFailureScreenshot(driver, t.name);
    throw error;
  } finally {
    await driver.quit();
  }
});

test("WEB-003 unauthenticated dashboard redirects to login", async (t) => {
  driver = await createBrowser();
  try {
    await openPage(driver, "/dashboard");
    await driver.wait(until.urlContains("/login"), 10000);
    await visibleText(driver, "Sign in to UniLink");
  } catch (error) {
    await saveFailureScreenshot(driver, t.name);
    throw error;
  } finally {
    await driver.quit();
  }
});

test("WEB-004 registration rejects an external email in the browser", async (t) => {
  driver = await createBrowser();
  try {
    await openPage(driver, "/register");
    const email = await driver.findElement(By.css('input[type="email"]'));
    await email.sendKeys("student@gmail.com");
    const submit = await driver.findElement(By.css('button[type="submit"]'));
    await submit.click();
    await visibleText(driver, "Only @saveetha.com email addresses are accepted");
  } catch (error) {
    await saveFailureScreenshot(driver, t.name);
    throw error;
  } finally {
    await driver.quit();
  }
});

test("WEB-005 registration form exposes the expected Saveetha email domain", async (t) => {
  driver = await createBrowser();
  try {
    await openPage(driver, "/register");
    const email = await driver.findElement(By.css('input[type="email"]'));
    assert.equal(await email.getAttribute("placeholder"), "yourname@saveetha.com");
  } catch (error) {
    await saveFailureScreenshot(driver, t.name);
    throw error;
  } finally {
    await driver.quit();
  }
});
