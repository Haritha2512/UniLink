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
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.*
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import com.saveetha.unilink.ui.components.*
import com.saveetha.unilink.ui.theme.*
import com.saveetha.unilink.viewmodel.AuthViewModel

@Composable
fun RegisterScreen(
    onRegisterSuccess: (String) -> Unit,
    onGoToLogin: () -> Unit,
    viewModel: AuthViewModel = hiltViewModel(),
) {
    val uiState by viewModel.uiState.collectAsState()
    var name     by remember { mutableStateOf("") }
    var email    by remember { mutableStateOf("") }
    var password by remember { mutableStateOf("") }
    var confirm  by remember { mutableStateOf("") }
    var showPass by remember { mutableStateOf(false) }
    var showConf by remember { mutableStateOf(false) }

    // Local validation errors
    var nameErr    by remember { mutableStateOf("") }
    var emailErr   by remember { mutableStateOf("") }
    var passErr    by remember { mutableStateOf("") }
    var confirmErr by remember { mutableStateOf("") }

    fun validate(): Boolean {
        var ok = true
        if (name.trim().length < 2)       { nameErr = "Name must be at least 2 characters"; ok = false } else nameErr = ""
        if (!email.trim().lowercase().endsWith("@saveetha.com")) { emailErr = "Only @saveetha.com emails allowed"; ok = false } else emailErr = ""
        if (password.length < 8 || !password.any { it.isUpperCase() } || !password.any { it.isDigit() }) {
            passErr = "8+ chars, 1 uppercase, 1 number"; ok = false
        } else passErr = ""
        if (password != confirm)           { confirmErr = "Passwords do not match"; ok = false } else confirmErr = ""
        return ok
    }

    Box(
        modifier = Modifier.fillMaxSize().background(UniLinkTheme.colors.bgBase),
    ) {
        Box(
            modifier = Modifier
                .size(500.dp)
                .offset(x = 100.dp, y = (-100).dp)
                .align(Alignment.TopEnd)
                .background(
                    Brush.radialGradient(listOf(UniLinkTheme.colors.primaryGlow, Color.Transparent))
                )
        )

        Column(
            modifier = Modifier
                .fillMaxSize()
                .verticalScroll(rememberScrollState())
                .padding(24.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            Spacer(Modifier.height(40.dp))
            UniLinkLogo()
            Spacer(Modifier.height(32.dp))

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
                        Text("Create Account", color = UniLinkTheme.colors.textPrimary, fontWeight = FontWeight.ExtraBold, fontSize = 28.sp)
                        Text("Join Saveetha's student network", color = UniLinkTheme.colors.textSecondary, fontSize = 15.sp)
                    }

                    if (uiState.error != null) ErrorBanner(uiState.error!!)

                    UniLinkTextField(
                        value = name,
                        onValueChange = { name = it; nameErr = "" },
                        label = "Full Name",
                        placeholder = "e.g. Priya Sharma",
                        isError = nameErr.isNotEmpty(),
                        errorMessage = nameErr,
                        keyboardOptions = KeyboardOptions(imeAction = ImeAction.Next),
                    )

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
                        ),
                    )

                    UniLinkTextField(
                        value = password,
                        onValueChange = { password = it; passErr = "" },
                        label = "Password",
                        placeholder = "Min 8 chars, 1 uppercase, 1 number",
                        isError = passErr.isNotEmpty(),
                        errorMessage = passErr,
                        visualTransformation = if (showPass) VisualTransformation.None else PasswordVisualTransformation(),
                        keyboardOptions = KeyboardOptions(
                            keyboardType = KeyboardType.Password,
                            imeAction = ImeAction.Next,
                        ),
                        trailingIcon = {
                            IconButton(onClick = { showPass = !showPass }) {
                                Icon(
                                    imageVector = if (showPass) Icons.Default.Visibility else Icons.Default.VisibilityOff,
                                    contentDescription = null, tint = TextMuted,
                                )
                            }
                        },
                    )

                    UniLinkTextField(
                        value = confirm,
                        onValueChange = { confirm = it; confirmErr = "" },
                        label = "Confirm Password",
                        placeholder = "Re-enter your password",
                        isError = confirmErr.isNotEmpty(),
                        errorMessage = confirmErr,
                        visualTransformation = if (showConf) VisualTransformation.None else PasswordVisualTransformation(),
                        keyboardOptions = KeyboardOptions(
                            keyboardType = KeyboardType.Password,
                            imeAction = ImeAction.Done,
                        ),
                        trailingIcon = {
                            IconButton(onClick = { showConf = !showConf }) {
                                Icon(
                                    imageVector = if (showConf) Icons.Default.Visibility else Icons.Default.VisibilityOff,
                                    contentDescription = null, tint = TextMuted,
                                )
                            }
                        },
                    )

                    UniLinkButton(
                        text = "🚀  Create Account",
                        isLoading = uiState.isLoading,
                        onClick = {
                            if (validate()) {
                                viewModel.clearError()
                                viewModel.register(
                                    name  = name.trim(),
                                    email = email.trim(),
                                    password = password,
                                    onSuccess = onRegisterSuccess,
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
                        Text("Already have an account? ", color = UniLinkTheme.colors.textSecondary, fontSize = 14.sp)
                        TextButton(onClick = onGoToLogin, contentPadding = PaddingValues(0.dp)) {
                            Text("Sign in →", color = UniLinkTheme.colors.primaryLight, fontWeight = FontWeight.Bold, fontSize = 14.sp)
                        }
                    }
                }
            }
            Spacer(Modifier.height(32.dp))
            Text("Requires an official @saveetha.com email", color = UniLinkTheme.colors.textMuted, fontSize = 13.sp)
            Spacer(Modifier.height(24.dp))
        }
    }
}
