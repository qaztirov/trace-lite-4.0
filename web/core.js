'use strict';
const $ = (q) => document.querySelector(q),
  $$ = (q) => Array.from(document.querySelectorAll(q)),
  root = $('#root'),
  modal = $('#modal');
const C = ['#38e4c0', '#ffbc61', '#ff7186', '#65acff', '#b69aff'];
const paths = {
  home: 'M3 3h7v8H3zM14 3h7v5h-7zM3 15h7v6H3zM14 12h7v9h-7z',
  tx: 'M3 7h18l-4-4m4 14H3l4 4',
  risk: 'M12 3 2 21h20L12 3zM12 10v4m0 3v.1',
  graph:
    'M7 6a3 3 0 1 1-6 0 3 3 0 1 1 6 0m16 0a3 3 0 1 1-6 0 3 3 0 1 1 6 0m-8 13a3 3 0 1 1-6 0 3 3 0 1 1 6 0M7 6h10M6 9l4 7m4 0 4-7',
  map: 'M3 5l6-2 6 3 6-2v15l-6 2-6-3-6 2zM9 3v15m6 3V6',
  live: 'M2 12h4l4-9 4 18 4-9h4',
  flow: 'M12 2l10 10-10 10L2 12 12 2zm0 6 4 4-4 4-4-4 4-4',
  acc: 'M16 8a4 4 0 1 1-8 0 4 4 0 1 1 8 0M4 21c0-9 16-9 16 0',
  cases: 'M2 6q0-2 2-2h5l3 3h8q2 0 2 2v9q0 2-2 2H4q-2 0-2-2zM2 10h20',
  lab: 'M8 3h8m-6 0v6L3 19q-1 2 2 2h14q3 0 2-2L14 9V3M7 14h10',
  ai: 'M11 3q1 8 9 9-8 1-9 9-1-8-9-9 8-1 9-9zm8 0v5m-2.5-2.5h5',
  report: 'M5 3h10l4 4v14H5zM14 3v5h5M9 12h6m-6 4h6',
  log: 'M12 2l9 4v6q0 6-9 10-9-4-9-10V6zM8 12l3 3 5-6',
  menu: 'M3 5h18M3 12h18M3 19h18',
  search: 'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0m-2 5 6 6',
  load: 'M12 16V3M7 8l5-5 5 5M3 15v5h18v-5',
  down: 'M12 3v12m-5-5 5 5 5-5M3 16v5h18v-5',
  play: 'M6 3v18l15-9z',
  next: 'M4 12h16m-6-6 6 6-6 6',
  close: 'm6 6 12 12M6 18 18 6',
  time: 'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M12 7v5l4 2',
  bank: 'M2 9l10-6 10 6H2zm3 3v6m5-6v6m4-6v6m5-6v6M2 21h20',
  tune: 'M3 7h4m5 0h9M3 17h10m5 0h3M12 7a2.5 2.5 0 1 1-5 0 2.5 2.5 0 1 1 5 0m6 10a2.5 2.5 0 1 1-5 0 2.5 2.5 0 1 1 5 0',
  full: 'M3 9V3h6m6 0h6v6M3 15v6h6m6 0h6v-6',
  plus: 'M12 4v16M4 12h16',
  pause: 'M8 5v14m8-14v14',
  reset: 'M4 4v6h6M4 10a8 8 0 1 1 1 7',
  wallet: 'M4 6l12-3 1 4M3 7h18v13H3zM21 12h-7v4h7',
};
const icon = (k) =>
  k
    ? '<svg aria-hidden="true" class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="' +
      paths[k] +
      '"/></svg>'
    : '';
let showAccounts = false,
  lang = 0,
  D,
  R,
  byId,
  accts,
  ranked,
  schemes,
  cityRows,
  ledger = [],
  cases = [],
  marked = [],
  P = 'home',
  A,
  tid,
  idx = 0,
  step = 0,
  timer = null,
  speed = 5,
  liveN = 0,
  depth = 1,
  zoom = 1,
  focusPair = null,
  demoStep = 0,
  chosen = '',
  caseId = '',
  th = 70,
  method = 's',
  filter = 'all',
  query = '',
  pageN = 0,
  riskMin = 70,
  motion = true,
  request = null,
  aiText = '',
  mapping = null,
  sim = [75, 30, 10],
  seq = 0;
