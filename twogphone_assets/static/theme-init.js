/* 첫 페인트 전에 테마와 글꼴 크기를 적용해 깜빡임(FOUC)을 방지한다. */
(function () {
  "use strict";
  var pref = "system";
  var fontSize = "medium";
  try {
    pref = localStorage.getItem("2gtalk_theme") || "system";
    fontSize = localStorage.getItem("2gtalk_font_size") || "medium";
  } catch (e) {}

  if (pref !== "light" && pref !== "dark" && pref !== "system") pref = "system";
  if (fontSize !== "small" && fontSize !== "medium" && fontSize !== "large") fontSize = "medium";

  var resolved = pref;
  if (pref === "system") {
    try {
      resolved = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
    } catch (e) {
      resolved = "light";
    }
  }

  var root = document.documentElement;
  root.dataset.themePref = pref;
  root.dataset.theme = resolved;
  root.dataset.fontSize = fontSize;

  var fav = document.getElementById("app-favicon");
  if (fav) {
    fav.setAttribute("href", resolved === "dark" ? "/static/icons/icon_dark.svg" : "/static/icons/icon_light.svg");
  }
  var meta = document.querySelector('meta[name="theme-color"]');
  if (meta) {
    meta.setAttribute("content", resolved === "dark" ? "#14181E" : "#1A73E8");
  }
})();
