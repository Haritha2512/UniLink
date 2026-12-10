# UniLink E2E Automation Framework

This is a starter E2E framework based on the supplied UniLink React and Android source.

## What is included

- Selenium WebDriver tests for the React web app.
- Appium 2 / UiAutomator2 tests for the Android app.
- Failure screenshots in `screenshots/`.
- Configurable URLs and Android APK path.
- Separate commands so web and Android tests can be run independently.

**Important:** This framework has not yet been executed against your running application. A test is only PASS after it has actually run and passed. The included tests are a starting smoke suite, not a claim that all screens or 300 E2E cases have passed.

## Requirements

- Node.js 20 or later
- Google Chrome
- ChromeDriver compatible with your Chrome version (Selenium Manager may download/manage it)
- Android Studio and an Android emulator, or a USB-debugging-enabled Android phone
- Android SDK Platform Tools (`adb`)
- Appium 2 and UiAutomator2 driver for Android tests
- UniLink backend running at `API_BASE_URL`
- UniLink frontend running at `WEB_BASE_URL`

## Install

From this folder:

```powershell
npm install
Copy-Item .env.example .env
```

Edit `.env` if your URLs or APK path differ.

## Start the application

Terminal 1 — backend, from `C:\UniLink\unilink\backend`:

```powershell
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Terminal 2 — frontend, from `C:\UniLink\unilink\frontend`:

```powershell
npm run dev -- --host 0.0.0.0
```

Open `http://localhost:5173` and confirm the app loads.

## Run web tests

From this framework folder:

```powershell
npm run test:web
```

## Run Android tests

1. Start an Android emulator in Android Studio, or connect a phone with USB debugging.
2. Confirm it appears:

```powershell
adb devices
```

3. Install Appium 2 and the UiAutomator2 driver:

```powershell
npm install --global appium
appium driver install uiautomator2
```

4. Start Appium in a separate terminal:

```powershell
appium
```

5. Run:

```powershell
npm run test:android
```

## Android backend address warning

The supplied Android debug build config uses `http://127.0.0.1:8000/`. On the Android emulator, `127.0.0.1` points to the emulator itself, not Windows. For emulator testing, the debug `BASE_URL` should be `http://10.0.2.2:8000/`.

For a physical Android phone, use your computer's LAN IP address and ensure both devices are on the same network. Do not use `10.0.2.2` on a physical phone.

After changing the Android debug URL, rebuild and install the debug APK. Do not change the release URL without confirming the real production API endpoint.

## Test account safety

Use a dedicated test account and test data. Do not put real student passwords, production tokens, or personal information in `.env` or test files. OTP verification needs a test-friendly backend/email setup; this framework does not bypass OTP.

## Current scope

The React smoke tests check the landing page, navigation to registration, required form validation, Saveetha email validation, password validation, and protected-route redirection.

The Android smoke tests check app launch and visible auth screen content, plus navigation between Login and Register where those controls are exposed by the app's Compose UI.

More authenticated feature tests should be added after confirming a stable test account, backend test environment, and selectors/content descriptions for the actual UI.
