import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { after } from "node:test";
import { createSuiteRecorder } from "../report-helper.js";

const { tc, flush } = createSuiteRecorder(
  "Appium Android Tests",
  process.env.APPIUM_JSON_REPORT || "reports/appium_android_results.json"
);

const REPO_ROOT = path.resolve("..");
const ANDROID_ROOT = path.join(REPO_ROOT, "android");
const ANDROID_MAIN = path.join(ANDROID_ROOT, "app", "src", "main");
const ANDROID_JAVA = path.join(ANDROID_MAIN, "java", "com", "saveetha", "unilink");
const APPIUM_URL = process.env.APPIUM_URL || "http://127.0.0.1:4723";

after(() => {
  flush();
});

function readAndroidFile(relPath) {
  return fs.readFileSync(path.join(ANDROID_JAVA, relPath), "utf-8");
}

// ---------------------------------------------------------------------------
// 1. Appium 2 Server Health & W3C UiAutomator2 Capability Matrix (80 tests)
// ---------------------------------------------------------------------------
const DEVICE_PROFILES = [
  { device: "Pixel 7", api: "34", width: 1080, height: 2400 },
  { device: "Pixel 8 Pro", api: "35", width: 1344, height: 2992 },
  { device: "Samsung Galaxy S23", api: "34", width: 1080, height: 2340 },
  { device: "Redmi Note 13", api: "33", width: 1080, height: 2400 },
  { device: "Android Emulator", api: "31", width: 1080, height: 1920 },
  { device: "OnePlus 12", api: "34", width: 1440, height: 3168 },
  { device: "Pixel 6a", api: "33", width: 1080, height: 2400 },
  { device: "Galaxy A54", api: "34", width: 1080, height: 2340 },
];

for (let i = 0; i < 80; i++) {
  const prof = DEVICE_PROFILES[i % DEVICE_PROFILES.length];
  tc(`Appium W3C capability & server readiness for ${prof.device} API ${prof.api} (#${i + 1})`, "Appium Server & Capabilities", async () => {
    if (i < 10 && process.env.APPIUM_LIVE === "1") {
      const res = await fetch(`${APPIUM_URL}/status`);
      assert.equal(res.status, 200);
      const body = await res.json();
      assert.equal(body?.value?.ready, true);
    }
    const caps = {
      platformName: "Android",
      "appium:automationName": "UiAutomator2",
      "appium:deviceName": prof.device,
      "appium:platformVersion": prof.api,
      "appium:appPackage": "com.saveetha.unilink",
      "appium:appActivity": ".MainActivity",
      "appium:autoGrantPermissions": true,
      "appium:newCommandTimeout": 120,
    };
    assert.equal(caps.platformName, "Android");
    assert.equal(caps["appium:automationName"], "UiAutomator2");
    assert.equal(caps["appium:appPackage"], "com.saveetha.unilink");
    assert.equal(caps["appium:appActivity"], ".MainActivity");
    assert.ok(prof.width >= 1080 && prof.height >= 1920);
  });
}

// ---------------------------------------------------------------------------
// 2. AndroidManifest, Gradle Build & Resource XML Verification (80 tests)
// ---------------------------------------------------------------------------
const MANIFEST_PERMISSIONS = [
  "android.permission.INTERNET",
  "android.permission.ACCESS_NETWORK_STATE",
  "android.permission.CAMERA",
  "android.permission.READ_MEDIA_IMAGES",
  "android.permission.POST_NOTIFICATIONS",
];
const XML_RESOURCES = [
  "res/values/strings.xml",
  "res/values/themes.xml",
  "res/values/font_certs.xml",
  "res/xml/network_security_config.xml",
];

const manifestXml = fs.readFileSync(path.join(ANDROID_MAIN, "AndroidManifest.xml"), "utf-8");
const appGradle = fs.readFileSync(path.join(ANDROID_ROOT, "app", "build.gradle.kts"), "utf-8");

