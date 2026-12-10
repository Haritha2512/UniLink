package com.saveetha.unilink.di

import android.content.Context
import androidx.room.Room
import com.saveetha.unilink.data.local.ChatDao
import com.saveetha.unilink.data.local.GroupDao
import com.saveetha.unilink.data.local.UniLinkDatabase
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.android.qualifiers.ApplicationContext
import dagger.hilt.components.SingletonComponent
import javax.inject.Singleton

@Module
@InstallIn(SingletonComponent::class)
object DatabaseModule {

    @Provides
    @Singleton
    fun provideUniLinkDatabase(
        @ApplicationContext context: Context,
    ): UniLinkDatabase = Room.databaseBuilder(
        context,
        UniLinkDatabase::class.java,
        "unilink_db",
    ).fallbackToDestructiveMigration().build()

    @Provides
    @Singleton
    fun provideGroupDao(db: UniLinkDatabase): GroupDao = db.groupDao()

    @Provides
    @Singleton
    fun provideChatDao(db: UniLinkDatabase): ChatDao = db.chatDao()
}
