package net.practicenetwork.social;

import org.bukkit.plugin.java.JavaPlugin;

/** Bootstrap only. Feature implementations are intentionally deferred. */
public final class PracticeSocial extends JavaPlugin {
    @Override
    public void onEnable() {
        getLogger().info("PracticeSocial scaffold initialized; NOT production-ready.");
    }
}
