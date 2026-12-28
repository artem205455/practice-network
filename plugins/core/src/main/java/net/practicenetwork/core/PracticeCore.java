package net.practicenetwork.core;

import org.bukkit.plugin.java.JavaPlugin;

/** Bootstrap only. Feature implementations are intentionally deferred. */
public final class PracticeCore extends JavaPlugin {
    @Override
    public void onEnable() {
        getLogger().info("PracticeCore scaffold initialized; NOT production-ready.");
    }
}
