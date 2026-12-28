plugins { base }

group = "net.practicenetwork"
version = "0.1.0-alpha.1"

val pluginNames = mapOf(
    "core" to "PracticeCore", "arena" to "PracticeArena", "games" to "PracticeGames",
    "lobby" to "PracticeLobby", "ui" to "PracticeUI", "social" to "PracticeSocial",
    "staff" to "PracticeStaff", "progression" to "PracticeProgression",
    "security" to "PracticeSecurity", "proxy" to "PracticeProxy"
)
subprojects {
    if (name !in pluginNames) return@subprojects
    apply(plugin = "java")
    group = rootProject.group
    version = rootProject.version
    val isProxy = name == "proxy"
    val api = if (isProxy) "velocity-api.jar" else "panda-api.jar"
    val apiFile = rootProject.layout.projectDirectory.file(".deps/api/$api")
    dependencies.add("compileOnly", files(apiFile))
    configure<JavaPluginExtension> {
        toolchain.languageVersion.set(JavaLanguageVersion.of(25))
    }
    tasks.withType<JavaCompile>().configureEach {
        options.encoding = "UTF-8"
        options.release.set(if (isProxy) 25 else 17)
        options.compilerArgs.add("-proc:none")
        doFirst { check(apiFile.asFile.isFile) { "Run python3 scripts/fetch_artifacts.py api first: missing $api" } }
    }
    tasks.withType<Jar>().configureEach {
        archiveBaseName.set(pluginNames.getValue(project.name))
        isPreserveFileTimestamps = false
        isReproducibleFileOrder = true
    }
    tasks.named<ProcessResources>("processResources") {
        val ver = project.version.toString()
        inputs.property("pluginVersion", ver)
        filesMatching(listOf("plugin.yml", "velocity-plugin.json")) { expand("version" to ver) }
    }
}

tasks.register<Sync>("bundlePlugins") {
    dependsOn(subprojects.filter { it.name in pluginNames }.map { "${it.path}:jar" })
    from(subprojects.filter { it.name in pluginNames }.map { it.tasks.named<Jar>("jar").flatMap { jar -> jar.archiveFile } })
    into(layout.buildDirectory.dir("plugins"))
}
tasks.named("assemble") { dependsOn("bundlePlugins") }
