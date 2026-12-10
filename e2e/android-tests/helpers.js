import fs from "node:fs";
import path from "node:path";
import { remote } from "webdriverio";

export const screenshotsDir = path.resolve("screenshots");

export async function createAndroidDriver() {
  fs.mkdirSync(screenshotsDir, { recursive: true });
  const appPath = process.env.ANDROID_APP_PATH;
  if (!appPath || !fs.existsSync(appPath)) {
    throw new Error(`Set ANDROID_APP_PATH in .env to an existing debug APK. Current value: ${appPath || "(not set)"}`);
  }

  const caps = {
    platformName: "Android",
    "appium:automationName": "UiAutomator2",
    "appium:deviceName": process.env.ANDROID_DEVICE_NAME || "Android Emulator",
    "appium:app": path.resolve(appPath),
    "appium:appPackage": "com.saveetha.unilink",
    "appium:appActivity": ".MainActivity",
    "appium:autoGrantPermissions": true,
    "appium:newCommandTimeout": 120
  };
  if (process.env.ANDROID_PLATFORM_VERSION) {
    caps["appium:platformVersion"] = process.env.ANDROID_PLATFORM_VERSION;
  }

  return remote({
    protocol: "http",
    hostname: "127.0.0.1",
    port: 4723,
    path: "/",
    capabilities: caps
  });
}

export async function saveAndroidScreenshot(driver, testName) {
  if (!driver) return;
  try {
    const safe = testName.replace(/[^a-z0-9-_]/gi, "_");
    const shot = await driver.takeScreenshot();
    fs.writeFileSync(path.join(screenshotsDir, `${safe}-${Date.now()}.png`), shot, "base64");
  } catch (error) {
    console.error("Could not save Android screenshot:", error.message);
  }
}
