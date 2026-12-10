package com.saveetha.unilink.utils

fun String.isValidSaveethaMail(): Boolean =
    this.trim().lowercase().endsWith("@saveetha.com")

fun String.isValidPassword(): Boolean =
    this.length >= 8 && this.any { it.isUpperCase() } && this.any { it.isDigit() }

fun String.isValidOtp(): Boolean =
    this.length == 6 && this.all { it.isDigit() }

fun String.maskEmail(): String {
    val parts = this.split("@")
    if (parts.size != 2) return this
    val local = parts[0]
    val masked = if (local.length <= 2) local
    else local.take(2) + "*".repeat(local.length - 2)
    return "$masked@${parts[1]}"
}
