package net.practicenetwork.proxy;

import com.velocitypowered.api.event.Subscribe;
import com.velocitypowered.api.event.proxy.ProxyInitializeEvent;
import com.velocitypowered.api.plugin.Plugin;

/** Bootstrap only: no authentication or routing policy implemented yet. */
@Plugin(id = "practiceproxy", name = "PracticeProxy", version = "0.1.0-alpha.1")
public final class PracticeProxy {
    @Subscribe
    public void onInitialize(ProxyInitializeEvent event) {
        System.getLogger("PracticeProxy").log(System.Logger.Level.INFO,
                "PracticeProxy scaffold initialized; NOT production-ready.");
    }
}
