(function () {
  var root = document.documentElement;
  var toggle = document.getElementById("theme-toggle");
  var themeMeta = document.querySelector('meta[name="theme-color"]');
  if (!toggle) return;

  function deviceTheme() {
    return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches
      ? "dark"
      : "light";
  }

  function currentTheme() {
    return root.dataset.theme || deviceTheme();
  }

  function paint(theme) {
    var isDark = theme === "dark";
    toggle.setAttribute("aria-checked", String(isDark));
    toggle.setAttribute("aria-label", isDark ? "Use light mode" : "Use dark mode");
    if (themeMeta) themeMeta.setAttribute("content", isDark ? "#160D20" : "#FFF8EF");
  }

  paint(currentTheme());

  toggle.addEventListener("click", function () {
    var next = currentTheme() === "dark" ? "light" : "dark";
    root.dataset.theme = next;
    try { localStorage.setItem("pakka-theme", next); } catch (error) { /* non-persistent fallback */ }
    paint(next);
  });

  if (window.matchMedia) {
    window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", function () {
      if (!root.dataset.theme) paint(deviceTheme());
    });
  }
}());
