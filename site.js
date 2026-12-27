/* Syntax — theme cycling and theme-aware images (screenshots + bionic-arm emblem).
   Loaded synchronously in <head> so the theme applies before first paint. */
(function () {
  var KEY = 'syntax-theme';
  var themes = ['auto', 'light', 'dark', 'paper', 'high-contrast'];
  var root = document.documentElement;
  var zh = /^zh/i.test(root.lang || '');
  var labels = zh
    ? { auto: '跟随系统', light: '浅色', dark: '深色', paper: '暖纸', 'high-contrast': '高对比' }
    : { auto: 'System', light: 'Mono Light', dark: 'Mono Dark', paper: 'Warm Paper', 'high-contrast': 'High Contrast' };
  var S = 'width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"';
  var icons = {
    auto: '<svg ' + S + '><rect x="1.75" y="2.75" width="12.5" height="8.5" rx="1.5"/><path d="M5.5 14h5M8 11.25V14"/></svg>',
    light: '<svg ' + S + '><circle cx="8" cy="8" r="3"/><path d="M8 1v1.5M8 13.5V15M1 8h1.5M13.5 8H15M3.05 3.05l1.06 1.06M11.89 11.89l1.06 1.06M3.05 12.95l1.06-1.06M11.89 4.11l1.06-1.06"/></svg>',
    dark: '<svg ' + S + '><path d="M13.4 10.1A5.5 5.5 0 0 1 5.9 2.6a5.75 5.75 0 1 0 7.5 7.5z"/></svg>',
    paper: '<svg ' + S + '><path d="M4 1.75h5.5L12.25 4.5v9.75H4z"/><path d="M9.25 1.75V4.75h3M6 8h4M6 10.5h4"/></svg>',
    'high-contrast': '<svg ' + S + '><circle cx="8" cy="8" r="6.25"/><path d="M8 1.75v12.5A6.25 6.25 0 0 0 8 1.75z" fill="currentColor"/></svg>'
  };
  var mq = window.matchMedia ? window.matchMedia('(prefers-color-scheme: dark)') : null;

  function stored() {
    try { var t = localStorage.getItem(KEY); return themes.indexOf(t) >= 0 ? t : 'auto'; } catch (e) { return 'auto'; }
  }
  function save(t) { try { localStorage.setItem(KEY, t); } catch (e) {} }

  /* light | dark — which screenshot family matches the current theme */
  function resolved(theme) {
    if (theme === 'dark' || theme === 'high-contrast') return 'dark';
    if (theme === 'light' || theme === 'paper') return 'light';
    return mq && mq.matches ? 'dark' : 'light';
  }

  function setShots(mode, scope) {
    var rootScope = scope || document;
    var imgs = rootScope.querySelectorAll('img.theme-shot');
    for (var i = 0; i < imgs.length; i++) {
      var src = imgs[i].getAttribute('data-' + mode);
      if (src && imgs[i].getAttribute('src') !== src) imgs[i].setAttribute('src', src);
    }
    setVideo(mode, rootScope);
  }

  /* Match video edition (Contrast Light guide vs Dark launch film) to the active theme. */
  function setVideo(edition, scope) {
    var vids = scope.querySelectorAll('video.theme-video');
    for (var v = 0; v < vids.length; v++) {
      var vsrc = vids[v].getAttribute('data-' + edition);
      var vposter = vids[v].getAttribute('data-poster-' + edition);
      if (vposter && vids[v].getAttribute('poster') !== vposter) vids[v].setAttribute('poster', vposter);
      if (vsrc && vids[v].getAttribute('src') !== vsrc) {
        var shouldPlay = (!vids[v].paused && !vids[v].ended) || vids[v].hasAttribute('autoplay');
        vids[v].setAttribute('src', vsrc);
        vids[v].load();
        if (shouldPlay) vids[v].play().catch(function () {});
      }
    }
    var segs = scope.querySelectorAll('[data-shot-mode]');
    for (var j = 0; j < segs.length; j++) {
      segs[j].setAttribute('aria-pressed', segs[j].getAttribute('data-shot-mode') === edition ? 'true' : 'false');
    }
  }

  function paintToggle(theme) {
    var btn = document.getElementById('theme-toggle');
    if (!btn) return;
    btn.innerHTML = icons[theme];
    var label = (zh ? '主题：' : 'Theme: ') + labels[theme];
    btn.title = label;
    btn.setAttribute('aria-label', label);
  }

  function apply(theme) {
    if (theme === 'auto') root.removeAttribute('data-theme');
    else root.setAttribute('data-theme', theme);
    paintToggle(theme);
    setShots(resolved(theme));
  }

  function selectTab(selected) {
    var group = selected.closest('[data-tab-group]');
    group.querySelectorAll('[data-tab]').forEach(function (tab) {
      var active = tab === selected;
      tab.classList.toggle('is-active', active);
      tab.setAttribute('aria-selected', active);
      tab.tabIndex = active ? 0 : -1;
      var panel = document.getElementById(tab.getAttribute('aria-controls'));
      panel.hidden = !active;
      panel.classList.toggle('is-active', active);
    });
  }

  if (stored() !== 'auto') root.setAttribute('data-theme', stored());

  document.addEventListener('DOMContentLoaded', function () {
    apply(stored());
    if (mq) {
      var onChange = function () { if (stored() === 'auto') setShots(resolved('auto')); };
      if (mq.addEventListener) mq.addEventListener('change', onChange); else if (mq.addListener) mq.addListener(onChange);
    }
  });

  document.addEventListener('click', function (e) {
    /* theme cycle */
    if (e.target.closest('#theme-toggle')) {
      var next = themes[(themes.indexOf(stored()) + 1) % themes.length];
      save(next);
      apply(next);
      return;
    }

    /* video edition switch (never tied to the site theme) */
    var seg = e.target.closest('[data-shot-mode]');
    if (seg) {
      setVideo(seg.getAttribute('data-shot-mode'), seg.closest('[data-shot-scope]') || document);
      return;
    }

    /* palette strip */
    var pal = e.target.closest('[data-palette]');
    if (pal) {
      var name = pal.getAttribute('data-palette');
      var strip = pal.closest('[data-palette-scope]') || document;
      var items = strip.querySelectorAll('[data-palette]');
      for (var k = 0; k < items.length; k++) {
        var on = items[k].getAttribute('data-palette') === name;
        items[k].classList.toggle('is-active', on);
        if (items[k].tagName === 'BUTTON') items[k].setAttribute('aria-pressed', on ? 'true' : 'false');
      }
      return;
    }

    /* interactive 2nd phone: screen tabs (Train / Exercises / History) */
    var tab = e.target.closest('[data-demo-screen]');
    if (tab) {
      var box = tab.closest('[data-demo-phone]');
      var img = box && box.querySelector('img[data-demo-target]');
      if (img) {
        var light = tab.getAttribute('data-light');
        var dark = tab.getAttribute('data-dark');
        if (light) img.setAttribute('data-light', light);
        if (dark) img.setAttribute('data-dark', dark);
        img.classList.add('theme-shot');
        var mode = resolved(stored());
        img.setAttribute('src', mode === 'dark' ? dark : light);
        img.alt = tab.getAttribute('data-alt');
        var tabs = box.querySelectorAll('[data-demo-screen]');
        for (var t = 0; t < tabs.length; t++) {
          var active = tabs[t] === tab;
          tabs[t].classList.toggle('is-active', active);
          tabs[t].setAttribute('aria-pressed', active ? 'true' : 'false');
        }
        var dots = document.querySelectorAll('[data-demo-palette]');
        for (var d = 0; d < dots.length; d++) {
          dots[d].classList.remove('is-active');
          dots[d].setAttribute('aria-pressed', 'false');
        }
      }
      return;
    }

    /* interactive 2nd phone: palette dots (Mono / Paper / Contrast / Slate) */
    var dot = e.target.closest('[data-demo-palette]');
    if (dot) {
      var targetImg = document.querySelector('img[data-demo-target]');
      if (targetImg) {
        var shot = dot.getAttribute('data-shot');
        if (shot) {
          targetImg.classList.remove('theme-shot');
          targetImg.setAttribute('src', shot);
          targetImg.alt = dot.getAttribute('data-alt');
        }
        var allDots = document.querySelectorAll('[data-demo-palette]');
        for (var p = 0; p < allDots.length; p++) {
          var onDot = allDots[p] === dot;
          allDots[p].classList.toggle('is-active', onDot);
          allDots[p].setAttribute('aria-pressed', onDot ? 'true' : 'false');
        }
        var allTabs = document.querySelectorAll('[data-demo-screen]');
        for (var q = 0; q < allTabs.length; q++) {
          allTabs[q].classList.remove('is-active');
          allTabs[q].setAttribute('aria-pressed', 'false');
        }
      }
      return;
    }

    /* mobile nav burger */
    var burger = e.target.closest('#nav-burger');
    if (burger) {
      var navLinks = document.getElementById('nav-links');
      if (navLinks) {
        var isOpen = navLinks.classList.toggle('open');
        burger.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
      }
      return;
    }

    /* generic interactive tabs (AI client switcher & prompt studio) */
    var tabBtn = e.target.closest('[data-tab]');
    if (tabBtn) {
      selectTab(tabBtn);
      return;
    }

    /* 1-click copy buttons */
    var copyBtn = e.target.closest('[data-copy]');
    if (copyBtn) {
      var textToCopy = copyBtn.getAttribute('data-copy');
      if (textToCopy === '@prev') {
        var wrap = copyBtn.closest('.snippet, .code');
        var pre = wrap && wrap.querySelector('pre');
        textToCopy = pre ? pre.textContent.trim() : '';
      }
      if (textToCopy) {
        var markCopied = function () {
          var orig = copyBtn.getAttribute('data-orig') || copyBtn.textContent;
          copyBtn.setAttribute('data-orig', orig);
          copyBtn.textContent = zh ? '✓ 已复制' : '✓ Copied';
          copyBtn.classList.add('is-copied');
          setTimeout(function () {
            copyBtn.textContent = orig;
            copyBtn.classList.remove('is-copied');
          }, 1600);
        };
        var fallbackCopy = function () {
          var ta = document.createElement('textarea');
          ta.value = textToCopy;
          ta.setAttribute('readonly', '');
          ta.style.position = 'fixed';
          ta.style.opacity = '0';
          document.body.appendChild(ta);
          ta.select();
          try { document.execCommand('copy'); } catch (err) {}
          document.body.removeChild(ta);
          markCopied();
        };
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(textToCopy).then(markCopied, fallbackCopy);
        } else {
          fallbackCopy();
        }
      }
      return;
    }
  });

  document.addEventListener('keydown', function (e) {
    var tab = e.target.closest('[data-tab]');
    if (tab) {
      var tabs = Array.from(tab.closest('[role="tablist"]').querySelectorAll('[data-tab]'));
      var index = tabs.indexOf(tab);
      var next;
      switch (e.key) {
        case 'ArrowLeft': next = (index - 1 + tabs.length) % tabs.length; break;
        case 'ArrowRight': next = (index + 1) % tabs.length; break;
        case 'Home': next = 0; break;
        case 'End': next = tabs.length - 1; break;
      }
      if (next !== undefined) {
        e.preventDefault();
        selectTab(tabs[next]);
        tabs[next].focus();
        return;
      }
    }
    if (e.key === 'Escape') {
      var navLinks = document.getElementById('nav-links');
      var burger = document.getElementById('nav-burger');
      if (navLinks && navLinks.classList.contains('open')) {
        navLinks.classList.remove('open');
        if (burger) burger.setAttribute('aria-expanded', 'false');
      }
    }
  });

  /* figure keyboard support for palette strip */
  document.addEventListener('keydown', function (e) {
    if ((e.key === 'Enter' || e.key === ' ') && e.target.matches && e.target.matches('figure[data-palette]')) {
      e.preventDefault();
      e.target.click();
    }
  });
})();

