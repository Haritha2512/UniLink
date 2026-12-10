package com.saveetha.unilink.ui.screens.auth

import androidx.compose.animation.animateColorAsState
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.focusRequester
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.input.key.*
import androidx.compose.ui.text.TextRange
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.TextFieldValue
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import com.saveetha.unilink.ui.components.*
import com.saveetha.unilink.ui.theme.*
import com.saveetha.unilink.utils.maskEmail
import com.saveetha.unilink.viewmodel.AuthViewModel
import kotlinx.coroutines.delay

private const val OTP_LENGTH = 6

@Composable
fun VerifyOtpScreen(
    email: String,
    onVerified: () -> Unit,
    viewModel: AuthViewModel = hiltViewModel(),
) {
    val uiState by viewModel.uiState.collectAsState()
    val focusRequesters = remember { List(OTP_LENGTH) { FocusRequester() } }
    val otpValues = remember { mutableStateListOf(*Array(OTP_LENGTH) { "" }) }
    var resendCooldown by remember { mutableIntStateOf(0) }

    // Auto-focus first field
    LaunchedEffect(Unit) { focusRequesters[0].requestFocus() }

    // Cooldown timer
    LaunchedEffect(resendCooldown) {
        if (resendCooldown > 0) { delay(1000L); resendCooldown-- }
    }

    fun submitOtp() {
        val code = otpValues.joinToString("")
        if (code.length == OTP_LENGTH) {
            viewModel.clearError()
            viewModel.verifyOtp(email, code, onSuccess = onVerified)
        }
    }

    Box(
        modifier = Modifier.fillMaxSize().background(BgBase),
        contentAlignment = Alignment.Center,
    ) {
        // Glow
        Box(
            modifier = Modifier
                .size(350.dp)
                .background(Brush.radialGradient(listOf(PrimaryGlow, Color.Transparent)))
        )

        Column(
            modifier = Modifier
                .fillMaxWidth()
                .padding(28.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(0.dp),
        ) {
            UniLinkLogo()
            Spacer(Modifier.height(32.dp))

            // Email icon
            Box(
                modifier = Modifier
                    .size(72.dp)
                    .background(Brush.linearGradient(listOf(Primary, Accent)), RoundedCornerShape(36.dp)),
                contentAlignment = Alignment.Center,
            ) { Text("📧", fontSize = 32.sp) }

            Spacer(Modifier.height(20.dp))

            Text("Check your email", color = TextPrimary, fontWeight = FontWeight.Bold, fontSize = 24.sp)
            Spacer(Modifier.height(8.dp))
            Text("We sent a 6-digit code to", color = TextSecondary, fontSize = 14.sp)
            Text(email.maskEmail(), color = PrimaryLight, fontWeight = FontWeight.SemiBold, fontSize = 15.sp)

            Spacer(Modifier.height(32.dp))

            if (uiState.error != null) {
                ErrorBanner(uiState.error!!, modifier = Modifier.fillMaxWidth())
                Spacer(Modifier.height(16.dp))
            }

            // OTP boxes
            Row(
                horizontalArrangement = Arrangement.spacedBy(10.dp),
                modifier = Modifier.fillMaxWidth(),
            ) {
                repeat(OTP_LENGTH) { i ->
                    val value = otpValues[i]
                    val isFilled = value.isNotEmpty()
                    val borderColor by animateColorAsState(
                        if (uiState.error != null) Danger
                        else if (isFilled) Primary
                        else BorderDefault,
                        label = "otpBorder"
                    )

                    BasicTextField(
                        value = TextFieldValue(value, selection = TextRange(value.length)),
                        onValueChange = { tf ->
                            val digit = tf.text.filter { it.isDigit() }.takeLast(1)
                            otpValues[i] = digit
                            if (digit.isNotEmpty() && i < OTP_LENGTH - 1)
                                focusRequesters[i + 1].requestFocus()
                            if (otpValues.all { it.isNotEmpty() }) submitOtp()
                        },
                        modifier = Modifier
                            .weight(1f)
                            .aspectRatio(0.85f)
                            .clip(RoundedCornerShape(12.dp))
                            .background(BgSurface)
                            .border(2.dp, borderColor, RoundedCornerShape(12.dp))
                            .focusRequester(focusRequesters[i])
                            .onKeyEvent { event ->
                                if (event.key == Key.Backspace && event.type == KeyEventType.KeyDown && value.isEmpty() && i > 0) {
                                    focusRequesters[i - 1].requestFocus()
                                    otpValues[i - 1] = ""
                                    true
                                } else false
                            },
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.NumberPassword),
                        cursorBrush = SolidColor(Primary),
                        textStyle = TextStyle(
                            color = if (isFilled) PrimaryLight else TextPrimary,
                            fontSize = 24.sp,
                            fontWeight = FontWeight.Bold,
                            textAlign = TextAlign.Center,
                        ),
                        decorationBox = { inner ->
                            Box(contentAlignment = Alignment.Center, modifier = Modifier.fillMaxSize()) { inner() }
                        },
                    )
                }
            }

            Spacer(Modifier.height(28.dp))

            UniLinkButton(
                text = "✅  Verify Email",
                isLoading = uiState.isLoading,
                enabled = otpValues.all { it.isNotEmpty() },
                onClick = ::submitOtp,
                modifier = Modifier.fillMaxWidth(),
            )

            Spacer(Modifier.height(20.dp))

            Row(
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.Center,
            ) {
                Text("Didn't receive it? ", color = TextSecondary, fontSize = 14.sp)
                TextButton(
                    onClick = {
                        resendCooldown = 60
                        otpValues.indices.forEach { otpValues[it] = "" }
                        focusRequesters[0].requestFocus()
                        viewModel.clearError()
                        // Trigger resend by re-registering (backend re-sends OTP)
                        viewModel.register("User", email, "Placeholder1", onSuccess = {})
                    },
                    enabled = resendCooldown == 0 && !uiState.isLoading,
                    contentPadding = PaddingValues(0.dp),
                ) {
                    Text(
                        text = if (resendCooldown > 0) "Resend in ${resendCooldown}s" else "Resend OTP",
                        color = if (resendCooldown > 0) TextMuted else PrimaryLight,
                        fontWeight = FontWeight.SemiBold,
                        fontSize = 14.sp,
                    )
                }
            }
        }
    }
}
