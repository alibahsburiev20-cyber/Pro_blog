package com.nicheradar.app.data

import android.content.Context
import androidx.room.Dao
import androidx.room.Database
import androidx.room.Entity
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.PrimaryKey
import androidx.room.Query
import androidx.room.Room
import androidx.room.RoomDatabase
import androidx.room.Transaction
import kotlinx.coroutines.flow.Flow

// Lists/nested objects are stored as JSON strings (see Repository mapping).

@Entity(tableName = "niches")
data class NicheEntity(
    @PrimaryKey val name: String,
    val keywordsJson: String,
    val videoCount: Int,
    val medianVelocity: Double,
    val medianEngagement: Double,
    val totalViews: Int,
    val growth: Double,
    val score: Double,
    val topVideosJson: String
)

@Entity(tableName = "channels")
data class ChannelEntity(
    @PrimaryKey val channelId: String,
    val name: String,
    val niche: String,
    val url: String,
    val firstVideoAt: String,
    val ageDays: Double,
    val videoCount: Int,
    val medianVelocity: Double,
    val medianEngagement: Double,
    val totalViews: Int,
    val score: Double,
    val topVideoJson: String?
)

@Entity(tableName = "gaps")
data class GapEntity(
    @PrimaryKey val topic: String,
    val demand: Double,
    val supply: Int,
    val avgContentAgeDays: Double,
    val score: Double,
    val painPointsJson: String
)

@Entity(tableName = "meta")
data class MetaEntity(
    @PrimaryKey val key: String,
    val value: String
)

@Dao
interface NicheDao {
    @Query("SELECT * FROM niches ORDER BY score DESC")
    fun observeAll(): Flow<List<NicheEntity>>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertAll(items: List<NicheEntity>)

    @Query("DELETE FROM niches")
    suspend fun clearAll()

    @Transaction
    suspend fun replaceAll(items: List<NicheEntity>) {
        clearAll()
        insertAll(items)
    }
}

@Dao
interface ChannelDao {
    @Query("SELECT * FROM channels ORDER BY score DESC")
    fun observeAll(): Flow<List<ChannelEntity>>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertAll(items: List<ChannelEntity>)

    @Query("DELETE FROM channels")
    suspend fun clearAll()

    @Transaction
    suspend fun replaceAll(items: List<ChannelEntity>) {
        clearAll()
        insertAll(items)
    }
}

@Dao
interface GapDao {
    @Query("SELECT * FROM gaps ORDER BY score DESC")
    fun observeAll(): Flow<List<GapEntity>>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertAll(items: List<GapEntity>)

    @Query("DELETE FROM gaps")
    suspend fun clearAll()

    @Transaction
    suspend fun replaceAll(items: List<GapEntity>) {
        clearAll()
        insertAll(items)
    }
}

@Dao
interface MetaDao {
    @Query("SELECT value FROM meta WHERE `key` = :key")
    fun observe(key: String): Flow<String?>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun put(item: MetaEntity)
}

@Database(
    entities = [NicheEntity::class, ChannelEntity::class, GapEntity::class, MetaEntity::class],
    version = 1,
    exportSchema = false
)
abstract class AppDatabase : RoomDatabase() {
    abstract fun nicheDao(): NicheDao
    abstract fun channelDao(): ChannelDao
    abstract fun gapDao(): GapDao
    abstract fun metaDao(): MetaDao

    companion object {
        @Volatile
        private var instance: AppDatabase? = null

        fun build(context: Context): AppDatabase =
            instance ?: synchronized(this) {
                instance ?: Room.databaseBuilder(
                    context.applicationContext,
                    AppDatabase::class.java,
                    "nicheradar.db"
                ).fallbackToDestructiveMigration().build().also { instance = it }
            }
    }
}
