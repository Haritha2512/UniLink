package com.saveetha.unilink.ui.screens.profile

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import coil.compose.AsyncImage
import com.saveetha.unilink.BuildConfig
import com.saveetha.unilink.ui.theme.UniLinkTheme
import com.saveetha.unilink.viewmodel.ProfileViewModel

@OptIn(ExperimentalMaterial3Api::class, ExperimentalLayoutApi::class)
@Composable
fun ProfileScreen(
    onBack: () -> Unit,
    onNeedsSetup: () -> Unit,
    viewModel: ProfileViewModel = hiltViewModel(),
) {
    val uiState by viewModel.uiState.collectAsState()

    LaunchedEffect(Unit) {
        viewModel.fetchMyProfile(onNotFound = onNeedsSetup)
    }

    val profile = uiState.profile

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Student Profile", color = UniLinkTheme.colors.textPrimary, fontWeight = FontWeight.Bold) },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Back", tint = UniLinkTheme.colors.textPrimary)
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = UniLinkTheme.colors.bgBase),
            )
        },
        containerColor = UniLinkTheme.colors.bgBase,
    ) { padding ->

        if (uiState.isLoading) {
            Box(modifier = Modifier.fillMaxSize().padding(padding), contentAlignment = Alignment.Center) {
                CircularProgressIndicator(color = UniLinkTheme.colors.primary)
            }
        } else if (profile != null) {
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(padding)
                    .verticalScroll(rememberScrollState())
                    .padding(16.dp),
                verticalArrangement = Arrangement.spacedBy(16.dp),
            ) {

                // ── Profile Header Bento ─────────────────────────────
                Surface(
                    color = UniLinkTheme.colors.bgSurface,
                    shape = RoundedCornerShape(32.dp),
                    modifier = Modifier.fillMaxWidth()
                ) {
                    Column(
                        modifier = Modifier.padding(32.dp),
                        horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.spacedBy(16.dp),
                    ) {
                        Box(
                            modifier = Modifier
                                .size(100.dp)
                                .clip(CircleShape)
                                .background(UniLinkTheme.colors.bgElevated),
                        ) {
                            if (!profile.profilePictureUrl.isNullOrEmpty()) {
                                val imgUrl = if (profile.profilePictureUrl.startsWith("/static"))
                                    "${BuildConfig.BASE_URL}${profile.profilePictureUrl}"
                                else profile.profilePictureUrl
                                AsyncImage(
                                    model = imgUrl,
                                    contentDescription = profile.name,
                                    modifier = Modifier.fillMaxSize().clip(CircleShape),
                                    contentScale = ContentScale.Crop,
                                )
                            } else {
                                Box(
                                    modifier = Modifier.fillMaxSize().clip(CircleShape).background(UniLinkTheme.colors.bgElevated),
                                    contentAlignment = Alignment.Center,
                                ) {
                                    Text(
                                        profile.name.take(2).uppercase(),
                                        color = UniLinkTheme.colors.textPrimary,
                                        fontWeight = FontWeight.ExtraBold,
                                        fontSize = 32.sp,
                                    )
                                }
                            }
                        }

                        Column(horizontalAlignment = Alignment.CenterHorizontally) {
                            Text(profile.name, color = UniLinkTheme.colors.textPrimary, fontWeight = FontWeight.ExtraBold, fontSize = 24.sp, letterSpacing = (-0.5).sp)
                            Text(profile.email, color = UniLinkTheme.colors.textSecondary, fontSize = 14.sp)
                        }

                        FlowRow(
                            horizontalArrangement = Arrangement.spacedBy(8.dp, Alignment.CenterHorizontally),
                            verticalArrangement = Arrangement.spacedBy(8.dp),
                        ) {
                            Surface(shape = CircleShape, color = UniLinkTheme.colors.primary) {
                                Text("🏫 ${profile.department}", color = UniLinkTheme.colors.bgBase, fontSize = 13.sp, fontWeight = FontWeight.Bold, modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp))
                            }
                            Surface(shape = CircleShape, color = UniLinkTheme.colors.accent) {
                                Text("🎓 Year ${profile.yearOfStudy}", color = UniLinkTheme.colors.bgBase, fontSize = 13.sp, fontWeight = FontWeight.Bold, modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp))
                            }
                        }
                    }
                }

                // ── About Me Bento ──────────────────────────────────
                Surface(
                    color = UniLinkTheme.colors.bgSurface,
                    shape = RoundedCornerShape(24.dp),
                    modifier = Modifier.fillMaxWidth()
                ) {
                    Column(modifier = Modifier.padding(24.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                        Text("About Me", color = UniLinkTheme.colors.textPrimary, fontWeight = FontWeight.Bold, fontSize = 18.sp)
                        Text(
                            profile.bio ?: "No bio provided.",
                            color = UniLinkTheme.colors.textSecondary,
                            fontSize = 15.sp,
                            lineHeight = 22.sp,
                        )
                    }
                }

                // ── Skills Bento ────────────────────────────────────
                if (profile.skills.isNotEmpty()) {
                    Surface(
                        color = UniLinkTheme.colors.bgSurface,
                        shape = RoundedCornerShape(24.dp),
                        modifier = Modifier.fillMaxWidth()
                    ) {
                        Column(modifier = Modifier.padding(24.dp), verticalArrangement = Arrangement.spacedBy(16.dp)) {
                            Text("Skills & Expertise", color = UniLinkTheme.colors.textPrimary, fontWeight = FontWeight.Bold, fontSize = 18.sp)
                            FlowRow(
                                horizontalArrangement = Arrangement.spacedBy(8.dp),
                                verticalArrangement = Arrangement.spacedBy(8.dp),
                            ) {
                                profile.skills.forEach { skill ->
                                    Surface(shape = RoundedCornerShape(12.dp), color = UniLinkTheme.colors.bgElevated) {
                                        Text(skill, color = UniLinkTheme.colors.textPrimary, fontSize = 14.sp, modifier = Modifier.padding(horizontal = 14.dp, vertical = 8.dp))
                                    }
                                }
                            }
                        }
                    }
                }

                // ── Subjects Bento ──────────────────────────────────
                if (profile.subjects.isNotEmpty()) {
                    Surface(
                        color = UniLinkTheme.colors.bgSurface,
                        shape = RoundedCornerShape(24.dp),
                        modifier = Modifier.fillMaxWidth()
                    ) {
                        Column(modifier = Modifier.padding(24.dp), verticalArrangement = Arrangement.spacedBy(16.dp)) {
                            Text("Currently Studying", color = UniLinkTheme.colors.textPrimary, fontWeight = FontWeight.Bold, fontSize = 18.sp)
                            FlowRow(
                                horizontalArrangement = Arrangement.spacedBy(8.dp),
                                verticalArrangement = Arrangement.spacedBy(8.dp),
                            ) {
                                profile.subjects.forEach { subject ->
                                    Surface(shape = RoundedCornerShape(12.dp), color = UniLinkTheme.colors.bgElevated) {
                                        Text(subject, color = UniLinkTheme.colors.textSecondary, fontSize = 14.sp, modifier = Modifier.padding(horizontal = 14.dp, vertical = 8.dp))
                                    }
                                }
                            }
                        }
                    }
                }

                Spacer(Modifier.height(80.dp))
            }
        }
    }
}
