package net.practicenetwork.progression;

import org.bukkit.plugin.java.JavaPlugin;

/** Bootstrap only. Feature implementations are intentionally deferred. */
public final class PracticeProgression extends JavaPlugin {
    @Override
    public void onEnable() {
        getLogger().info("PracticeProgression scaffold initialized; NOT production-ready.");
    }
}
