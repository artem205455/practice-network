package net.practicenetwork.security;

import org.bukkit.plugin.java.JavaPlugin;

/** Bootstrap only. Feature implementations are intentionally deferred. */
public final class PracticeSecurity extends JavaPlugin {
    @Override
    public void onEnable() {
        getLogger().info("PracticeSecurity scaffold initialized; NOT production-ready.");
    }
}
