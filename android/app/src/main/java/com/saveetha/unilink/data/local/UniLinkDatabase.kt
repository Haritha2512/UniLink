package com.saveetha.unilink.data.local

import androidx.room.Database
import androidx.room.RoomDatabase

@Database(
    entities = [GroupEntity::class, ConversationEntity::class, MessageEntity::class],
    version = 2,
    exportSchema = false,
)
abstract class UniLinkDatabase : RoomDatabase() {
    abstract fun groupDao(): GroupDao
    abstract fun chatDao(): ChatDao
}
