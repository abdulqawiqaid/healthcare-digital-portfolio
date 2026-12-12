package org.abdulqawiqaid.portfolio

import android.content.Context
import androidx.work.Worker
import androidx.work.WorkerParameters
import java.io.File
import java.net.HttpURLConnection
import java.net.URL

class ContentSyncWorker(context: Context, params: WorkerParameters) : Worker(context, params) {
    override fun doWork(): Result {
        val root = File(applicationContext.filesDir, "www")
        val assets = listOf(
            "index.html",
            "style.css",
            "assets/projects/digital-health.svg",
            "assets/projects/azal-quality.svg",
            "assets/projects/executive-ai.svg",
            "assets/projects/medical-app.svg"
        )
        return try {
            for (path in assets) {
                val url = URL("https://raw.githubusercontent.com/abdulqawiqaid/healthcare-digital-portfolio/main/docs/$path")
                val connection = (url.openConnection() as HttpURLConnection).apply {
                    connectTimeout = 12000
                    readTimeout = 20000
                    requestMethod = "GET"
                    setRequestProperty("User-Agent", "HealthcareDigitalPortfolio-Android/1.0")
                }
                try {
                    if (connection.responseCode != HttpURLConnection.HTTP_OK) throw IllegalStateException("HTTP ${connection.responseCode}")
                    val target = File(root, path)
                    target.parentFile?.mkdirs()
                    val temp = File(target.parentFile, target.name + ".download")
                    connection.inputStream.use { input -> temp.outputStream().use { output -> input.copyTo(output) } }
                    if (!temp.renameTo(target)) {
                        target.delete()
                        if (!temp.renameTo(target)) throw IllegalStateException("Cannot replace $path")
                    }
                } finally {
                    connection.disconnect()
                }
            }
            Result.success()
        } catch (_: Exception) {
            Result.retry()
        }
    }
}
