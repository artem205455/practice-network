package net.practicenetwork.arena;

import org.bukkit.plugin.java.JavaPlugin;

/** Bootstrap only. Feature implementations are intentionally deferred. */
public final class PracticeArena extends JavaPlugin {
    @Override
    public void onEnable() {
        getLogger().info("PracticeArena scaffold initialized; NOT production-ready.");
    }
}
