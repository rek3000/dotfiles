var ps = panels();
for (var i = 0; i < ps.length; i++) {
  var p = ps[i];
  if (p.location != "top") continue;
  var cl = p.widgets("org.kde.plasma.digitalclock");
  for (var c = 0; c < cl.length; c++) {
    cl[c].currentConfigGroup = ["Appearance"];
    cl[c].writeConfig("autoFontAndSize", false);
    cl[c].writeConfig("fontFamily", "Doto");
    cl[c].writeConfig("fontWeight", 800);
    cl[c].writeConfig("fontSize", 13);
    cl[c].writeConfig("customDateFormat", "dd MMM yyyy  ·");
  }
  var ko = p.widgets("org.kde.plasma.kickoff");
  for (var k = 0; k < ko.length; k++) {
    var g = ko[k].geometry; var idx = 0;
    ko[k].remove();
    var a = p.addWidget("AndromedaLauncher");
    a.index = 0;
    a.currentConfigGroup = ["General"];
    a.writeConfig("icon", "start-here-symbolic");
    a.writeConfig("activationIndicator", true);
    a.writeConfig("indicatorColor", "#eb3131");
    a.writeConfig("enableGlow", false);
    a.writeConfig("floating", true);
    a.writeConfig("enableGreeting", false);
  }
}
