import { Builder, By, until } from "selenium-webdriver";
import chrome from "selenium-webdriver/chrome.js";
import fs from "node:fs";
import path from "node:path";

export const baseUrl = process.env.WEB_BASE_URL || "http://localhost:5173";
export const screenshotsDir = path.resolve("screenshots");

export async function createBrowser() {
  fs.mkdirSync(screenshotsDir, { recursive: true });
  const options = new chrome.Options();
  options.addArguments("--window-size=1440,1000");
  if (process.env.HEADLESS === "1" || process.platform === "linux") {
    options.addArguments("--headless=new", "--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu");
  }
  return new Builder().forBrowser("chrome").setChromeOptions(options).build();
}

export async function saveFailureScreenshot(driver, testName) {
  if (!driver) return;
  try {
    const safe = testName.replace(/[^a-z0-9-_]/gi, "_");
    const image = await driver.takeScreenshot();
    fs.writeFileSync(path.join(screenshotsDir, `${safe}-${Date.now()}.png`), image, "base64");
  } catch (error) {
    console.error("Could not save screenshot:", error.message);
  }
}

export async function openPage(driver, route = "/") {
  await driver.get(`${baseUrl}${route}`);
  await driver.wait(until.elementLocated(By.css("body")), 10000);
}

export async function visibleText(driver, text) {
  return driver.wait(until.elementLocated(By.xpath(`//*[contains(normalize-space(.), ${xpathLiteral(text)})]`)), 10000);
}

function xpathLiteral(value) {
  if (!value.includes("'")) return `'${value}'`;
  if (!value.includes('"')) return `"${value}"`;
  return `concat(${value.split("'").map((part, i) => `${i ? `,"'",` : ""}'${part}'`).join(",")})`;
}
