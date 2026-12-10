package com.saveetha.unilink.ui.screens.profile

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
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
import com.saveetha.unilink.data.model.ProfileRequest
import com.saveetha.unilink.ui.components.*
import com.saveetha.unilink.ui.theme.*
import com.saveetha.unilink.viewmodel.ProfileViewModel

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun ProfileSetupScreen(
    onSetupComplete: () -> Unit,
    viewModel: ProfileViewModel = hiltViewModel(),
) {
    val uiState by viewModel.uiState.collectAsState()
    var step by remember { mutableIntStateOf(1) }

    var selectedDept by remember { mutableStateOf("") }
    var yearOfStudy  by remember { mutableIntStateOf(1) }
    var bio          by remember { mutableStateOf("") }
    var subjectInput by remember { mutableStateOf("") }
    var subjects     by remember { mutableStateOf(listOf("Machine Learning", "DBMS")) }
    var skillInput   by remember { mutableStateOf("") }
    var skills       by remember { mutableStateOf(listOf("Python", "React", "SQL")) }
    var interestInput by remember { mutableStateOf("") }
    var academicInterests by remember { mutableStateOf(listOf("Artificial Intelligence")) }

    val departments = if (uiState.departments.isNotEmpty()) uiState.departments else listOf(
        "Computer Science & Engineering (CSE)",
        "Artificial Intelligence & Data Science (AI&DS)",
        "Electronics & Communication Engineering (ECE)",
        "Information Technology (IT)",
        "Other"
    )

    LaunchedEffect(departments) {
        if (selectedDept.isEmpty() && departments.isNotEmpty()) {
            selectedDept = departments.first()
        }
    }

    Scaffold(
        containerColor = BgBase,
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .verticalScroll(rememberScrollState())
                .padding(24.dp),
            verticalArrangement = Arrangement.spacedBy(20.dp),
        ) {
            UniLinkLogo()

            // Header Indicator
            Surface(
                shape = RoundedCornerShape(16.dp),
                color = BgElevated,
                modifier = Modifier.fillMaxWidth(),
            ) {
                Column(modifier = Modifier.padding(20.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.SpaceBetween,
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Text("Profile Setup", color = TextPrimary, fontWeight = FontWeight.Bold, fontSize = 18.sp)
                        Text("Step $step of 3", color = PrimaryLight, fontWeight = FontWeight.SemiBold, fontSize = 13.sp)
                    }

                    Row(horizontalArrangement = Arrangement.spacedBy(6.dp), modifier = Modifier.fillMaxWidth()) {
                        repeat(3) { index ->
                            Box(
                                modifier = Modifier
                                    .weight(1f)
                                    .height(6.dp)
                                    .clip(RoundedCornerShape(3.dp))
                                    .background(if (index + 1 <= step) Primary else BorderDefault)
                            )
                        }
                    }
                }
            }

            if (uiState.error != null) {
                ErrorBanner(uiState.error!!)
            }

            when (step) {
                1 -> {
                    // Step 1: Dept & Year
                    Text("Department & Year", color = TextPrimary, fontWeight = FontWeight.Bold, fontSize = 20.sp)
                    Text("Select your current academic program at Saveetha", color = TextSecondary, fontSize = 13.sp)

                    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        Text("Select Department", color = TextMuted, fontSize = 12.sp)
                        departments.forEach { dept ->
                            val isSel = dept == selectedDept
                            Box(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .clip(RoundedCornerShape(12.dp))
                                    .background(if (isSel) Color(0x306366F1) else BgSurface)
                                    .border(1.dp, if (isSel) Primary else BorderDefault, RoundedCornerShape(12.dp))
                                    .clickable { selectedDept = dept }
                                    .padding(14.dp),
                            ) {
                                Text(dept, color = if (isSel) TextPrimary else TextSecondary, fontSize = 14.sp)
                            }
                        }
                    }

                    Text("Year of Study", color = TextMuted, fontSize = 12.sp)
                    Row(horizontalArrangement = Arrangement.spacedBy(10.dp), modifier = Modifier.fillMaxWidth()) {
                        (1..4).forEach { yr ->
                            val isSel = yr == yearOfStudy
                            Box(
                                modifier = Modifier
                                    .weight(1f)
                                    .clip(RoundedCornerShape(12.dp))
                                    .background(if (isSel) Primary else BgSurface)
                                    .clickable { yearOfStudy = yr }
                                    .padding(vertical = 12.dp),
                                contentAlignment = Alignment.Center,
                            ) {
                                Text("Year $yr", color = if (isSel) Color.White else TextPrimary, fontWeight = FontWeight.SemiBold, fontSize = 13.sp)
                            }
                        }
                    }

                    UniLinkButton(
                        text = "Next: Bio & Subjects →",
                        onClick = { step = 2 },
                        modifier = Modifier.fillMaxWidth(),
                    )
                }

                2 -> {
                    // Step 2: Bio & Subjects
                    Text("Bio & Subjects", color = TextPrimary, fontWeight = FontWeight.Bold, fontSize = 20.sp)

                    UniLinkTextField(
                        value = bio,
                        onValueChange = { bio = it },
                        label = "Short Bio",
                        placeholder = "Share your learning goals or project ideas...",
                    )

                    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        Text("Subjects Currently Studying", color = TextMuted, fontSize = 12.sp)
                        FlowRow(
                            horizontalArrangement = Arrangement.spacedBy(8.dp),
                            verticalArrangement = Arrangement.spacedBy(8.dp),
                        ) {
                            subjects.forEach { s ->
                                Surface(
                                    shape = CircleShape,
                                    color = BgElevated,
                                    border = androidx.compose.foundation.BorderStroke(1.dp, BorderPrimary),
                                ) {
                                    Row(
                                        modifier = Modifier.padding(horizontal = 12.dp, vertical = 6.dp),
                                        verticalAlignment = Alignment.CenterVertically,
                                        horizontalArrangement = Arrangement.spacedBy(6.dp),
                                    ) {
                                        Text(s, color = TextPrimary, fontSize = 13.sp)
                                        Text("×", color = TextMuted, modifier = Modifier.clickable { subjects = subjects - s })
                                    }
                                }
                            }
                        }

                        Row(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
                            OutlinedTextField(
                                value = subjectInput,
                                onValueChange = { subjectInput = it },
                                placeholder = { Text("Add subject...", color = TextMuted, fontSize = 13.sp) },
                                modifier = Modifier.weight(1f),
                                shape = RoundedCornerShape(10.dp),
                                singleLine = true,
                            )
                            Button(
                                onClick = {
                                    if (subjectInput.isNotBlank()) {
                                        subjects = subjects + subjectInput.trim()
                                        subjectInput = ""
                                    }
                                },
                                shape = RoundedCornerShape(10.dp),
                            ) { Text("+") }
                        }
                    }

                    Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                        UniLinkOutlineButton("← Back", onClick = { step = 1 }, modifier = Modifier.weight(1f))
                        UniLinkButton("Next: Skills →", onClick = { step = 3 }, modifier = Modifier.weight(1f))
                    }
                }

                3 -> {
                    // Step 3: Skills & Finish
                    Text("Skills & Technical Expertise", color = TextPrimary, fontWeight = FontWeight.Bold, fontSize = 20.sp)

                    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        Text("Skills (Programming, Design, Research)", color = TextMuted, fontSize = 12.sp)
                        FlowRow(
                            horizontalArrangement = Arrangement.spacedBy(8.dp),
                            verticalArrangement = Arrangement.spacedBy(8.dp),
                        ) {
                            skills.forEach { sk ->
                                Surface(
                                    shape = CircleShape,
                                    color = Color(0x3006B6D4),
                                    border = androidx.compose.foundation.BorderStroke(1.dp, Accent),
                                ) {
                                    Row(
                                        modifier = Modifier.padding(horizontal = 12.dp, vertical = 6.dp),
                                        verticalAlignment = Alignment.CenterVertically,
                                        horizontalArrangement = Arrangement.spacedBy(6.dp),
                                    ) {
                                        Text("⚡ $sk", color = TextPrimary, fontSize = 13.sp)
                                        Text("×", color = TextMuted, modifier = Modifier.clickable { skills = skills - sk })
                                    }
                                }
                            }
                        }

                        Row(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
                            OutlinedTextField(
                                value = skillInput,
                                onValueChange = { skillInput = it },
                                placeholder = { Text("Add skill...", color = TextMuted, fontSize = 13.sp) },
                                modifier = Modifier.weight(1f),
                                shape = RoundedCornerShape(10.dp),
                                singleLine = true,
                            )
                            Button(
                                onClick = {
                                    if (skillInput.isNotBlank()) {
                                        skills = skills + skillInput.trim()
                                        skillInput = ""
                                    }
                                },
                                shape = RoundedCornerShape(10.dp),
                            ) { Text("+") }
                        }
                    }

                    Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                        UniLinkOutlineButton("← Back", onClick = { step = 2 }, modifier = Modifier.weight(1f))
                        UniLinkButton(
                            text = "🚀 Finish Setup",
                            isLoading = uiState.isLoading,
                            onClick = {
                                val req = ProfileRequest(
                                    department = selectedDept,
                                    yearOfStudy = yearOfStudy,
                                    bio = bio.ifBlank { null },
                                    subjects = subjects,
                                    academicInterests = academicInterests,
                                    skills = skills,
                                )
                                viewModel.createProfile(req, onSuccess = onSetupComplete)
                            },
                            modifier = Modifier.weight(1f),
                        )
                    }
                }
            }
        }
    }
}
