const places = [
  ['Алматы|Almaty', 76.95, 43.24],
  ['Астана|Astana|Nur-Sultan|Нур-Султан', 71.43, 51.17],
  ['Шымкент|Shymkent', 69.59, 42.32],
  ['Караганда|Karaganda|Қарағанды', 73.1, 49.8],
  ['Актобе|Aktobe|Ақтөбе', 57.21, 50.28],
  ['Семей|Semey', 80.23, 50.41],
  ['Атырау|Atyrau', 51.92, 47.11],
  ['Павлодар|Pavlodar', 76.95, 52.29],
  ['Костанай|Kostanay|Қостанай', 63.63, 53.21],
  ['Тараз|Taraz', 71.37, 42.9],
  ['Кызылорда|Kyzylorda|Қызылорда', 65.51, 44.85],
  ['Актау|Aktau|Ақтау', 51.16, 43.65],
  ['Уральск|Oral|Орал|Uralsk', 51.37, 51.23],
  ['Усть-Каменогорск|Oskemen|Өскемен', 82.61, 49.95],
  ['Петропавловск|Petropavl|Петропавл', 69.15, 54.87],
  ['Кокшетау|Kokshetau|Көкшетау', 69.39, 53.28],
  ['Туркестан|Turkestan|Түркістан', 68.25, 43.3],
  ['Талдыкорган|Taldykorgan|Талдықорған', 78.38, 45.02],
  ['Жезказган|Zhezkazgan|Жезқазған', 67.71, 47.8],
];
function cities() {
  const g = new Map();
  for (const r of R) {
    const k = r.city.trim().toLowerCase(),
      p = places.find(([names]) => names.toLowerCase().split('|').includes(k)),
      id = p ? p[0] : k;
    if (!g.has(id)) g.set(id, { id, p, name: r.city, rows: [] });
    g.get(id).rows.push(r);
  }
  return [...g.values()].sort((a, b) => b.rows.length - a.rows.length);
}
const cityName = (g) =>
  g.p
    ? lang === 1 && g.p === places[1]
      ? 'Астана'
      : g.id.split('|')[[0, 2, 1][lang]] || g.id.split('|')[0]
    : g.name === 'Unknown'
      ? T('Без города', 'Қала жоқ', 'Unknown')
      : g.name;