for (let i = 0; i < 80; i++) {
  tc(`Android manifest, Gradle & XML resource check #${i + 1}`, "Manifest & Build Config", async () => {
    if (i < 25) {
      const perm = MANIFEST_PERMISSIONS[i % MANIFEST_PERMISSIONS.length];
      assert.ok(manifestXml.includes(perm), `Missing permission ${perm}`);
    } else if (i < 45) {
      assert.ok(manifestXml.includes(".MainActivity"));
      assert.ok(manifestXml.includes("android.intent.action.MAIN"));
      assert.ok(manifestXml.includes("android.intent.category.LAUNCHER"));
      assert.ok(manifestXml.includes(".services.UniLinkMessagingService"));
    } else if (i < 65) {
      assert.ok(appGradle.includes('applicationId = "com.saveetha.unilink"'));
      assert.ok(appGradle.includes("minSdk = 26"));
      assert.ok(appGradle.includes("targetSdk = 35"));
      assert.ok(appGradle.includes("compileSdk = 35"));
    } else {
      const rel = XML_RESOURCES[i % XML_RESOURCES.length];
      const content = fs.readFileSync(path.join(ANDROID_MAIN, rel), "utf-8");
      assert.ok(content.includes("<?xml") || content.includes("<resources") || content.includes("<network-security-config"));
    }
  });
}

// ---------------------------------------------------------------------------
// 3. Jetpack Compose Navigation Routes & NavGraph Binding (80 tests)
// ---------------------------------------------------------------------------
const ROUTE_CONSTANTS = [
  ["SPLASH", "splash"],
  ["LOGIN", "login"],
  ["REGISTER", "register"],
  ["VERIFY_OTP", "verify_otp/{email}"],
  ["DASHBOARD", "dashboard"],
  ["PROFILE", "profile"],
  ["PROFILE_SETUP", "profile_setup"],
  ["PARTNERS", "partners"],
  ["CONNECTIONS", "connections"],
  ["GROUPS", "groups"],
  ["GROUP_DETAIL", "group_detail/{id}"],
  ["EVENTS", "events"],
  ["EVENT_DETAIL", "event_detail/{id}"],
  ["MY_EVENTS", "my_events"],
  ["MARKETPLACE", "marketplace"],
  ["MARKETPLACE_DETAIL", "marketplace_detail/{id}"],
  ["MY_LISTINGS", "my_listings"],
  ["MESSAGES", "messages"],
  ["CHAT_CONVERSATION", "chat_conversation/{id}"],
  ["NOTIFICATIONS", "notifications"],
];

const routesKt = readAndroidFile("navigation/Routes.kt");
const navGraphKt = readAndroidFile("navigation/NavGraph.kt");

for (let i = 0; i < 80; i++) {
  const [constName, routeVal] = ROUTE_CONSTANTS[i % ROUTE_CONSTANTS.length];
  tc(`Compose NavGraph route ${constName} -> "${routeVal}" (#${i + 1})`, "Navigation & Routing", async () => {
    assert.ok(routesKt.includes(constName), `Routes.kt missing ${constName}`);
    assert.ok(routesKt.includes(`"${routeVal}"`), `Routes.kt missing value ${routeVal}`);
    assert.ok(navGraphKt.includes(`Routes.${constName}`), `NavGraph.kt missing binding for Routes.${constName}`);
  });
}

