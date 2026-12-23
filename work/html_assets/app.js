(function () {
  "use strict";

  var sidebar = document.getElementById("sidebar");
  var menuToggle = document.getElementById("menuToggle");
  var sidebarClose = document.getElementById("sidebarClose");
  var overlay = document.getElementById("overlay");
  var progressBar = document.getElementById("progressBar");
  var backToTop = document.getElementById("backToTop");
  var expandAll = document.getElementById("expandAll");
  var collapseAll = document.getElementById("collapseAll");
  var searchInput = document.getElementById("searchInput");
  var searchClear = document.getElementById("searchClear");
  var searchPanel = document.getElementById("searchPanel");
  var tocGroups = Array.prototype.slice.call(document.querySelectorAll(".toc-group"));
  var tocLinks = Array.prototype.slice.call(document.querySelectorAll(".toc a"));
  var searchIndex = [];
  var answerStates = new Map();
  var searchTimer = null;

  function openMenu() {
    sidebar.classList.add("open");
    overlay.classList.add("show");
    document.body.classList.add("menu-open");
  }
  function closeMenu() {
    sidebar.classList.remove("open");
    overlay.classList.remove("show");
    document.body.classList.remove("menu-open");
  }

  if (menuToggle) {
    menuToggle.addEventListener("click", function () {
      if (sidebar.classList.contains("open")) closeMenu(); else openMenu();
    });
  }
  if (sidebarClose) {
    sidebarClose.addEventListener("click", closeMenu);
  }
  if (overlay) {
    overlay.addEventListener("click", closeMenu);
  }

  tocLinks.forEach(function (link) {
    link.addEventListener("click", function () {
      var group = link.closest(".toc-group");
      if (group) {
        group.classList.add("open");
      }
      if (window.innerWidth <= 1080) {
        closeMenu();
      }
    });
  });

  document.querySelectorAll(".toc-chapter").forEach(function (link) {
    link.addEventListener("click", function () {
      var group = link.closest(".toc-group");
      if (group) {
        group.classList.toggle("open");
      }
    });
  });

  function updateScroll() {
    var doc = document.documentElement;
    var scrollTop = window.scrollY || doc.scrollTop;
    var maxScroll = (doc.scrollHeight || document.body.scrollHeight) - window.innerHeight;
    var ratio = maxScroll > 0 ? Math.min(1, scrollTop / maxScroll) : 0;
    if (progressBar) {
      progressBar.style.width = (ratio * 100).toFixed(2) + "%";
    }
    if (backToTop) {
      backToTop.classList.toggle("show", scrollTop > 650);
    }

    var headings = Array.prototype.slice.call(document.querySelectorAll(".content h1[id], .content h2[id]"));
    var current = headings[0];
    for (var i = 0; i < headings.length; i++) {
      if (headings[i].getBoundingClientRect().top <= 130) {
        current = headings[i];
      } else {
        break;
      }
    }
    if (!current) return;
    var currentId = current.getAttribute("id");
    var activeChapter = null;
    tocLinks.forEach(function (link) {
      var target = link.getAttribute("href");
      var isActive = target === "#" + currentId;
      link.classList.toggle("active", isActive);
      if (isActive) {
        var group = link.closest(".toc-group");
        if (group) {
          activeChapter = group;
          group.classList.add("open");
        }
      }
    });
    tocGroups.forEach(function (group) {
      if (group !== activeChapter && !group.contains(document.activeElement)) {
        group.classList.remove("open");
      }
    });
  }

  var ticking = false;
  window.addEventListener("scroll", function () {
    if (!ticking) {
      window.requestAnimationFrame(function () {
        updateScroll();
        ticking = false;
      });
      ticking = true;
    }
  }, { passive: true });
  window.addEventListener("resize", updateScroll);
  updateScroll();

  if (backToTop) {
    backToTop.addEventListener("click", function () {
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
  }

  if (expandAll) {
    expandAll.addEventListener("click", function () {
      document.querySelectorAll("details.answer").forEach(function (item, index) {
        item.open = true;
        if (index === 0 && item.id) {
          item.scrollIntoView({ behavior: "smooth", block: "center" });
        }
      });
    });
  }
  if (collapseAll) {
    collapseAll.addEventListener("click", function () {
      document.querySelectorAll("details.answer").forEach(function (item) {
        item.open = false;
      });
    });
  }

  function openAllForPrint() {
    answerStates.clear();
    document.querySelectorAll("details.answer").forEach(function (item) {
      answerStates.set(item, item.open);
      item.open = true;
    });
  }
  function restoreAfterPrint() {
    answerStates.forEach(function (wasOpen, item) {
      item.open = wasOpen;
    });
  }
  window.addEventListener("beforeprint", openAllForPrint);
  window.addEventListener("afterprint", restoreAfterPrint);

  function buildSearchIndex() {
    if (searchIndex.length > 0) return;
    var content = document.getElementById("content");
    if (!content) return;
    var blocks = content.querySelectorAll("h1, h2, h3, p, li, td");
    var chapter = "";
    var section = "";
    var seen = new Set();
    blocks.forEach(function (el) {
      var text = (el.textContent || "").replace(/\s+/g, " ").trim();
      if (!text) return;
      if (el.tagName === "H1") {
        chapter = text;
        section = "";
      } else if (el.tagName === "H2") {
        section = text;
      }
      if (text.length < 6) return;
      if (text.length > 900) text = text.slice(0, 900);
      var key = text.slice(0, 120);
      if (seen.has(key)) return;
      seen.add(key);
      searchIndex.push({
        el: el,
        chapter: chapter,
        section: section,
        title: el.tagName === "H3" ? text : (section || chapter || text),
        text: text,
        lower: text.toLowerCase()
      });
    });
  }

  function appendHighlighted(container, text, query) {
    var lower = text.toLowerCase();
    var q = query.toLowerCase();
    var start = 0;
    var index = lower.indexOf(q, start);
    if (index === -1) {
      container.textContent = text;
      return;
    }
    while (index !== -1 && start < text.length) {
      if (index > start) {
        container.appendChild(document.createTextNode(text.slice(start, index)));
      }
      var mark = document.createElement("mark");
      mark.textContent = text.slice(index, index + q.length);
      container.appendChild(mark);
      start = index + q.length;
      index = lower.indexOf(q, start);
    }
    if (start < text.length) {
      container.appendChild(document.createTextNode(text.slice(start)));
    }
  }

  function snippetAround(text, query) {
    var lower = text.toLowerCase();
    var index = lower.indexOf(query.toLowerCase());
    if (index === -1) {
      return text.slice(0, 96) + (text.length > 96 ? "…" : "");
    }
    var start = Math.max(0, index - 36);
    var end = Math.min(text.length, index + query.length + 64);
    return (start > 0 ? "…" : "") + text.slice(start, end) + (end < text.length ? "…" : "");
  }

  function runSearch() {
    var query = (searchInput.value || "").trim();
    searchClear.classList.toggle("show", query.length > 0);
    if (query.length < 1) {
      searchPanel.hidden = true;
      searchPanel.innerHTML = "";
      return;
    }
    buildSearchIndex();
    var q = query.toLowerCase();
    var results = [];
    searchIndex.forEach(function (item) {
      var titleHit = item.title.toLowerCase().indexOf(q) !== -1;
      var textHit = item.lower.indexOf(q) !== -1;
      if (titleHit || textHit) {
        results.push({ item: item, score: (titleHit ? 2 : 0) + (textHit ? 1 : 0) });
      }
    });
    results.sort(function (a, b) { return b.score - a.score; });
    searchPanel.innerHTML = "";
    var status = document.createElement("div");
    status.className = "search-status";
    status.textContent = results.length ? "找到 " + results.length + " 条相关内容" : "没有找到相关内容";
    searchPanel.appendChild(status);
    results.slice(0, 24).forEach(function (entry) {
      var item = entry.item;
      var button = document.createElement("button");
      button.type = "button";
      button.className = "search-result";
      var meta = document.createElement("span");
      meta.className = "sr-meta";
      meta.textContent = item.chapter + (item.section && item.section !== item.title ? " · " + item.section : "");
      var title = document.createElement("span");
      title.className = "sr-title";
      appendHighlighted(title, item.title, query);
      var snippet = document.createElement("span");
      snippet.className = "sr-snippet";
      appendHighlighted(snippet, snippetAround(item.text, query), query);
      button.appendChild(meta);
      button.appendChild(title);
      button.appendChild(snippet);
      button.addEventListener("click", function () {
        searchPanel.hidden = true;
        var target = item.title === item.section || item.el.tagName === "H2" || item.el.tagName === "H3" ? item.el : item.el;
        target.scrollIntoView({ behavior: "smooth", block: "center" });
        target.classList.remove("flash");
        void target.offsetWidth;
        target.classList.add("flash");
        window.setTimeout(function () { target.classList.remove("flash"); }, 1900);
        if (window.innerWidth <= 1080) closeMenu();
      });
      searchPanel.appendChild(button);
    });
    searchPanel.hidden = false;
  }

  if (searchInput) {
    searchInput.addEventListener("input", function () {
      window.clearTimeout(searchTimer);
      searchTimer = window.setTimeout(runSearch, 110);
    });
    searchInput.addEventListener("focus", function () {
      if ((searchInput.value || "").trim().length > 0) runSearch();
    });
    searchInput.addEventListener("keydown", function (event) {
      if (event.key === "Escape") {
        searchPanel.hidden = true;
        searchInput.blur();
      }
      if (event.key === "Enter") {
        var first = searchPanel.querySelector(".search-result");
        if (first) first.click();
      }
    });
  }
  if (searchClear) {
    searchClear.addEventListener("click", function () {
      searchInput.value = "";
      searchClear.classList.remove("show");
      searchPanel.hidden = true;
      searchInput.focus();
    });
  }
  document.addEventListener("click", function (event) {
    if (!searchPanel || searchPanel.hidden) return;
    if (searchPanel.contains(event.target) || (searchInput && searchInput.contains(event.target)) || (searchClear && searchClear.contains(event.target))) {
      return;
    }
    searchPanel.hidden = true;
  });
  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape") closeMenu();
  });
})();
