package com.saveetha.unilink.ui.screens.partners

import androidx.compose.animation.*
import androidx.compose.animation.core.spring
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.FilterList
import androidx.compose.material.icons.filled.Group
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import coil.compose.AsyncImage
import com.saveetha.unilink.BuildConfig
import com.saveetha.unilink.data.model.PartnerCardData
import com.saveetha.unilink.ui.theme.UniLinkTheme
import com.saveetha.unilink.viewmodel.PartnerSearchFilter
import com.saveetha.unilink.viewmodel.PartnerViewModel

@OptIn(ExperimentalMaterial3Api::class, ExperimentalLayoutApi::class)
@Composable
fun PartnerDiscoveryScreen(
    onOpenConnections: () -> Unit,
    viewModel: PartnerViewModel = hiltViewModel(),
) {
    val uiState by viewModel.uiState.collectAsState()
    var searchInput by remember { mutableStateOf("") }
    var showFilterSheet by remember { mutableStateOf(false) }

    // Filter states
    var selectedDept by remember { mutableStateOf("") }
    var selectedYear by remember { mutableStateOf<Int?>(null) }

    val departments = listOf(
        "Computer Science & Engineering (CSE)",
        "Artificial Intelligence & Data Science (AI&DS)",
        "Electronics & Communication Engineering (ECE)",
        "Information Technology (IT)",
    )

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Find Partners", color = UniLinkTheme.colors.textPrimary, fontWeight = FontWeight.Bold) },
                actions = {
                    IconButton(onClick = onOpenConnections) {
                        Icon(Icons.Default.Group, contentDescription = "Connections", tint = UniLinkTheme.colors.primary)
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = UniLinkTheme.colors.bgBase),
            )
        },
        containerColor = UniLinkTheme.colors.bgBase,
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(horizontal = 16.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp),
        ) {
            Spacer(Modifier.height(4.dp))

            // ── Search & Filter Row ──────────────────────────────
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(10.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                OutlinedTextField(
                    value = searchInput,
                    onValueChange = {
                        searchInput = it
                        viewModel.searchPartners(viewModel.uiState.value.filter.copy(query = it.ifBlank { null }))
                    },
                    placeholder = { Text("Search skills, names...", color = UniLinkTheme.colors.textMuted, fontSize = 14.sp) },
                    leadingIcon = { Icon(Icons.Default.Search, contentDescription = null, tint = UniLinkTheme.colors.textMuted) },
                    modifier = Modifier.weight(1f),
                    shape = RoundedCornerShape(24.dp),
                    colors = OutlinedTextFieldDefaults.colors(
                        focusedContainerColor = UniLinkTheme.colors.bgElevated,
                        unfocusedContainerColor = UniLinkTheme.colors.bgSurface,
                        focusedBorderColor = UniLinkTheme.colors.primary,
                        unfocusedBorderColor = UniLinkTheme.colors.borderDefault,
                    ),
                    singleLine = true,
                )

                Surface(
                    color = if (selectedDept.isNotEmpty() || selectedYear != null) UniLinkTheme.colors.primary else UniLinkTheme.colors.bgSurface,
                    shape = RoundedCornerShape(20.dp),
                    modifier = Modifier.size(54.dp).clickable { showFilterSheet = true }
                ) {
                    Box(contentAlignment = Alignment.Center) {
                        Icon(
                            Icons.Default.FilterList,
                            contentDescription = "Filter",
                            tint = if (selectedDept.isNotEmpty() || selectedYear != null) UniLinkTheme.colors.bgBase else UniLinkTheme.colors.textPrimary,
                        )
                    }
                }
            }

            // ── AI Recommendations ───────────────────────────────
            if (uiState.recommendations.isNotEmpty() && searchInput.isBlank() && selectedDept.isEmpty()) {
                Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text("Top Matches For You", color = UniLinkTheme.colors.textPrimary, fontWeight = FontWeight.ExtraBold, fontSize = 18.sp, letterSpacing = (-0.5).sp)
                    LazyRow(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                        items(uiState.recommendations) { student ->
                            RecommendationChipCard(student = student, onConnect = { viewModel.sendConnectionRequest(student.id) })
                        }
                    }
                }
            }

            // ── Student List ─────────────────────────────────────
            Text("All Students", color = UniLinkTheme.colors.textSecondary, fontWeight = FontWeight.Bold, fontSize = 16.sp)

            if (uiState.isLoading) {
                Box(modifier = Modifier.fillMaxWidth().height(200.dp), contentAlignment = Alignment.Center) {
                    CircularProgressIndicator(color = UniLinkTheme.colors.primary)
                }
            } else if (uiState.partners.isNotEmpty()) {
                LazyColumn(
                    verticalArrangement = Arrangement.spacedBy(16.dp),
                    modifier = Modifier.fillMaxSize(),
                    contentPadding = PaddingValues(bottom = 80.dp)
                ) {
                    items(uiState.partners, key = { it.id }) { student ->
                        AnimatedVisibility(visible = true, enter = fadeIn() + slideInVertically(animationSpec = spring())) {
                            StudentComposeCard(
                                student = student,
                                onConnect = { viewModel.sendConnectionRequest(student.id) },
                                onAccept = { connId -> viewModel.respondToRequest(connId, "accepted") },
                            )
                        }
                    }
                }
            } else {
                Box(modifier = Modifier.fillMaxWidth().padding(40.dp), contentAlignment = Alignment.Center) {
                    Text("No students found.", color = UniLinkTheme.colors.textMuted, fontSize = 14.sp)
                }
            }
        }
    }

    // ── Filter BottomSheet ───────────────────────────────────────
    if (showFilterSheet) {
        ModalBottomSheet(
            onDismissRequest = { showFilterSheet = false },
            containerColor = UniLinkTheme.colors.bgSurface,
        ) {
            Column(
                modifier = Modifier.fillMaxWidth().padding(24.dp),
                verticalArrangement = Arrangement.spacedBy(16.dp),
            ) {
                Text("Filter Partners", color = UniLinkTheme.colors.textPrimary, fontWeight = FontWeight.Bold, fontSize = 24.sp)

                Text("Department", color = UniLinkTheme.colors.textMuted, fontSize = 14.sp)
                departments.forEach { dept ->
                    val isSel = dept == selectedDept
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .clickable { selectedDept = if (isSel) "" else dept }
                            .padding(vertical = 12.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.SpaceBetween,
                    ) {
                        Text(dept, color = if (isSel) UniLinkTheme.colors.primary else UniLinkTheme.colors.textPrimary, fontSize = 15.sp, fontWeight = if(isSel) FontWeight.Bold else FontWeight.Normal)
                        RadioButton(selected = isSel, onClick = { selectedDept = if (isSel) "" else dept }, colors = RadioButtonDefaults.colors(selectedColor = UniLinkTheme.colors.primary))
                    }
                }

                Text("Year of Study", color = UniLinkTheme.colors.textMuted, fontSize = 14.sp)
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    listOf(null, 1, 2, 3, 4).forEach { yr ->
                        val isSel = yr == selectedYear
                        FilterChip(
                            selected = isSel,
                            onClick = { selectedYear = if (isSel) null else yr },
                            label = { Text(if (yr == null) "All" else "Yr $yr") },
                            colors = FilterChipDefaults.filterChipColors(selectedContainerColor = UniLinkTheme.colors.primary, selectedLabelColor = UniLinkTheme.colors.bgBase)
                        )
                    }
                }

                Button(
                    onClick = {
                        showFilterSheet = false
                        viewModel.searchPartners(
                            PartnerSearchFilter(
                                department = selectedDept.ifEmpty { null },
                                yearOfStudy = selectedYear,
                                query = searchInput.ifBlank { null },
                            )
                        )
                    },
                    modifier = Modifier.fillMaxWidth().height(56.dp),
                    shape = RoundedCornerShape(16.dp),
                    colors = ButtonDefaults.buttonColors(containerColor = UniLinkTheme.colors.primary)
                ) {
                    Text("Apply Filters", fontWeight = FontWeight.Bold)
                }
            }
        }
    }
}

