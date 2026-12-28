package net.practicenetwork.lobby;

import org.bukkit.plugin.java.JavaPlugin;

/** Bootstrap only. Feature implementations are intentionally deferred. */
public final class PracticeLobby extends JavaPlugin {
    @Override
    public void onEnable() {
        getLogger().info("PracticeLobby scaffold initialized; NOT production-ready.");
    }
}
