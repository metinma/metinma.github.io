// Light/dark toggle. The page follows the system setting until the visitor
// clicks; the choice is then kept in this browser. Choosing the mode the
// system already uses clears it, so the page goes back to following the system.
(function () {
  var root = document.documentElement;
  var button = document.querySelector(".theme-toggle");
  if (!button) return;
  var system = window.matchMedia("(prefers-color-scheme: dark)");
  button.hidden = false;
  button.addEventListener("click", function () {
    var dark = (root.dataset.theme || (system.matches ? "dark" : "light")) === "dark";
    var next = dark ? "light" : "dark";
    var followsSystem = (next === "dark") === system.matches;
    try {
      if (followsSystem) localStorage.removeItem("theme");
      else localStorage.setItem("theme", next);
    } catch (e) {}
    if (followsSystem) delete root.dataset.theme;
    else root.dataset.theme = next;
  });
})();
