package com.saveetha.unilink.navigation

import androidx.compose.animation.*
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.unit.dp
import androidx.navigation.NavController
import androidx.navigation.NavDestination.Companion.hierarchy
import androidx.navigation.NavGraph.Companion.findStartDestination
import androidx.navigation.compose.currentBackStackEntryAsState
import com.saveetha.unilink.ui.theme.UniLinkTheme

sealed class BottomNavItem(val route: String, val icon: ImageVector, val label: String) {
    object Home : BottomNavItem(Routes.DASHBOARD, Icons.Default.Home, "Home")
    object Partners : BottomNavItem(Routes.PARTNERS, Icons.Default.Group, "Partners")
    object Messages : BottomNavItem(Routes.MESSAGES, Icons.Default.ChatBubble, "Chats")
    object Profile : BottomNavItem(Routes.PROFILE, Icons.Default.Person, "Profile")
}

@Composable
fun MainBottomNavBar(navController: NavController, onFabClick: () -> Unit) {
    val items = listOf(
        BottomNavItem.Home,
        BottomNavItem.Partners,
        BottomNavItem.Messages,
        BottomNavItem.Profile
    )

    val navBackStackEntry by navController.currentBackStackEntryAsState()
    val currentDestination = navBackStackEntry?.destination
    val currentRoute = currentDestination?.route

    // Hide bottom bar on deep screens (e.g. chat conversation, auth)
    val showBottomBar = items.any { it.route == currentRoute }

    AnimatedVisibility(
        visible = showBottomBar,
        enter = slideInVertically(initialOffsetY = { it }) + fadeIn(),
        exit = slideOutVertically(targetOffsetY = { it }) + fadeOut()
    ) {
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .padding(16.dp)
                .shadow(24.dp, RoundedCornerShape(32.dp), spotColor = UniLinkTheme.colors.primaryGlow)
                .clip(RoundedCornerShape(32.dp))
                .background(UniLinkTheme.colors.glassSurface)
                .border(1.dp, UniLinkTheme.colors.borderSubtle, RoundedCornerShape(32.dp)),
            contentAlignment = Alignment.Center
        ) {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 8.dp, vertical = 8.dp),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                items.forEachIndexed { index, item ->
                    val selected = currentDestination?.hierarchy?.any { it.route == item.route } == true

                    // Insert the central FAB after the 2nd item (index 1)
                    if (index == 2) {
                        FloatingActionButton(
                            onClick = onFabClick,
                            shape = CircleShape,
                            containerColor = UniLinkTheme.colors.primary,
                            contentColor = UniLinkTheme.colors.bgBase,
                            elevation = FloatingActionButtonDefaults.elevation(0.dp, 0.dp, 0.dp),
                            modifier = Modifier.size(56.dp)
                        ) {
                            Icon(Icons.Default.Add, contentDescription = "More Actions")
                        }
                    }

                    IconButton(
                        onClick = {
                            navController.navigate(item.route) {
                                popUpTo(navController.graph.findStartDestination().id) {
                                    saveState = true
                                }
                                launchSingleTop = true
                                restoreState = true
                            }
                        },
                        modifier = Modifier.weight(1f)
                    ) {
                        Icon(
                            imageVector = item.icon,
                            contentDescription = item.label,
                            tint = if (selected) UniLinkTheme.colors.primary else UniLinkTheme.colors.textMuted,
                            modifier = Modifier.size(if (selected) 28.dp else 24.dp)
                        )
                    }
                }
            }
        }
    }
}