(function () {
  var zh = /^zh/i.test(document.documentElement.lang || '');

  function copyWithFallback(text, onSuccess) {
    var fallback = function () {
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.position = 'fixed';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.select();
      try { document.execCommand('copy'); } catch (err) {}
      document.body.removeChild(ta);
      onSuccess();
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(onSuccess, fallback);
    } else {
      fallback();
    }
  }

  function initGuideToc() {
    var toc = document.querySelector('.guide-toc');
    if (!toc) return;
    var links = toc.querySelectorAll('.guide-toc-list a[href^="#"]');
    var targets = [];
    var lockUntil = 0;

    function setActive(id) {
      for (var i = 0; i < links.length; i++) {
        links[i].classList.toggle('is-active', links[i].getAttribute('href').slice(1) === id);
      }
    }

    for (var i = 0; i < links.length; i++) {
      var id = links[i].getAttribute('href').slice(1);
      var sec = document.getElementById(id);
      if (sec) targets.push(sec);
      links[i].addEventListener('click', (function (targetId) {
        return function () {
          lockUntil = Date.now() + 500;
          setActive(targetId);
        };
      })(id));
    }

    if (!targets.length || !('IntersectionObserver' in window)) return;
    var io = new IntersectionObserver(function (entries) {
      if (Date.now() < lockUntil) return;
      for (var e = 0; e < entries.length; e++) {
        if (entries[e].isIntersecting) {
          setActive(entries[e].target.id);
          break;
        }
      }
    }, { rootMargin: '-18% 0px -65% 0px', threshold: 0 });
    for (var t = 0; t < targets.length; t++) io.observe(targets[t]);
  }

  document.addEventListener('DOMContentLoaded', function () {
    initGuideToc();
  });

  document.addEventListener('click', function (e) {
    var anchor = e.target.closest('.guide-anchor');
    if (anchor) {
      var id = anchor.getAttribute('data-anchor');
      if (id) {
        var url = window.location.origin + window.location.pathname + '#' + id;
        if (window.history && window.history.replaceState) window.history.replaceState(null, '', '#' + id);
        copyWithFallback(url, function () {
          anchor.textContent = '✓';
          anchor.classList.add('is-copied');
          setTimeout(function () {
            anchor.textContent = '#';
            anchor.classList.remove('is-copied');
          }, 1200);
        });
      }
      return;
    }

    var planBtn = e.target.closest('[data-guide-plan]');
    if (planBtn) {
      var box = planBtn.closest('[data-plan-switcher]');
      if (!box) return;
      var target = planBtn.getAttribute('data-guide-plan');
      var btns = box.querySelectorAll('[data-guide-plan]');
      for (var b = 0; b < btns.length; b++) {
        var active = btns[b] === planBtn;
        btns[b].classList.toggle('is-active', active);
        btns[b].setAttribute('aria-pressed', active ? 'true' : 'false');
      }
      var panels = box.querySelectorAll('[data-plan-panel]');
      for (var p = 0; p < panels.length; p++) {
        panels[p].hidden = panels[p].getAttribute('data-plan-panel') !== target;
      }
      return;
    }

    var check = e.target.closest('.guide-check');
    if (check) {
      var wb = check.closest('[data-guide-wb]');
      var row = check.closest('.guide-wb-row');
      var nextDone = check.getAttribute('aria-pressed') !== 'true';
      check.setAttribute('aria-pressed', nextDone ? 'true' : 'false');
      if (row) row.classList.toggle('is-done', nextDone);
      if (wb) {
        var setId = check.getAttribute('data-set-id');
        var line = wb.querySelector('[data-md-set="' + setId + '"]');
        if (line) {
          line.classList.toggle('is-pending', !nextDone);
          line.classList.remove('is-flash');
          if (nextDone) {
            void line.offsetWidth;
            line.classList.add('is-flash');
            setTimeout(function () { line.classList.remove('is-flash'); }, 420);
          }
        }
        var done = wb.querySelectorAll('.guide-check[aria-pressed="true"]').length;
        var total = wb.querySelectorAll('.guide-check').length;
        var counter = wb.querySelector('[data-wb-count]');
        if (counter) counter.textContent = done + ' / ' + total;
      }
      return;
    }

    var wbCopy = e.target.closest('.guide-wb-copy');
    if (wbCopy && !wbCopy.hasAttribute('data-copy')) {
      var wbRoot = wbCopy.closest('[data-guide-wb]');
      if (wbRoot) {
        var lines = wbRoot.querySelectorAll('.guide-md-line');
        var out = [];
        for (var l = 0; l < lines.length; l++) {
          if (!lines[l].classList.contains('is-pending')) {
            out.push(lines[l].textContent.replace(/\u00a0/g, ''));
          }
        }
        var wbText = out.join('\n');
        copyWithFallback(wbText, function () {
          var orig = wbCopy.getAttribute('data-orig') || wbCopy.textContent;
          wbCopy.setAttribute('data-orig', orig);
          wbCopy.textContent = zh ? '✓ 已复制' : '✓ Copied';
          wbCopy.classList.add('is-copied');
          setTimeout(function () {
            wbCopy.textContent = orig;
            wbCopy.classList.remove('is-copied');
          }, 1400);
        });
      }
    }
  });

  document.addEventListener('DOMContentLoaded', function () {
    var nodes = document.querySelectorAll('[data-gh-stars]');
    if (!nodes.length) return;
    var repo = nodes[0].getAttribute('data-gh-stars');
    if (!repo) return;

    var formatStars = function (n) {
      if (n >= 1000) {
        return (n / 1000).toFixed(n >= 10000 ? 0 : 1).replace(/\.0$/, '') + 'k';
      }
      return String(n);
    };

    var renderStars = function (count) {
      if (typeof count !== 'number' || count < 10) return;
      var text = formatStars(count);
      for (var i = 0; i < nodes.length; i++) {
        var badge = nodes[i].querySelector('.nav-gh-count');
        if (!badge) continue;
        badge.textContent = text;
        badge.hidden = false;
        nodes[i].classList.add('has-stars');
        nodes[i].setAttribute('aria-label', 'GitHub (' + text + ' stars)');
      }
    };

    var key = 'syntax-gh-stars:' + repo;
    var ttl = 10 * 60 * 1000;
    try {
      var raw = sessionStorage.getItem(key);
      if (raw) {
        var cached = JSON.parse(raw);
        if (cached && typeof cached.count === 'number' && (Date.now() - cached.ts) < ttl) {
          renderStars(cached.count);
          return;
        }
      }
    } catch (err) {}

    if (typeof fetch !== 'function') return;
    fetch('https://api.github.com/repos/' + repo, { headers: { Accept: 'application/vnd.github+json' } })
      .then(function (res) { return res.ok ? res.json() : null; })
      .then(function (data) {
        if (!data || typeof data.stargazers_count !== 'number') return;
        try {
          sessionStorage.setItem(key, JSON.stringify({ count: data.stargazers_count, ts: Date.now() }));
        } catch (err) {}
        renderStars(data.stargazers_count);
      })
      .catch(function () {});
  });
})();