@Composable
private fun RecommendationChipCard(student: PartnerCardData, onConnect: () -> Unit) {
    Surface(
        color = UniLinkTheme.colors.bgSurface,
        shape = RoundedCornerShape(24.dp),
        modifier = Modifier.width(240.dp)
    ) {
        Column(
            modifier = Modifier.padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Text(student.name.split(" ").first(), color = UniLinkTheme.colors.textPrimary, fontWeight = FontWeight.ExtraBold, fontSize = 18.sp)
                Surface(shape = RoundedCornerShape(12.dp), color = UniLinkTheme.colors.primary) {
                    Text("⚡ ${student.matchPercentage}%", color = UniLinkTheme.colors.bgBase, fontSize = 12.sp, fontWeight = FontWeight.Bold, modifier = Modifier.padding(horizontal = 10.dp, vertical = 4.dp))
                }
            }
            Text(student.department.split("(")[0], color = UniLinkTheme.colors.textSecondary, fontSize = 13.sp, maxLines = 1)
            Button(
                onClick = onConnect,
                modifier = Modifier.fillMaxWidth().height(42.dp),
                shape = RoundedCornerShape(12.dp),
                colors = ButtonDefaults.buttonColors(containerColor = UniLinkTheme.colors.primaryLight, contentColor = UniLinkTheme.colors.textPrimary)
            ) {
                Text("Connect", fontWeight = FontWeight.Bold)
            }
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun StudentComposeCard(
    student: PartnerCardData,
    onConnect: () -> Unit,
    onAccept: (String) -> Unit,
) {
    Surface(
        color = UniLinkTheme.colors.bgSurface,
        shape = RoundedCornerShape(24.dp),
        modifier = Modifier.fillMaxWidth()
    ) {
        Column(
            modifier = Modifier.padding(20.dp),
            verticalArrangement = Arrangement.spacedBy(16.dp),
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.Top,
            ) {
                Row(
                    modifier = Modifier.weight(1f).padding(end = 12.dp),
                    horizontalArrangement = Arrangement.spacedBy(16.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Box(
                        modifier = Modifier
                            .size(64.dp)
                            .clip(CircleShape)
                            .background(UniLinkTheme.colors.bgElevated),
                    ) {
                        if (!student.profilePictureUrl.isNullOrEmpty()) {
                            val imgUrl = if (student.profilePictureUrl.startsWith("/static"))
                                "${BuildConfig.BASE_URL}${student.profilePictureUrl}"
                            else student.profilePictureUrl
                            AsyncImage(
                                model = imgUrl,
                                contentDescription = student.name,
                                modifier = Modifier.fillMaxSize().clip(CircleShape),
                                contentScale = ContentScale.Crop,
                            )
                        } else {
                            Box(
                                modifier = Modifier.fillMaxSize().clip(CircleShape).background(UniLinkTheme.colors.bgElevated),
                                contentAlignment = Alignment.Center,
                            ) {
                                Text(student.name.take(2).uppercase(), color = UniLinkTheme.colors.textPrimary, fontWeight = FontWeight.Bold, fontSize = 20.sp)
                            }
                        }
                    }

                    Column {
                        Text(student.name, color = UniLinkTheme.colors.textPrimary, fontWeight = FontWeight.ExtraBold, fontSize = 20.sp, letterSpacing = (-0.5).sp)
                        Text("${student.department.split("(")[0]} • Year ${student.yearOfStudy}", color = UniLinkTheme.colors.textSecondary, fontSize = 14.sp)
                    }
                }

                Surface(
                    shape = RoundedCornerShape(12.dp),
                    color = UniLinkTheme.colors.primary,
                ) {
                    Text(
                        "⚡ ${student.matchPercentage}%",
                        color = UniLinkTheme.colors.bgBase,
                        fontSize = 14.sp,
                        fontWeight = FontWeight.Bold,
                        modifier = Modifier.padding(horizontal = 12.dp, vertical = 6.dp),
                    )
                }
            }

            if (!student.bio.isNullOrBlank()) {
                Text(student.bio, color = UniLinkTheme.colors.textSecondary, fontSize = 15.sp, maxLines = 3, lineHeight = 22.sp)
            }

            if (student.skills.isNotEmpty()) {
                FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    student.skills.take(5).forEach { skill ->
                        val isOverlap = student.overlappingSkills.contains(skill)
                        Surface(
                            shape = RoundedCornerShape(12.dp),
                            color = if (isOverlap) UniLinkTheme.colors.primary.copy(alpha = 0.1f) else UniLinkTheme.colors.bgElevated,
                        ) {
                            Text(
                                skill,
                                color = if (isOverlap) UniLinkTheme.colors.primary else UniLinkTheme.colors.textSecondary,
                                fontSize = 13.sp,
                                fontWeight = if(isOverlap) FontWeight.Bold else FontWeight.Normal,
                                modifier = Modifier.padding(horizontal = 12.dp, vertical = 6.dp),
                            )
                        }
                    }
                }
            }

            // Action Row
            when (student.connectionStatus) {
                "none" -> {
                    Button(
                        onClick = onConnect,
                        modifier = Modifier.fillMaxWidth().height(48.dp),
                        shape = RoundedCornerShape(16.dp),
                        colors = ButtonDefaults.buttonColors(containerColor = UniLinkTheme.colors.primary, contentColor = UniLinkTheme.colors.bgBase)
                    ) {
                        Text("Connect", fontSize = 15.sp, fontWeight = FontWeight.Bold)
                    }
                }
                "pending_sent" -> {
                    OutlinedButton(
                        onClick = {},
                        enabled = false,
                        modifier = Modifier.fillMaxWidth().height(48.dp),
                        shape = RoundedCornerShape(16.dp),
                    ) {
                        Text("Request Sent", fontSize = 15.sp, fontWeight = FontWeight.Bold)
                    }
                }
                "pending_received" -> {
                    Button(
                        onClick = { student.connectionId?.let { onAccept(it) } },
                        modifier = Modifier.fillMaxWidth().height(48.dp),
                        colors = ButtonDefaults.buttonColors(containerColor = UniLinkTheme.colors.success),
                        shape = RoundedCornerShape(16.dp),
                    ) {
                        Text("Accept Connection", fontSize = 15.sp, fontWeight = FontWeight.Bold)
                    }
                }
                "accepted" -> {
                    Button(
                        onClick = {},
                        modifier = Modifier.fillMaxWidth().height(48.dp),
                        colors = ButtonDefaults.buttonColors(containerColor = UniLinkTheme.colors.accent),
                        shape = RoundedCornerShape(16.dp),
                    ) {
                        Text("Send Message", fontSize = 15.sp, fontWeight = FontWeight.Bold)
                    }
                }
            }
        }
    }
}
