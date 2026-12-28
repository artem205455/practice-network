package net.practicenetwork.games;

import org.bukkit.plugin.java.JavaPlugin;

/** Bootstrap only. Feature implementations are intentionally deferred. */
public final class PracticeGames extends JavaPlugin {
    @Override
    public void onEnable() {
        getLogger().info("PracticeGames scaffold initialized; NOT production-ready.");
    }
}
