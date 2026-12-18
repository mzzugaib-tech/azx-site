/* AZX Construtora — interações. Todo o conteúdo já está no HTML; este script só controla movimento e atalhos. */
{
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
const CFG = window.AZX || {};
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
const NARROW = matchMedia('(max-width: 700px)').matches;
const wa = t => 'https://wa.me/' + (CFG.wa || '5573988477695') + '?text=' + encodeURIComponent(t);

/* ---------- menu ---------- */
const mb = $('.menu-btn'), nav = $('#nav');
if (mb && nav) {
  const set = o => { nav.classList.toggle('open', o); mb.setAttribute('aria-expanded', o); mb.querySelector('em').textContent = o ? 'Fechar' : 'Menu'; };
  mb.addEventListener('click', () => set(!nav.classList.contains('open')));
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && nav.classList.contains('open')) { set(false); mb.focus(); } });
  nav.addEventListener('click', e => { if (e.target.closest('a')) set(false); });
}

/* ---------- casa: utilidades ---------- */
const STAGES = ['Locação do projeto', 'Fundações e arranques', 'Pilares, vigas e laje', 'Paredes', 'Cobertura', 'Esquadrias, revestimentos, paisagismo e luz'];
function groups(svg) { const m = {}; $$('.stage', svg).forEach(g => (m[g.dataset.s] = m[g.dataset.s] || []).push(g)); return m; }
function showUpTo(svg, gs, n) { for (let k = 0; k <= 5; k++) (gs[k] || []).forEach(g => g.classList.toggle('on', k <= n)); }

/* ---------- abertura ---------- */
const hero = $('#hero-house');
if (hero) {
  const gs = groups(hero), now = $('#stage-now'), bar = $('#stage-bar'), skip = $('#stage-skip'), again = $('#stage-again');
  const T = [0, 1150, 2300, 3400, 4500, 5600], END = 7000;
  let timers = [];
  const label = n => { if (now) now.textContent = STAGES[n]; if (bar) bar.style.width = ((n + 1) / 6 * 100) + '%'; };
  const finish = () => { timers.forEach(clearTimeout); timers = []; showUpTo(hero, gs, 5); hero.classList.add('done'); label(5); if (skip) skip.hidden = true; if (again) again.hidden = false; };
  const play = () => {
    timers.forEach(clearTimeout); timers = [];
    hero.classList.remove('done'); showUpTo(hero, gs, -1);
    if (skip) skip.hidden = false; if (again) again.hidden = true;
    void hero.getBoundingClientRect();
    T.forEach((t, k) => timers.push(setTimeout(() => { showUpTo(hero, gs, k); label(k); }, t + 120)));
    timers.push(setTimeout(finish, END));
  };
  if (RM) { finish(); if (again) again.hidden = true; if (skip) skip.hidden = true; }
  else {
    hero.classList.add('ctl'); if (NARROW) hero.classList.add('lite');
    skip && skip.addEventListener('click', finish);
    again && again.addEventListener('click', play);
    play();
  }
}

/* ---------- explorador "Antes de fechar a parede" ---------- */
const xh = $('#xp-house');
if (xh) {
  document.documentElement.classList.add('js');
  const gs = groups(xh), rg = $('#xp-range'), ticks = $$('.ticks button'), layers = $$('.layer');
  const MAP = { 1: 1, 2: 3, 3: 4, 4: 5 };
  xh.classList.add('ctl');
  if (NARROW) xh.classList.add('lite');
  const set = (lv, focusPanel) => {
    lv = Math.max(1, Math.min(4, +lv));
    showUpTo(xh, gs, MAP[lv]);
    xh.classList.toggle('done', lv > 1);
    xh.classList.toggle('show-ghost', lv < 4);
    rg.value = lv; rg.setAttribute('aria-valuetext', ticks[lv - 1].textContent);
    ticks.forEach((b, k) => b.setAttribute('aria-pressed', k === lv - 1));
    layers.forEach((l, k) => l.classList.toggle('cur', k === lv - 1));
    if (focusPanel) layers[lv - 1].focus({ preventScroll: true });
  };
  rg.addEventListener('input', () => set(rg.value));
  ticks.forEach((b, k) => b.addEventListener('click', () => set(k + 1)));
  set(1);
}

