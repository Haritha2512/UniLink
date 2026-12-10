package com.saveetha.unilink.ui.components

import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.tween
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.saveetha.unilink.ui.theme.*

// ─── Modifiers for Premium Aesthetic ──────────────────────────────────────────

fun Modifier.glassmorphismCard(): Modifier = this
    .clip(RoundedCornerShape(20.dp))
    .background(GlassSurface)
    .border(1.dp, BorderSubtle, RoundedCornerShape(20.dp))

// ─── Brand Button ─────────────────────────────────────────────────────────────
@Composable
fun UniLinkButton(
    text: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    isLoading: Boolean = false,
    enabled: Boolean = true,
) {
    Button(
        onClick = onClick,
        enabled = enabled && !isLoading,
        modifier = modifier
            .height(56.dp)
            .shadow(if (enabled && !isLoading) 12.dp else 0.dp, RoundedCornerShape(16.dp), spotColor = UniLinkTheme.colors.primaryGlow),
        shape = RoundedCornerShape(16.dp),
        colors = ButtonDefaults.buttonColors(
            containerColor = Color.Transparent,
            disabledContainerColor = Color.Transparent,
        ),
        contentPadding = PaddingValues(0.dp),
    ) {
        Box(
            modifier = Modifier
                .fillMaxSize()
                .background(
                    brush = if (enabled && !isLoading)
                        Brush.horizontalGradient(listOf(UniLinkTheme.colors.primary, UniLinkTheme.colors.secondary))
                    else
                        Brush.horizontalGradient(listOf(UniLinkTheme.colors.primary.copy(alpha = 0.4f), UniLinkTheme.colors.secondary.copy(alpha = 0.4f))),
                    shape = RoundedCornerShape(16.dp),
                ),
            contentAlignment = Alignment.Center,
        ) {
            if (isLoading) {
                CircularProgressIndicator(
                    modifier = Modifier.size(24.dp),
                    color = Color.White,
                    strokeWidth = 2.5.dp,
                )
            } else {
                Text(
                    text = text,
                    color = Color.White,
                    fontWeight = FontWeight.Bold,
                    fontSize = 16.sp,
                    letterSpacing = 0.5.sp
                )
            }
        }
    }
}

// ─── Outline Button ───────────────────────────────────────────────────────────
@Composable
fun UniLinkOutlineButton(
    text: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
) {
    OutlinedButton(
        onClick = onClick,
        modifier = modifier.height(52.dp),
        shape = RoundedCornerShape(16.dp),
        colors = ButtonDefaults.outlinedButtonColors(contentColor = UniLinkTheme.colors.primaryLight),
        border = androidx.compose.foundation.BorderStroke(1.dp, UniLinkTheme.colors.borderPrimary),
    ) {
        Text(text = text, fontWeight = FontWeight.SemiBold, fontSize = 15.sp)
    }
}

// ─── Text Field ───────────────────────────────────────────────────────────────
@Composable
fun UniLinkTextField(
    value: String,
    onValueChange: (String) -> Unit,
    label: String,
    placeholder: String = "",
    modifier: Modifier = Modifier,
    isError: Boolean = false,
    errorMessage: String? = null,
    trailingIcon: @Composable (() -> Unit)? = null,
    visualTransformation: androidx.compose.ui.text.input.VisualTransformation =
        androidx.compose.ui.text.input.VisualTransformation.None,
    keyboardOptions: androidx.compose.foundation.text.KeyboardOptions =
        androidx.compose.foundation.text.KeyboardOptions.Default,
) {
    Column(modifier = modifier) {
        Text(
            text = label,
            color = UniLinkTheme.colors.textSecondary,
            fontSize = 13.sp,
            fontWeight = FontWeight.SemiBold,
            modifier = Modifier.padding(bottom = 8.dp, start = 4.dp),
        )
        OutlinedTextField(
            value = value,
            onValueChange = onValueChange,
            placeholder = { Text(placeholder, color = UniLinkTheme.colors.textMuted, fontSize = 15.sp) },
            isError = isError,
            trailingIcon = trailingIcon,
            visualTransformation = visualTransformation,
            keyboardOptions = keyboardOptions,
            singleLine = true,
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(16.dp),
            colors = OutlinedTextFieldDefaults.colors(
                focusedBorderColor      = UniLinkTheme.colors.primary,
                unfocusedBorderColor    = UniLinkTheme.colors.borderDefault,
                errorBorderColor        = UniLinkTheme.colors.danger,
                focusedContainerColor   = UniLinkTheme.colors.bgElevated,
                unfocusedContainerColor = UniLinkTheme.colors.bgSurface,
                errorContainerColor     = UniLinkTheme.colors.bgSurface,
                focusedTextColor        = UniLinkTheme.colors.textPrimary,
                unfocusedTextColor      = UniLinkTheme.colors.textPrimary,
                cursorColor             = UniLinkTheme.colors.primary,
            ),
        )
        if (isError && errorMessage != null) {
            Text(
                text = errorMessage,
                color = UniLinkTheme.colors.danger,
                fontSize = 12.sp,
                modifier = Modifier.padding(top = 4.dp, start = 4.dp),
            )
        }
    }
}

// ─── Error Banner ─────────────────────────────────────────────────────────────
@Composable
fun ErrorBanner(message: String, modifier: Modifier = Modifier) {
    Row(
        modifier = modifier
            .fillMaxWidth()
            .background(UniLinkTheme.colors.danger.copy(alpha = 0.15f), RoundedCornerShape(12.dp))
            .border(1.dp, UniLinkTheme.colors.danger.copy(alpha = 0.3f), RoundedCornerShape(12.dp))
            .padding(14.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        Text("⚠️", fontSize = 18.sp)
        Text(message, color = Color(0xFFFCA5A5), fontSize = 14.sp, fontWeight = FontWeight.Medium, modifier = Modifier.weight(1f))
    }
}

// ─── Skill Chip ───────────────────────────────────────────────────────────────
@Composable
fun SkillChip(skill: String, modifier: Modifier = Modifier) {
    Box(
        modifier = modifier
            .background(UniLinkTheme.colors.primary.copy(alpha = 0.15f), RoundedCornerShape(8.dp))
            .border(1.dp, UniLinkTheme.colors.primary.copy(alpha = 0.3f), RoundedCornerShape(8.dp))
            .padding(horizontal = 10.dp, vertical = 6.dp)
    ) {
        Text(
            text = skill,
            color = UniLinkTheme.colors.primaryLight,
            fontSize = 12.sp,
            fontWeight = FontWeight.Medium
        )
    }
}

// ─── Logo Header ─────────────────────────────────────────────────────────────
@Composable
fun UniLinkLogo(modifier: Modifier = Modifier) {
    Row(
        modifier = modifier,
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        Box(
            modifier = Modifier
                .size(42.dp)
                .background(
                    Brush.linearGradient(listOf(UniLinkTheme.colors.primary, UniLinkTheme.colors.secondary)),
                    RoundedCornerShape(12.dp),
                )
                .shadow(8.dp, RoundedCornerShape(12.dp), spotColor = UniLinkTheme.colors.primary),
            contentAlignment = Alignment.Center,
        ) {
            Text("🔗", fontSize = 22.sp)
        }
        Text(
            text = "UniLink",
            color = UniLinkTheme.colors.textPrimary,
            fontWeight = FontWeight.ExtraBold,
            fontSize = 26.sp,
            letterSpacing = (-0.5).sp
        )
    }
}
