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
            "assets/projects/medical-app.svg",
            "assets/profile-portrait-final.png",
        )
        return try {
            for (path in assets) {
                val remotePath = if (path == "assets/profile-portrait-final.png") {
                    "android-portfolio/app/src/main/assets/www/$path"
                } else {
                    "docs/$path"
                }
                val url = URL("https://raw.githubusercontent.com/abdulqawiqaid/healthcare-digital-portfolio/main/$remotePath")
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
                    if (path == "index.html") {
                        val html = connection.inputStream.bufferedReader(Charsets.UTF_8).use { it.readText() }
                        temp.writeText(html.replace("https://raw.githubusercontent.com/abdulqawiqaid/healthcare-digital-portfolio/main/android-portfolio/app/src/main/assets/www/assets/profile-portrait-final.png", "assets/profile-portrait-final.png"), Charsets.UTF_8)
                    } else {
                        connection.inputStream.use { input ->
                            temp.outputStream().use { output -> input.copyTo(output) }
                        }
                    }
                    try {
                        android.system.Os.rename(temp.absolutePath, target.absolutePath)
                    } finally {
                        if (temp.exists()) temp.delete()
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