/* ---------- "Qual é o seu desafio?" ---------- */
const dz = $('#desafio');
if (dz) {
  const D = JSON.parse($('#dz-data').textContent);
  const opts = $$('.opt', dz), cards = $$('.dz-cards .card', dz), sum = $('#dz-sum'), link = $('#dz-wa'), more = $('#dz-more');
  const cid = $('#dz-cidade'), svc = $('#dz-servico'), est = $('#dz-estagio'), nome = $('#dz-nome'), cnt = $('#dz-count');
  let cur = null, edited = false;
  const compose = () => {
    const d = D.desafios.find(x => x.id === cur);
    const cases = d ? d.obras.map(s => D.obras[s]).join('; ') : '';
    const l = ['Olá, equipe AZX! Gostaria de agendar uma visita técnica.', ''];
    if (nome.value.trim()) l.push('• Nome: ' + nome.value.trim());
    l.push('• Tipo de demanda: ' + (d ? d.nome : 'a definir'));
    l.push('• Cidade: ' + cid.value);
    l.push('• Serviço: ' + svc.value);
    l.push('• Estágio: ' + est.value);
    if (cases) l.push('• Casos que vi no site: ' + cases);
    l.push('', 'Fico no aguardo para combinarmos a visita e a avaliação da demanda.');
    return l.join('\n');
  };
  const refresh = force => { if (!edited || force) { sum.value = compose(); edited = false; } link.href = wa(sum.value); };
  const pick = id => {
    cur = id;
    opts.forEach(o => o.setAttribute('aria-pressed', o.dataset.d === id));
    const d = D.desafios.find(x => x.id === id);
    let n = 0;
    cards.forEach(c => { const show = !d || d.obras.includes(c.dataset.slug); c.hidden = !show; if (show) n++; });
    if (cnt) cnt.textContent = d ? `${n} ${n === 1 ? 'caso relacionado' : 'casos relacionados'} no portfólio` : 'Todos os casos do portfólio';
    if (d && d.servico) svc.value = d.servico;
    if (more) more.href = more.dataset.base + '#seg-' + id;
    refresh(true);
  };
  opts.forEach(o => o.addEventListener('click', () => pick(o.dataset.d)));
  [cid, svc, est, nome].forEach(el => el.addEventListener('input', () => refresh()));
  sum.addEventListener('input', () => { edited = true; refresh(); });
  $('#dz-reset').addEventListener('click', () => refresh(true));
  refresh(true);
}

/* ---------- filtro de obras ---------- */
const flt = $('#filtros');
if (flt) {
  const chips = $$('.chip', flt), cards = $$('#lista-obras .card'), empty = $('#vazio'), live = $('#filtro-status');
  const apply = f => {
    let n = 0;
    chips.forEach(c => c.setAttribute('aria-pressed', c.dataset.f === f));
    cards.forEach(c => { const s = f === 'todas' || c.dataset.frente === f; c.hidden = !s; if (s) n++; });
    empty.hidden = n > 0;
    live.textContent = `${n} ${n === 1 ? 'obra exibida' : 'obras exibidas'}`;
  };
  chips.forEach(c => c.addEventListener('click', () => { apply(c.dataset.f); try { history.replaceState(null, '', c.dataset.f === 'todas' ? location.pathname : '#' + c.dataset.f); } catch (e) {} }));
  const h = location.hash.slice(1);
  apply(chips.some(c => c.dataset.f === h) ? h : 'todas');
}

/* ---------- galeria com ampliação ---------- */
const lb = $('#lb');
if (lb && lb.showModal) {
  const items = $$('[data-lb]'), img = $('img', lb), cap = $('figcaption', lb), pos = $('#lb-pos');
  let i = 0, opener = null;
  const show = k => { i = (k + items.length) % items.length; const b = items[i]; img.src = b.dataset.lb; img.alt = b.querySelector('img').alt; cap.textContent = b.dataset.cap; pos.textContent = `${i + 1} de ${items.length}`; };
  items.forEach((b, k) => b.addEventListener('click', () => { opener = b; show(k); lb.showModal(); }));
  $('#lb-prev').addEventListener('click', () => show(i - 1));
  $('#lb-next').addEventListener('click', () => show(i + 1));
  $('#lb-close').addEventListener('click', () => lb.close());
  lb.addEventListener('keydown', e => { if (e.key === 'ArrowLeft') show(i - 1); if (e.key === 'ArrowRight') show(i + 1); });
  lb.addEventListener('click', e => { if (e.target === lb) lb.close(); });
  lb.addEventListener('close', () => opener && opener.focus());
  if (items.length < 2) { $('#lb-prev').hidden = $('#lb-next').hidden = true; }
}

