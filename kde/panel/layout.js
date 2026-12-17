// Nothing rice panel layout for Plasma 6.
// Run with: qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript "$(cat layout.js)"
// install.sh replaces the placeholders below before running it:
//   __COLORIZER_JSON__  Panel Colorizer globalSettings (kde/panel/panel-colorizer.json)
//   __LAUNCHER_ICON__   absolute path of the dot launcher icon
//   __LAUNCHERS__       comma separated .desktop files pinned in the dock

// Start clean: remove every existing panel.
var old = panels();
for (var i = 0; i < old.length; i++) old[i].remove();

// ── Top bar: launcher, app menu | clock | tray ──────────────────────────────
var top = new Panel;
top.location = "top";
top.height = 32;
top.floating = false;
top.lengthMode = "fill";
top.hiding = "none";

var dash = top.addWidget("org.kde.plasma.kickerdash");
dash.currentConfigGroup = ["General"];
dash.writeConfig("icon", "file://__LAUNCHER_ICON__");
dash.writeConfig("showRecentApps", false);
dash.writeConfig("showRecentDocs", false);
dash.writeConfig("useExtraRunners", true);

top.addWidget("org.kde.plasma.appmenu");
top.addWidget("org.kde.plasma.panelspacer");

var clock = top.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("showDate", true);
clock.writeConfig("dateFormat", "custom");
clock.writeConfig("customDateFormat", "dd MMM yyyy  ·");
clock.writeConfig("dateDisplayFormat", "BesideTime");
clock.writeConfig("use24hFormat", 2);
clock.writeConfig("autoFontAndSize", false);
clock.writeConfig("fontFamily", "Doto");
clock.writeConfig("fontWeight", 800);
clock.writeConfig("fontSize", 13);

top.addWidget("org.kde.plasma.panelspacer");
top.addWidget("org.kde.plasma.systemtray");

var col = top.addWidget("luisbocanegra.panel.colorizer");
col.currentConfigGroup = ["General"];
col.writeConfig("isEnabled", true);
col.writeConfig("hideWidget", true);
col.writeConfig("globalSettings", JSON.stringify(__COLORIZER_JSON__));

// ── Bottom dock: pinned apps + desktop pager ───────────────────────────────
var dock = new Panel;
dock.location = "bottom";
dock.height = 46;
dock.floating = true;
dock.alignment = "center";
dock.lengthMode = "fit";
dock.hiding = "dodgewindows";

var tasks = dock.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("launchers", "__LAUNCHERS__".split(","));
tasks.writeConfig("indicateAudioStreams", true);

dock.addWidget("org.kde.plasma.marginsseparator");
var pager = dock.addWidget("org.kde.plasma.pager");
pager.currentConfigGroup = ["General"];
pager.writeConfig("displayedText", "Number");
pager.writeConfig("showWindowIcons", true);   // windows show as app icons you can drag between desktops
pager.writeConfig("showWindowOutlines", true);
