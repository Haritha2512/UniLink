package com.saveetha.unilink.ui.screens.auth

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Visibility
import androidx.compose.material.icons.filled.VisibilityOff
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.*
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import com.saveetha.unilink.ui.components.*
import com.saveetha.unilink.ui.theme.*
import com.saveetha.unilink.viewmodel.AuthViewModel

@Composable
fun LoginScreen(
    onLoginSuccess: () -> Unit,
    onGoToRegister: () -> Unit,
    onNeedsOtp: (String) -> Unit,
    viewModel: AuthViewModel = hiltViewModel(),
) {
    val uiState by viewModel.uiState.collectAsState()
    var email    by remember { mutableStateOf("") }
    var password by remember { mutableStateOf("") }
    var showPass by remember { mutableStateOf(false) }
    var emailErr by remember { mutableStateOf("") }

    fun validateEmail(): Boolean {
        return if (!email.trim().lowercase().endsWith("@saveetha.com")) {
            emailErr = "Only @saveetha.com emails are allowed"
            false
        } else { emailErr = ""; true }
    }

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(UniLinkTheme.colors.bgBase),
    ) {
        // Background glow
        Box(
            modifier = Modifier
                .size(400.dp)
                .offset(x = (-80).dp, y = (-80).dp)
                .background(
                    androidx.compose.ui.graphics.Brush.radialGradient(
                        listOf(UniLinkTheme.colors.primaryGlow, androidx.compose.ui.graphics.Color.Transparent)
                    )
                )
        )

        Column(
            modifier = Modifier
                .fillMaxSize()
                .verticalScroll(rememberScrollState())
                .padding(24.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            Spacer(Modifier.height(48.dp))

            UniLinkLogo()

            Spacer(Modifier.height(40.dp))

            // Card
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .glassmorphismCard()
                    .padding(28.dp)
            ) {
                Column(
                    verticalArrangement = Arrangement.spacedBy(24.dp),
                ) {
                    Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
                        Text("Sign In", color = UniLinkTheme.colors.textPrimary, fontWeight = FontWeight.ExtraBold, fontSize = 28.sp)
                        Text("Access your campus network", color = UniLinkTheme.colors.textSecondary, fontSize = 15.sp)
                    }

                    if (uiState.error != null) {
                        ErrorBanner(uiState.error!!)
                    }

                    UniLinkTextField(
                        value = email,
                        onValueChange = { email = it; emailErr = "" },
                        label = "Saveetha Email",
                        placeholder = "yourname@saveetha.com",
                        isError = emailErr.isNotEmpty(),
                        errorMessage = emailErr,
                        keyboardOptions = KeyboardOptions(
                            keyboardType = KeyboardType.Email,
                            imeAction = ImeAction.Next,
                            capitalization = KeyboardCapitalization.None,
                            autoCorrect = false,
                        ),
                    )

                    UniLinkTextField(
                        value = password,
                        onValueChange = { password = it },
                        label = "Password",
                        placeholder = "Enter your password",
                        visualTransformation = if (showPass) VisualTransformation.None else PasswordVisualTransformation(),
                        keyboardOptions = KeyboardOptions(
                            keyboardType = KeyboardType.Password,
                            imeAction = ImeAction.Done,
                        ),
                        trailingIcon = {
                            IconButton(onClick = { showPass = !showPass }) {
                                Icon(
                                    imageVector = if (showPass) Icons.Default.Visibility else Icons.Default.VisibilityOff,
                                    contentDescription = if (showPass) "Hide" else "Show",
                                    tint = TextMuted,
                                )
                            }
                        },
                    )

                    UniLinkButton(
                        text = "🔐  Sign In",
                        isLoading = uiState.isLoading,
                        onClick = {
                            if (validateEmail()) {
                                viewModel.clearError()
                                viewModel.login(
                                    email = email.trim(),
                                    password = password,
                                    onSuccess = onLoginSuccess,
                                    onNeedsOtp = onNeedsOtp,
                                )
                            }
                        },
                        modifier = Modifier.fillMaxWidth(),
                    )

                    HorizontalDivider(color = UniLinkTheme.colors.borderDefault)

                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.Center,
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Text("New to UniLink? ", color = UniLinkTheme.colors.textSecondary, fontSize = 14.sp)
                        TextButton(onClick = onGoToRegister, contentPadding = PaddingValues(0.dp)) {
                            Text("Create account →", color = UniLinkTheme.colors.primaryLight, fontWeight = FontWeight.Bold, fontSize = 14.sp)
                        }
                    }
                }
            }

            Spacer(Modifier.height(32.dp))
            Text(
                "Exclusive to @saveetha.com email addresses",
                color = UniLinkTheme.colors.textMuted, fontSize = 13.sp,
            )
        }
    }
}