function mapSVG() {
  const geo = cityRows.filter((g) => g.p),
    p = (x, y) => [42 + (x - 46) * 14.16, 24 + (55.4 - y) * 18.1];
  if (!geo.length)
    return (
      '<p class="pad muted">' +
      T(
        'Нет распознанных городов Казахстана',
        'Қазақстан қалалары анықталмады',
        'No recognized Kazakhstan cities',
      ) +
      '</p>'
    );
  const shape =
    'M' +
    BORDER.map((x) =>
      p(...x)
        .map((n) => n.toFixed(1))
        .join(','),
    ).join('L') +
    'Z';
  const max = Math.max(...geo.map((g) => g.rows.length));
  return (
    '<div class="mapwrap"><svg viewBox="0 0 680 310" class="map"><defs><pattern id="dots" width="5" height="5" patternUnits="userSpaceOnUse"><circle r="1.25" cx="2" cy="2" fill="#235473"/></pattern><radialGradient id="bg"><stop stop-color="#0d3550"/><stop offset="1" stop-color="#0b2136"/></radialGradient></defs><path d="' +
    shape +
    '" fill="url(#bg)"/><path d="' +
    shape +
    '" fill="url(#dots)" stroke="#377194" stroke-width="1.2"/>' +
    geo
      .map((g, i) => {
        const [x, y] = p(g.p[1], g.p[2]),
          risk = high(g.rows).length / g.rows.length,
          c = risk >= 0.05 ? C[2] : risk >= 0.02 ? C[1] : C[0],
          radius = 4 + Math.sqrt(g.rows.length / max) * 5;
        const above = [1, 5, 12, 14, 8, 7].includes(places.indexOf(g.p)),
          dy = above ? -16 : 25;
        return (
          '<g ' +
          data('city', g.id) +
          ' transform="translate(' +
          x +
          ' ' +
          y +
          ')" tabindex="0"><title>' +
          h(cityName(g)) +
          ' · ' +
          fmt(g.rows.length) +
          ' · ' +
          pct(risk) +
          '</title>' +
          [3.1, 2.25, 1.55]
            .map((d) => '<circle fill="' + c + '" opacity=".10" r="' + d * radius + '"/>')
            .join('') +
          '<circle stroke="' +
          c +
          '" class="pulse" style="animation-delay:-' +
          i * 0.45 +
          's" fill="none" r="13"/><circle r="' +
          radius +
          '" fill="' +
          c +
          '" stroke="#d7ffff" stroke-width=".9"/><circle r="2.6" fill="white"/>' +
          (i < 11
            ? '<text text-anchor="middle" font-size="14" y="' + dy + '">' + h(cityName(g)) + '</text>'
            : '') +
          '</g>'
        );
      })
      .join('') +
    '</svg></div>'
  );
}
function mapCard() {
  return (
    '<section class="card">' +
    head(
      T('География переводов', 'Аударымдар картасы', 'Transaction map'),
      P === 'home' ? jump('map') : tag('KZ'),
    ) +
    mapSVG() +
    '<div class="legend row wrap"><span>' +
    T('Доля риска ≥ 70', 'Тәуекел ≥ 70 үлесі', 'Share scoring ≥ 70') +
    '</span>' +
    ['< 2%', '2 – 4.99%', '≥ 5%']
      .map((s, i) => '<span class="row"><i class="dot" style="color:' + C[i] + '"></i>' + s + '</span>')
      .join('') +
    '</div></section>'
  );
}
function home() {
  const days = new Map();
  for (const r of R) {
    const d = r.at.slice(0, 10);
    if (!days.has(d)) days.set(d, []);
    days.get(d).push(r);
  }
  const arr = [...days.values()],
    data = (f) => arr.map(f),
    alerts = high(R),
    main = schemes[0];
  return (
    '<div class="four">' +
    kpi(
      names().tx,
      fmt(R.length),
      T('По дням', 'Күндер бойынша', 'By day'),
      C[3],
      'tx',
      data((a) => a.length),
    ) +
    kpi(
      T('Объём переводов', 'Аударым көлемі', 'Volume'),
      short(sum(R)),
      T('Тенге', 'Теңге', 'Tenge'),
      C[0],
      'wallet',
      data(sum),
    ) +
    kpi(
      T('Высокий риск', 'Жоғары тәуекел', 'High risk'),
      fmt(alerts.length),
      pct(alerts.length / R.length) + ' · ≥ 70',
      C[2],
      'risk',
      data((a) => high(a).length),
    ) +
    kpi(
      T('Уникальные счета', 'Бірегей шоттар', 'Unique accounts'),
      fmt(accts.size),
      fmt(D.communities.length) + ' ' + T('групп', 'топ', 'groups'),
      C[4],
      'acc',
      data((a) => new Set(a.flatMap((r) => [r.a, r.b])).size),
    ) +
    '</div>' +
    '<div class="two">' +
    mapCard() +
    '<section class="card" style="display:flex;flex-direction:column;justify-content:space-between">' +
    head(T('Уровни риска', 'Тәуекел деңгейлері', 'Risk levels'), jump('risk')) +
    ring(R) +
    '<div class="trend"><div class="between"><b>' +
    T('Сигналы по дням', 'Күн сайынғы белгілер', 'Daily alerts') +
    '</b><span class="mint">' +
    fmt(alerts.length) +
    '</span></div>' +
    spark(
      data((a) => high(a).length),
      C[0],
    ) +
    '<div class="between muted"><span>' +
    R[0].at.slice(0, 10) +
    '</span><span>' +
    R.at(-1).at.slice(0, 10) +
    '</span></div></div></section></div>' +
    '<div class="wide"><section class="card">' +
    head(
      T('Приоритет проверки', 'Тексеру кезегі', 'Review priority'),
      jump('risk', T('Все операции', 'Барлығы', 'All transactions')),
    ) +
    table(ranked.slice(0, 5), true) +
    '</section><section class="card">' +
    head(T('В фокусе', 'Назарда', 'Investigation focus'), tag(kind(main.type), C[4])) +
    graph(main.rows, true) +
    '<div class="pad tight stack"><div class="between"><span class="muted">' +
    T('Переводов', 'Аударым', 'Transfers') +
    ' · ' +
    main.rows.length +
    '</span>' +
    badge(
      T('Риск', 'Тәуекел', 'Risk') + ' ' + Math.max(...main.rows.map((r) => r.s)),
      tone(Math.max(...main.rows.map((r) => r.s))),
    ) +
    '</div>' +
    btn('scheme', T('Разобрать схему', 'Схеманы қарау', 'Investigate'), 'next', 'block', 0) +
    '</div></section></div>'
  );
}
function geography() {
  const g = cityRows.find((x) => x.id === chosen) || cityRows[0];
  return (
    '<div class="wide">' +
    mapCard() +
    '<div class="card">' +
    head(T('Города', 'Қалалар', 'Cities')) +
    '<div class="pad stack" style="max-height:430px;overflow:auto">' +
    cityRows
      .map(
        (x) =>
          '<button class="entry ' +
          (g === x ? 'sel' : '') +
          '" ' +
          data('city', x.id) +
          '><span class="grow"><b>' +
          h(cityName(x)) +
          '</b>' +
          stripe((x.rows.length / cityRows[0].rows.length) * 100) +
          '</span>' +
          x.rows.length +
          ' · ' +
          pct(high(x.rows).length / x.rows.length) +
          '</button>',
      )
      .join('') +
    '</div></div></div><p class="sub">' +
    T(
      'Размер точки отражает число операций. Город указан в CSV. Без координат',
      'Нүкте көлемі операция санына сәйкес. Координатсыз',
      'Size indicates volume by count. Single operation city per CSV row. Unmapped',
    ) +
    ' · ' +
    fmt(cityRows.filter((x) => !x.p).reduce((s, x) => s + x.rows.length, 0)) +
    ' · Natural Earth</p><div class="card">' +
    head(h(cityName(g)) + ' · ' + cash(sum(g.rows)), btn('citycsv', 'CSV', 'down', 'small')) +
    table(g.rows.slice().sort(byRisk).slice(0, 100)) +
    '<div class="sub pad">' +
    Math.min(100, g.rows.length) +
    ' / ' +
    g.rows.length +
    '</div></div>'
  );
}
function graph(rows, compact = false, all = rows, rootId = '') {
  const nodes = [...new Set(all.flatMap((r) => [r.a, r.b]))],
    n = nodes.length,
    loc = new Map(),
    W = 700,
    H = compact ? 310 : 380;
  const src = all[0]?.a,
    dst = all.at(-1)?.b;
  const split =
    all.length >= 4 &&
    all.filter((r) => r.a === src).length >= 2 &&
    all.filter((r) => r.b === dst).length >= 2 &&
    src !== dst;
  const chain = all.every((r, i) => !i || all[i - 1].b === r.a) && src !== dst;
  const middle = nodes.filter((a) => a !== src && a !== dst);
  for (let [i, id] of nodes.entries()) {
    let t = (i * 2 * Math.PI) / n - Math.PI / 2;
    let pos = [350 + 245 * Math.cos(t), H / 2 + (H / 2 - 60) * Math.sin(t)];
    if (rootId) {
      const j = nodes.filter((v) => v !== rootId).indexOf(id),
        large = n > 13,
        k = large && j >= 10 ? j - 10 : j,
        angle = (2 * Math.PI * k) / (large ? (j >= 10 ? n - 11 : 10) : Math.max(n - 1, 1));
      pos =
        id === rootId
          ? [350, H / 2]
          : [
              350 + Math.cos(angle) * (large && j < 10 ? 135 : 273),
              H / 2 + Math.sin(angle) * (large && j < 10 ? 74 : 148),
            ];
    } else if (split)
      pos =
        id === src
          ? [94, H / 2]
          : id === dst
            ? [606, H / 2]
            : [350, 50 + ((H - 100) * middle.indexOf(id)) / Math.max(middle.length - 1, 1)];
    else if (chain) pos = [85 + (i * 530) / Math.max(1, n - 1), H / 2 + (i % 2 ? 25 : -25)];
    else if (n === 2) pos = [i ? 530 : 170, H / 2];
    loc.set(id, pos);
  }
  const uid = 'net' + ++seq,
    parts = [];
  for (const [i, r] of rows.entries()) {
    const [x, y] = loc.get(r.a),
      [u, v] = loc.get(r.b),
      dx = u - x,
      dy = v - y,
      len = Math.hypot(dx, dy) || 1,
      off = rows.some((s) => s.a === r.b && s.b === r.a) ? 32 : 0;
    const mx = (x + u) / 2 - (dy * off) / len,
      my = (y + v) / 2 + (dx * off) / len;
    const rad = n > 14 ? 10 : 18,
      curve =
        r.a === r.b
          ? 'M' + x + ' ' + (y - rad) + 'c-55 -49 55 -49 3 0'
          : 'M' +
            (x + (dx * rad) / len) +
            ' ' +
            (y + (dy * rad) / len) +
            ' Q' +
            mx +
            ' ' +
            my +
            ' ' +
            (u - (dx * (rad + 6)) / len) +
            ' ' +
            (v - (dy * (rad + 6)) / len);
    const c = tone(r.s);
    const dot =
      !compact &&
      motion &&
      !matchMedia('(prefers-reduced-motion: reduce)').matches &&
      i === rows.length - 1 &&
      !rootId &&
      step > 0
        ? '<circle r="5" fill="#ecfffe" class="traveller"><animateMotion dur="0.95s" path="' +
          curve +
          '" repeatCount="1" fill="freeze"/><animate attributeName="opacity" values="0;1;1;0" dur=".95s" fill="freeze"/></circle>'
        : '';
    parts.push(
      '<g class="edgehot" ' +
        data(r.pair ? 'pair' : 'detail', r.pair || r.id) +
        '><title>' +
        h(r.a) +
        ' → ' +
        h(r.b) +
        ' · ' +
        cash(r.v) +
        '</title><path d="' +
        curve +
        '" fill="none" stroke="transparent" stroke-width="14"/><path d="' +
        curve +
        '" fill="none" stroke="' +
        c +
        '" stroke-width="2" opacity="' +
        (n > 14 ? 0.55 : 0.92) +
        '" marker-end="url(#' +
        uid +
        band(r.s) +
        ')" class="' +
        (n < 15 ? 'edge' : '') +
        '"/>' +
        (n < 8 && !compact
          ? '<text font-size="12" text-anchor="middle" x="' +
            mx +
            '" y="' +
            (my - 8) +
            '">' +
            cash(r.v) +
            '</text>'
          : '') +
        dot +
        '</g>',
    );
  }
  return (
    '<div class="netbox ' +
    (compact ? 'compact' : '') +
    '"><svg class="net" viewBox="0 0 ' +
    W +
    ' ' +
    H +
    '"><defs>' +
    C.slice(0, 3)
      .map(
        (c, i) =>
          '<marker id="' +
          uid +
          i +
          '" markerWidth="7" markerHeight="6" refX="6" refY="3" orient="auto"><path d="M0 0L6 3 0 6Z" fill="' +
          c +
          '"/></marker>',
      )
      .join('') +
    '</defs><g transform="translate(350 ' +
    H / 2 +
    ') scale(' +
    (rootId ? zoom : 1) +
    ') translate(-350 ' +
    -H / 2 +
    ')">' +
    parts.join('') +
    nodes
      .map((id) => {
        const [x, y] = loc.get(id),
          s = accts.get(id).s,
          c = tone(s),
          r = n > 14 ? 9 : compact ? 22 : 17;
        return (
          '<g ' +
          data('passport', id) +
          ' tabindex="0" transform="translate(' +
          x +
          ' ' +
          y +
          ')"><title>' +
          h(id) +
          ' · ' +
          s +
          '/100</title><circle r="' +
          (r + 7) +
          '" fill="' +
          c +
          '" opacity=".09"/><circle r="' +
          r +
          '" fill="#10233a" stroke="' +
          c +
          '" stroke-width="2.5"/><circle r="' +
          r * 0.37 +
          '" fill="' +
          c +
          '"/><text text-anchor="middle" font-size="' +
          (compact ? 21 : n > 14 ? 10 : 14) +
          '" y="' +
          (r + (compact ? 24 : 17)) +
          '">' +
          h(id.length > 14 ? id.slice(0, 12) + '…' : id) +
          '</text></g>'
        );
      })
      .join('') +
    '</g></svg></div>'
  );
}
function pageRows(rows, compact = false, extra = false) {
  const n = 15;
  pageN = Math.min(pageN, Math.max(0, Math.ceil(rows.length / n) - 1));
  return (
    table(rows.slice(pageN * n, pageN * n + n), compact, extra) +
    '<div class="between pad"><span class="sub">' +
    (rows.length ? pageN * n + 1 : 0) +
    ' – ' +
    Math.min((pageN + 1) * n, rows.length) +
    ' / ' +
    fmt(rows.length) +
    '</span><div class="tools">' +
    btn('prev', '←', '', 'small', '', pageN === 0 ? 'disabled' : '') +
    btn('next', '→', '', 'small', '', (pageN + 1) * n >= rows.length ? 'disabled' : '') +
    '</div></div>'
  );
}
function transactions() {
  const risk = P === 'risk';
  const tabs = risk
    ? '<div class="tools">' +
      btn('riskMode', names().tx, 'tx', showAccounts ? '' : 'sel', 'tx') +
      btn('riskMode', T('Счета', 'Шоттар', 'Accounts'), 'acc', showAccounts ? 'sel' : '', 'accounts') +
      '</div>'
    : '';
  return (
    tabs +
    '<div class="card"><div class="pad tools"><input class="grow" type="search" id="query" value="' +
    h(query) +
    '" placeholder="' +
    (risk && showAccounts
      ? T('Счёт…', 'Шот…', 'Account…')
      : T('ID, счёт, город…', 'ID, шот, қала…', 'ID, account, city…')) +
    '">' +
    (risk
      ? '<b id="floor">' +
        T('Риск', 'Тәуекел', 'Risk') +
        ' ≥ ' +
        riskMin +
        '</b><input type="range" min="0" max="100" value="' +
        riskMin +
        '" id="riskMin">'
      : '') +
    btn('export', 'CSV', 'down', 'small', 'filtered') +
    '</div><div id="list">' +
    riskList() +
    '</div></div>'
  );
}
function filtered() {
  return (P === 'risk' ? ranked : R).filter(
    (r) =>
      (P !== 'risk' || r.s >= riskMin) &&
      [r.a, r.b, r.id, r.city, r.ch].some((x) => x.toLowerCase().includes(query.toLowerCase())),
  );
}
const accountPick = () => select('account', [...accts.keys()].sort(), A);
function passport() {
  const a = accts.get(A),
    top = a.rows.slice().sort(byRisk)[0],
    days = [...new Set(a.rows.map((r) => r.at.slice(0, 10)))];
  const daily = new Map(days.map((d) => [d, [0, 0]]));
  for (const r of a.rows) {
    const val = daily.get(r.at.slice(0, 10));
    if (r.a === A) val[1] += r.v;
    if (r.b === A) val[0] += r.v;
  }
  const peak = Math.max(1, ...[...daily.values()].flat());
  return (
    '<div class="tools">' +
    accountPick() +
    btn('go', names().graph, 'graph', '', 'graph') +
    btn('caseFrom', T('Создать дело', 'Іс ашу', 'Open case'), 'plus', 'primary', 'account') +
    btn('pdf', 'PDF', 'down', '', 'account') +
    btn('export', 'CSV', 'down', '', 'account') +
    '</div><div class="four">' +
    kpi(
      T('Получено', 'Кіріс', 'Received'),
      short(a.inc),
      fmt(a.rows.filter((r) => r.b === A).length),
      C[0],
      'wallet',
    ) +
    kpi(T('Отправлено', 'Шығыс', 'Sent'), short(a.out), fmt(a.rows.filter((r) => r.a === A).length), C[3], 'tx') +
    kpi(
      T('Контрагенты', 'Серіктестер', 'Peers'),
      a.peers.size,
      T('Возраст счёта, дни', 'Шот жасы, күн', 'Age, days') + ' · ' + (a.age ?? '—'),
      C[4],
      'acc',
    ) +
    kpi(names().risk, a.s + '/100', label(a.s), tone(a.s), 'risk') +
    '</div>' +
    '<div class="two"><div class="card pad stack"><h3>' +
    T('Оборот по активным дням', 'Белсенді күндердегі айналым', 'Volume on active dates') +
    '</h3><div class="row" style="height:100px;align-items:end;gap:3px">' +
    [...daily]
      .map(
        ([day, v]) =>
          '<div class="grow" style="display:flex;gap:1px;height:100%;align-items:end" title="' +
          day +
          ' ↑ ' +
          cash(v[1]) +
          ' ↓ ' +
          cash(v[0]) +
          '">' +
          v
            .map(
              (x, i) =>
                '<i style="flex:1;background:' +
                C[i ? 3 : 0] +
                ';height:' +
                (x / peak) * 100 +
                '%;border-radius:3px 3px 0 0"></i>',
            )
            .join('') +
          '</div>',
      )
      .join('') +
    '</div><small>' +
    days[0] +
    ' — ' +
    days.at(-1) +
    '</small></div><div class="card pad stack"><h3>' +
    T('Максимум по операциям', 'Ең жоғары балл', 'Highest transaction score') +
    '</h3><p>' +
    h(why(top)) +
    '</p>' +
    btn('detail', h(top.id) + ' · ' + top.s + '/100', 'next', '', top.id) +
    '</div></div><div class="card">' +
    head(names().tx) +
    pageRows(a.rows) +
    '</div>'
  );
}
function network() {
  const ids = new Set([A]);
  let pool = [];
  for (let j = 0; j < depth; j++) {
    pool = ranked.filter((r) => ids.has(r.a) || ids.has(r.b));
    pool.forEach((r) => {
      ids.add(r.a);
      ids.add(r.b);
    });
  }
  const shown = new Set([...ids].slice(0, 27)),
    pairs = new Map();
  for (const r of R.filter((r) => shown.has(r.a) && shown.has(r.b))) {
    const key = JSON.stringify([r.a, r.b]);
    if (!pairs.has(key)) pairs.set(key, { a: r.a, b: r.b, v: 0, s: 0, pair: key });
    const p = pairs.get(key);
    p.v += r.v;
    p.s = Math.max(p.s, r.s);
  }
  const total = [...pairs.values()],
    a = accts.get(A);
  return (
    '<div class="tools">' +
    accountPick() +
    select(
      'depth',
      [1, 2, 3].map((n) => [n, T('Глубина', 'Тереңдік', 'Depth') + ' · ' + n]),
      depth,
    ) +
    btn('passport', names().acc, 'acc', '', A) +
    btn('zoom', '−', '', '', -1) +
    btn('zoom', '+', '', '', 1) +
    btn('full', T('Развернуть', 'Кеңейту', 'Expand'), 'full') +
    '</div><div class="card">' +
    head(h(A) + ' · ' + shown.size + ' / ' + ids.size, badge(label(a.s) + ' ' + a.s, tone(a.s))) +
    graph(total, false, total, A) +
    '<div class="pad sub">' +
    T(
      'Узел открывает паспорт, стрелка — переводы. До 27 узлов с приоритетом высокого риска.',
      'Түйін паспортты, көрсеткі аударымдарды ашады. 27 түйінге дейін.',
      'Click a node for its passport or an arrow for transfers. Up to 27 nodes, prioritizing risk.',
    ) +
    '</div><div class="legend row wrap">' +
    [0, 40, 70].map((s, i) => badge(label(s) + ' · ' + ['0–39', '40–69', '70–100'][i], tone(s))).join('') +
    '</div></div><section class="card">' +
    head(names().tx + ' · ' + h(A)) +
    pageRows(a.rows) +
    '</section>'
  );
}
function picker() {
  return select(
    'scheme',
    schemes.map((g, i) => [
      i,
      '#' +
        String(i + 1).padStart(2, '0') +
        ' · ' +
        kind(g.type) +
        ' · ' +
        g.rows.length +
        ' · ' +
        g.rows[0].at.slice(0, 10),
    ]),
    idx,
  );
}
function replay(g) {
  return (
    '<div class="card">' +
    head(kind(g.type) + ' · ' + step + ' / ' + g.rows.length, tag(g.rows[step - 1]?.at || '00:00')) +
    graph(g.rows.slice(0, step), false, g.rows) +
    routeStats(g) +
    '<div class="pad tools">' +
    btn('reset', '', 'reset') +
    btn(
      'toggle',
      timer ? T('Пауза', 'Кідіріс', 'Pause') : T('Пуск', 'Бастау', 'Play'),
      timer ? 'pause' : 'play',
      'primary',
    ) +
    '<input aria-label="Replay" type="range" id="step" min="0" max="' +
    g.rows.length +
    '" value="' +
    step +
    '">' +
    btn('step', '+1', '', 'small') +
    '</div></div>'
  );
}
function flow() {
  const g = schemes[idx];
  return (
    '<div class="tools">' +
    picker() +
    btn('caseFrom', T('Создать дело', 'Іс ашу', 'Open case'), 'plus', 'primary', 'scheme') +
    btn('pdf', 'PDF', 'down', '', 'scheme') +
    btn('export', 'CSV', 'down', '', 'scheme') +
    '</div>' +
    (g.type === 'Signal'
      ? '<p>' +
        T(
          'Схем нет. Показан один перевод.',
          'Схема жоқ. Бір аударым көрсетілді.',
          'No pattern, showing one transfer.',
        ) +
        '</p>'
      : '') +
    '<div class="wide">' +
    replay(g) +
    '<div class="card">' +
    head(T('Хронология', 'Уақыт реті', 'Timeline')) +
    '<div class="pad stack" style="max-height:470px;overflow:auto">' +
    g.rows
      .map(
        (r, i) =>
          '<button class="entry between ' +
          (step === i + 1 ? 'sel' : '') +
          '" ' +
          data('detail', r.id) +
          '><span><small>' +
          r.at.slice(11) +
          ' · ' +
          h(r.id) +
          '</small><br>' +
          h(r.a) +
          ' → ' +
          h(r.b) +
          '<br><b>' +
          cash(r.v) +
          '</b></span>' +
          score(r.s) +
          '</button>',
      )
      .join('') +
    '</div></div></div><small>' +
    T(
      'Пересекающиеся цепочки могут содержать одни и те же переводы.',
      'Тізбектердегі аударымдар қайталануы мүмкін.',
      'Overlapping patterns may include the same transfers.',
    ) +
    '</small>'
  );
}
function accountRanking() {
  const q = query.toLowerCase().trim();
  return [...accts.values()]
    .filter((a) => a.s >= riskMin && a.id.toLowerCase().includes(q))
    .sort((a, b) => b.s - a.s || b.peers.size - a.peers.size);
}
function riskList() {
  if (P !== 'risk' || !showAccounts) return pageRows(filtered());
  const rows = accountRanking(),
    n = 15;
  pageN = Math.max(0, Math.min(pageN, Math.ceil(rows.length / n) - 1));
  const header = [
    T('Счёт', 'Шот', 'Account'),
    T('Контрагенты', 'Серіктестер', 'Peers'),
    T('Получено', 'Кіріс', 'Received'),
    T('Отправлено', 'Шығыс', 'Sent'),
    T('Риск', 'Тәуекел', 'Risk'),
    T('Главный признак', 'Негізгі белгі', 'Top reason'),
  ];
  return (
    '<div class="sub delim">' +
    T(
      'Балл счёта равен максимальному баллу его операций. Нажмите на счёт, чтобы открыть паспорт.',
      'Шот балы операциялардың ең жоғары балына тең. Паспортты ашу үшін шотты басыңыз.',
      'Account risk is its maximum transaction score. Click to open a passport.',
    ) +
    '</div><div class="scroll"><table><thead><tr>' +
    header.map((x) => '<th>' + x + '</th>').join('') +
    '</tr></thead><tbody>' +
    rows
      .slice(n * pageN, n * (pageN + 1))
      .map((a) => {
        const r = a.rows.find((r) => r.s === a.s);
        return (
          '<tr tabindex="0" ' +
          data('passport', a.id) +
          '><td class="mint">' +
          h(a.id) +
          '</td><td>' +
          a.peers.size +
          '</td><td>' +
          cash(a.inc) +
          '</td><td>' +
          cash(a.out) +
          '</td><td>' +
          score(a.s) +
          '</td><td>' +
          h(r.why[0]?.[lang + 1] || why(r)) +
          '</td></tr>'
        );
      })
      .join('') +
    '</tbody></table></div><div class="between pad"><span class="sub">' +
    (rows.length ? pageN * n + 1 : 0) +
    ' – ' +
    Math.min((pageN + 1) * n, rows.length) +
    ' / ' +
    fmt(rows.length) +
    '</span><div class="tools">' +
    btn('prev', '←', '', 'small', '', pageN === 0 ? 'disabled' : '') +
    btn('next', '→', '', 'small', '', (pageN + 1) * n >= rows.length ? 'disabled' : '') +
    '</div></div>'
  );
}
