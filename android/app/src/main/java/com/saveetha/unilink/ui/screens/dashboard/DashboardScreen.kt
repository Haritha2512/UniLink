package com.saveetha.unilink.ui.screens.dashboard

import androidx.compose.animation.animateContentSize
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ExitToApp
import androidx.compose.material.icons.automirrored.filled.ArrowForward
import androidx.compose.material.icons.filled.Notifications
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import com.saveetha.unilink.ui.theme.UniLinkTheme
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import com.saveetha.unilink.viewmodel.AuthViewModel
import com.saveetha.unilink.viewmodel.EventViewModel

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun DashboardScreen(
    onLogout: () -> Unit,
    onOpenProfile: () -> Unit = {},
    onOpenPartners: () -> Unit = {},
    onOpenGroups: () -> Unit = {},
    onOpenEvents: () -> Unit = {},
    onOpenMarketplace: () -> Unit = {},
    onOpenMessages: () -> Unit = {},
    onOpenNotifications: () -> Unit = {},
    viewModel: AuthViewModel = hiltViewModel(),
    eventViewModel: EventViewModel = hiltViewModel(),
) {
    val userName = viewModel.userName ?: "Student"

    Scaffold(
        topBar = {
            TopAppBar(
                title = {
                    Text("UniLink", color = UniLinkTheme.colors.textPrimary, fontWeight = FontWeight.ExtraBold, fontSize = 24.sp, letterSpacing = (-0.5).sp)
                },
                actions = {
                    IconButton(onClick = onOpenNotifications) {
                        Icon(Icons.Default.Notifications, contentDescription = "Notifications", tint = UniLinkTheme.colors.textPrimary)
                    }
                    IconButton(onClick = { viewModel.logout(onDone = onLogout) }) {
                        Icon(Icons.AutoMirrored.Filled.ExitToApp, contentDescription = "Logout", tint = UniLinkTheme.colors.textSecondary)
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(
                    containerColor = UniLinkTheme.colors.bgBase,
                    scrolledContainerColor = UniLinkTheme.colors.bgBase,
                ),
            )
        },
        containerColor = UniLinkTheme.colors.bgBase,
    ) { padding ->

        Column(
            modifier = Modifier
                .fillMaxSize()
                .verticalScroll(rememberScrollState())
                .padding(padding)
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(16.dp),
        ) {
            // ── Large Welcome Bento ─────────────────────────────
            Surface(
                color = UniLinkTheme.colors.primary,
                shape = RoundedCornerShape(32.dp),
                modifier = Modifier.fillMaxWidth().animateContentSize()
            ) {
                Column(modifier = Modifier.padding(24.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text(
                        "Good Morning,\n${userName.split(" ").first()}.",
                        color = UniLinkTheme.colors.bgBase,
                        fontWeight = FontWeight.Bold,
                        fontSize = 32.sp,
                        lineHeight = 36.sp
                    )
                    Spacer(Modifier.height(8.dp))
                    Text("You have 3 new partner recommendations today.", color = UniLinkTheme.colors.bgBase.copy(alpha = 0.8f), fontSize = 15.sp)
                    Spacer(Modifier.height(8.dp))
                    Button(
                        onClick = onOpenPartners,
                        colors = ButtonDefaults.buttonColors(containerColor = UniLinkTheme.colors.bgBase, contentColor = UniLinkTheme.colors.primary),
                        shape = RoundedCornerShape(16.dp)
                    ) {
                        Text("View Matches", fontWeight = FontWeight.Bold)
                    }
                }
            }

            // ── Secondary Bento Row ─────────────────────────────
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(16.dp)
            ) {
                // Profile Setup / Status
                Surface(
                    color = UniLinkTheme.colors.bgSurface,
                    shape = RoundedCornerShape(24.dp),
                    modifier = Modifier.weight(1f).aspectRatio(1f).clickable { onOpenProfile() }
                ) {
                    Column(modifier = Modifier.padding(20.dp), verticalArrangement = Arrangement.SpaceBetween) {
                        Box(
                            modifier = Modifier.size(48.dp).background(UniLinkTheme.colors.accent.copy(alpha = 0.1f), CircleShape),
                            contentAlignment = Alignment.Center
                        ) {
                            Text("👤", fontSize = 24.sp)
                        }
                        Column {
                            Text("Profile", color = UniLinkTheme.colors.textSecondary, fontSize = 14.sp)
                            Text("80% Complete", color = UniLinkTheme.colors.textPrimary, fontWeight = FontWeight.Bold, fontSize = 16.sp)
                        }
                    }
                }

                // Messages / Activity
                Surface(
                    color = UniLinkTheme.colors.bgElevated,
                    shape = RoundedCornerShape(24.dp),
                    modifier = Modifier.weight(1f).aspectRatio(1f).clickable { onOpenMessages() }
                ) {
                    Column(modifier = Modifier.padding(20.dp), verticalArrangement = Arrangement.SpaceBetween) {
                        Box(
                            modifier = Modifier.size(48.dp).background(UniLinkTheme.colors.success.copy(alpha = 0.1f), CircleShape),
                            contentAlignment = Alignment.Center
                        ) {
                            Text("💬", fontSize = 24.sp)
                        }
                        Column {
                            Text("Messages", color = UniLinkTheme.colors.textSecondary, fontSize = 14.sp)
                            Text("2 Unread", color = UniLinkTheme.colors.textPrimary, fontWeight = FontWeight.Bold, fontSize = 16.sp)
                        }
                    }
                }
            }

            // ── Live Upcoming Events ─────────────────────────────
            Text("Upcoming Campus Events", color = UniLinkTheme.colors.textPrimary, fontWeight = FontWeight.Bold, fontSize = 18.sp, modifier = Modifier.padding(horizontal = 4.dp))
            
            val eventState by eventViewModel.uiState.collectAsState()
            
            if (eventState.isLoading) {
                Box(modifier = Modifier.fillMaxWidth().height(120.dp), contentAlignment = Alignment.Center) {
                    CircularProgressIndicator(color = UniLinkTheme.colors.primary)
                }
            } else if (eventState.upcomingEvents.isNotEmpty()) {
                LazyRow(
                    horizontalArrangement = Arrangement.spacedBy(16.dp),
                    contentPadding = PaddingValues(start = 4.dp, end = 4.dp, bottom = 32.dp)
                ) {
                    items(eventState.upcomingEvents) { event ->
                        Surface(
                            color = UniLinkTheme.colors.bgSurface,
                            shape = RoundedCornerShape(24.dp),
                            modifier = Modifier
                                .width(280.dp)
                                .animateContentSize()
                                .clickable { onOpenEvents() } // Clicking goes to events list/detail
                        ) {
                            Column(modifier = Modifier.padding(20.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                                Surface(shape = RoundedCornerShape(12.dp), color = UniLinkTheme.colors.primary.copy(alpha = 0.15f)) {
                                    Text(
                                        event.eventType.uppercase(),
                                        color = UniLinkTheme.colors.primary,
                                        fontSize = 10.sp,
                                        fontWeight = FontWeight.Bold,
                                        modifier = Modifier.padding(horizontal = 10.dp, vertical = 4.dp)
                                    )
                                }
                                Text(event.title, color = UniLinkTheme.colors.textPrimary, fontWeight = FontWeight.Bold, fontSize = 16.sp, maxLines = 2)
                                Row(horizontalArrangement = Arrangement.SpaceBetween, modifier = Modifier.fillMaxWidth()) {
                                    Text("📅 ${event.eventDate.split("T").firstOrNull() ?: event.eventDate}", color = UniLinkTheme.colors.textSecondary, fontSize = 12.sp)
                                    Text("📍 ${event.venue}", color = UniLinkTheme.colors.textSecondary, fontSize = 12.sp)
                                }
                            }
                        }
                    }
                }
            } else {
                Surface(
                    color = UniLinkTheme.colors.bgSurface,
                    shape = RoundedCornerShape(24.dp),
                    modifier = Modifier.fillMaxWidth().clickable { onOpenEvents() }
                ) {
                    Row(
                        modifier = Modifier.padding(20.dp),
                        horizontalArrangement = Arrangement.SpaceBetween,
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                            Text("Campus Events", color = UniLinkTheme.colors.textPrimary, fontWeight = FontWeight.Bold, fontSize = 18.sp)
                            Text("No upcoming events. Check back later!", color = UniLinkTheme.colors.textSecondary, fontSize = 14.sp)
                        }
                        Box(
                            modifier = Modifier.size(40.dp).background(UniLinkTheme.colors.bgElevated, CircleShape),
                            contentAlignment = Alignment.Center
                        ) {
                            Icon(Icons.AutoMirrored.Filled.ArrowForward, contentDescription = "Go", tint = UniLinkTheme.colors.textPrimary)
                        }
                    }
                }
                Spacer(Modifier.height(32.dp))
            }
        }
    }
}