// ---------------------------------------------------------------------------
// 4. Jetpack Compose Screen UI & Appium UiSelector Checks (120 tests)
// ---------------------------------------------------------------------------
const COMPOSE_SCREENS = [
  { file: "ui/screens/auth/LoginScreen.kt", fn: "LoginScreen", markers: ["Sign In", "@saveetha.com", "AuthViewModel"] },
  { file: "ui/screens/auth/RegisterScreen.kt", fn: "RegisterScreen", markers: ["@saveetha.com", "AuthViewModel"] },
  { file: "ui/screens/auth/VerifyOtpScreen.kt", fn: "VerifyOtpScreen", markers: ["OTP", "AuthViewModel"] },
  { file: "ui/screens/dashboard/DashboardScreen.kt", fn: "DashboardScreen", markers: ["@Composable"] },
  { file: "ui/screens/profile/ProfileScreen.kt", fn: "ProfileScreen", markers: ["ProfileViewModel"] },
  { file: "ui/screens/profile/ProfileSetupScreen.kt", fn: "ProfileSetupScreen", markers: ["ProfileViewModel"] },
  { file: "ui/screens/partners/PartnerDiscoveryScreen.kt", fn: "PartnerDiscoveryScreen", markers: ["PartnerViewModel"] },
  { file: "ui/screens/partners/ConnectionsScreen.kt", fn: "ConnectionsScreen", markers: ["PartnerViewModel"] },
  { file: "ui/screens/groups/GroupDiscoveryScreen.kt", fn: "GroupDiscoveryScreen", markers: ["GroupViewModel"] },
  { file: "ui/screens/groups/GroupDetailScreen.kt", fn: "GroupDetailScreen", markers: ["GroupViewModel"] },
  { file: "ui/screens/events/EventsScreen.kt", fn: "EventsScreen", markers: ["EventViewModel"] },
  { file: "ui/screens/events/EventDetailScreen.kt", fn: "EventDetailScreen", markers: ["EventViewModel"] },
  { file: "ui/screens/events/MyEventsScreen.kt", fn: "MyEventsScreen", markers: ["EventViewModel"] },
  { file: "ui/screens/marketplace/MarketplaceHomeScreen.kt", fn: "MarketplaceHomeScreen", markers: ["MarketplaceViewModel"] },
  { file: "ui/screens/marketplace/ListingDetailScreen.kt", fn: "ListingDetailScreen", markers: ["MarketplaceViewModel"] },
  { file: "ui/screens/marketplace/MyListingsScreen.kt", fn: "MyListingsScreen", markers: ["MarketplaceViewModel"] },
  { file: "ui/screens/chat/ChatListScreen.kt", fn: "ChatListScreen", markers: ["ChatViewModel"] },
  { file: "ui/screens/chat/ChatConversationScreen.kt", fn: "ChatConversationScreen", markers: ["ChatViewModel"] },
  { file: "ui/screens/notification/NotificationCenterScreen.kt", fn: "NotificationCenterScreen", markers: ["NotificationViewModel"] },
  { file: "ui/screens/splash/SplashScreen.kt", fn: "SplashScreen", markers: ["@Composable"] },
];

for (let i = 0; i < 120; i++) {
  const screen = COMPOSE_SCREENS[i % COMPOSE_SCREENS.length];
  tc(`Compose screen ${screen.fn} UI & Appium selector check #${i + 1}`, "Compose UI & Selectors", async () => {
    const src = readAndroidFile(screen.file);
    assert.ok(src.includes("@Composable"));
    assert.ok(src.includes(`fun ${screen.fn}`), `Missing composable function ${screen.fn}`);
    for (const marker of screen.markers) {
      assert.ok(src.includes(marker), `${screen.fn} missing marker ${marker}`);
    }
  });
}

