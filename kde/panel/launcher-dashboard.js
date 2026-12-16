var ps = panels();
for (var i = 0; i < ps.length; i++) {
  var p = ps[i]; if (p.location != "top") continue;
  var a = p.widgets("AndromedaLauncher");
  for (var k = 0; k < a.length; k++) {
    a[k].remove();
    var d = p.addWidget("org.kde.plasma.kickerdash");
    d.index = 0;
    d.currentConfigGroup = ["General"];
    d.writeConfig("icon", "file:///home/rek/.local/share/icons/hicolor/scalable/apps/nothing-launcher.svg");
    d.writeConfig("showRecentApps", false);
    d.writeConfig("showRecentDocs", false);
    d.writeConfig("useExtraRunners", true);
    d.writeConfig("alignResultsToBottom", false);
    d.writeConfig("favoritesPortedToKAstats", true);
  }
}
