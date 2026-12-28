function live() {
  const rows = R.slice(0, liveN),
    alarms = high(rows);
  return (
    '<div class="hint">' +
    T(
      'Симуляция по времени CSV. Оценки заранее рассчитаны на всём файле.',
      'CSV уақытын ойнату. Балдар бүкіл файл бойынша алдын ала есептелген.',
      'Historical CSV replay. Scores were computed on the entire file.',
    ) +
    '</div><div class="tools">' +
    btn(
      'toggle',
      timer ? T('Пауза', 'Кідіріс', 'Pause') : T('Старт', 'Бастау', 'Start'),
      timer ? 'pause' : 'play',
      'primary',
    ) +
    btn('reset', T('Сброс', 'Қалпына келтіру', 'Reset'), 'reset') +
    select(
      'speed',
      [1, 5, 10, 25, 50].map((n) => [n, n + ' / ' + T('сек', 'сек', 'sec')]),
      speed,
    ) +
    tag(rows.at(-1)?.at || '—') +
    '</div><div class="three">' +
    kpi(names().tx, liveN + ' / ' + R.length, pct(liveN / R.length), C[3]) +
    kpi(T('Тревоги', 'Дабыл', 'Alerts'), alarms.length, '≥ 70', C[2], 'risk') +
    kpi(
      T('Оборот', 'Айналым', 'Volume'),
      short(sum(rows)),
      T('С начала', 'Басынан', 'Cumulative'),
      C[0],
      'wallet',
    ) +
    '</div><div class="card pad stack">' +
    stripe((100 * liveN) / R.length) +
    '<b>' +
    T('Риск последних 100 операций', 'Соңғы 100 операция тәуекелі', 'Risk across last 100 transfers') +
    '</b><div class="trend">' +
    spark(rows.length ? rows.slice(-100).map((r) => r.s) : [0, 0], C[0]) +
    '</div></div><div class="card">' +
    head(T('Последние сигналы', 'Соңғы белгілер', 'Latest alerts')) +
    table(alarms.slice(-5).reverse()) +
    '</div><div class="card">' +
    head(names().tx) +
    table(rows.slice(-12).reverse()) +
    '</div>'
  );
}
function breakdown(r) {
  let v = 0;
  return (
    '<div class="stack"><div class="between"><div><small>' +
    h(r.id) +
    ' · ' +
    r.at +
    '</small><h2>' +
    cash(r.v) +
    '</h2></div><div style="color:' +
    tone(r.s) +
    '" class="heroNum">' +
    r.s +
    ' / 100 <small>' +
    label(r.s) +
    '</small></div></div><div class="tools">' +
    btn('passport', h(r.a), 'acc', 'small', r.a) +
    ' → ' +
    btn('passport', h(r.b), 'acc', 'small', r.b) +
    '<small>' +
    h(r.city) +
    ' · ' +
    h(r.ch) +
    '</small></div>' +
    r.why
      .map((w) => {
        const d = ((100 - v) * w[0]) / 100;
        v += d;
        return (
          '<div class="stack tight"><div class="between"><span>' +
          h(w[lang + 1]) +
          ' <small>× ' +
          w[0] +
          '%</small></span><b class="mint">+' +
          fmt(d) +
          '</b></div>' +
          stripe(d) +
          '</div>'
        );
      })
      .join('') +
    '<p class="sub">' +
    (r.why.length
      ? T(
          'Каждый вес применяется к остатку до 100. Учтены до трёх сильнейших признаков.',
          'Әр салмақ 100-ге дейінгі қалдыққа қолданылады. Ең күшті үш белгі алынады.',
          'Each weight applies to the remaining points to 100. Up to three strongest signals.',
        ) +
        ' ' +
        fmt(v) +
        ' → ' +
        r.s
      : h(why(r))) +
    '</p><div class="row wrap">' +
    tag(T('Без графа и ML', 'Графсыз және ML-сіз', 'No graph or ML') + ' · ' + r.base, C[3]) +
    tag('TRACE · ' + r.s, tone(r.s)) +
    (r.age != null
      ? tag(T('Возраст счёта, дни', 'Шот жасы, күн', 'Account age, days') + ' · ' + r.age, C[4])
      : '') +
    '</div></div>'
  );
}
const statuses = () => [
  T('Новое', 'Жаңа', 'New'),
  T('В работе', 'Жұмыста', 'Review'),
  T('Эскалация', 'Қосымша тексеру', 'Escalated'),
  T('Закрыто', 'Жабық', 'Closed'),
];
const currentCase = () => cases.find((c) => c.id === caseId) || cases[0];
function caseEditor(c) {
  const rows = c.ids.map((x) => byId.get(x)),
    peers = new Set(rows.flatMap((r) => [r.a, r.b]));
  return (
    '<div class="card pad stack"><div class="between"><h2>' +
    h(c.id) +
    '</h2>' +
    tag(statuses()[c.status], C[[3, 1, 2, 0][c.status]]) +
    '</div><label class="field">' +
    T('Название', 'Атауы', 'Title') +
    '<input id="ctitle" maxlength="85" value="' +
    h(c.title) +
    '"></label><div class="tools">' +
    select(
      'status',
      statuses().map((s, i) => [i, s]),
      c.status,
    ) +
    tag(rows.length + ' ' + T('операций', 'операция', 'transfers'), C[3]) +
    tag(peers.size + ' ' + T('счетов', 'шот', 'accounts'), C[4]) +
    '</div><label class="field">' +
    T('Заметки аналитика', 'Сарапшы жазбалары', 'Analyst notes') +
    '<textarea rows="4" maxlength="3000" id="note">' +
    h(c.note) +
    '</textarea></label><div class="tools">' +
    btn('saveCase', T('Сохранить', 'Сақтау', 'Save'), 'log', 'primary') +
    btn('pdf', T('Отчёт PDF', 'PDF есеп', 'PDF report'), 'down', '', 'case') +
    btn('addEvidence', T('Добавить перевод', 'Аударым қосу', 'Add transfer'), 'plus') +
    '</div><div class="scroll" style="max-height:400px">' +
    table(rows, true) +
    '</div></div>'
  );
}
function casePage() {
  const c = currentCase();
  return (
    '<div class="tools">' +
    btn('newCase', T('Новое дело', 'Жаңа іс', 'New case'), 'plus', 'primary') +
    btn(
      'caseExport',
      T('Экспорт дел', 'Істерді сақтау', 'Export cases'),
      'down',
      '',
      '',
      cases.length ? '' : 'disabled',
    ) +
    btn('file', T('Вернуть из JSON', 'JSON ашу', 'Import JSON'), 'load', '', 'cases') +
    '</div><small>' +
    T(
      'Дела привязаны к текущему CSV и вкладке. Экспортируйте JSON перед закрытием.',
      'Істер CSV мен қойындыға байланысты. Жаппас бұрын JSON жүктеңіз.',
      'Cases are scoped to this CSV and browser tab. Export JSON before closing.',
    ) +
    '</small>' +
    (!c
      ? '<div class="card pad stack"><h2>' +
        T('С чего начать', 'Алғашқы қадам', 'Start a review') +
        '</h2>' +
        picker() +
        btn(
          'caseFrom',
          T(
            'Открыть дело по выбранной схеме',
            'Таңдалған схема бойынша іс ашу',
            'Create case from selected pattern',
          ),
          'cases',
          'primary',
          'scheme',
        ) +
        table(ranked.slice(0, 4)) +
        '</div>'
      : '<div class="wide">' +
        caseEditor(c) +
        '<div class="stack"><div class="card pad stack"><h3>' +
        names().cases +
        ' · ' +
        cases.length +
        '</h3>' +
        cases
          .map(
            (x) =>
              '<button ' +
              data('case', x.id) +
              ' class="entry ' +
              (x === c ? 'sel' : '') +
              '"><span class="grow"><small>' +
              h(x.id) +
              ' · ' +
              statuses()[x.status] +
              '</small><br>' +
              h(x.title) +
              '</span>' +
              score(Math.max(...x.ids.map((id) => byId.get(id).s))) +
              '</button>',
          )
          .join('') +
        '</div><div class="card">' +
        head(names().graph) +
        graph(
          c.ids.slice(0, 8).map((x) => byId.get(x)),
          true,
        ) +
        '<div class="pad sub">' +
        Math.min(c.ids.length, 8) +
        ' / ' +
        c.ids.length +
        '</div></div></div></div>')
  );
}
const divide = (a, b) => (b ? a / b : null);
const methodNames = () => ({
  s: 'TRACE Lite',
  r: T('Правила с графом', 'Графы бар ережелер', 'Rules + graph'),
  base: T('Без графа и ML', 'Графсыз және ML-сіз', 'No graph or ML'),
  ml: 'Isolation Forest',
});
const outcome = (r, m = method, t = th) =>
  (r[m] >= (m === 'ml' ? 1 : t) ? 'P' : 'N') + (+D.labels[r.id] ? '1' : '0');