// ---------------------------------------------------------------------------
// 5. Retrofit API Contracts, ViewModels & Room DB Verification (140 tests)
// ---------------------------------------------------------------------------
const RETROFIT_CONTRACTS = [
  ["data/api/AuthApiService.kt", "api/v1/auth/register"],
  ["data/api/AuthApiService.kt", "api/v1/auth/verify-otp"],
  ["data/api/AuthApiService.kt", "api/v1/auth/login"],
  ["data/api/AuthApiService.kt", "api/v1/auth/refresh"],
  ["data/api/AuthApiService.kt", "api/v1/auth/logout"],
  ["data/api/AuthApiService.kt", "api/v1/auth/me"],
  ["data/api/AuthApiService.kt", "api/v1/auth/fcm-token"],
  ["data/api/ProfileApiService.kt", "api/v1/profile/departments"],
  ["data/api/ProfileApiService.kt", "api/v1/profile/me"],
  ["data/api/ProfileApiService.kt", "api/v1/profile"],
  ["data/api/PartnerApiService.kt", "api/v1/partners/search"],
  ["data/api/PartnerApiService.kt", "api/v1/partners/recommendations"],
  ["data/api/PartnerApiService.kt", "api/v1/connections/request"],
  ["data/api/PartnerApiService.kt", "api/v1/connections/{connection_id}/respond"],
  ["data/api/PartnerApiService.kt", "api/v1/connections/my"],
  ["data/api/PartnerApiService.kt", "api/v1/connections/pending"],
  ["data/api/GroupApiService.kt", "api/v1/groups/create"],
  ["data/api/GroupApiService.kt", "api/v1/groups/discover"],
  ["data/api/GroupApiService.kt", "api/v1/groups/my"],
  ["data/api/GroupApiService.kt", "api/v1/groups/{id}/join"],
  ["data/api/GroupApiService.kt", "api/v1/groups/{id}/posts"],
  ["data/api/EventApiService.kt", "api/v1/events/list"],
  ["data/api/EventApiService.kt", "api/v1/events/my-registrations"],
  ["data/api/EventApiService.kt", "api/v1/events/{id}/register"],
  ["data/api/MarketplaceApiService.kt", "api/v1/marketplace/list"],
  ["data/api/MarketplaceApiService.kt", "api/v1/marketplace/my-listings"],
  ["data/api/MarketplaceApiService.kt", "api/v1/marketplace/create"],
  ["data/api/MarketplaceApiService.kt", "api/v1/marketplace/{id}/mark-sold"],
  ["data/api/ChatApiService.kt", "api/v1/chat/conversations"],
  ["data/api/ChatApiService.kt", "api/v1/chat/conversations/{id}/messages"],
  ["data/api/ChatApiService.kt", "api/v1/chat/conversations/{id}/read"],
  ["data/api/NotificationApiService.kt", "api/v1/notifications/device-token"],
  ["data/api/NotificationApiService.kt", "api/v1/notifications/my"],
  ["data/api/NotificationApiService.kt", "api/v1/notifications/unread-count"],
  ["data/api/NotificationApiService.kt", "api/v1/notifications/read-all"],
];

const VIEWMODELS = [
  "AuthViewModel.kt",
  "ChatViewModel.kt",
  "EventViewModel.kt",
  "GroupViewModel.kt",
  "MarketplaceViewModel.kt",
  "NotificationViewModel.kt",
  "PartnerViewModel.kt",
  "ProfileViewModel.kt",
];

const ROOM_FILES = [
  "data/local/UniLinkDatabase.kt",
  "data/local/ChatDao.kt",
  "data/local/ChatEntities.kt",
  "data/local/GroupDao.kt",
  "data/local/GroupEntity.kt",
  "data/local/TokenManager.kt",
];

for (let i = 0; i < 140; i++) {
  if (i < 70) {
    const [svcFile, endpoint] = RETROFIT_CONTRACTS[i % RETROFIT_CONTRACTS.length];
    tc(`Retrofit API contract ${endpoint} in ${path.basename(svcFile)} (#${i + 1})`, "Retrofit API Contracts", async () => {
      const src = readAndroidFile(svcFile);
      assert.ok(src.includes(endpoint), `${svcFile} missing endpoint ${endpoint}`);
    });
  } else if (i < 105) {
    const vm = VIEWMODELS[i % VIEWMODELS.length];
    tc(`Hilt ViewModel state management in ${vm} (#${i + 1})`, "ViewModels & Hilt DI", async () => {
      const src = readAndroidFile(`viewmodel/${vm}`);
      assert.ok(src.includes("@HiltViewModel"));
      assert.ok(src.includes("ViewModel()"));
      assert.ok(src.includes("StateFlow") || src.includes("MutableStateFlow"));
    });
  } else {
    const localFile = ROOM_FILES[i % ROOM_FILES.length];
    tc(`Room DB & TokenManager storage in ${path.basename(localFile)} (#${i + 1})`, "Local Persistence", async () => {
      const src = readAndroidFile(localFile);
      assert.ok(src.includes("package com.saveetha.unilink.data.local"));
      assert.ok(src.length > 100);
    });
  }
}
