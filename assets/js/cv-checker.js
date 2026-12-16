/* CV checker: reads a CV inside the visitor's browser and gives an indicative
   ATS-readiness score. Nothing is uploaded; the file never leaves the device.
   PDF via pdf.js, Word (.docx) via mammoth.js, both self-hosted in /assets/vendor/. */
(function () {
    'use strict';
    var root = document.querySelector('[data-cv-checker]');
    if (!root) return;

    var MAX_BYTES = 5 * 1024 * 1024;
    var VENDOR = '/assets/vendor/';

    /* ---------- skills vocabulary: label -> pattern ---------- */
    var V = {
        'SQL': /\bsql\b|t-sql|pl\/sql/i, 'Python': /\bpython\b/i, 'Spark': /\b(py)?spark\b/i, 'Airflow': /\bairflow\b/i,
        'dbt': /\bdbt\b/i, 'Kafka': /\bkafka\b/i, 'Snowflake': /\bsnowflake\b/i, 'Databricks': /\bdatabricks\b/i,
        'AWS': /\baws\b|amazon web services/i, 'Azure': /\bazure\b/i, 'GCP': /\bgcp\b|google cloud|bigquery/i,
        'ETL / ELT': /\betl\b|\belt\b|data pipelines?/i, 'Data modelling': /data model(l)?ing|dimensional model|star schema|data vault|kimball/i,
        'Terraform': /\bterraform\b/i, 'Docker': /\bdocker\b|containers?/i, 'Kubernetes': /\bkubernetes\b|\bk8s\b/i,
        'CI/CD': /ci\s*\/\s*cd|github actions|azure devops|jenkins|gitlab ci/i, 'Git': /\bgit(hub|lab)?\b/i,
        'Iceberg / Delta': /\biceberg\b|delta lake/i, 'Data quality': /data quality|great expectations|data testing|data tests/i,
        'Looker / LookML': /\blooker\b|lookml/i, 'Power BI': /power\s?bi/i, 'DAX': /\bdax\b/i, 'Tableau': /\btableau\b/i,
        'Microsoft Fabric': /microsoft fabric|\bfabric\b/i, 'SSIS / SSRS': /\bssis\b|\bssrs\b|\bssas\b/i, 'Excel': /\bexcel\b/i,
        'KPIs & dashboards': /\bkpis?\b|dashboards?/i, 'Semantic layer': /semantic (layer|model)|metrics layer/i,
        'Stakeholder management': /stakeholders?/i, 'Documentation': /documentation|documented/i, 'Testing': /\btest(s|ing)?\b|unit tests?/i,
        'pandas': /\bpandas\b/i, 'scikit-learn': /scikit|sklearn/i, 'Statistics': /statistic(s|al)/i,
        'Machine learning': /machine learning|\bml\b/i, 'A/B testing': /a\s*\/\s*b test|experiment(s|ation)/i,
        'Forecasting': /forecast(s|ing)?|time series/i, 'Regression / classification': /regression|classification|clustering/i,
        'PyTorch': /\bpytorch\b/i, 'TensorFlow': /tensorflow|keras/i, 'Data visualisation': /visuali[sz]ation|matplotlib|seaborn|plotly/i,
        'MLOps': /\bmlops\b|model deployment|model monitoring/i, 'MLflow': /\bmlflow\b/i, 'LLMs': /\bllms?\b|large language model|gpt|claude|gemini/i,
        'RAG': /\brag\b|retrieval[- ]augmented/i, 'Vector databases': /vector (database|db|store|search)|pinecone|pgvector|weaviate|qdrant/i,
        'LangChain / agents': /langchain|llamaindex|agents?\b|agentic/i, 'APIs': /\bapis?\b|fastapi|rest\b/i,
        'Hugging Face': /hugging\s?face|transformers/i, 'Fine-tuning': /fine[- ]tun(e|ing)|lora\b/i, 'Monitoring': /monitoring|observability/i,
        'Informatica': /informatica|iics/i, 'Teradata': /teradata/i, 'SQL Server': /sql server|mssql/i, 'Oracle': /\boracle\b/i,
        'Linux': /\blinux\b|bash|shell script/i, 'Scala': /\bscala\b/i, 'Java': /\bjava\b/i, 'R': /\bR\b(?![&\/-])|\brstudio\b/,
        'Agile': /\bagile\b|scrum|kanban/i, 'Data governance': /data governance|data catalog|lineage|gdpr/i
    };

    var ROLES = {
        'data-engineer': { name: 'Data Engineer', core: ['SQL', 'Python', 'ETL / ELT', 'Data modelling', 'Spark', 'Airflow'],
            more: ['dbt', 'Kafka', 'Snowflake', 'Databricks', 'AWS', 'Azure', 'GCP', 'Terraform', 'Docker', 'CI/CD', 'Git', 'Iceberg / Delta', 'Data quality'] },
        'analytics-engineer': { name: 'Analytics Engineer', core: ['SQL', 'dbt', 'Data modelling', 'Testing', 'Git'],
            more: ['Snowflake', 'GCP', 'Databricks', 'Python', 'Airflow', 'Looker / LookML', 'Power BI', 'Tableau', 'Semantic layer', 'Documentation', 'Data quality', 'Stakeholder management', 'CI/CD'] },
        'bi-developer': { name: 'BI Developer', core: ['Power BI', 'SQL', 'Data modelling', 'KPIs & dashboards'],
            more: ['DAX', 'Tableau', 'Microsoft Fabric', 'SSIS / SSRS', 'Excel', 'Semantic layer', 'Stakeholder management', 'Azure', 'Snowflake', 'Python', 'Data quality', 'Documentation'] },
        'data-scientist': { name: 'Data Scientist', core: ['Python', 'SQL', 'Machine learning', 'Statistics'],
            more: ['pandas', 'scikit-learn', 'A/B testing', 'Forecasting', 'Regression / classification', 'PyTorch', 'TensorFlow', 'Data visualisation', 'R', 'Spark', 'Databricks', 'Stakeholder management', 'Git'] },
        'ml-engineer': { name: 'ML / AI Engineer', core: ['Python', 'Machine learning', 'MLOps', 'APIs'],
            more: ['PyTorch', 'TensorFlow', 'MLflow', 'Docker', 'Kubernetes', 'AWS', 'Azure', 'GCP', 'LLMs', 'RAG', 'Vector databases', 'LangChain / agents', 'Hugging Face', 'Fine-tuning', 'CI/CD', 'Monitoring'] }
    };

    var VERBS = /\b(built|designed|developed|delivered|led|launched|migrated|automated|reduced|increased|improved|implemented|created|optimi[sz]ed|architected|owned|managed|deployed|scaled|streamlined|introduced|established|mentored|drove|cut|saved|modernised|modernized|engineered|analysed|analyzed|trained|shipped)\b/gi;

    /* ---------- elements ---------- */
    var $ = function (s) { return root.querySelector(s); };
    var fileInput = $('#cv-file'), drop = $('.cv-drop'), roleSel = $('#cv-role'), jd = $('#cv-jd');
    var statusEl = $('.cv-status'), out = $('.cv-results'), fileName = $('.cv-file-name');
    var lastText = null, lastMeta = null;

    function status(msg, isError) {
        statusEl.textContent = msg || '';
        statusEl.classList.toggle('is-error', !!isError);
    }

    /* ---------- reading files ---------- */
    var pdfjsPromise = null, mammothPromise = null;
    function loadPdfjs() {
        if (!pdfjsPromise) {
            pdfjsPromise = import(VENDOR + 'pdfjs/pdf.min.mjs').then(function (lib) {
                lib.GlobalWorkerOptions.workerSrc = VENDOR + 'pdfjs/pdf.worker.min.mjs';
                return lib;
            });
        }
        return pdfjsPromise;
    }
    function loadMammoth() {
        if (!mammothPromise) {
            mammothPromise = new Promise(function (resolve, reject) {
                if (window.mammoth) return resolve(window.mammoth);
                var s = document.createElement('script');
                s.src = VENDOR + 'mammoth/mammoth.browser.min.js';
                s.onload = function () { resolve(window.mammoth); };
                s.onerror = reject;
                document.head.appendChild(s);
            });
        }
        return mammothPromise;
    }

    function readPdf(buf) {
        return loadPdfjs().then(function (lib) {
            return lib.getDocument({ data: buf, isEvalSupported: false }).promise;
        }).then(function (doc) {
            var pages = [];
            for (var i = 1; i <= doc.numPages; i++) pages.push(i);
            return Promise.all(pages.map(function (n) {
                return doc.getPage(n).then(function (p) { return p.getTextContent(); }).then(function (tc) {
                    var line = '', lines = [];
                    tc.items.forEach(function (it) {
                        line += it.str;
                        if (it.hasEOL) { lines.push(line); line = ''; } else if (it.str && !/\s$/.test(it.str)) { line += ' '; }
                    });
                    if (line) lines.push(line);
                    return lines.join('\n');
                });
            })).then(function (texts) { return { text: texts.join('\n'), pages: doc.numPages, type: 'PDF' }; });
        });
    }
    function readDocx(buf) {
        return loadMammoth().then(function (m) { return m.extractRawText({ arrayBuffer: buf }); })
            .then(function (r) { return { text: r.value, pages: null, type: 'Word' }; });
    }

    function handleFile(file) {
        if (!file) return;
        out.hidden = true;
        var name = file.name || 'CV', ext = (name.split('.').pop() || '').toLowerCase();
        fileName.textContent = name;
        if (file.size > MAX_BYTES) return status('That file is over 5 MB. Please use a smaller PDF or Word file.', true);
        if (ext === 'doc') return status('Older .doc files cannot be read here. Save your CV as PDF or .docx and try again.', true);
        if (['pdf', 'docx', 'txt'].indexOf(ext) < 0) return status('Please choose a PDF, Word (.docx) or plain-text file.', true);
        status('Reading your CV on this device…');
        var reader = ext === 'txt' ? file.text().then(function (t) { return { text: t, pages: null, type: 'Text' }; })
            : file.arrayBuffer().then(function (buf) { return ext === 'pdf' ? readPdf(buf) : readDocx(buf); });
        reader.then(function (res) {
            lastText = res.text || ''; lastMeta = res;
            status('');
            render(analyse(lastText, res), true);
        }).catch(function () {
            status('Sorry, we could not read that file. If it is password-protected or damaged, export a fresh PDF or .docx and try again.', true);
        });
    }

    /* ---------- scoring ---------- */
    function count(re, text) { var m = text.match(re); return m ? m.length : 0; }

    function targetSkills() {
        var ad = (jd && jd.value || '').trim();
        if (ad.length > 80) {
            var fromAd = Object.keys(V).filter(function (k) { return V[k].test(ad); });
            if (fromAd.length >= 5) return { list: fromAd, core: [], source: 'the job ad you pasted' };
        }
        var r = ROLES[roleSel.value] || ROLES['data-engineer'];
        return { list: r.core.concat(r.more), core: r.core, source: 'a typical ' + r.name + ' role' };
    }

    function analyse(text, meta) {
        var t = text.replace(/ /g, ' ');
        var words = (t.match(/[A-Za-z][A-Za-z'’+#.-]*/g) || []).length;
        var lines = t.split(/\n+/).map(function (l) { return l.trim(); }).filter(Boolean);
        var tips = [], cats = [];

        /* 1. Can an ATS read it? (20) */
        var read = 20;
        if (words < 30) {
            /* Nothing readable: the other checks would only repeat this, so stop here. */
            return { score: 0, cats: [['ATS readability', 0, 20], ['Contact details', 0, 10], ['Standard sections', 0, 20], ['Skills match', 0, 25], ['Measurable impact', 0, 15], ['Length & structure', 0, 10]],
                tips: ['We could not find readable text. Your CV is probably a scanned image or designed in a graphics tool, which most ATS cannot read. Export it as a text-based PDF or .docx from Word or Google Docs, then check again.'],
                found: [], missing: [], source: targetSkills().source, words: words, meta: meta };
        } else {
            var odd = count(/[^\x00-\x7FÀ-ɏ–—‘’“”•€£·•–—€£]/g, t) / Math.max(1, t.length);
            if (odd > 0.02) { read -= 6; tips.push([2, 'Some characters did not come through cleanly (icons, special fonts or symbols). Use standard fonts and plain bullet points.']); }
            var shortLines = lines.filter(function (l) { return l.length < 18; }).length / Math.max(1, lines.length);
            if (shortLines > 0.55) { read -= 5; tips.push([2, 'The text reads as many short fragments, which often means columns, tables or text boxes. A single-column layout parses more reliably.']); }
        }
        cats.push(['ATS readability', read, 20]);

        /* 2. Contact details (10) */
        var contact = 0;
        var hasEmail = /[\w.+-]+@[\w-]+\.[\w.]+/.test(t), hasPhone = (t.match(/\+?\d[\d\s().-]{7,}\d/g) || []).some(function (c) { return c.replace(/\D/g, '').length >= 9 && !/^(19|20)\d\d\s*[-–]\s*(19|20)\d\d$/.test(c.trim()); });
        var hasLink = /linkedin\.com|github\.com|gitlab\.com|portfolio|kaggle\.com/i.test(t);
        contact += hasEmail ? 4 : 0; contact += hasPhone ? 3 : 0; contact += hasLink ? 3 : 0;
        if (!hasEmail) tips.push([3, 'Add an email address in the main text, not only in a header or footer.']);
        if (!hasPhone) tips.push([2, 'Add a phone number with your country code.']);
        if (!hasLink) tips.push([1, 'Add your LinkedIn URL, and GitHub or a portfolio if you have public work.']);
        cats.push(['Contact details', contact, 10]);

        /* 3. Standard sections (20) */
        var S = [
            ['Experience', /\b(work |professional |employment )?(experience|employment history|work history|career history)\b/i, 6],
            ['Skills', /\b(technical |key |core )?skills\b|technologies|tech stack|competencies/i, 5],
            ['Education', /\beducation\b|qualifications|academic|degree|university|college/i, 4],
            ['Summary', /\b(summary|profile|about me|objective|personal statement)\b/i, 3],
            ['Projects or certifications', /\bprojects?\b|certifications?|certificates?|certified/i, 2]
        ];
        var sec = 0, missing = [];
        S.forEach(function (s) { if (s[1].test(t)) sec += s[2]; else missing.push(s[0]); });
        if (missing.length) tips.push([missing.indexOf('Experience') > -1 || missing.indexOf('Skills') > -1 ? 3 : 1,
            'Use clear standard headings an ATS recognises. Missing or unclear: ' + missing.join(', ') + '.']);
        cats.push(['Standard sections', sec, 20]);

        /* 4. Skills match (25) */
        var tgt = targetSkills();
        var found = tgt.list.filter(function (k) { return V[k].test(t); });
        var miss = tgt.list.filter(function (k) { return found.indexOf(k) < 0; });
        var coreMiss = tgt.core.filter(function (k) { return miss.indexOf(k) > -1; });
        var ratio = found.length / Math.max(1, tgt.list.length);
        var kw = Math.round(Math.min(1, ratio / 0.7) * 25) - coreMiss.length * 2;
        kw = Math.max(0, Math.min(25, kw));
        if (coreMiss.length) tips.push([3, 'Core skills for this role that we could not find: ' + coreMiss.join(', ') + '. If you have them, name them explicitly.']);
        else if (ratio < 0.5) tips.push([2, 'Your CV mentions fewer of the usual skills for this role than most strong CVs. Add the tools you have genuinely used, with context.']);
        cats.push(['Skills match', kw, 25]);

        /* 5. Impact (15) */
        var nums = count(/(\d+(\.\d+)?\s?(%|percent|x\b|k\b|m\b|million|hours?|days?|users|customers|records|rows|tb|gb|pipelines|reports|dashboards|models))|([€$£]\s?\d)/gi, t);
        var verbs = count(VERBS, t);
        var impact = Math.round(Math.min(1, nums / 6) * 8 + Math.min(1, verbs / 10) * 7);
        if (nums < 4) tips.push([2, 'Quantify results: how much faster, cheaper or bigger, e.g. "cut report run time from 4 hours to 20 minutes".']);
        if (verbs < 6) tips.push([1, 'Start bullet points with strong action verbs such as built, migrated, automated or reduced.']);
        cats.push(['Measurable impact', impact, 15]);

        /* 6. Length and structure (10) */
        var len = 0;
        if (words >= 350 && words <= 1100) len += 6; else if (words >= 250 && words <= 1500) len += 3;
        if (meta.pages == null || meta.pages <= 3) len += 2;
        var years = count(/\b(19[89]\d|20[0-3]\d)\b/g, t);
        if (years >= 2) len += 2; else tips.push([2, 'Add dates (month and year) to each role and qualification. Many ATS use them to calculate experience.']);
        if (words > 1100) tips.push([1, 'Your CV is long (about ' + words + ' words). Two pages is usually enough; trim older or less relevant detail.']);
        if (words < 350) tips.push([2, 'Your CV is short (about ' + words + ' words). Add detail on what you built and the results.']);
        if (meta.pages > 3) tips.push([1, 'Your PDF has ' + meta.pages + ' pages. Aim for two, or three at most for long careers.']);
        cats.push(['Length & structure', len, 10]);

        var firstPerson = count(/\b(I|my|me)\b/g, t);
        if (firstPerson > 12) tips.push([1, 'Cut most uses of "I" and "my". Short, factual bullet points read better.']);

        var score = cats.reduce(function (a, c) { return a + c[1]; }, 0);
        if (words < 250) score = Math.min(score, 74); /* a very short CV cannot rate as Strong */
        tips.sort(function (a, b) { return b[0] - a[0]; });
        return { score: score, cats: cats, tips: tips.slice(0, 7).map(function (x) { return x[1]; }), found: found, missing: miss, source: tgt.source, words: words, meta: meta };
    }

    /* ---------- results ---------- */
    function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }

    function render(r, scroll) {
        var band = r.score >= 80 ? ['Strong', 'is-strong'] : r.score >= 65 ? ['Good', 'is-good'] : r.score >= 50 ? ['Needs work', 'is-fair'] : ['Low', 'is-low'];
        out.hidden = false;
        var ring = out.querySelector('.cv-ring');
        ring.className = 'cv-ring ' + band[1];
        var arc = ring.querySelector('.cv-arc'), C = 2 * Math.PI * 52;
        arc.style.strokeDasharray = C.toFixed(1);
        arc.style.strokeDashoffset = C.toFixed(1);
        var n = out.querySelector('.cv-score-n'), start = null;
        function step(ts) {
            if (!start) start = ts;
            var k = Math.min(1, (ts - start) / 900), v = Math.round(r.score * (1 - Math.pow(1 - k, 3)));
            n.textContent = v;
            arc.style.strokeDashoffset = (C * (1 - v / 100)).toFixed(1);
            if (k < 1) requestAnimationFrame(step);
        }
        requestAnimationFrame(step);
        out.querySelector('.cv-band').textContent = band[0];
        out.querySelector('.cv-meta').textContent = (r.meta.type || '') + ' · about ' + r.words + ' words' + (r.meta.pages ? ' · ' + r.meta.pages + (r.meta.pages === 1 ? ' page' : ' pages') : '') + ' · skills compared with ' + r.source;

        var bars = out.querySelector('.cv-bars'); bars.textContent = '';
        r.cats.forEach(function (c) {
            var row = el('div', 'cv-bar');
            var head = el('div', 'cv-bar-head');
            head.appendChild(el('span', null, c[0]));
            head.appendChild(el('b', null, c[1] + ' / ' + c[2]));
            var track = el('div', 'cv-bar-track'), fill = el('i');
            fill.style.width = Math.round(100 * c[1] / c[2]) + '%';
            track.appendChild(fill); row.appendChild(head); row.appendChild(track); bars.appendChild(row);
        });

        var tips = out.querySelector('.cv-tips'); tips.textContent = '';
        if (!r.tips.length) tips.appendChild(el('li', null, 'No major issues found. Tailor your skills and summary to each role you apply for.'));
        r.tips.forEach(function (tx) { tips.appendChild(el('li', null, tx)); });

        var f = out.querySelector('.cv-kw-found'), m = out.querySelector('.cv-kw-missing');
        f.textContent = ''; m.textContent = '';
        r.found.forEach(function (k) { f.appendChild(el('li', null, k)); });
        r.missing.forEach(function (k) { m.appendChild(el('li', null, k)); });
        if (!r.found.length) f.appendChild(el('li', 'is-empty', 'None found'));
        if (!r.missing.length) m.appendChild(el('li', 'is-empty', 'None. Good coverage'));

        if (scroll) out.scrollIntoView({ behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' });
        if (scroll) out.focus({ preventScroll: true });
    }

    /* ---------- wiring ---------- */
    fileInput.addEventListener('change', function () { handleFile(fileInput.files[0]); });
    ['dragenter', 'dragover'].forEach(function (ev) {
        drop.addEventListener(ev, function (e) { e.preventDefault(); drop.classList.add('is-over'); });
    });
    ['dragleave', 'drop'].forEach(function (ev) {
        drop.addEventListener(ev, function (e) { e.preventDefault(); drop.classList.remove('is-over'); });
    });
    drop.addEventListener('drop', function (e) { if (e.dataTransfer.files[0]) handleFile(e.dataTransfer.files[0]); });
    function rescore() { if (lastText != null) render(analyse(lastText, lastMeta)); }
    roleSel.addEventListener('change', rescore);
    var t; if (jd) jd.addEventListener('input', function () { clearTimeout(t); t = setTimeout(rescore, 600); });
})();
