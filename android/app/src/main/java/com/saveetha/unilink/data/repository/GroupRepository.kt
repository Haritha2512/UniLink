package com.saveetha.unilink.data.repository

import com.saveetha.unilink.data.api.GroupApiService
import com.saveetha.unilink.data.local.GroupDao
import com.saveetha.unilink.data.local.GroupEntity
import com.saveetha.unilink.data.model.*
import com.saveetha.unilink.utils.Result
import com.saveetha.unilink.utils.safeApiCall
import okhttp3.MediaType.Companion.toMediaTypeOrNull
import okhttp3.MultipartBody
import okhttp3.RequestBody.Companion.asRequestBody
import okhttp3.RequestBody.Companion.toRequestBody
import java.io.File
import javax.inject.Inject
import javax.inject.Singleton

@Singleton
class GroupRepository @Inject constructor(
    private val api: GroupApiService,
    private val groupDao: GroupDao,
) {

    suspend fun createGroup(request: GroupCreateRequest): Result<GroupResponse> {
        val result = safeApiCall { api.createGroup(request) }
        if (result is Result.Success) {
            cacheGroup(result.data)
        }
        return result
    }

    suspend fun discoverGroups(
        department: String? = null,
        subject: String? = null,
        query: String? = null,
        page: Int = 1,
        limit: Int = 12,
    ): Result<GroupSearchResponse> {
        val result = safeApiCall {
            api.discoverGroups(department = department, subject = subject, query = query, page = page, limit = limit)
        }
        if (result is Result.Success) {
            cacheGroups(result.data.items)
        }
        return result
    }

    suspend fun getMyGroups(): Result<List<GroupResponse>> {
        val result = safeApiCall { api.getMyGroups() }
        if (result is Result.Success) {
            cacheGroups(result.data)
        }
        return result
    }

    suspend fun getGroupDetail(groupId: String): Result<GroupResponse> =
        safeApiCall { api.getGroupDetail(groupId) }

    suspend fun joinGroup(groupId: String): Result<GroupResponse> =
        safeApiCall { api.joinGroup(groupId) }

    suspend fun leaveGroup(groupId: String): Result<Map<String, String>> =
        safeApiCall { api.leaveGroup(groupId) }

    // Feed
    suspend fun getGroupPosts(groupId: String): Result<List<PostResponse>> =
        safeApiCall { api.getGroupPosts(groupId) }

    suspend fun createGroupPost(groupId: String, content: String): Result<PostResponse> =
        safeApiCall { api.createGroupPost(groupId, PostCreateRequest(content)) }

    suspend fun updateGroupPost(groupId: String, postId: String, content: String): Result<PostResponse> =
        safeApiCall { api.updateGroupPost(groupId, postId, PostUpdateRequest(content)) }

    suspend fun deleteGroupPost(groupId: String, postId: String): Result<Map<String, String>> =
        safeApiCall { api.deleteGroupPost(groupId, postId) }

    suspend fun reactToPost(groupId: String, postId: String, emoji: String): Result<PostResponse> =
        safeApiCall { api.reactToPost(groupId, postId, PostReactionRequest(emoji)) }

    // Resources
    suspend fun getGroupResources(groupId: String): Result<List<ResourceResponse>> =
        safeApiCall { api.getGroupResources(groupId) }

    suspend fun uploadResource(
        groupId: String,
        file: File,
        title: String,
        description: String? = null,
    ): Result<ResourceResponse> = safeApiCall {
        val reqFile = file.asRequestBody("application/octet-stream".toMediaTypeOrNull())
        val body = MultipartBody.Part.createFormData("file", file.name, reqFile)
        val titleBody = title.toRequestBody("text/plain".toMediaTypeOrNull())
        val descBody = description?.toRequestBody("text/plain".toMediaTypeOrNull())
        api.uploadResource(groupId, titleBody, descBody, body)
    }

    suspend fun getGroupMembers(groupId: String): Result<List<GroupMemberResponse>> =
        safeApiCall { api.getGroupMembers(groupId) }

    // Room Cache Helpers
    private suspend fun cacheGroups(groups: List<GroupResponse>) {
        val entities = groups.map { g ->
            GroupEntity(
                id = g.id,
                name = g.name,
                description = g.description,
                department = g.department,
                subject = g.subject,
                adminId = g.adminId,
                adminName = g.adminName,
                memberCount = g.memberCount,
                isMember = g.isMember,
                isAdmin = g.isAdmin,
                createdAt = g.createdAt,
                updatedAt = g.updatedAt,
            )
        }
        groupDao.insertGroups(entities)
    }

    private suspend fun cacheGroup(g: GroupResponse) {
        val entity = GroupEntity(
            id = g.id,
            name = g.name,
            description = g.description,
            department = g.department,
            subject = g.subject,
            adminId = g.adminId,
            adminName = g.adminName,
            memberCount = g.memberCount,
            isMember = g.isMember,
            isAdmin = g.isAdmin,
            createdAt = g.createdAt,
            updatedAt = g.updatedAt,
        )
        groupDao.insertGroup(entity)
    }
}
