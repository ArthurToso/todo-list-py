(function () {
    var STORAGE_KEY = "tema";
    var root = document.documentElement;
    var btn = document.getElementById("tema-toggle");
    if (!btn) return;

    btn.addEventListener("click", function () {
        var atual = root.getAttribute("data-theme") === "dark" ? "dark" : "light";
        var novo = atual === "dark" ? "light" : "dark";
        localStorage.setItem(STORAGE_KEY, novo);
        root.setAttribute("data-theme", novo);
    });
})();
