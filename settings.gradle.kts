rootProject.name = "practice-network"
listOf("core", "arena", "games", "lobby", "ui", "social", "staff", "progression", "security", "proxy").forEach {
    include(":plugins:$it")
}
