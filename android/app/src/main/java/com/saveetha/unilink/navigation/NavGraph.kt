package com.saveetha.unilink.navigation

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.text.font.FontWeight
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.navigation.NavType
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import androidx.navigation.navArgument
import com.saveetha.unilink.ui.screens.auth.LoginScreen
import com.saveetha.unilink.ui.screens.auth.RegisterScreen
import com.saveetha.unilink.ui.screens.auth.VerifyOtpScreen
import com.saveetha.unilink.ui.screens.chat.ChatConversationScreen
import com.saveetha.unilink.ui.screens.chat.ChatListScreen
import com.saveetha.unilink.ui.screens.dashboard.DashboardScreen
import com.saveetha.unilink.ui.screens.events.EventDetailScreen
import com.saveetha.unilink.ui.screens.events.EventsScreen
import com.saveetha.unilink.ui.screens.events.MyEventsScreen
import com.saveetha.unilink.ui.screens.groups.GroupDetailScreen
import com.saveetha.unilink.ui.screens.groups.GroupDiscoveryScreen
import com.saveetha.unilink.ui.screens.marketplace.ListingDetailScreen
import com.saveetha.unilink.ui.screens.marketplace.MarketplaceHomeScreen
import com.saveetha.unilink.ui.screens.marketplace.MyListingsScreen
import com.saveetha.unilink.ui.screens.notification.NotificationCenterScreen
import com.saveetha.unilink.ui.screens.partners.ConnectionsScreen
import com.saveetha.unilink.ui.screens.partners.PartnerDiscoveryScreen
import com.saveetha.unilink.ui.screens.profile.ProfileScreen
import com.saveetha.unilink.ui.screens.profile.ProfileSetupScreen
import com.saveetha.unilink.ui.screens.splash.SplashScreen
import com.saveetha.unilink.ui.theme.UniLinkTheme
import com.saveetha.unilink.viewmodel.AuthViewModel

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun UniLinkNavGraph() {
    val navController = rememberNavController()
    val authViewModel: AuthViewModel = hiltViewModel()
    val isLoggedIn by authViewModel.isLoggedIn.collectAsState()

    var showActionSheet by remember { mutableStateOf(false) }

    Scaffold(
        bottomBar = {
            MainBottomNavBar(navController = navController, onFabClick = { showActionSheet = true })
        }
    ) { innerPadding ->
        Box(modifier = Modifier.padding(bottom = innerPadding.calculateBottomPadding())) {
            NavHost(
                navController = navController,
                startDestination = Routes.SPLASH,
            ) {
                // ── Splash ─────────────────────────────────────────────
                composable(Routes.SPLASH) {
                    SplashScreen(
                        onNavigate = {
                            val dest = if (isLoggedIn) Routes.DASHBOARD else Routes.LOGIN
                            navController.navigate(dest) {
                                popUpTo(Routes.SPLASH) { inclusive = true }
                            }
                        }
                    )
                }

                // ── Login ──────────────────────────────────────────────
                composable(Routes.LOGIN) {
                    LoginScreen(
                        onLoginSuccess = {
                            navController.navigate(Routes.DASHBOARD) {
                                popUpTo(Routes.LOGIN) { inclusive = true }
                            }
                        },
                        onGoToRegister = { navController.navigate(Routes.REGISTER) },
                        onNeedsOtp = { email ->
                            navController.navigate(Routes.verifyOtp(email))
                        }
                    )
                }

                // ── Register ───────────────────────────────────────────
                composable(Routes.REGISTER) {
                    RegisterScreen(
                        onRegisterSuccess = { email ->
                            navController.navigate(Routes.verifyOtp(email)) {
                                popUpTo(Routes.REGISTER) { inclusive = true }
                            }
                        },
                        onGoToLogin = { navController.popBackStack() }
                    )
                }

                // ── Verify OTP ─────────────────────────────────────────
                composable(
                    Routes.VERIFY_OTP,
                    arguments = listOf(navArgument("email") { type = NavType.StringType })
                ) { backStack ->
                    val email = backStack.arguments?.getString("email") ?: ""
                    VerifyOtpScreen(
                        email = email,
                        onVerified = {
                            navController.navigate(Routes.DASHBOARD) {
                                popUpTo(0) { inclusive = true }
                            }
                        }
                    )
                }

                // ── Dashboard ──────────────────────────────────────────
                composable(Routes.DASHBOARD) {
                    DashboardScreen(
                        onLogout = {
                            navController.navigate(Routes.LOGIN) {
                                popUpTo(0) { inclusive = true }
                            }
                        },
                        onOpenProfile = { navController.navigate(Routes.PROFILE) },
                        onOpenPartners = { navController.navigate(Routes.PARTNERS) },
                        onOpenGroups = { navController.navigate(Routes.GROUPS) },
                        onOpenEvents = { navController.navigate(Routes.EVENTS) },
                        onOpenMarketplace = { navController.navigate(Routes.MARKETPLACE) },
                        onOpenMessages = { navController.navigate(Routes.MESSAGES) },
                        onOpenNotifications = { navController.navigate(Routes.NOTIFICATIONS) }
                    )
                }

                // ── Profile ────────────────────────────────────────────
                composable(Routes.PROFILE) {
                    ProfileScreen(
                        onBack = { navController.popBackStack() },
                        onNeedsSetup = {
                            navController.navigate(Routes.PROFILE_SETUP) {
                                popUpTo(Routes.PROFILE) { inclusive = true }
                            }
                        }
                    )
                }

                // ── Profile Setup ──────────────────────────────────────
                composable(Routes.PROFILE_SETUP) {
                    ProfileSetupScreen(
                        onSetupComplete = {
                            navController.navigate(Routes.PROFILE) {
                                popUpTo(Routes.PROFILE_SETUP) { inclusive = true }
                            }
                        }
                    )
                }

                // ── Partners Discovery ─────────────────────────────────
                composable(Routes.PARTNERS) {
                    PartnerDiscoveryScreen(
                        onOpenConnections = { navController.navigate(Routes.CONNECTIONS) }
                    )
                }

                // ── Connections ────────────────────────────────────────
                composable(Routes.CONNECTIONS) {
                    ConnectionsScreen(
                        onBack = { navController.popBackStack() }
                    )
                }

                // ── Study Groups Discovery ─────────────────────────────
                composable(Routes.GROUPS) {
                    GroupDiscoveryScreen(
                        onOpenGroup = { id -> navController.navigate(Routes.groupDetail(id)) }
                    )
                }

                // ── Study Group Detail ─────────────────────────────────
                composable(
                    Routes.GROUP_DETAIL,
                    arguments = listOf(navArgument("id") { type = NavType.StringType })
                ) { backStack ->
                    val groupId = backStack.arguments?.getString("id") ?: ""
                    GroupDetailScreen(
                        groupId = groupId,
                        onBack = { navController.popBackStack() }
                    )
                }

                // ── Events Feed ────────────────────────────────────────
                composable(Routes.EVENTS) {
                    EventsScreen(
                        onOpenEvent = { id -> navController.navigate(Routes.eventDetail(id)) },
                        onOpenMyEvents = { navController.navigate(Routes.MY_EVENTS) }
                    )
                }

                // ── Event Detail ───────────────────────────────────────
                composable(
                    Routes.EVENT_DETAIL,
                    arguments = listOf(navArgument("id") { type = NavType.StringType })
                ) { backStack ->
                    val eventId = backStack.arguments?.getString("id") ?: ""
                    EventDetailScreen(
                        eventId = eventId,
                        onBack = { navController.popBackStack() }
                    )
                }

                // ── My Event Registrations ──────────────────────────────
                composable(Routes.MY_EVENTS) {
                    MyEventsScreen(
                        onOpenEvent = { id -> navController.navigate(Routes.eventDetail(id)) },
                        onBack = { navController.popBackStack() }
                    )
                }

                // ── Marketplace Home ────────────────────────────────────
                composable(Routes.MARKETPLACE) {
                    MarketplaceHomeScreen(
                        onOpenItem = { id -> navController.navigate(Routes.marketplaceDetail(id)) },
                        onOpenMyListings = { navController.navigate(Routes.MY_LISTINGS) }
                    )
                }

                // ── Marketplace Detail ──────────────────────────────────
                composable(
                    Routes.MARKETPLACE_DETAIL,
                    arguments = listOf(navArgument("id") { type = NavType.StringType })
                ) { backStack ->
                    val listingId = backStack.arguments?.getString("id") ?: ""
                    ListingDetailScreen(
                        listingId = listingId,
                        onBack = { navController.popBackStack() }
                    )
                }

                // ── My Marketplace Listings ─────────────────────────────
                composable(Routes.MY_LISTINGS) {
                    MyListingsScreen(
                        onOpenItem = { id -> navController.navigate(Routes.marketplaceDetail(id)) },
                        onBack = { navController.popBackStack() }
                    )
                }

                // ── Chat List ───────────────────────────────────────────
                composable(Routes.MESSAGES) {
                    ChatListScreen(
                        onOpenConversation = { id -> navController.navigate(Routes.chatConversation(id)) },
                        onBack = { navController.popBackStack() }
                    )
                }

                // ── Chat Conversation ───────────────────────────────────
                composable(
                    Routes.CHAT_CONVERSATION,
                    arguments = listOf(navArgument("id") { type = NavType.StringType })
                ) { backStack ->
                    val convId = backStack.arguments?.getString("id") ?: ""
                    ChatConversationScreen(
                        conversationId = convId,
                        onBack = { navController.popBackStack() }
                    )
                }

                // ── Notifications ───────────────────────────────────────
                composable(Routes.NOTIFICATIONS) {
                    NotificationCenterScreen(
                        onBack = { navController.popBackStack() }
                    )
                }
            }
        }
    }

    if (showActionSheet) {
        ModalBottomSheet(
            onDismissRequest = { showActionSheet = false },
            containerColor = UniLinkTheme.colors.bgSurface
        ) {
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(24.dp),
                verticalArrangement = Arrangement.spacedBy(16.dp)
            ) {
                Text("Explore UniLink", fontSize = 24.sp, fontWeight = FontWeight.Bold, color = UniLinkTheme.colors.textPrimary)
                
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(16.dp)
                ) {
                    ActionSheetItem(
                        icon = Icons.Default.Event,
                        label = "Events",
                        onClick = { showActionSheet = false; navController.navigate(Routes.EVENTS) },
                        modifier = Modifier.weight(1f)
                    )
                    ActionSheetItem(
                        icon = Icons.Default.Store,
                        label = "Marketplace",
                        onClick = { showActionSheet = false; navController.navigate(Routes.MARKETPLACE) },
                        modifier = Modifier.weight(1f)
                    )
                    ActionSheetItem(
                        icon = Icons.Default.Groups,
                        label = "Groups",
                        onClick = { showActionSheet = false; navController.navigate(Routes.GROUPS) },
                        modifier = Modifier.weight(1f)
                    )
                }
                Spacer(Modifier.height(16.dp))
            }
        }
    }
}

@Composable
private fun ActionSheetItem(
    icon: androidx.compose.ui.graphics.vector.ImageVector,
    label: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier
) {
    Surface(
        color = UniLinkTheme.colors.bgElevated,
        shape = androidx.compose.foundation.shape.RoundedCornerShape(16.dp),
        modifier = modifier.clickable { onClick() }
    ) {
        Column(
            horizontalAlignment = androidx.compose.ui.Alignment.CenterHorizontally,
            modifier = Modifier.padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            Icon(icon, contentDescription = label, tint = UniLinkTheme.colors.primary, modifier = Modifier.size(28.dp))
            Text(label, color = UniLinkTheme.colors.textPrimary, fontWeight = FontWeight.Medium, fontSize = 14.sp)
        }
    }
}