const T = (ru, kz, en) => [ru, kz, en][lang] ?? ru;
const h = (x) =>
  String(x ?? '').replace(
    /[&<>"']/g,
    (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c],
  );
const data = (action, v = '') => 'data-act="' + action + '" data-val="' + h(v) + '"';
const btn = (action, label, i = '', style = '', v = '', attr = '') =>
  '<button type="button" ' +
  data(action, v) +
  ' class="' +
  style +
  '" ' +
  attr +
  '>' +
  icon(i) +
  label +
  '</button>';
const opt = (k, title, sel) =>
  '<option value="' + h(k) + '" ' + (k === sel ? 'selected' : '') + '>' + h(title) + '</option>';
const select = (id, options, current, css = '') =>
  '<select id="' +
  id +
  '" aria-label="' +
  h(id) +
  '" class="' +
  css +
  '">' +
  options.map((x) => (Array.isArray(x) ? opt(...x, current) : opt(x, x, current))).join('') +
  '</select>';
const fmt = (x) => Number(x).toLocaleString(['ru-RU', 'kk-KZ', 'en-US'][lang], { maximumFractionDigits: 2 });
const cash = (x) => fmt(x) + ' ₸',
  short = (x) => (x >= 1e6 ? fmt(x / 1e6) + ' ' + T('млн', 'млн', 'M') + ' ₸' : cash(x)),
  sum = (a) => a.reduce((s, r) => s + r.v, 0);
const pct = (x) => (x == null ? '—' : fmt(Math.round(x * 1000) / 10) + '%'),
  band = (s) => (s >= 70 ? 2 : s >= 40 ? 1 : 0),
  tone = (s) => C[band(s)];
const label = (s) =>
  [T('Низкий', 'Төмен', 'Low'), T('Средний', 'Орташа', 'Medium'), T('Высокий', 'Жоғары', 'High')][band(s)];
const high = (rows) => rows.filter((r) => r.s >= 70),
  byRisk = (a, b) => b.s - a.s || a.at.localeCompare(b.at);
const score = (s) => '<span class="score" title="' + label(s) + '" style="color:' + tone(s) + '">' + s + '</span>';
const why = (r) => r.why.map((v) => v[lang + 1]).join(' · ') || T('Сигналов нет', 'Белгі жоқ', 'No indicators');
const head = (t, b = '') => '<div class="head"><h3>' + t + '</h3>' + b + '</div>';
const jump = (page, t = T('Подробнее', 'Толығырақ', 'Details')) => btn('go', t + ' ↗', '', 'link', page);
const tag = (s, c = C[0]) => '<span class="tag" style="color:' + c + '">' + s + '</span>';
const badge = (s, c = C[0]) => '<span class="badge" style="color:' + c + '">' + s + '</span>';
const stripe = (w, c = C[0]) =>
  '<div class="stripe"><i style="width:' + Math.max(0, Math.min(w, 100)) + '%;background:' + c + '"></i></div>';
const notice = () =>
  T(
    'Риск помогает выбрать операции для проверки. Решение принимает аналитик.',
    'Тәуекел тексерілетін операцияларды таңдауға көмектеседі. Шешімді талдаушы қабылдайды.',
    'Risk prioritizes review. An analyst makes the decision.',
  );
const names = () => ({
  home: T('Обзор', 'Шолу', 'Overview'),
  tx: T('Транзакции', 'Транзакциялар', 'Transactions'),
  risk: T('Риски', 'Тәуекелдер', 'Risk queue'),
  graph: T('Граф связей', 'Байланыстар', 'Network'),
  flow: T('Схемы и повторы', 'Схемалар', 'Patterns & replay'),
  map: T('Геоаналитика', 'Геоталдау', 'Geography'),
  live: T('Мониторинг', 'Мониторинг', 'Monitoring'),
  acc: T('Паспорт счёта', 'Шот паспорты', 'Account passport'),
  cases: T('Дела', 'Істер', 'Cases'),
  lab: T('Проверка точности', 'Сапаны тексеру', 'Accuracy Lab'),
  ai: T('ИИ-помощник', 'ЖИ көмекшісі', 'AI Copilot'),
  report: T('Отчёты', 'Есептер', 'Reports'),
  log: T('Журнал аудита', 'Аудит журналы', 'Audit log'),
  tune: T('Инструменты', 'Құралдар', 'Tools'),
  play: T('Демо для жюри', 'Қазыларға демо', 'Jury demo'),
});
const kind = (x) =>
  ({
    Diamond: T('Разветвление', 'Тармақталу', 'Diamond'),
    Chain: T('Цепочка', 'Тізбек', 'Chain'),
    Cycle: T('Цикл', 'Цикл', 'Cycle'),
    Signal: T('Сигнал', 'Белгі', 'Signal'),
  })[x];
const sourceTitle = () =>
  D.sample === 'main'
    ? T('Данные организаторов', 'Ұйымдастырушылар деректері', 'Organizer sample')
    : D.sample === 'lab'
      ? T('Синтетический тест', 'Синтетикалық тест', 'Synthetic test')
      : D.sample === 'test'
        ? T('Учебный CSV', 'Оқу CSV', 'Test CSV')
        : T('Загруженный CSV', 'Жүктелген CSV', 'Uploaded CSV');
function start(d) {
  stop();
  showAccounts = false;
  D = d;
  R = d.rows;
  byId = new Map(R.map((r) => [r.id, r]));
  accts = new Map();
  for (const r of R)
    for (const a of new Set([r.a, r.b])) {
      if (!accts.has(a)) accts.set(a, { id: a, rows: [], inc: 0, out: 0, s: 0, peers: new Set(), age: null });
      const k = accts.get(a);
      k.rows.push(r);
      k.s = Math.max(k.s, r.s);
      if (a === r.a) {
        k.out += r.v;
        if (r.age != null) k.age = r.age;
      }
      if (a === r.b) k.inc += r.v;
      if (r.a !== r.b) k.peers.add(a === r.a ? r.b : r.a);
    }
  ranked = [...R].sort(byRisk);
  schemes = d.groups
    .map(([type, ids]) => ({ type, rows: ids.map((id) => byId.get(id)).sort((a, b) => a.at.localeCompare(b.at)) }))
    .sort((a, b) => b.rows.length - a.rows.length);
  if (!schemes.length) schemes.push({ type: 'Signal', rows: [ranked[0]] });
  A = schemes[0].rows[0].a;
  tid = ranked[0].id;
  idx = demoStep = pageN = liveN = 0;
  step = schemes[0].rows.length;
  query = '';
  th = riskMin = 70;
  method = 's';
  filter = 'all';
  zoom = depth = 1;
  focusPair = null;
  cityRows = cities();
  chosen = cityRows[0]?.id || '';
  marked = [];
  cases = [];
  caseId = '';
  aiText = '';
  ledger = [];
  try {
    const old = JSON.parse(sessionStorage.getItem('trace42-' + D.hash) || '{}');
    cases = old.cases || [];
    marked = old.marked || [];
    caseId = cases[0]?.id || '';
  } catch {}
}
function persist() {
  try {
    sessionStorage.setItem('trace42-' + D.hash, JSON.stringify({ cases, marked }));
  } catch {}
}
function stop() {
  clearInterval(timer);
  timer = null;
}
function nav(k) {
  stop();
  modal.close();
  P = k;
  pageN = 0;
  query = '';
  if (k === 'risk') showAccounts = false;
  if (k === 'flow') step = schemes[idx].rows.length;
  if (k === 'play') demoStep = 0;
  draw(true);
}
function draw(enter = false) {
  const items = names(),
    prev = $('.scr')?.scrollTop || 0,
    nprev = $('nav')?.scrollTop || 0;
  const tabs = [
    ['home', 'tx', 'risk', 'graph', 'map', 'live'],
    ['flow', 'acc', 'cases', 'ai'],
    ['lab', 'report', 'log', 'tune'],
  ];
  const groups = [
    T('Аналитика', 'Талдау', 'Analytics'),
    T('Расследования', 'Тергеулер', 'Investigation'),
    T('Контроль', 'Бақылау', 'Quality'),
  ];
  const logo =
    '<svg width="31" height="31" viewBox="0 0 32 32" fill="none"><path fill="#38e4c0" d="M1 4h30l-3 5H10l8 14-3 5z"/><path fill="#538fff" d="M15 12h12l-6 11z"/></svg>';
  const sidebar =
    '<aside><div class="brand">' +
    logo +
    '<span>TRACE <b>Lite</b></span><sup>4.2</sup></div><nav>' +
    tabs
      .map(
        (arr, i) =>
          '<div class="sect">' +
          groups[i] +
          '</div>' +
          arr
            .map((k) =>
              btn(
                'go',
                items[k] +
                  (k === 'risk'
                    ? '<span class="count">' + high(R).length + '</span>'
                    : k === 'cases' && cases.length
                      ? '<span class="count">' + cases.length + '</span>'
                      : ''),
                k,
                P === k ? 'sel' : '',
                k,
              ),
            )
            .join(''),
      )
      .join('') +
    '</nav><div class="foot"><div class="row mint">' +
    icon('bank') +
    '<b class="ell">' +
    h(D.name) +
    '</b></div><div class="sub gap">' +
    fmt(R.length) +
    ' ' +
    T('операций', 'операция', 'transactions') +
    ' · ' +
    fmt(accts.size) +
    ' ' +
    T('счетов', 'шот', 'accounts') +
    '</div>' +
    btn(
      'import',
      window.PREVIEW
        ? T('Выбрать пример', 'Мысал таңдау', 'Select sample')
        : T('Загрузить CSV', 'CSV жүктеу', 'Upload CSV'),
      'load',
      'small block',
    ) +
    '</div></aside>';
  const top =
    '<div class="top between"><div class="row">' +
    btn('menu', '', 'menu', 'mobile') +
    btn(
      'search',
      '<span>' + T('Счёт или операция', 'Шот не операция', 'Account or transaction') + '</span><kbd>/</kbd>',
      'search',
      'search',
    ) +
    '</div><div class="row">' +
    btn('go', items.play, 'play', 'primary', 'play') +
    select(
      'language',
      [
        [0, 'RU'],
        [1, 'KZ'],
        [2, 'EN'],
      ],
      lang,
    ) +
    btn('motion', '', 'tune', 'ghost', '', 'title="' + T('Анимации', 'Анимация', 'Motion') + '"') +
    '<div class="avatar">TL</div></div></div>';
  root.className = enter ? 'go' : '';
  const title =
    (window.PREVIEW
      ? '<div class="hint">' +
        T(
          'Офлайн-демо · 3 примера. Свой CSV, новые PDF, аудит и Gemini доступны в версии из ZIP.',
          'Офлайн демо · 3 мысал. CSV, жаңа PDF, аудит пен Gemini ZIP нұсқасында.',
          'Offline demo · 3 examples. Custom CSV, new PDFs, audit and Gemini require the full ZIP.',
        ) +
        '</div>'
      : '') +
    '<div class="title between"><div><h1>' +
    (P === 'home' ? T('Обзор рисков', 'Тәуекелдерге шолу', 'Risk overview') : items[P]) +
    '</h1><p>' +
    sourceTitle() +
    '  ·  ' +
    h(D.name) +
    '  ·  ' +
    fmt(R.length) +
    ' ' +
    T('операций', 'операция', 'transactions') +
    '</p></div><div class="date row">' +
    icon('time') +
    R[0].at.slice(0, 10) +
    ' — ' +
    R.at(-1).at.slice(0, 10) +
    '</div></div>';
  root.innerHTML =
    sidebar +
    '<div class="scr">' +
    top +
    '<main>' +
    title +
    {
      home,
      tx: transactions,
      risk: transactions,
      flow,
      graph: network,
      map: geography,
      live,
      acc: passport,
      cases: casePage,
      lab,
      report: reports,
      ai: assistant,
      log: audit,
      tune: tools,
      play: demo,
    }[P]() +
    '<div class="row sub">' +
    icon('log') +
    notice() +
    '</div></main></div>';
  document.documentElement.lang = ['ru', 'kk', 'en'][lang];
  $('.scr').scrollTop = enter ? 0 : prev;
  $('nav').scrollTop = nprev;
}
function spark(vals, c, area = true) {
  const mx = Math.max(...vals, 1),
    id = 'g' + ++seq,
    pts = vals.map(
      (v, i) => ((i * 200) / Math.max(1, vals.length - 1)).toFixed(2) + ',' + (47 - (43 * v) / mx).toFixed(2),
    );
  if (pts.length < 2) pts.push('200,' + (47 - (43 * vals[0]) / mx));
  const path = 'M' + pts.join(' L');
  return (
    '<svg class="spark" viewBox="0 0 200 50" preserveAspectRatio="none"><defs><linearGradient id="' +
    id +
    '" x2="0" y2="1"><stop stop-color="' +
    c +
    '" stop-opacity=".25"/><stop offset="1" stop-color="' +
    c +
    '" stop-opacity="0"/></linearGradient></defs>' +
    (area ? '<path d="' + path + ' L200 50H0Z" fill="url(#' + id + ')"/>' : '') +
    '<path class="draw" d="' +
    path +
    '" fill="none" stroke="' +
    c +
    '" pathLength="1" stroke-linejoin="round" stroke-width="1.8" vector-effect="non-scaling-stroke"/></svg>'
  );
}
function kpi(name, value, note, c = C[0], i = 'tx', vals = null) {
  return (
    '<div class="card kpi"><div class="row"><span class="sicon" style="color:' +
    c +
    '">' +
    icon(i) +
    '</span>' +
    name +
    '</div><strong>' +
    value +
    '</strong><small style="color:' +
    c +
    '">' +
    note +
    '</small>' +
    (vals ? spark(vals, c) : '') +
    '</div>'
  );
}
function table(rows, compact = false, extra = false) {
  const cols = [
    T('Операция', 'Операция', 'Transaction'),
    T('Откуда', 'Жіберуші', 'From'),
    T('Куда', 'Алушы', 'To'),
    T('Сумма', 'Сома', 'Amount'),
    T('Риск', 'Тәуекел', 'Risk'),
  ];
  if (!compact) cols.splice(1, 0, T('Время', 'Уақыт', 'Time'));
  if (extra) cols.push(T('Разметка', 'Белгі', 'Label'));
  if (!rows.length)
    return (
      '<div class="pad muted">' +
      T('Нет операций по этим условиям', 'Операциялар жоқ', 'No matching transactions') +
      '</div>'
    );
  return (
    '<div class="scroll"><table><thead><tr>' +
    cols.map((x) => '<th>' + x + '</th>').join('') +
    '<th></th></tr></thead><tbody>' +
    rows
      .map(
        (r) =>
          '<tr tabindex="0" ' +
          data('detail', r.id) +
          '><td class="mono mint">' +
          h(r.id) +
          '</td>' +
          (!compact ? '<td class="muted">' + r.at.slice(0, 19) + '</td>' : '') +
          '<td>' +
          h(r.a) +
          '</td><td>' +
          h(r.b) +
          '</td><td>' +
          cash(r.v) +
          '</td><td>' +
          score(r.s) +
          '</td>' +
          (extra ? '<td>' + D.labels[r.id] + '</td>' : '') +
          '<td class="muted">›</td></tr>',
      )
      .join('') +
    '</tbody></table></div>'
  );
}
function ring(rows) {
  const counts = [2, 1, 0].map((k) => rows.filter((r) => band(r.s) === k).length);
  let offset = 0;
  return (
    '<div class="dist"><div class="circle"><svg viewBox="0 0 160 160"><circle cx="80" cy="80" r="64" stroke="#203249" stroke-width="15" fill="none"/>' +
    counts
      .map((n, i) => {
        const l = (n / rows.length) * 100,
          s =
            '<circle cx="80" cy="80" r="64" fill="none" pathLength="100" stroke="' +
            C[2 - i] +
            '" transform="rotate(-90 80 80)" stroke-width="15" stroke-dasharray="' +
            Math.max(0.001, l - Math.min(l * 0.1, 0.45)) +
            ' 101" stroke-dashoffset="' +
            -offset +
            '"/>';
        offset += l;
        return n ? s : '';
      })
      .join('') +
    '<text x="80" y="80" font-weight="650" fill="#f0f6ff" font-size="25" text-anchor="middle">' +
    fmt(rows.length) +
    '</text><text x="80" y="99" font-size="12" text-anchor="middle" fill="#afc4db">' +
    T('операций', 'операция', 'transactions') +
    '</text></svg></div><div class="grow stack">' +
    counts
      .map(
        (n, i) =>
          '<div class="between"><span class="row"><i class="dot" style="color:' +
          C[2 - i] +
          '"></i>' +
          label([70, 40, 0][i]) +
          '</span><b>' +
          fmt(n) +
          '</b><span class="muted">' +
          pct(n / rows.length) +
          '</span></div>',
      )
      .join('') +
    '</div></div>'
  );
}
