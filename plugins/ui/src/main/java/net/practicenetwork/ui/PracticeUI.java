package net.practicenetwork.ui;

import org.bukkit.plugin.java.JavaPlugin;

/** Bootstrap only. Feature implementations are intentionally deferred. */
public final class PracticeUI extends JavaPlugin {
    @Override
    public void onEnable() {
        getLogger().info("PracticeUI scaffold initialized; NOT production-ready.");
    }
}
