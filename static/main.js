// Plain HTML remains readable with scripting disabled and when opened locally.
(() => {
  'use strict';
  const $ = (q, root = document) => root.querySelector(q);
  const $$ = (q, root = document) => Array.from(root.querySelectorAll(q));
  const html = document.documentElement;
  const chinese = () => html.lang.startsWith('zh');
  const t = (en, zh) => chinese() ? zh : en;
  const menu = $('#nav'), toggle = $('#menubtn');
  function menuOpen(yes) {
    menu.classList.toggle('open', yes);
    toggle.setAttribute('aria-expanded', String(yes));
  }
  toggle.onclick = () => menuOpen(!menu.classList.contains('open'));
  document.addEventListener('click', e => {
    if (!toggle.contains(e.target)) menuOpen(false);
  });
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && menu.classList.contains('open')) {
      menuOpen(false);
      toggle.focus();
    }
  });
  $('#masthead').addEventListener('focusout', e => {
    if (!e.currentTarget.contains(e.relatedTarget)) menuOpen(false);
  });
  const navLinks = $$('#nav a');
  const sections = navLinks.map(a => $(a.hash));
  let lastActive = '', queued = false;
  function position() {
    queued = false;
    const limit = Math.min(innerHeight * .34, 215);
    let current = 0;
    for (let i = 1; i < sections.length; i++) {
      if (sections[i].getBoundingClientRect().top <= limit) current = i;
    }
    if (innerHeight + scrollY >= html.scrollHeight - 5) current = sections.length - 1;
    // A desktop pair shares a row. Keep the requested link highlighted.
    const requested = navLinks.findIndex(a => a.hash === location.hash);
    if (requested >= 0 && Math.abs(sections[requested].offsetTop - sections[current].offsetTop) <= 12)
      current = requested;
    if (lastActive !== current) {
      navLinks.forEach((a,i) => i === current ? a.setAttribute('aria-current','location') : a.removeAttribute('aria-current'));
      lastActive = current;
    }
  }
  function schedulePosition() {
    if (!queued) { queued = true; requestAnimationFrame(position); }
  }
  window.addEventListener('scroll', schedulePosition, {passive:true});
  window.addEventListener('resize', () => {
    if (innerWidth > 840) menuOpen(false);
    schedulePosition();
  });
  window.addEventListener('load', schedulePosition);

  // Each research topic opens the bibliography with its own visible filter.
  const query = $('#search'), year = $('#year'), filters = $$('.filters button'), topics = $$('.topic');
  const normalize = text => text.normalize('NFKC').toLowerCase().replace(/[^\p{L}\p{N}]+/gu,' ').trim();
  const papers = $$('.paper').map(el => ({
    el, haystack: normalize([
      el.dataset.keywords, $('h3',el).textContent, $('.authors',el).textContent,
      $('.venue',el).textContent, $('time',el).dateTime, $('.summary',el).textContent,
      ...topics.filter(a => el.dataset.topics.split(' ').includes(a.dataset.topic)).map(a => $('strong',a).textContent)
    ].join(' '))
  }));
  let status = 'all', topic = null;
  function renderPapers() {
    // Preserve punctuation-separated terms such as SC-LEC and arXiv IDs as one phrase.
    const words = query.value.trim().replace(/\bsc[\s_-]*lec\b/gi,'SCLEC').split(/\s+/).map(normalize).filter(Boolean);
    let visible = 0;
    for (const {el,haystack} of papers) {
      const show = (status === 'all' || status === el.dataset.type)
        && (!year.value || $('time',el).dateTime.startsWith(year.value))
        && (!topic || el.dataset.topics.split(' ').includes(topic.dataset.topic))
        && words.every(word => haystack.includes(word));
      el.hidden = !show;
      if (show) visible++;
    }
    filters.forEach(btn => btn.setAttribute('aria-pressed', String(status === btn.dataset.type)));
    $('#count').textContent = t(visible + (visible === 1 ? ' work' : ' works'), '共 ' + visible + ' 项研究');
    $('#noresult').hidden = visible > 0;
    $('.chosen').hidden = !topic;
    if (topic) {
      const name = $(t('strong .en','strong .zh'),topic).textContent;
      $('#clear-topic span').textContent = name;
      $('#clear-topic').setAttribute('aria-label', t('Remove filter for ', '取消筛选 · ') + name);
    }
    schedulePosition();
  }
  function reset(selected = null) {
    topic = selected;
    status = 'all';
    query.value = '';
    year.value = '';
    renderPapers();
  }
  filters.forEach(btn => btn.onclick = () => { status = btn.dataset.type; renderPapers(); });
  $('#clear-topic').onclick = () => { topic = null; renderPapers(); query.focus({preventScroll:true}); };
  $('#reset').onclick = () => { reset(); query.focus({preventScroll:true}); };
  query.addEventListener('input', renderPapers);
  year.addEventListener('change', renderPapers);
  topics.forEach(a => a.onclick = () => reset(a));
  $$('[data-paper], #nav a[href="#papers"]').forEach(a => a.onclick = () => reset());
  function onHash() {
    const anchor = document.getElementById(location.hash.slice(1));
    if (anchor?.classList.contains('paper') && anchor.hidden) {
      reset();
      anchor.scrollIntoView({block:'start'});
    }
    schedulePosition();
  }
  window.addEventListener('hashchange', onHash);

  // Local files have opaque origins in Chromium. Keep the page open when reading the CV.
  if (location.protocol === 'file:') {
    const cv = $('.btn-cv');
    cv.removeAttribute('download');
    cv.target = '_blank';
    cv.rel = 'noopener';
    cv.dataset.labelEn = 'Open CV in English (PDF)';
    cv.dataset.labelZh = '打开英文简历 PDF';
    $('.ic use',cv).setAttribute('href','#i-up');
    const text = papers.map(({el}) => $('.bib',el).content.textContent).join('\n\n') + '\n';
    $('.pub-links a[download]').href = URL.createObjectURL(new Blob([text],{type:'application/x-bibtex;charset=utf-8'}));
  }
  function translate() {
    $$('[data-label-en]').forEach(el => el.setAttribute('aria-label', t(el.dataset.labelEn,el.dataset.labelZh)));
    year.options[0].textContent = t('All years','全部年份');
    query.placeholder = t('Title, author, venue…','搜索题名、作者或刊会…');
    document.title = t('Yuanchang Ye · 叶原畅 | National University of Singapore','叶原畅 · Yuanchang Ye | 新加坡国立大学');
    renderPapers();
  }
  $('#language').onclick = () => {
    html.lang = chinese() ? 'en' : 'zh-Hans';
    try { localStorage.setItem('yy-lang',chinese() ? 'zh' : 'en'); } catch {}
    translate();
  };
  translate();
  onHash();

  // The paper illustrations are conceptual. The larger view pairs each with its research question.
  const artDialog = $('#overviewbox');
  for (const {el} of papers) {
    const chart = $('.diagram',el), title = $('h3 a',el);
    const trigger = document.createElement('button');
    trigger.type = 'button';
    trigger.className = 'art-open';
    trigger.setAttribute('aria-haspopup','dialog');
    trigger.dataset.labelEn = 'View overview of ' + title.textContent;
    trigger.dataset.labelZh = '查看论文示意图 · ' + title.textContent;
    trigger.setAttribute('aria-label',t(trigger.dataset.labelEn,trigger.dataset.labelZh));
    chart.before(trigger);
    trigger.append(chart);
    trigger.addEventListener('click', () => {
      $('.big-art',artDialog).replaceChildren(chart.cloneNode(true));
      $('h3',artDialog).textContent = title.textContent;
      $('.art-note',artDialog).textContent = $(t('.summary p .en','.summary p .zh'),el).textContent;
      $('.art-link',artDialog).href = title.href;
      artDialog.showModal();
      artDialog.scrollTop = 0;
    });
  }
  $('#close-art').onclick = () => artDialog.close();
  artDialog.addEventListener('close',()=>$('.big-art',artDialog).replaceChildren());
  artDialog.onclick = e => {
    if (e.target !== artDialog) return;
    const r = artDialog.getBoundingClientRect();
    if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) artDialog.close();
  };
  // Cite the archival version where verified, and otherwise cite the preprint.
  const dialog = $('#bibbox'), code = $('code',dialog), saved = $('#savebib');
  const feedback = $('#copy-status');
  let timer;
  async function copy(text) {
    try { await navigator.clipboard.writeText(text); return true; }
    catch {
      const field = document.createElement('textarea');
      field.value = text;
      field.style.cssText = 'position:fixed;top:0;left:0;opacity:0';
      const active = document.activeElement;
      (dialog.open ? dialog : document.body).append(field);
      field.select();
      let result = false;
      try { result = document.execCommand('copy'); } catch {}
      field.remove();
      active?.focus({preventScroll:true});
      return result;
    }
  }
  $('.copy-mail').onclick = async () => {
    const address = $('.email a').textContent.trim();
    const done = await copy(address);
    if (!done) {
      const range = document.createRange();
      range.selectNodeContents($('.email a'));
      const sel = getSelection(); sel.removeAllRanges(); sel.addRange(range);
    }
    clearTimeout(timer);
    $('#toast').textContent = done ? t('Email address copied','邮箱地址已复制') : t('Email selected. Use Copy.','已选中邮箱，请手动复制');
    timer = setTimeout(() => $('#toast').textContent = '', 2400);
  };
  $$('.cite').forEach(btn => btn.onclick = () => {
    code.textContent = $('.bib',btn.closest('article')).content.textContent;
    feedback.textContent = '';
    saved.href = URL.createObjectURL(new Blob([code.textContent+'\n'],{type:'application/x-bibtex;charset=utf-8'}));
    saved.download = btn.dataset.key+'.bib';
    dialog.showModal();
    $('pre',dialog).scrollTop = 0;
  });
  $('#copybib').onclick = async () => {
    const done = await copy(code.textContent);
    if (!done) {
      const sel = getSelection(), range = document.createRange();
      range.selectNodeContents(code); sel.removeAllRanges(); sel.addRange(range);
    }
    feedback.textContent = done ? t('Copied','已复制') : t('Select Copy','请手动复制');
  };
  $('#exit').onclick = () => dialog.close();
  dialog.onclick = e => {
    if (e.target !== dialog) return;
    const r = dialog.getBoundingClientRect();
    if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) dialog.close();
  };
  dialog.onclose = () => URL.revokeObjectURL(saved.href);
})();
