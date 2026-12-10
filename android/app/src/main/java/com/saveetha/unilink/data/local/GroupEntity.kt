package com.saveetha.unilink.data.local

import androidx.room.Entity
import androidx.room.PrimaryKey

@Entity(tableName = "cached_groups")
data class GroupEntity(
    @PrimaryKey val id: String,
    val name: String,
    val description: String,
    val department: String,
    val subject: String,
    val adminId: String,
    val adminName: String,
    val memberCount: Int,
    val isMember: Boolean,
    val isAdmin: Boolean,
    val createdAt: String,
    val updatedAt: String,
)
