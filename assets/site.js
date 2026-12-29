// Menu, More menu, theme toggle, footer year, email copy button and the skill filter on the Projects page.
// Loaded with defer. The theme is applied before first paint by a tiny inline script allowed by hash in the CSP.
(function () {
  "use strict";
  var root = document.documentElement;

  // Mobile menu
  var menuBtn = document.querySelector(".menu-btn");
  var nav = document.getElementById("site-nav");
  if (menuBtn && nav) {
    menuBtn.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      menuBtn.setAttribute("aria-expanded", open ? "true" : "false");
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && nav.classList.contains("open")) {
        nav.classList.remove("open");
        menuBtn.setAttribute("aria-expanded", "false");
        menuBtn.focus();
      }
    });
  }

  // Theme: system by default; a manual choice is remembered
  var themeBtn = document.querySelector(".theme-btn");
  function current() {
    if (root.dataset.theme) return root.dataset.theme;
    return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }
  function label() {
    var next = current() === "dark" ? "light" : "dark";
    themeBtn.setAttribute("aria-label", "Switch to " + next + " mode");
    themeBtn.setAttribute("title", "Switch to " + next + " mode");
  }
  if (themeBtn) {
    root.dataset.theme = current();
    label();
    themeBtn.addEventListener("click", function () {
      root.dataset.theme = current() === "dark" ? "light" : "dark";
      try { localStorage.setItem("theme", root.dataset.theme); } catch (e) { /* storage blocked */ }
      label();
    });
  }

  // Footer year (2026 is in the HTML as the fallback)
  var year = document.querySelector("[data-year]");
  if (year) year.textContent = String(new Date().getFullYear());

  // Copy email to the clipboard, with a visible confirmation
  document.querySelectorAll("[data-copy]").forEach(function (btn) {
    var status = document.getElementById(btn.getAttribute("aria-describedby"));
    btn.hidden = false;
    btn.addEventListener("click", function () {
      var text = btn.getAttribute("data-copy");
      function done(ok) {
        if (status) status.textContent = ok ? "Copied" : "Press Ctrl+C to copy";
        setTimeout(function () { if (status) status.textContent = ""; }, 2500);
      }
      // Fallback when the Clipboard API is missing or denied: select the visible address, then try
      // the older copy command; if that fails too, the selection makes "Press Ctrl+C" true.
      function fallback() {
        var shown = btn.closest(".card") && btn.closest(".card").querySelector('a[href^="mailto:"]');
        if (!shown || !window.getSelection) return done(false);
        var range = document.createRange();
        range.selectNodeContents(shown);
        var sel = window.getSelection();
        sel.removeAllRanges();
        sel.addRange(range);
        var ok = false;
        try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
        done(ok);
      }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(function () { done(true); }, fallback);
      } else {
        fallback();
      }
    });
  });

  // "More" menu: a disclosure button (desktop); on phones its links are a group inside the menu
  var more = document.querySelector(".site-nav .more");
  var moreBtn = more && more.querySelector(".more-btn");
  if (more && moreBtn) {
    var setMore = function (open) {
      more.classList.toggle("open", open);
      moreBtn.setAttribute("aria-expanded", open ? "true" : "false");
    };
    moreBtn.addEventListener("click", function () { setMore(!more.classList.contains("open")); });
    document.addEventListener("click", function (e) { if (!more.contains(e.target)) setMore(false); });
    more.addEventListener("focusout", function (e) { if (e.relatedTarget && !more.contains(e.relatedTarget)) setMore(false); });
    more.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && more.classList.contains("open")) {
        e.stopPropagation();
        setMore(false);
        moreBtn.focus();
      }
    });
  }

  // Projects: show one skill at a time. Without JavaScript the chips are plain links to the group headings.
  var filter = document.querySelector(".skill-filter");
  if (filter) {
    var chips = Array.prototype.slice.call(filter.querySelectorAll("[data-skill]"));
    var groups = document.querySelectorAll(".skill-group");
    var status = document.querySelector(".filter-status");
    var show = function (skill) {
      var total = 0;
      var chosen = null;
      chips.forEach(function (c) {
        if (c.getAttribute("data-skill") === skill) { c.setAttribute("aria-current", "true"); chosen = c; }
        else c.removeAttribute("aria-current");
      });
      groups.forEach(function (g) {
        var shown = 0;
        g.querySelectorAll("[data-skills]").forEach(function (card) {
          var match = !skill || card.getAttribute("data-skills").split(" ").indexOf(skill) !== -1;
          card.hidden = !match;
          if (match) shown += 1;
        });
        g.hidden = !shown;
        total += shown;
      });
      if (status) status.textContent = skill ? "Showing " + total + " projects: " + chosen.textContent.replace(/ \(\d+\)$/, "") + "." : "";
    };
    var fromHash = function () {
      var id = location.hash.slice(1);
      return chips.some(function (c) { return id && c.getAttribute("data-skill") === id; }) ? id : "";
    };
    filter.addEventListener("click", function (e) {
      var chip = e.target.closest("[data-skill]");
      if (!chip) return;
      e.preventDefault();
      var skill = chip.getAttribute("data-skill");
      show(skill);
      history.replaceState(null, "", "#" + (skill || "stages"));
    });
    // A link such as projects.html#ai-platforms opens the list already filtered.
    var open = function () {
      var skill = fromHash();
      show(skill);
      if (skill) document.getElementById("stages").scrollIntoView();
    };
    window.addEventListener("hashchange", open);
    if (fromHash()) {
      open();
      // While loading, the browser itself jumps to the group's heading. Go back to the top of the list after that.
      window.addEventListener("load", function () { requestAnimationFrame(open); });
    }
  }
})();
