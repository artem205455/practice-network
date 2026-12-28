package net.practicenetwork.staff;

import org.bukkit.plugin.java.JavaPlugin;

/** Bootstrap only. Feature implementations are intentionally deferred. */
public final class PracticeStaff extends JavaPlugin {
    @Override
    public void onEnable() {
        getLogger().info("PracticeStaff scaffold initialized; NOT production-ready.");
    }
}