function measures(m = method, t = th) {
  let c = { P1: 0, P0: 0, N1: 0, N0: 0 };
  for (const r of R) c[outcome(r, m, t)]++;
  const { P1: a, P0: b, N1: f, N0: d } = c;
  return {
    ...c,
    precision: divide(a, a + b),
    recall: divide(a, a + f),
    falseShare: divide(b, a + b),
    f1: divide(2 * a, 2 * a + b + f),
    accuracy: divide(a + d, R.length),
  };
}
function lab() {
  const controls =
    '<div class="tools">' +
    btn(
      'sample',
      T('Открыть тест · 1 308', 'Сынақты ашу · 1 308', 'Load benchmark · 1,308'),
      'lab',
      'primary',
      'lab',
    ) +
    btn('file', T('Загрузить разметку', 'Белгілерді жүктеу', 'Upload labels'), 'load', '', 'labels') +
    btn('export', T('Шаблон разметки', 'Белгі үлгісі', 'Label template'), 'down', '', 'template') +
    '</div>';
  if (!D.labels)
    return (
      '<section class="card pad intro stack"><span class="over mint">Accuracy Lab</span><h2>' +
      T(
        'Для этого файла нет эталонных ответов',
        'Бұл файлда эталон белгілері жоқ',
        'No reference labels for this file',
      ) +
      '</h2><p>' +
      T(
        'Откройте независимый от конкурсного CSV синтетический тест или загрузите проверенную разметку всех операций. Ответы организаторов скрыты.',
        'Синтетикалық сынақты ашыңыз немесе барлық операцияның белгісін жүктеңіз. Қазылардың жауабы жасырын.',
        'Load a separate synthetic benchmark or import verified labels for every row. Jury labels are hidden.',
      ) +
      '</p>' +
      controls +
      '<code>transaction_id,label  ·  1 = ' +
      T('проверить', 'тексеру', 'review') +
      '  ·  0 = ' +
      T('обычная', 'қалыпты', 'ordinary') +
      '</code></section><div class="three">' +
      kpi(names().tx, fmt(R.length), 'CSV') +
      kpi(names().risk, high(R).length, '≥ 70', C[2], 'risk') +
      kpi('F1', '—', T('Нет разметки', 'Белгі жоқ', 'No labels'), C[3], 'lab') +
      '</div>'
    );
  const c = measures(),
    ms = methodNames(),
    kinds = {
      P1: 'TP · ' + T('Найдено', 'Табылды', 'Correct alerts'),
      P0: 'FP · ' + T('Ложные тревоги', 'Жалған дабыл', 'False alerts'),
      N1: 'FN · ' + T('Пропуски', 'Өткізіп алды', 'Missed'),
      N0: 'TN · ' + T('Верно сняты', 'Дұрыс теріс', 'Correct negatives'),
    };
  const mrows = R.filter((r) => filter === 'all' || outcome(r) === filter);
  return (
    '<div class="hint">' +
    (D.sample === 'lab' && !D.customLabels
      ? T(
          'Синтетический тест. Четыре серии, в каждой есть обычные переводы, возвраты и пять типов сценариев риска. Это не оценка жюри.',
          'Синтетикалық сынақ. Төрт топта қалыпты аударымдар, қайтарымдар және бес тәуекел сценарийі бар. Қазылар бағасы бөлек.',
          'Synthetic benchmark. Four cohorts with ordinary transfers, refunds and five risk scenarios. Jury results are unknown.',
        )
      : T('Проверка по загруженным меткам', 'Жүктелген белгілер', 'Using supplied reference labels')) +
    '</div><div class="tools">' +
    select('method', Object.entries(ms), method) +
    (method === 'ml'
      ? tag('Isolation Forest · 3%')
      : '<label>' +
        T('Порог', 'Шек', 'Threshold') +
        ' <b class="mint" id="cut">' +
        th +
        '</b></label><input type="range" min="0" max="100" id="threshold" value="' +
        th +
        '">') +
    btn('official', T('Порог жюри · 70', 'Қазылар шегі · 70', 'Jury cutoff · 70'), 'reset', 'small') +
    btn('export', 'CSV', 'down', '', 'metrics') +
    btn('pdf', 'PDF · ≥ 70', 'down', '', 'all') +
    '</div>' +
    '<div class="four">' +
    kpi(T('Точность', 'Дәлдік', 'Precision'), pct(c.precision), 'TP / (TP + FP)', C[0], 'lab') +
    kpi(T('Полнота', 'Толықтық', 'Recall'), pct(c.recall), 'TP / (TP + FN)', C[3], 'search') +
    kpi('F1', pct(c.f1), '2TP / (2TP + FP + FN)', C[4], 'live') +
    kpi(T('Ложные тревоги', 'Жалған дабыл', 'False share'), pct(c.falseShare), 'FP / (TP + FP)', C[2], 'risk') +
    '</div>' +
    '<div class="two"><div class="card">' +
    head(T('Сравнение методов', 'Әдістерді салыстыру', 'Method comparison')) +
    '<div class="scroll"><table><thead><tr><th>' +
    T('Метод', 'Әдіс', 'Method') +
    '</th><th>Precision</th><th>Recall</th><th>F1</th><th>FP</th><th>FN</th></tr></thead><tbody>' +
    Object.entries(ms)
      .map(([m, n]) => {
        let z = measures(m);
        return (
          '<tr ' +
          data('method', m) +
          '><td class="' +
          (m === method ? 'mint' : '') +
          '">' +
          n +
          '</td><td>' +
          pct(z.precision) +
          '</td><td>' +
          pct(z.recall) +
          '</td><td>' +
          pct(z.f1) +
          '</td><td>' +
          z.P0 +
          '</td><td>' +
          z.N1 +
          '</td></tr>'
        );
      })
      .join('') +
    '</tbody></table></div><p class="pad sub">' +
    T(
      'Модель ищет выбросы на этом же CSV без меток. Для неё порог не применяется. У правил без графа потолок 66 баллов. Прочерк означает деление на ноль.',
      'Модель осы CSV файлында белгілерсіз ауытқуды іздейді. Шек оған қолданылмайды. Графсыз шекті балл 66. Сызықша нөлге бөлуді білдіреді.',
      'Isolation Forest fits this same unlabeled CSV and uses its own cutoff. Simple rules cap at 66. A dash means an undefined ratio.',
    ) +
    '</p></div>' +
    '<div class="card pad stack"><h3>' +
    T('Матрица ошибок', 'Қателер матрицасы', 'Confusion matrix') +
    '</h3><div class="matrix">' +
    Object.entries(kinds)
      .map(
        ([k, n]) =>
          '<button ' +
          data('filter', k) +
          ' style="color:' +
          (['P1', 'N0'].includes(k) ? C[0] : C[2]) +
          ';' +
          (filter === k ? 'border-color:currentColor' : '') +
          '"><b>' +
          c[k] +
          '</b>' +
          n +
          '</button>',
      )
      .join('') +
    '</div></div></div>' +
    evidenceLab() +
    '<div class="card" id="mistakes">' +
    head(
      (kinds[filter] || names().tx) + ' · ' + mrows.length,
      btn('filter', T('Все', 'Барлығы', 'All'), '', '', 'all'),
    ) +
    '<p class="sub delim">' +
    T(
      'В столбце риска всегда показана оценка TRACE. Для разбора нажмите на операцию.',
      'Тәуекел бағанында TRACE балы көрсетілген. Операцияны басыңыз.',
      'The score column always shows TRACE. Select a transfer to inspect it.',
    ) +
    '</p>' +
    pageRows(mrows, true, true) +
    '</div>' +
    controls
  );
}
function demo() {
  const g = schemes[idx],
    top = g.rows.slice().sort(byRisk)[0],
    series = g.rows,
    who = series[0].b;
  const steps = [
    T('Найти сигнал', 'Белгіні табу', 'Detect'),
    T('Проследить деньги', 'Ақша жолы', 'Trace funds'),
    T('Объяснить балл', 'Балды түсіндіру', 'Explain risk'),
    T('Проверить точность', 'Сапаны тексеру', 'Validate'),
    T('Оформить выводы', 'Есеп жасау', 'Report'),
  ];
  const body = [
    '<div class="card">' +
      head(kind(g.type) + ' · ' + series.length, tag(series[0].at.slice(0, 10))) +
      routeStats(g) +
      table(series) +
      '</div>',
    replay(g),
    '<div class="card pad stack">' +
      breakdown(top) +
      offline(who) +
      btn('demoAI', names().ai + ' · ' + h(who), 'ai') +
      '</div>',
    demoLab(),
    '<div class="card pad stack"><h2>' +
      kind(g.type) +
      ' · ' +
      h(top.id) +
      '</h2><p>' +
      h(why(top)) +
      '</p><p>' +
      notice() +
      '</p><div class="tools">' +
      btn('caseFrom', names().cases, 'plus', '', 'scheme') +
      btn('pdf', T('Итоговый PDF', 'Қорытынды PDF', 'Executive PDF'), 'down', 'primary', 'scheme') +
      '</div></div>',
  ][demoStep];
  return (
    '<div class="card intro pad stack"><div class="tools">' +
    tag(demoStep + 1 + ' / 5') +
    '<h2>' +
    steps[demoStep] +
    '</h2></div><div class="row">' +
    steps.map((x, i) => '<span class="step ' + (i <= demoStep ? 'on' : '') + '"></span>').join('') +
    '</div><div class="between wrap">' +
    picker() +
    '<div class="tools">' +
    btn('demo', '←', '', '', -1, demoStep === 0 ? 'disabled' : '') +
    btn('demo', demoStep === 4 ? T('Сначала', 'Қайта', 'Restart') : steps[demoStep + 1], 'next', 'primary', 1) +
    '</div></div></div>' +
    body
  );
}
function reports() {
  if (window.PREVIEW)
    return (
      '<div class="card pad stack"><h2>QUATATHON · PDF</h2><p>transactions.csv + Accuracy Lab</p>' +
      btn('dossier', 'PDF', 'down', 'primary') +
      btn('export', 'results.csv · ' + h(D.name), 'down', '', 'jury') +
      btn('export', 'Excel CSV', 'down', '', 'all') +
      '</div>'
    );
  return (
    '<div class="card intro pad stack"><div class="over mint">Executive Report</div><h2>' +
    T('Итог расследования', 'Тергеу қорытындысы', 'Investigation summary') +
    '</h2><p>' +
    T(
      'Граф, ключевые операции, объяснение риска и план проверки. Для сохранённого дела в отчёт войдут заметки.',
      'Граф, маңызды аударымдар, тәуекел себептері және тексеру жоспары. Іс жазбалары есепке кіреді.',
      'Graph, key transfers, risk evidence and review steps. Case reports include saved notes.',
    ) +
    '</p><div class="tools">' +
    btn('pdf', T('По всему CSV', 'Бүкіл CSV', 'Full analysis'), 'down', 'primary', 'all') +
    btn('pdf', T('По схеме', 'Схема', 'Pattern'), 'down', '', 'scheme') +
    picker() +
    '</div><div class="tools">' +
    accountPick() +
    btn('pdf', names().acc + ' · PDF', 'down', '', 'account') +
    btn('export', 'CSV', 'down', '', 'account') +
    '</div>' +
    (cases.length
      ? '<div class="tools">' +
        select(
          'case',
          cases.map((c) => [c.id, c.title]),
          caseId,
        ) +
        btn('pdf', T('Дело · PDF', 'Іс · PDF', 'Case PDF'), 'down', '', 'case') +
        '</div>'
      : '') +
    '</div>' +
    '<div class="card pad stack"><div class="between wrap"><h2>QUATATHON · PDF</h2>' +
    tag('RU · 4 ' + T('страницы', 'бет', 'pages')) +
    '</div><p>' +
    T(
      'Включает конкурсный CSV, методику, синтетический тест и инструкцию запуска. Для сдачи добавьте роли команды, по одной в строке.',
      'Байқау деректері, әдіс, синтетикалық сынақ және іске қосу нұсқаулығы. Команда рөлдерін бөлек жолдарға жазыңыз.',
      'Uses the organizer CSV, method, synthetic test and setup guide. Enter one team role per line for submission.',
    ) +
    '</p><textarea id="team" rows="4" maxlength="430" placeholder="' +
    T(
      'До пяти строк, до 85 знаков в строке',
      '5 жолға дейін, әр жолда 85 таңба',
      'Up to five lines, 85 characters each',
    ) +
    '"></textarea>' +
    btn('dossier', T('Скачать PDF для жюри', 'Қазыларға PDF жүктеу', 'Download jury PDF'), 'down', 'block') +
    '</div>' +
    '<div class="card pad stack"><h2>' +
    T('Выгрузки', 'Экспорт', 'Exports') +
    '</h2><div class="tools">' +
    btn('export', 'results.csv', 'down', 'primary', 'jury') +
    btn('export', 'Excel CSV', 'down', '', 'all') +
    btn('export', names().risk + ' · ' + marked.length, 'down', '', 'marked', marked.length ? '' : 'disabled') +
    '</div><small>' +
    T(
      'results.csv содержит ID и баллы активного CSV. Для сдачи выберите файл организаторов.',
      'results.csv ағымдағы файлдың ID мен балдарын қамтиды. Қазылар үшін бастапқы файлды таңдаңыз.',
      'results.csv uses the active dataset. Select the original for submission.',
    ) +
    '</small></div>'
  );
}
function offline(id) {
  const a = accts.get(id),
    r = a.rows.slice().sort(byRisk)[0];
  return (
    '<div class="hint pre"><b>' +
    T('Локальная справка по правилам', 'Ережелер бойынша анықтама', 'Offline rule summary') +
    ' · ' +
    h(id) +
    '</b><br>' +
    T('Операций', 'Операциялар', 'Transfers') +
    ' · ' +
    a.rows.length +
    '　≥ 70 · ' +
    high(a.rows).length +
    '　' +
    T('Контрагенты', 'Серіктестер', 'Peers') +
    ' · ' +
    a.peers.size +
    '<br>' +
    h(r.id) +
    ' · ' +
    r.s +
    '/100 — ' +
    h(why(r)) +
    '<br>' +
    notice() +
    '</div>'
  );
}
function assistant() {
  if (window.PREVIEW) return '<div class="card pad stack">' + accountPick() + offline(A) + '</div>';
  return (
    '<div class="card pad stack">' +
    accountPick() +
    offline(A) +
    '<div class="sep"></div><div class="between wrap"><h2>Google Gemini</h2><a href="https://aistudio.google.com/apikey" rel="noopener noreferrer" target="_blank">Google AI Studio ↗</a></div><label class="field">' +
    T('Вопрос', 'Сұрақ', 'Question') +
    '<textarea id="question" rows="3" maxlength="1500">' +
    T(
      'Какие связанные операции стоит проверить и почему?',
      'Қандай операцияларды тексеру керек және неге?',
      'Which linked transfers warrant review and why?',
    ) +
    '</textarea></label><div class="tools"><input class="grow" autocomplete="off" id="token" type="password" placeholder="Gemini API key"><input class="grow" id="model" value="gemini-3.5-flash"></div><label class="check"><input type="checkbox" id="consent">' +
    T(
      'Разрешаю отправить в Gemini вопрос и признаки до 20 учебных переводов, включая ID, направление, сумму и риск. Возможна оплата.',
      'Gemini-ге сұрақты және 20 оқу аударымының ID, бағыт, сома және тәуекел белгілерін жіберуге келісемін. Ақылы болуы мүмкін.',
      'I allow Gemini to receive my question and features for up to 20 synthetic transfers including ID, direction, amount and risk. Charges may apply.',
    ) +
    '</label>' +
    btn('ask', T('Спросить Gemini', 'Gemini-ден сұрау', 'Ask Gemini'), 'ai', 'primary') +
    '<div id="answer" class="pre">' +
    h(aiText) +
    '</div></div>'
  );
}
function audit() {
  return (
    '<div class="hint">' +
    T(
      'Локальная хеш-цепочка SHA-256 для текущего сеанса. Перед закрытием сохраните JSON. Проверка не выявит полную замену журнала.',
      'Осы сеанстың SHA-256 тізбегі. Жаппас бұрын JSON сақтаңыз. Толық ауыстыру анықталмайды.',
      'Session SHA-256 chain. Export JSON before closing. Cannot independently detect complete rewrites.',
    ) +
    '</div><div class="tools">' +
    btn('audit', T('Сохранить снимок', 'Нәтижені сақтау', 'Record snapshot'), 'plus', 'primary') +
    btn('export', 'JSON', 'down', '', 'audit') +
    btn('file', T('Проверить и открыть', 'Тексеру', 'Verify and open'), 'log', '', 'audit') +
    '</div>' +
    (!ledger.length
      ? '<p>' + T('Журнал пуст', 'Журнал бос', 'No events') + '</p>'
      : ledger
          .slice()
          .reverse()
          .map(
            (x) =>
              '<div class="card pad stack"><div class="between"><b class="mint">#' +
              x.index +
              ' · ' +
              h(x.event.kind) +
              ' ' +
              h(x.event.item) +
              '</b><small>' +
              h(x.utc) +
              '</small></div><div class="mono pre sub">' +
              h(x.previous) +
              ' → <span class="mint">' +
              h(x.hash) +
              '</span></div></div>',
          )
          .join(''))
  );
}
function tools() {
  let s = 0;
  sim.forEach((w) => (s += ((100 - s) * w) / 100));
  return (
    '<div class="half"><div class="card pad stack"><h2>' +
    T('Диагностика', 'Диагностика', 'Diagnostics') +
    '</h2><p>' +
    D.rawCount +
    ' → ' +
    R.length +
    ' · ' +
    names().tx +
    '</p><span class="pre sub">SHA-256 · ' +
    D.hash +
    '</span>' +
    btn('motion', T('Анимации', 'Анимация', 'Motion') + ' · ' + (motion ? 'ON' : 'OFF'), 'tune') +
    '</div><div class="card pad stack"><h2>' +
    T('Симулятор риска', 'Тәуекел симуляторы', 'Risk simulator') +
    ' · ' +
    Math.round(s) +
    '</h2>' +
    sim
      .map(
        (v, i) =>
          '<label class="row">' +
          [kind('Chain'), T('Сумма', 'Сома', 'Amount'), T('Ночь', 'Түн', 'Night')][i] +
          '<input class="sim" type="range" data-index="' +
          i +
          '" value="' +
          v +
          '">' +
          v +
          '</label>',
      )
      .join('') +
    btn('simReset', T('Сбросить веса', 'Қайтару', 'Reset weights'), 'reset') +
    '<small>' +
    T('Не меняет баллы CSV', 'CSV балдары өзгермейді', 'No effect on CSV scores') +
    '</small></div></div><div class="card pad stack"><h2>' +
    T('Группы счетов', 'Шот топтары', 'Account groups') +
    ' · Louvain</h2>' +
    D.communities
      .map(
        (g, i) =>
          '<details><summary>#' +
          (i + 1) +
          ' · ' +
          g.length +
          '</summary><div class="tools gap">' +
          g.map((id) => btn('passport', h(id), '', 'small', id)).join('') +
          '</div></details>',
      )
      .join('') +
    '</div><div class="card">' +
    head(T('Отмечено', 'Белгіленді', 'Review queue'), btn('export', 'CSV', 'down', '', 'marked')) +
    pageRows(R.filter((r) => marked.includes(r.id))) +
    '</div>'
  );
}
function routeStats(g) {
  const rows = g.rows,
    src = rows[0].a,
    dst = rows.at(-1).b;
  const inc = sum(rows.filter((r) => r.b === dst)),
    out = sum(rows.filter((r) => r.a === src));
  const duration =
    Date.parse(rows.at(-1).at.replace(' ', 'T') + 'Z') - Date.parse(rows[0].at.replace(' ', 'T') + 'Z');
  const time =
    Math.floor(duration / 60000) +
    ' ' +
    T('мин', 'мин', 'min') +
    ' ' +
    Math.floor((duration % 60000) / 1000) +
    ' ' +
    T('сек', 'сек', 'sec');
  const stats = [
    [T('Отправлено', 'Жіберілді', 'Sent') + ' · ' + src, cash(out)],
    [T('Получено', 'Алынды', 'Received') + ' · ' + dst, cash(inc)],
    [T('Доля суммы', 'Сома үлесі', 'Retained'), pct(inc / out)],
    [T('Время пути', 'Өту уақыты', 'Elapsed'), time],
  ];
  return (
    '<div class="route">' +
    stats.map(([title, value]) => '<div><small>' + h(title) + '</small><b>' + value + '</b></div>').join('') +
    '</div>'
  );
}
function demoLab() {
  const c = D.labels ? measures('s', 70) : D.reference;
  if (!c) return jump('lab');
  return (
    '<div class="stack"><div class="hint">' +
    (D.labels
      ? D.sample === 'lab' && !D.customLabels
        ? T('Активный синтетический тест', 'Синтетикалық сынақ', 'Synthetic test')
        : T('Разметка пользователя', 'Пайдаланушы белгілері', 'User-provided labels')
      : T(
          'Метки текущего файла неизвестны. Ниже отдельный синтетический тест из 1 308 операций.',
          'Ағымдағы файлда белгі жоқ. Төменде 1 308 операциядан тұратын бөлек сынақ.',
          'Current data has no labels. Results below use a separate 1,308-transfer synthetic test.',
        )) +
    ' · TRACE ≥ 70</div><div class="four">' +
    kpi('Precision', pct(c.precision), 'TP · ' + c.P1, C[0], 'lab') +
    kpi('Recall', pct(c.recall), 'FN · ' + c.N1, C[3], 'search') +
    kpi('F1', pct(c.f1), 'TN · ' + fmt(c.N0), C[4], 'live') +
    kpi(T('Ложные тревоги', 'Жалған дабыл', 'False alerts'), pct(c.falseShare), 'FP · ' + c.P0, C[2], 'risk') +
    '</div>' +
    '<p class="sub">' +
    T(
      'Возможная ошибка — быстрый возврат покупки выглядит как цикл. При паузах более часа алгоритм может пропустить цепочку.',
      'Төлемді тез қайтару циклге ұқсайды. Үзіліс бір сағаттан асса, тізбек анықталмауы мүмкін.',
      'A fast refund can look like a cycle. Gaps over an hour may hide relays.',
    ) +
    '</p>' +
    jump('lab', names().lab) +
    '</div>'
  );
}
function evidenceLab() {
  const m = method === 'ml' ? 's' : method;
  const sequence = Array.from({ length: 101 }, (_, x) => measures(m, x));
  const line = (key, color) =>
    '<path d="' +
    sequence
      .map((c, x) =>
        c[key] == null
          ? ''
          : (!x || sequence[x - 1][key] == null ? 'M' : 'L') + (24 + x * 4.9) + ' ' + (168 - 142 * c[key]),
      )
      .join(' ') +
    '" stroke="' +
    color +
    '" fill="none" stroke-width="2.5" stroke-linejoin="round" class="draw" pathLength="1"/>';
  const graph =
    '<div class="card pad stack"><div class="between wrap"><h3>' +
    T('Как влияет порог', 'Шек әсері', 'Threshold sensitivity') +
    '</h3>' +
    tag(methodNames()[m]) +
    '</div><div class="tools">' +
    tag('Precision') +
    tag('Recall', C[3]) +
    tag('F1', C[4]) +
    '</div><svg viewBox="0 0 535 200" class="curves">' +
    [0, 0.5, 1]
      .map(
        (v) =>
          '<line x1="24" x2="514" y1="' +
          (168 - 142 * v) +
          '" y2="' +
          (168 - 142 * v) +
          '" stroke="#28425d" /><text fill="#91a8c0" x="7" y="' +
          (172 - 142 * v) +
          '">' +
          v +
          '</text>',
      )
      .join('') +
    line('precision', C[0]) +
    line('recall', C[3]) +
    line('f1', C[4]) +
    '<path d="M' +
    (24 + 4.9 * th) +
    ' 15v154" stroke="#fff" stroke-dasharray="4 3"/>' +
    [0, 20, 40, 60, 80, 100]
      .map((n) => '<text fill="#b7cbe3" x="' + (24 + 4.9 * n) + '" y="192">' + n + '</text>')
      .join('') +
    '<text x="' +
    (24 + 4.9 * th) +
    '" y="12" fill="#fff">' +
    th +
    '</text></svg><div class="tools">' +
    [40, 55, 70, 80, 90].map((n) => btn('cutoff', '≥ ' + n, '', th === n ? 'sel small' : 'small', n)).join('') +
    '</div><small>' +
    T(
      'Порог меняется только в лаборатории. Файл для жюри содержит исходные баллы.',
      'Шек тек зертханада өзгереді. Қазылар файлы бастапқы балдарды сақтайды.',
      'Cutoff only affects the lab. The jury export keeps original scores.',
    ) +
    '</small></div>';
  const scenarios = {
    relay: T('Цепочка', 'Тізбек', 'Relay'),
    loop: T('Цикл', 'Цикл', 'Loop'),
    split: T('Разветвление', 'Тармақталу', 'Split and merge'),
    slow_relay: T('Длинные паузы', 'Ұзақ үзіліс', 'Slow relay'),
    lossy_relay: T('Потери суммы', 'Сома азаюы', 'Lossy relay'),
    refund: T('Возвраты', 'Қайтарым', 'Refunds'),
    payroll: T('Выплаты', 'Төлемдер', 'Payroll'),
    background: T('Прочие', 'Басқасы', 'Other'),
  };
  const c = measures(),
    overall = tag('Accuracy · ' + pct(c.accuracy), C[3]);
  const intro =
    '<div class="card pad stack"><div class="between wrap"><h3>' +
    T('Сигналы по группам', 'Топтардағы дабыл', 'Alerts by group') +
    '</h3>' +
    overall +
    '</div>';
  if (D.scenarios && Object.keys(D.scenarios).length) {
    return (
      '<div class="half">' +
      graph +
      intro +
      Object.entries(scenarios)
        .map(([k, n]) => {
          const rows = R.filter((r) => D.scenarios[r.id] === k),
            found = rows.filter((r) => outcome(r)[0] === 'P').length,
            positive = D.labels[rows[0].id];
          return (
            '<div class="cohort"><span>' +
            n +
            '</span>' +
            stripe((found / rows.length) * 100, positive ? C[0] : C[2]) +
            '<b>' +
            found +
            ' / ' +
            fmt(rows.length) +
            '</b></div>'
          );
        })
        .join('') +
      '<small>' +
      T(
        'Тревоги / все переводы сценария. Первые пять групп требуют проверки. В последних трёх тревоги ложные.',
        'Дабылдар / топтағы барлық аударым. Алғашқы бес топ тексеріледі, соңғы үшеуінде дабыл жалған.',
        'Alerts / transfers in group. The first five warrant review. In the last three all alerts are false.',
      ) +
      '</small></div></div>'
    );
  }
  return (
    '<div class="half">' +
    graph +
    intro +
    '<b>Label 1 · ' +
    (c.P1 + c.N1) +
    '</b>' +
    stripe(c.recall * 100) +
    '<b>Label 0 · ' +
    (c.P0 + c.N0) +
    '</b>' +
    stripe(100 * (divide(c.P0, c.P0 + c.N0) || 0), C[2]) +
    '<small>' +
    T('Доля тревог внутри каждого класса.', 'Әр кластағы дабыл үлесі.', 'Alert share within each class.') +
    '</small></div></div>'
  );
}