/* ---------- formulário de contato ---------- */
const form = $('#form-contato');
if (form) {
  const out = $('#f-msg'), st = $('#f-status'), act = $('#f-acoes'), bw = $('#f-wa'), be = $('#f-mail'), bc = $('#f-copy');
  const INT = { visita: 'Gostaria de agendar uma visita técnica.', orcamento: 'Gostaria de solicitar um orçamento.', reuniao: 'Gostaria de marcar uma reunião comercial.' };
  const SUBJ = { visita: 'Pedido de visita técnica', orcamento: 'Pedido de orçamento', reuniao: 'Pedido de reunião comercial' };
  const v = n => (form.elements[n].value || '').trim();
  const intent = () => (form.querySelector('input[name=intencao]:checked') || {}).value || 'visita';
  const build = () => {
    const l = ['Olá, equipe AZX! ' + INT[intent()], ''];
    l.push('Nome: ' + v('nome'));
    l.push('Retorno por: ' + v('canal') + ' — ' + v('contato'));
    l.push('Cidade: ' + v('cidade'));
    if (v('segmento')) l.push('Segmento: ' + v('segmento'));
    if (v('servico')) l.push('Serviço: ' + v('servico'));
    if (v('descricao')) l.push('', 'Descrição: ' + v('descricao'));
    return l.join('\n');
  };
  const links = () => { bw.href = wa(out.value); be.href = 'mailto:' + (CFG.email || '') + '?subject=' + encodeURIComponent(SUBJ[intent()] + ' — ' + v('nome')) + '&body=' + encodeURIComponent(out.value); };
  out.addEventListener('input', links);
  const canal = form.elements.canal, ct = form.elements.contato;
  const ph = () => { const c = canal.value; ct.type = c === 'E-mail' ? 'email' : 'tel'; ct.placeholder = c === 'E-mail' ? 'seu@email.com' : '(73) 9 0000-0000'; ct.autocomplete = c === 'E-mail' ? 'email' : 'tel'; };
  canal.addEventListener('change', ph); ph();
  // pré-preenchimento pelo endereço (#visita, #orcamento, #reuniao, #seg-…, #obra-…)
  const h = decodeURIComponent(location.hash.slice(1));
  if (INT[h]) form.querySelector(`input[value=${h}]`).checked = true;
  if (h.startsWith('seg-')) { const o = form.elements.segmento.querySelector(`option[data-id="${h.slice(4)}"]`); if (o) o.selected = true; }
  if (h.startsWith('obra-')) { const t = (CFG.obras || {})[h.slice(5)]; if (t) form.elements.descricao.value = `Vi o case "${t}" no site e gostaria de conversar sobre uma demanda parecida.`; }
  form.addEventListener('submit', async e => {
    e.preventDefault();
    if (!form.reportValidity()) return;
    out.value = build(); links(); act.hidden = false;
    if (CFG.endpoint) {
      st.textContent = 'Enviando…';
      try {
        const r = await fetch(CFG.endpoint, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(Object.fromEntries(new FormData(form))) });
        st.textContent = r.ok ? 'Recebemos seu pedido. A equipe comercial retorna pelo canal informado.' : 'Não foi possível enviar agora. Use o WhatsApp ou o e-mail abaixo — a mensagem já está pronta.';
      } catch (err) { st.textContent = 'Não foi possível enviar agora. Use o WhatsApp ou o e-mail abaixo — a mensagem já está pronta.'; }
    } else {
      st.textContent = 'Sua mensagem está pronta. Revise o texto e envie pelo WhatsApp ou por e-mail.';
    }
    out.focus();
  });
  bc.addEventListener('click', async () => { try { await navigator.clipboard.writeText(out.value); bc.textContent = 'Copiado'; } catch (e) { out.select(); bc.textContent = 'Selecione e copie'; } setTimeout(() => (bc.textContent = 'Copiar texto'), 2200); });
}

/* ---------- movimento ao rolar (só depois que tudo acima funcionou) ---------- */
if (!RM && 'IntersectionObserver' in window) {
  $$('.lines').forEach(h => {
    if (h.children.length) return;
    const txt = h.textContent.trim(); h.setAttribute('aria-label', txt);
    h.innerHTML = txt.split(/\s+/).map(w => `<span class="w">${w.replace(/&/g, '&amp;').replace(/</g, '&lt;')}</span>`).join(' ');
    const ws = $$('.w', h); const rows = [];
    ws.forEach(w => { const t = w.offsetTop; let r = rows.find(r => Math.abs(r.t - t) < 4); if (!r) rows.push(r = { t, w: [] }); r.w.push(w.textContent); });
    h.innerHTML = rows.map((r, k) => `<span class="ln" aria-hidden="true"><span style="--l:${k}">${r.w.join(' ')}</span></span>`).join(' ');
  });
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px', threshold: .08 });
  $$('.rv,.cota,.mask,.lines').forEach(el => io.observe(el));
  document.documentElement.classList.add('fx');
  const deep = $$('.depth');
  if (deep.length && !NARROW) {
    let tick = false;
    const upd = () => { tick = false; const vh = innerHeight; deep.forEach(d => { const r = d.getBoundingClientRect(); if (r.bottom < 0 || r.top > vh) return; const p = (r.top + r.height / 2 - vh / 2) / vh; d.querySelector('img').style.setProperty('--py', (p * -26).toFixed(1) + 'px'); }); };
    addEventListener('scroll', () => { if (!tick) { tick = true; requestAnimationFrame(upd); } }, { passive: true }); upd();
  }
}
}
