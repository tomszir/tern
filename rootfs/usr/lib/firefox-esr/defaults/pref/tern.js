// Tern: lighter on 2 GB of memory, hardware video, the Tern look. Change any of these in about:config.
pref("dom.ipc.processCount", 2);
pref("dom.ipc.processPrelaunch.enabled", false);
pref("browser.tabs.unloadOnLowMemory", true);
pref("browser.sessionhistory.max_total_viewers", 2);
pref("browser.cache.memory.capacity", 65536);
pref("browser.sessionstore.interval", 60000);
pref("media.ffmpeg.vaapi.enabled", true);
pref("media.av1.enabled", false);
pref("browser.uidensity", 2);
pref("browser.theme.native-theme", true);
pref("widget.gtk.libadwaita-colors.enabled", false);
pref("font.name.monospace.x-western", "Tern Mono");
pref("apz.gtk.touchpad_pinch.enabled", true);
pref("browser.aboutConfig.showWarning", false);
pref("browser.startup.homepage_override.mstone", "ignore");
// Lets Firefox follow `tern theme` (see /usr/lib/firefox-esr/tern.cfg)
pref("general.config.filename", "tern.cfg");
pref("general.config.obscure_value", 0);
pref("general.config.sandbox_enabled", false);
