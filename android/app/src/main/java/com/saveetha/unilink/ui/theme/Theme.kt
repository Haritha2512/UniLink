package com.saveetha.unilink.ui.theme

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.graphics.Color

// ─── Custom color holder so we can access our brand colors anywhere ───────────
data class UniLinkColors(
    val bgBase: Color,
    val bgSurface: Color,
    val bgElevated: Color,
    val bgOverlay: Color,
    val glassSurface: Color,
    val textPrimary: Color,
    val textSecondary: Color,
    val textMuted: Color,
    val primary: Color,
    val primaryLight: Color,
    val primaryGlow: Color,
    val secondary: Color,
    val accent: Color,
    val success: Color,
    val warning: Color,
    val danger: Color,
    val borderDefault: Color,
    val borderPrimary: Color,
    val borderSubtle: Color,
)

val LocalUniLinkColors = staticCompositionLocalOf<UniLinkColors> { error("No colors provided") }

val MotionDarkColors = UniLinkColors(
    bgBase = BgBase,
    bgSurface = BgSurface,
    bgElevated = BgElevated,
    bgOverlay = BgOverlay,
    glassSurface = GlassSurface,
    textPrimary = TextPrimary,
    textSecondary = TextSecondary,
    textMuted = TextMuted,
    primary = Primary,
    primaryLight = PrimaryLight,
    primaryGlow = PrimaryGlow,
    secondary = Secondary,
    accent = Accent,
    success = Success,
    warning = Warning,
    danger = Danger,
    borderDefault = BorderDefault,
    borderPrimary = BorderPrimary,
    borderSubtle = BorderSubtle,
)

// We enforce the Dark Motion theme universally for this revamp
val LightColors = MotionDarkColors
val DarkColors = MotionDarkColors

@Composable
fun UniLinkTheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    content: @Composable () -> Unit
) {
    val colors = if (darkTheme) DarkColors else LightColors

    CompositionLocalProvider(LocalUniLinkColors provides colors) {
        MaterialTheme(
            typography  = UniLinkTypography,
            content     = content,
        )
    }
}

// ─── Accessor ─────────────────────────────────────────────────────────────────
object UniLinkTheme {
    val colors: UniLinkColors
        @Composable get() = LocalUniLinkColors.current
}
