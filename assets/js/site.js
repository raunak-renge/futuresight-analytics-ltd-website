/* Futuresight Analytics — site interactions (no dependencies).
   Everything here is progressive enhancement: without JavaScript all
   content, links and forms still work. */
(function () {
    'use strict';

    var doc = document.documentElement;
    var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var $ = function (sel, ctx) { return (ctx || document).querySelector(sel); };
    var $$ = function (sel, ctx) { return Array.prototype.slice.call((ctx || document).querySelectorAll(sel)); };

    /* ---------- Header state, progress bar, floating actions ---------- */
    var header = $('.site-header');
    var progress = $('.scroll-progress');
    var floating = $('.floating-cta');
    var toTop = $('.back-to-top');
    var ticking = false;
    function onScroll() {
        var y = window.scrollY;
        var max = document.documentElement.scrollHeight - window.innerHeight;
        if (header) header.classList.toggle('is-scrolled', y > 12);
        if (progress) progress.style.transform = 'scaleX(' + (max > 0 ? Math.min(1, y / max) : 0) + ')';
        var show = y > window.innerHeight * 0.6;
        if (floating) floating.classList.toggle('is-visible', show);
        if (toTop) toTop.classList.toggle('is-visible', show);
        ticking = false;
    }
    window.addEventListener('scroll', function () {
        if (!ticking) { ticking = true; requestAnimationFrame(onScroll); }
    }, { passive: true });
    onScroll();
    if (toTop) toTop.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: reduceMotion ? 'auto' : 'smooth' }); });

    /* ---------- Mobile navigation ---------- */
    var toggle = $('.nav-toggle');
    var nav = $('#site-nav');
    function setNav(open) {
        if (!toggle || !nav) return;
        toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
        nav.classList.toggle('is-open', open);
        document.body.style.overflow = open ? 'hidden' : '';
    }
    if (toggle && nav) {
        toggle.addEventListener('click', function () { setNav(toggle.getAttribute('aria-expanded') !== 'true'); });
        $$('a', nav).forEach(function (a) { a.addEventListener('click', function () { setNav(false); }); });
        document.addEventListener('keydown', function (e) { if (e.key === 'Escape') setNav(false); });
        window.addEventListener('resize', function () { if (window.innerWidth > 980) setNav(false); });
    }

    /* ---------- Reveal on scroll + counters ---------- */
    function countUp(el) {
        var target = parseFloat(el.getAttribute('data-count'));
        if (isNaN(target) || reduceMotion) return;
        var numEl = el.querySelector('.n') || el;
        var start = null, dur = 1400;
        function step(t) {
            if (!start) start = t;
            var p = Math.min(1, (t - start) / dur);
            var eased = 1 - Math.pow(1 - p, 3);
            numEl.textContent = Math.round(target * eased);
            if (p < 1) requestAnimationFrame(step); else numEl.textContent = target;
        }
        numEl.textContent = '0';
        requestAnimationFrame(step);
    }
    if ('IntersectionObserver' in window) {
        var io = new IntersectionObserver(function (entries) {
            entries.forEach(function (en) {
                if (!en.isIntersecting) return;
                en.target.classList.add('is-in');
                $$('[data-count]', en.target).forEach(countUp);
                if (en.target.hasAttribute('data-count')) countUp(en.target);
                io.unobserve(en.target);
            });
        }, { threshold: 0.15, rootMargin: '0px 0px -6% 0px' });
        $$('[data-reveal], .kpi, .stats').forEach(function (el) { io.observe(el); });
    } else {
        $$('[data-reveal], .kpi').forEach(function (el) { el.classList.add('is-in'); });
    }

    /* ---------- Tabs (service explorer, case studies, forms) ---------- */
    function initTabs(root) {
        var tabs = $$('[role="tab"]', root).filter(function (t) { return t.closest('[data-tabs]') === root; });
        if (!tabs.length) return;
        function select(tab, focus, scroll) {
            tabs.forEach(function (t) {
                var on = t === tab;
                t.setAttribute('aria-selected', on ? 'true' : 'false');
                t.tabIndex = on ? 0 : -1;
                var panel = document.getElementById(t.getAttribute('aria-controls'));
                if (!panel) return;
                panel.hidden = !on;
                if (on) {
                    panel.classList.remove('is-entering'); void panel.offsetWidth; panel.classList.add('is-entering');
                    $$('.kpi', panel).forEach(function (k) { k.classList.remove('is-in'); requestAnimationFrame(function () { requestAnimationFrame(function () { k.classList.add('is-in'); }); }); });
                }
            });
            if (focus) tab.focus();
            if (scroll && window.innerWidth <= 980) {
                var panel = document.getElementById(tab.getAttribute('aria-controls'));
                if (panel) panel.scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth', block: 'start' });
            }
        }
        tabs.forEach(function (t, i) {
            t.addEventListener('click', function () { select(t, false, root.hasAttribute('data-tabs-scroll')); });
            t.addEventListener('keydown', function (e) {
                var vertical = root.getAttribute('data-tabs') === 'vertical' && window.innerWidth > 980;
                var next = vertical ? 'ArrowDown' : 'ArrowRight', prev = vertical ? 'ArrowUp' : 'ArrowLeft';
                var j = null;
                if (e.key === next) j = (i + 1) % tabs.length;
                if (e.key === prev) j = (i - 1 + tabs.length) % tabs.length;
                if (e.key === 'Home') j = 0;
                if (e.key === 'End') j = tabs.length - 1;
                if (j !== null) { e.preventDefault(); select(tabs[j], true); }
            });
        });
        root._selectTab = select;
        root._tabs = tabs;
    }
    $$('[data-tabs]').forEach(initTabs);

    // Open the tab that holds a linked anchor (e.g. /consultancy/#service-etl)
    function openFromHash() {
        var id = decodeURIComponent(location.hash.slice(1));
        if (!id) return;
        var target = document.getElementById(id);
        if (!target) return;
        var tab = null;
        if (target.getAttribute('role') === 'tab') tab = target;
        var panel = target.closest('[role="tabpanel"]');
        if (!tab && panel) tab = document.querySelector('[role="tab"][aria-controls="' + panel.id + '"]');
        if (!tab) return;
        var root = tab.closest('[data-tabs]');
        if (root && root._selectTab) {
            root._selectTab(tab, false, false);
            setTimeout(function () { target.scrollIntoView({ behavior: 'auto', block: 'start' }); }, 30);
        }
    }
    window.addEventListener('hashchange', openFromHash);
    openFromHash();
    // In-page links that point at a tab (e.g. "Hire talent" buttons on the contact page)
    $$('a[data-open-tab]').forEach(function (a) {
        a.addEventListener('click', function () {
            var tab = document.getElementById(a.getAttribute('data-open-tab'));
            var root = tab && tab.closest('[data-tabs]');
            if (root && root._selectTab) root._selectTab(tab, false, false);
        });
    });

    /* ---------- Filters (projects, roles) ---------- */
    $$('[data-filter]').forEach(function (bar) {
        var scope = document.getElementById(bar.getAttribute('data-filter'));
        if (!scope) return;
        var buttons = $$('button[data-value]', bar);
        var items = $$('[data-cat]', scope);
        buttons.forEach(function (b) {
            b.addEventListener('click', function () {
                var v = b.getAttribute('data-value');
                buttons.forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
                items.forEach(function (it) {
                    var cats = it.getAttribute('data-cat').split(' ');
                    it.classList.toggle('is-hidden', v !== 'all' && cats.indexOf(v) === -1);
                });
                var live = $('[data-filter-status]', bar.parentNode);
                if (live) live.textContent = items.filter(function (it) { return !it.classList.contains('is-hidden'); }).length + ' shown';
            });
        });
    });

    /* ---------- Architecture layers ---------- */
    $$('.arch').forEach(function (arch) {
        var layers = $$('.arch-layer', arch);
        var out = $('.arch-detail p', arch);
        layers.forEach(function (l) {
            l.addEventListener('click', function () {
                layers.forEach(function (x) { x.setAttribute('aria-pressed', x === l ? 'true' : 'false'); });
                if (out) out.innerHTML = l.getAttribute('data-detail');
            });
        });
    });

    /* ---------- Technology ecosystem orbit ---------- */
    $$('[data-stack]').forEach(function (root) {
        var cats = $$('.cat', root);
        var spokes = $$('.spoke', root);
        var lists = $$('.stack-list', root);
        function show(key) {
            cats.forEach(function (c) {
                var on = c.getAttribute('data-key') === key;
                c.classList.toggle('is-active', on);
                c.setAttribute('aria-pressed', on ? 'true' : 'false');
            });
            spokes.forEach(function (s) { s.classList.toggle('is-active', s.getAttribute('data-key') === key); });
            lists.forEach(function (l) { l.hidden = l.getAttribute('data-key') !== key; });
        }
        cats.forEach(function (c) {
            c.addEventListener('click', function () { show(c.getAttribute('data-key')); });
            c.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); show(c.getAttribute('data-key')); } });
        });
        $$('.stack-cats .filter', root).forEach(function (b) {
            b.addEventListener('click', function () {
                show(b.getAttribute('data-value'));
                $$('.stack-cats .filter', root).forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
            });
        });
        if (cats[0]) show(cats[0].getAttribute('data-key'));
    });

    /* ---------- Consultancy hero: orchestrated pipeline run ---------- */
    $$('.flow--dag svg').forEach(function (svg) {
        var tasks = $$('.task', svg), logs = $$('.log', svg), edges = $$('.edge', svg);
        var status = svg.querySelector('.run-status'), layer = svg.querySelector('.packets');
        if (reduceMotion) { if (status) status.classList.add('is-ok'); return; }
        var NS = 'http://www.w3.org/2000/svg', timers = [], packets = [], visible = true;
        function set(el, state, text) {
            el.classList.remove('is-queued', 'is-running', 'is-done');
            el.classList.add('is-' + state);
            var st = el.querySelector('.status'); if (st && text) st.textContent = text;
        }
        function later(fn, ms) { timers.push(setTimeout(fn, ms)); }
        function fire(id) {
            edges.forEach(function (ed) {
                if (ed.getAttribute('data-from') !== id) return;
                ed.classList.add('is-flowing');
                var c = document.createElementNS(NS, 'circle'); c.setAttribute('r', 2.4); c.setAttribute('class', 'packet');
                layer.appendChild(c);
                packets.push({ el: c, path: ed, len: ed.getTotalLength(), t: 0 });
            });
        }
        var last = null;
        function frame(ts) {
            var dt = last ? Math.min(64, ts - last) : 16; last = ts;
            packets = packets.filter(function (p) {
                p.t += dt / 650;
                if (p.t >= 1) { p.el.remove(); p.path.classList.remove('is-flowing'); return false; }
                var pt = p.path.getPointAtLength(p.t * p.len);
                p.el.setAttribute('cx', pt.x.toFixed(1)); p.el.setAttribute('cy', pt.y.toFixed(1));
                return true;
            });
            requestAnimationFrame(frame);
        }
        requestAnimationFrame(frame);
        function run() {
            timers.forEach(clearTimeout); timers = [];
            if (!visible || document.hidden) { later(run, 1200); return; }
            tasks.forEach(function (t) { set(t, 'queued', 'queued'); });
            logs.forEach(function (l) { l.classList.remove('is-done'); });
            status.textContent = 'Run · in progress'; status.classList.remove('is-ok');
            var start = 300;
            [0, 1, 2, 3].forEach(function (lvl) {
                var group = tasks.filter(function (t) { return t.getAttribute('data-level') === String(lvl); });
                group.forEach(function (t, i) {
                    var begin = start + i * 160, dur = 650 + Math.random() * 350;
                    later(function () { set(t, 'running', 'running…'); }, begin);
                    later(function () {
                        set(t, 'done', 'success · ' + (8 + Math.floor(Math.random() * 50)) + 's');
                        fire(t.getAttribute('data-id'));
                    }, begin + dur);
                });
                start += 160 * (group.length - 1) + 1050 + 650;
            });
            logs.forEach(function (l, i) { later(function () { l.classList.add('is-done'); }, start + i * 320); });
            later(function () { status.textContent = 'Run · succeeded'; status.classList.add('is-ok'); }, start + logs.length * 320);
            later(run, start + logs.length * 320 + 4200);
        }
        if ('IntersectionObserver' in window) {
            new IntersectionObserver(function (en) { visible = en[0].isIntersecting; }).observe(svg);
        }
        run();
    });

    /* ---------- Recruitment hero: role brief vs candidate skills ---------- */
    $$('.flow--radar').forEach(function (box) {
        var svg = box.querySelector('svg'), data;
        try { data = JSON.parse(box.getAttribute('data-radar')); } catch (err) { return; }
        var cand = svg.querySelector('polygon.cand'), dots = $$('.cand-dots circle', svg);
        var nameEl = svg.querySelector('.cand-name'), nEl = svg.querySelector('.match-n'), bar = svg.querySelector('.bar');
        var strong = svg.querySelector('.strong'), gap = svg.querySelector('.gap'), verdict = svg.querySelector('.verdict');
        var n = data.axes.length, cur = data.profiles[0][1].slice(), idx = 0, visible = true;
        function pt(i, v) { var a = -Math.PI / 2 + i * 2 * Math.PI / n; return [data.cx + data.r * v * Math.cos(a), data.cy + data.r * v * Math.sin(a)]; }
        function draw(vals) {
            cand.setAttribute('points', vals.map(function (v, i) { return pt(i, v).map(function (q) { return q.toFixed(1); }).join(','); }).join(' '));
            dots.forEach(function (d, i) { var q = pt(i, vals[i]); d.setAttribute('cx', q[0].toFixed(1)); d.setAttribute('cy', q[1].toFixed(1)); });
        }
        function describe(p) {
            var vals = p[1], best = 0, worst = -1, gapSize = 0;
            vals.forEach(function (v, i) { if (v > vals[best]) best = i; var g = data.role[i] - v; if (g > gapSize) { gapSize = g; worst = i; } });
            nameEl.textContent = p[0];
            strong.textContent = 'top · ' + data.axes[best];
            gap.textContent = worst < 0 ? 'gap · none against brief' : 'gap · ' + data.axes[worst];
            var ok = p[2] >= 85, vt = verdict.querySelector('text'), vr = verdict.querySelector('rect');
            verdict.classList.toggle('is-review', !ok);
            vt.textContent = ok ? 'SHORTLIST' : 'REVIEW GAPS';
            vr.setAttribute('width', ok ? 88 : 104);
            vt.setAttribute('x', ok ? 44 : 52);
        }
        function animateTo(p) {
            var from = cur.slice(), to = p[1], fromN = parseFloat(nEl.textContent) || 0, t0 = null, said = false;
            function step(ts) {
                if (!t0) t0 = ts;
                var k = Math.min(1, (ts - t0) / 380), ease = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
                if (!said && k >= 0.5) { said = true; describe(p); }
                cur = from.map(function (v, i) { return v + (to[i] - v) * ease; });
                draw(cur);
                var m = Math.round(fromN + (p[2] - fromN) * ease);
                nEl.textContent = m; bar.setAttribute('width', (142 * m / 100).toFixed(1));
                if (k < 1) requestAnimationFrame(step);
            }
            requestAnimationFrame(step);
        }
        describe(data.profiles[0]);
        if (reduceMotion) return;
        if ('IntersectionObserver' in window) new IntersectionObserver(function (en) { visible = en[0].isIntersecting; }).observe(svg);
        setInterval(function () {
            if (!visible || document.hidden) return;
            idx = (idx + 1) % data.profiles.length;
            animateTo(data.profiles[idx]);
        }, 1400);
    });

    /* ---------- Hero data-flow animation ---------- */
    $$('.flow svg').forEach(function (svg) {
        var edgesIn = $$('.edge[data-to="core"]', svg);
        var edgesOut = $$('.edge[data-from="core"]', svg);
        var nodes = $$('.node', svg);
        nodes.forEach(function (n) {
            var id = n.getAttribute('data-id');
            function hot(on) {
                n.classList.toggle('is-hot', on);
                $$('.edge', svg).forEach(function (e) {
                    if (e.getAttribute('data-from') === id || e.getAttribute('data-to') === id || id === 'core') e.classList.toggle('is-hot', on);
                });
            }
            n.addEventListener('mouseenter', function () { hot(true); });
            n.addEventListener('mouseleave', function () { hot(false); });
        });
        if (reduceMotion || !edgesIn.length || !edgesOut.length) return;
        var NS = 'http://www.w3.org/2000/svg';
        var layer = svg.querySelector('.packets');
        var packets = [];
        function spawn(offset) {
            var c = document.createElementNS(NS, 'circle');
            c.setAttribute('r', Math.random() < 0.3 ? 2.6 : 2);
            c.setAttribute('class', 'packet' + (Math.random() < 0.35 ? ' b' : ''));
            layer.appendChild(c);
            var p = { el: c, t: offset || 0 };
            route(p);
            packets.push(p);
        }
        function route(p) {
            p.a = edgesIn[Math.floor(Math.random() * edgesIn.length)];
            p.b = edgesOut[Math.floor(Math.random() * edgesOut.length)];
            p.la = p.a.getTotalLength(); p.lb = p.b.getTotalLength();
            p.speed = 0.00016 + Math.random() * 0.0001;
        }
        for (var i = 0; i < 14; i++) spawn(Math.random());
        var running = true, last = null;
        function frame(ts) {
            if (!running) { last = null; return; }
            var dt = last ? Math.min(64, ts - last) : 16; last = ts;
            packets.forEach(function (p) {
                p.t += p.speed * dt;
                if (p.t >= 1) { p.t = 0; route(p); }
                var pt, total = p.la + p.lb + 40, d = p.t * total;
                if (d < p.la) pt = p.a.getPointAtLength(d);
                else if (d < p.la + 40) { pt = p.a.getPointAtLength(p.la); p.el.style.opacity = 0; }
                else pt = p.b.getPointAtLength(d - p.la - 40);
                if (d < p.la || d >= p.la + 40) p.el.style.opacity = Math.min(1, Math.min(d, total - d) / 30);
                p.el.setAttribute('cx', pt.x.toFixed(1));
                p.el.setAttribute('cy', pt.y.toFixed(1));
            });
            requestAnimationFrame(frame);
        }
        if ('IntersectionObserver' in window) {
            new IntersectionObserver(function (en) {
                var vis = en[0].isIntersecting;
                if (vis && !running) { running = true; requestAnimationFrame(frame); }
                if (!vis) running = false;
            }).observe(svg);
        }
        document.addEventListener('visibilitychange', function () {
            if (document.hidden) running = false;
            else if (!running) { running = true; requestAnimationFrame(frame); }
        });
        requestAnimationFrame(frame);
    });

    /* ---------- Sub-navigation scroll-spy ---------- */
    var subLinks = $$('.subnav ul a[href^="#"]').filter(function (a) { return document.getElementById(a.getAttribute('href').slice(1)); });
    if (subLinks.length) {
        var sections = subLinks.map(function (a) { return document.getElementById(a.getAttribute('href').slice(1)); });
        var spyTick = false;
        var spy = function () {
            var line = window.innerHeight * 0.3, current = null;
            sections.forEach(function (s) { if (s.getBoundingClientRect().top <= line) current = s.id; });
            if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 4) current = sections[sections.length - 1].id;
            subLinks.forEach(function (a) {
                var on = a.getAttribute('href').slice(1) === current;
                a.classList.toggle('is-active', on);
                if (on) {
                    a.setAttribute('aria-current', 'location');
                    var bar = a.closest('.container');
                    if (bar && bar.scrollWidth > bar.clientWidth) bar.scrollTo({ left: a.offsetLeft - 80, behavior: 'smooth' });
                } else a.removeAttribute('aria-current');
            });
            spyTick = false;
        };
        window.addEventListener('scroll', function () { if (!spyTick) { spyTick = true; requestAnimationFrame(spy); } }, { passive: true });
        spy();
    }

    /* ---------- Forms (Formspree, native POST) ---------- */
    var emailRe = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
    function validateField(field) {
        var input = field.querySelector('input, select, textarea');
        if (!input) return true;
        var v = (input.value || '').trim();
        var ok = true;
        if (input.required && !v) ok = false;
        else if (input.type === 'email' && v && !emailRe.test(v)) ok = false;
        else if (input.type === 'url' && v && !/^https?:\/\/\S+\.\S+/.test(v)) ok = false;
        else if (input.minLength > 0 && v && v.length < input.minLength) ok = false;
        field.classList.toggle('is-invalid', !ok);
        input.setAttribute('aria-invalid', ok ? 'false' : 'true');
        return ok;
    }
    $$('form.js-form').forEach(function (form) {
        var fields = $$('.field', form);
        var err = $('.form-msg--err', form);
        fields.forEach(function (f) {
            var input = f.querySelector('input, select, textarea');
            if (!input) return;
            input.addEventListener('blur', function () { if (input.value) validateField(f); });
            input.addEventListener('input', function () { if (f.classList.contains('is-invalid')) validateField(f); });
        });
        form.addEventListener('submit', function (e) {
            var bad = fields.filter(function (f) { return !validateField(f); });
            if (bad.length) {
                e.preventDefault();
                if (err) err.classList.add('is-visible');
                var first = bad[0].querySelector('input, select, textarea');
                if (first) first.focus();
                return;
            }
            if (err) err.classList.remove('is-visible');
            var btn = form.querySelector('[type="submit"]');
            if (btn) { btn.disabled = true; btn.dataset.label = btn.textContent; btn.textContent = 'Sending…'; }
        });
    });
    // Formspree redirects back with ?sent=<form id>
    var sent = new URLSearchParams(location.search).get('sent');
    if (sent) {
        var f = document.getElementById(sent);
        var ok = f && $('.form-msg--ok', f);
        if (ok) {
            ok.classList.add('is-visible');
            var tabPanel = f.closest('[role="tabpanel"]');
            if (tabPanel) {
                var t = document.querySelector('[aria-controls="' + tabPanel.id + '"]');
                var r = t && t.closest('[data-tabs]');
                if (r && r._selectTab) r._selectTab(t, false, false);
            }
            setTimeout(function () { ok.scrollIntoView({ behavior: 'auto', block: 'center' }); }, 60);
        }
        history.replaceState(null, '', location.pathname + location.hash);
    }
    // Restore buttons when the page is shown from the back/forward cache
    window.addEventListener('pageshow', function () {
        $$('form.js-form [type="submit"]').forEach(function (b) { if (b.dataset.label) { b.disabled = false; b.textContent = b.dataset.label; } });
    });

    /* ---------- Calendly: load the widget only when it is near ---------- */
    var cal = $('.calendly-inline-widget');
    if (cal) {
        var loadCal = function () {
            if (window.__calLoaded) return; window.__calLoaded = true;
            var s = document.createElement('script');
            s.src = 'https://assets.calendly.com/assets/external/widget.js'; s.async = true;
            document.body.appendChild(s);
        };
        if ('IntersectionObserver' in window) {
            var cio = new IntersectionObserver(function (en) { if (en[0].isIntersecting) { loadCal(); cio.disconnect(); } }, { rootMargin: '600px' });
            cio.observe(cal);
        } else loadCal();
        if (location.hash === '#schedule-call') loadCal();
    }

    /* ---------- WhatsApp nudge: short page-specific messages beside the WhatsApp button ---------- */
    var waBtn = $('.floating-btn.whatsapp');
    var NUDGE_KEY = 'fs-wa-nudge-closed';
    var nudgeClosed = false;
    try { nudgeClosed = sessionStorage.getItem(NUDGE_KEY) === '1'; } catch (e) {}
    if (floating && waBtn && !nudgeClosed) {
        var path = location.pathname;
        var NUDGES = /^\/recruitment/.test(path) ? [
            ['Hi there 👋 Hiring data or AI talent?', 'Hi Futuresight, I am hiring for a data / AI role.'],
            ['Need a data engineer, BI developer or data scientist? Tell us the role.', 'Hi Futuresight, I would like to discuss a role I am hiring for.'],
            ['Need a contractor to start soon? Message us here.', 'Hi Futuresight, I am looking for a data contractor.'],
            ['Looking for your next data or AI role? Say hello.', 'Hi Futuresight, I am looking for a data / AI role.'],
            ['Want a second opinion on your CV? Send it over.', 'Hi Futuresight, could you review my CV?']
        ] : /^\/(consultancy|services|solutions|industries|locations)/.test(path) ? [
            ['Hi there 👋 Have a data or AI project in mind?', 'Hi Futuresight, I have a data / AI project to discuss.'],
            ['Want dashboards your team actually trusts?', 'Hi Futuresight, I would like help with our reporting and dashboards.'],
            ['Moving to Fabric, Databricks or Snowflake? Let’s talk it through.', 'Hi Futuresight, I would like to discuss a data platform project.'],
            ['Want AI to take repetitive work off your team?', 'Hi Futuresight, I would like to explore an AI use case.'],
            ['Pipelines breaking or running slow? Tell us what is going on.', 'Hi Futuresight, I need help with our data pipelines.']
        ] : [
            ['Hi there 👋 How can we help with your data today?', 'Hi Futuresight, I would like to know more about your services.'],
            ['Need a data or AI project delivered? Let’s talk.', 'Hi Futuresight, I have a data / AI project to discuss.'],
            ['Hiring data talent? We can send you a shortlist.', 'Hi Futuresight, I am hiring for a data / AI role.'],
            ['Looking for a data or AI role? Say hello.', 'Hi Futuresight, I am looking for a data / AI role.'],
            ['Questions about what we do? Ask us on WhatsApp.', 'Hi Futuresight, I have a question.']
        ];
        var base = waBtn.getAttribute('href');
        var nudge = document.createElement('div');
        nudge.className = 'wa-nudge';
        nudge.setAttribute('aria-live', 'polite');
        nudge.innerHTML = '<a class="wa-nudge-link" target="_blank" rel="noopener noreferrer">' +
            '<span class="wa-nudge-who"><i aria-hidden="true"></i>Futuresight Analytics</span>' +
            '<span class="wa-nudge-msg"></span><span class="wa-nudge-typing" aria-hidden="true"><b></b><b></b><b></b></span></a>' +
            '<button class="wa-nudge-close" type="button" aria-label="Dismiss message">' +
            '<svg viewBox="0 0 24 24" width="12" height="12" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button>';
        floating.insertBefore(nudge, floating.firstChild);
        var link = $('.wa-nudge-link', nudge), msg = $('.wa-nudge-msg', nudge);
        var idx = 0, timer = null, started = false, hovering = false, closed = false;
        function setMsg(i) {
            msg.textContent = NUDGES[i][0];
            link.href = base + (base.indexOf('?') < 0 ? '?' : '&') + 'text=' + encodeURIComponent(NUDGES[i][1]);
        }
        function next() {
            if (closed) return;
            if (hovering || !floating.classList.contains('is-visible')) { timer = setTimeout(next, 1500); return; }
            idx = (idx + 1) % NUDGES.length;
            if (reduceMotion) { setMsg(idx); timer = setTimeout(next, 7000); return; }
            nudge.classList.add('is-typing');
            setTimeout(function () { setMsg(idx); nudge.classList.remove('is-typing'); }, 900);
            timer = setTimeout(next, 7000);
        }
        function open() {
            if (started || closed) return;
            started = true;
            setMsg(0);
            nudge.classList.add('is-open');
            waBtn.classList.add('has-unread');
            timer = setTimeout(next, 7000);
        }
        function close() {
            closed = true;
            clearTimeout(timer);
            nudge.classList.remove('is-open');
            waBtn.classList.remove('has-unread');
            try { sessionStorage.setItem(NUDGE_KEY, '1'); } catch (e) {}
            setTimeout(function () { nudge.remove(); }, 400);
        }
        $('.wa-nudge-close', nudge).addEventListener('click', close);
        link.addEventListener('click', close);
        waBtn.addEventListener('click', close);
        nudge.addEventListener('mouseenter', function () { hovering = true; });
        nudge.addEventListener('mouseleave', function () { hovering = false; });
        /* Open a few seconds after the contact buttons first appear. */
        var watch = setInterval(function () {
            if (floating.classList.contains('is-visible')) { clearInterval(watch); setTimeout(open, 2500); }
        }, 500);
    }
})();
