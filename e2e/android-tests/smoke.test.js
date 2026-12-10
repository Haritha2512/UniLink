import test from "node:test";
import assert from "node:assert/strict";
import { createAndroidDriver, saveAndroidScreenshot } from "./helpers.js";

let driver;

test("ANDROID-001 app launches and shows the UniLink sign-in screen", async (t) => {
  try {
    driver = await createAndroidDriver();
    const signIn = await driver.$('android=new UiSelector().textContains("Sign In")');
    await signIn.waitForDisplayed({ timeout: 20000 });
    assert.equal(await signIn.isDisplayed(), true);
  } catch (error) {
    await saveAndroidScreenshot(driver, t.name);
    throw error;
  } finally {
    if (driver) await driver.deleteSession();
    driver = undefined;
  }
});

test("ANDROID-002 login screen provides email and password inputs", async (t) => {
  try {
    driver = await createAndroidDriver();
    const email = await driver.$('android=new UiSelector().className("android.widget.EditText").instance(0)');
    const password = await driver.$('android=new UiSelector().className("android.widget.EditText").instance(1)');
    await email.waitForDisplayed({ timeout: 20000 });
    assert.equal(await email.isDisplayed(), true);
    assert.equal(await password.isDisplayed(), true);
  } catch (error) {
    await saveAndroidScreenshot(driver, t.name);
    throw error;
  } finally {
    if (driver) await driver.deleteSession();
    driver = undefined;
  }
});
