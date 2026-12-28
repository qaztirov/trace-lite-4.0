let timeout, pendingTimeout;
function show(title, body) {
  modal.innerHTML =
    '<div class="stack"><div class="between"><h2>' +
    title +
    '</h2>' +
    btn('close', '', 'close', 'ghost') +
    '</div>' +
    body +
    '</div>';
  if (!modal.open) modal.showModal();
  modal.scrollTop = 0;
}
function toast(msg) {
  const box = $('#toast');
  box.textContent = msg;
  box.style.display = 'block';
  clearTimeout(timeout);
  timeout = setTimeout(() => (box.style.display = 'none'), 5200);
}
const errMsg = (key, status) =>
  ({
    labels: T(
      'Нужна разметка всех ID без повторов. Колонки transaction_id, label. Только 0 и 1.',
      'Барлық ID бір рет берілуі керек. transaction_id, label. Тек 0 және 1.',
      'Provide each ID exactly once in transaction_id,label with 0 or 1.',
    ),
    oversize: T('Файл больше 12 МБ.', 'Файл 12 МБ-тан үлкен.', 'File exceeds 12 MB.'),
    dense: T(
      'Слишком много пересекающихся маршрутов. Выберите меньший временной интервал.',
      'Өте көп байланыс. Қысқа кезең таңдаңыз.',
      'Too many overlapping paths. Select a shorter period.',
    ),
    rows: T(
      'Нужно от 1 до 10 000 строк и не больше 125 столбцов.',
      '1–10 000 жол және 125 бағанға дейін.',
      'Use 1 to 10,000 rows and up to 125 columns.',
    ),
    csv: T(
      'Проверьте разделитель, даты, ID и положительные суммы. Все обязательные поля нужно сопоставить один раз.',
      'Бөлгішті, күнді, ID және оң сомаларды тексеріңіз. Әр міндетті бағанды бір рет таңдаңыз.',
      'Check delimiters, dates, unique IDs and positive amounts. Map each required column once.',
    ),
    length: T('Поле длиннее 120 символов.', 'Өріс 120 таңбадан ұзын.', 'Field exceeds 120 characters.'),
    range: T(
      'Проверьте суммы и возраст счёта.',
      'Соманы және шот жасын тексеріңіз.',
      'Check amounts and account age.',
    ),
    stale: T(
      'Файл изменён. Обновите страницу.',
      'Файл өзгерді. Бетті жаңартыңыз.',
      'Dataset changed. Reload the page.',
    ),
    integrity: T(
      'Файл повреждён, устарел или относится к другому CSV.',
      'Файл бүлінген немесе басқа CSV-ге тиесілі.',
      'Invalid file, older revision or wrong dataset.',
    ),
    consent: T(
      'Введите личный ключ и подтвердите передачу учебных данных.',
      'Жеке кілтті енгізіп, келісім беріңіз.',
      'Enter your API key and confirm consent.',
    ),
    http:
      'Gemini · HTTP ' +
      status +
      ' · ' +
      (status === 429
        ? T('Лимит запросов', 'Сұрау шегі', 'Rate limit')
        : T('Проверьте ключ и модель', 'Кілт пен модельді тексеріңіз', 'Check key and model')),
    network: T(
      'Gemini недоступен. Выше есть локальная справка.',
      'Gemini қолжетімсіз. Жоғарыда жергілікті анықтама бар.',
      'Gemini unavailable. See the local summary above.',
    ),
  })[key] ||
  T(
    'Не удалось выполнить действие. Проверьте файл и повторите.',
    'Әрекет орындалмады. Қайталаңыз.',
    'Could not complete action. Check the file and retry.',
  );
const post = (type, args) =>
  parent.postMessage({ isStreamlitMessage: true, type: 'streamlit:' + type, ...args }, '*');
function send(cmd, args = {}) {
  if (request) {
    toast(T('Дождитесь завершения операции', 'Күте тұрыңыз', 'Please wait for the operation to finish'));
    return;
  }
  if (cmd !== 'audit') modal.close();
  if (window.PREVIEW) {
    if (cmd === 'dossier' && !args.team) {
      download(
        'TRACE-QUATATHON.pdf',
        Uint8Array.from(atob(window.DOSSIER), (c) => c.charCodeAt(0)),
        'application/pdf',
      );
      return;
    }
    if (cmd === 'sample') {
      start(PREVIEW[args.sample]);
      nav(args.sample === 'lab' ? 'lab' : 'home');
      return;
    }
    if (cmd === 'audit' && args.kind !== 'snapshot') return;
    show(
      'TRACE Lite · 4.2',
      T(
        'Для этого действия запустите полную версию из ZIP.',
        'Ол үшін ZIP ішіндегі толық нұсқаны іске қосыңыз.',
        'Run the full app from the ZIP for this action.',
      ),
    );
    return;
  }
  request = Date.now() + '-' + ++seq;
  if (cmd !== 'audit') {
    $('#busy').hidden = false;
    $('#busy').textContent = cmd === 'ask' ? 'Gemini…' : T('Обработка…', 'Өңделуде…', 'Processing…');
  }
  pendingTimeout = setTimeout(() => {
    request = null;
    $('#busy').hidden = true;
    toast(errMsg('stale'));
  }, 75000);
  post('setComponentValue', { dataType: 'json', value: { ...args, cmd, req: request, hash: D.hash, lang } });
}
function render({ dataset, reply, ledger: chain }) {
  if (!dataset) return;
  if (!D) {
    start(dataset);
    ledger = chain || [];
    draw(true);
    return;
  }
  if (!request || request !== reply?.req) return;
  clearTimeout(pendingTimeout);
  request = null;
  $('#busy').hidden = true;
  if (reply.error) {
    const message = errMsg(reply.error, reply.status);
    if (reply.cmd === 'ask' && P === 'ai') {
      $('#answer').textContent = message;
      aiText = message;
    } else if (reply.cmd === 'apply' && mapping) showMapping(message);
    else toast(message);
    return;
  }
  if (reply.changed) {
    mapping = null;
    start(dataset);
    ledger = chain || [];
    nav(D.sample === 'lab' ? 'lab' : 'home');
  }
  if (reply.labeled) {
    D = dataset;
    filter = 'all';
    th = 70;
    method = 's';
    nav('lab');
  }
  if (reply.columns) {
    mapping = reply;
    showMapping();
  }
  if (reply.pdf) {
    const bytes = Uint8Array.from(atob(reply.pdf), (x) => x.charCodeAt(0));
    download(reply.cmd === 'dossier' ? 'TRACE-QUATATHON.pdf' : 'TRACE-Executive.pdf', bytes, 'application/pdf');
  }
  if (reply.answer) {
    aiText =
      T(
        'Черновик Gemini. Сверьте выводы с CSV.',
        'Gemini жобасы. CSV-мен салыстырыңыз.',
        'Gemini draft. Check against the CSV.',
      ) +
      '\n\n' +
      reply.answer;
    if (P === 'ai') $('#answer').textContent = aiText;
  }
  if (reply.chain) {
    ledger = reply.chain;
    if (P === 'log') {
      draw();
      toast(T('Цепочка проверена', 'Тізбек тексерілді', 'Chain verified'));
    }
  }
}
function download(name, contents, type = 'application/json') {
  const a = document.createElement('a');
  const url = URL.createObjectURL(new Blob([contents], { type }));
  a.href = url;
  a.download = name;
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 20000);
}
function csv(name, rows, strict = false) {
  const cell = (x) => {
    let v = String(x ?? '');
    if (!strict && typeof x === 'string' && /^\s*[=+@\-\t\r]/.test(v)) v = "'" + v;
    return /[",\r\n]/.test(v) ? '"' + v.replaceAll('"', '""') + '"' : v;
  };
  download(
    name,
    (strict ? '' : '\uFEFF') + rows.map((r) => r.map(cell).join(',')).join('\n') + '\n',
    'text/csv;charset=utf-8',
  );
}
function selected(v) {
  if (v === 'case') return currentCase().ids.map((id) => byId.get(id));
  if (v === 'scheme') return schemes[idx].rows;
  if (v === 'account') return accts.get(A).rows;
  if (v === 'marked') return marked.map((id) => byId.get(id));
  if (v === 'filtered') return filtered();
  if (v === 'city') return cityRows.find((g) => g.id === chosen).rows;
  return R;
}
function exportFile(v) {
  if (v === 'filtered' && P === 'risk' && showAccounts)
    return csv('TRACE-accounts.csv', [
      ['account', 'received', 'sent', 'peers', 'risk_score', 'highest_transaction', 'reasons'],
      ...accountRanking().map((a) => {
        const r = a.rows.find((x) => x.s === a.s);
        return [a.id, a.inc, a.out, a.peers.size, a.s, r.id, why(r)];
      }),
    ]);
  if (v === 'audit') return download('TRACE-audit.json', JSON.stringify(ledger, null, 2));
  if (v === 'template') return csv('labels.csv', [['transaction_id', 'label'], ...R.map((r) => [r.id, ''])], true);
  if (v === 'jury')
    return csv(
      'results.csv',
      [
        ['transaction_id', 'risk_score'],
        ...R.map((r) => [r.id, r.s]).sort(([a], [b]) => (a < b ? -1 : a > b ? 1 : 0)),
      ],
      true,
    );
  if (v === 'metrics')
    return csv('TRACE-validation.csv', [
      [
        'transaction_id',
        'label',
        'method',
        'threshold',
        'value',
        'predicted',
        'outcome',
        'scenario',
        'trace_score',
        'rules_score',
        'simple_score',
        'ml_flag',
      ],
      ...R.map((r) => [
        r.id,
        D.labels[r.id],
        method,
        method === 'ml' ? 1 : th,
        r[method],
        +(outcome(r)[0] === 'P'),
        { P1: 'TP', P0: 'FP', N1: 'FN', N0: 'TN' }[outcome(r)],
        D.scenarios?.[r.id],
        r.s,
        r.r,
        r.base,
        r.ml,
      ]),
    ]);
  csv('TRACE-' + v + '.csv', [
    [
      'transaction_id',
      'timestamp',
      'sender_account',
      'receiver_account',
      'amount',
      'city',
      'channel',
      'risk_score',
      'reasons',
    ],
    ...selected(v).map((r) => [r.id, r.at, r.a, r.b, r.v, r.city, r.ch, r.s, why(r)]),
  ]);
}
function showMapping(error = '') {
  const { columns, preview, count } = mapping;
  const namesMap = [
    T('ID операции', 'Операция ID', 'Transaction ID'),
    T('Дата и время', 'Күні мен уақыты', 'Timestamp'),
    T('Отправитель', 'Жіберуші', 'Sender'),
    T('Получатель', 'Алушы', 'Receiver'),
    T('Сумма, ₸', 'Сома, ₸', 'Amount, ₸'),
    T('Канал', 'Арна', 'Channel'),
    T('Город', 'Қала', 'City'),
    T('Возраст счёта, дни', 'Шот жасы, күн', 'Account age in days'),
  ];
  const form = Object.entries(mapping.mapping)
    .map(
      ([k, value], i) =>
        '<label class="field">' +
        namesMap[i] +
        (i > 0 && i <= 4 ? ' *' : '') +
        select('col_' + k, [['', '—'], ...columns], value || '') +
        '</label>',
    )
    .join('');
  show(
    T('Поля файла', 'Бағандар', 'Column mapping') + ' · ' + count,
    (error ? '<span class="red">' + error + '</span>' : '') +
      '<div class="scroll"><table><thead><tr>' +
      columns.map((x) => '<th>' + h(x) + '</th>').join('') +
      '</tr></thead><tbody>' +
      preview
        .map(
          (row) => '<tr>' + row.map((x) => '<td>' + h(String(x ?? '').slice(0, 60)) + '</td>').join('') + '</tr>',
        )
        .join('') +
      '</tbody></table></div><div class="half">' +
      form +
      '</div><label class="check"><input type="checkbox" id="dayfirst" ' +
      (mapping.dayfirst ? 'checked' : '') +
      '>' +
      T('Сначала день для дат вида 05/03/2026', 'Күн алдымен 05/03/2026', 'Day first for dates like 05/03/2026') +
      '</label>' +
      btn('apply', T('Анализировать', 'Талдау', 'Analyze'), 'next', 'primary'),
  );
}
function importBox() {
  show(
    T('Источник данных', 'Дерек көзі', 'Data source'),
    '<p>' +
      T(
        'Только вымышленные данные. Файл будет обработан на сервере приложения. До 10 000 строк, 12 МБ.',
        'Тек жасанды деректер. Серверде өңделеді. 10 000 жол және 12 МБ дейін.',
        'Synthetic data only. Processed on the app server. Up to 10,000 rows and 12 MB.',
      ) +
      '</p>' +
      btn('file', T('Выбрать CSV', 'CSV таңдау', 'Choose CSV'), 'load', 'primary', 'csv') +
      '<small>timestamp · sender_account · receiver_account · amount (₸)</small><div class="sep"></div>' +
      ['main', 'test', 'lab']
        .map((v, i) =>
          btn(
            'sample',
            ['transactions.csv · 1 000', 'trace_test_transactions.csv · 290', 'Accuracy Lab · 1 308'][i],
            ['bank', 'tx', 'lab'][i],
            '',
            v,
          ),
        )
        .join(''),
  );
}
function chooseFile(v) {
  if (window.PREVIEW && v !== 'cases') {
    send('unsupported');
    return;
  }
  const input = document.createElement('input');
  input.type = 'file';
  input.accept = ['cases', 'audit'].includes(v) ? '.json' : '.csv,.txt,.tsv';
  input.onchange = async () => {
    const f = input.files[0];
    if (!f) return;
    modal.close();
    if (f.size > 12582912) return toast(errMsg('oversize'));
    try {
      if (v === 'cases') return restoreCases(JSON.parse(await f.text()));
      if (v === 'audit') return send('restore', { chain: JSON.parse(await f.text()) });
      const rd = new FileReader();
      rd.onload = () =>
        send(v === 'labels' ? 'labels' : 'inspect', { data: rd.result.split(',')[1], name: f.name });
      rd.onerror = () => toast(errMsg('csv'));
      rd.readAsDataURL(f);
    } catch {
      toast(errMsg('integrity'));
    }
  };
  input.click();
}
function searchResults(q = '') {
  const has = (x) => x.toLowerCase().includes(q.trim().toLowerCase());
  $('#hits').innerHTML =
    '<div class="tools">' +
    [...accts.keys()]
      .filter(has)
      .slice(0, 7)
      .map((x) => btn('passport', h(x), 'acc', 'small', x))
      .join('') +
    '</div>' +
    table(ranked.filter((r) => [r.a, r.b, r.id].some(has)).slice(0, 7), true);
}
function searchBox() {
  show(
    T('Поиск', 'Іздеу', 'Search'),
    '<input type="search" id="lookup" placeholder="ID…"><div id="hits" class="stack"></div>',
  );
  searchResults();
  $('#lookup').focus();
}
function detail(id) {
  tid = id;
  const r = byId.get(id),
    i = schemes.findIndex((g) => g.type !== 'Signal' && g.rows.includes(r));
  const mark = marked.includes(id);
  show(
    T('Риск операции', 'Операция тәуекелі', 'Risk breakdown'),
    breakdown(r) +
      '<div class="tools">' +
      btn(
        'mark',
        mark ? T('Снять отметку', 'Белгіні алу', 'Unmark') : T('Отметить', 'Белгілеу', 'Mark'),
        'risk',
        mark ? 'sel' : '',
      ) +
      btn('caseFrom', T('Создать дело', 'Іс ашу', 'New case'), 'cases', 'primary', 'single') +
      btn('network', names().graph, 'graph', '', r.a) +
      (i < 0 ? '' : btn('scheme', kind(schemes[i].type), 'flow', '', i)) +
      '</div><small>' +
      notice() +
      '</small>',
  );
}
function saveDraft() {
  if (!$('#ctitle')) return;
  const c = currentCase();
  c.title = $('#ctitle').value.trim() || c.id;
  c.note = $('#note').value;
  c.status = +$('#status').value;
  persist();
}
function createCase(rows, title) {
  let n = cases.length + 1;
  while (cases.some((c) => c.id === 'CASE-' + String(n).padStart(3, '0'))) n++;
  caseId = 'CASE-' + String(n).padStart(3, '0');
  cases.unshift({
    id: caseId,
    title: title.slice(0, 85),
    ids: [...new Set(rows.map((r) => r.id))],
    note: '',
    status: 0,
  });
  persist();
  nav('cases');
  send('audit', { kind: 'CASE_OPEN', item: caseId });
}
function restoreCases(o) {
  if (
    o.hash !== D.hash ||
    !Array.isArray(o.cases) ||
    !o.cases.length ||
    o.cases.length > 1000 ||
    new Set(o.cases.map((c) => c.id)).size !== o.cases.length ||
    !o.cases.every(
      (c) =>
        typeof c.id === 'string' &&
        /^CASE-\d{1,6}$/.test(c.id) &&
        typeof c.title === 'string' &&
        c.title.length <= 85 &&
        typeof c.note === 'string' &&
        c.note.length <= 3000 &&
        [0, 1, 2, 3].includes(c.status) &&
        Array.isArray(c.ids) &&
        c.ids.length &&
        c.ids.every((id) => byId.has(id)) &&
        new Set(c.ids).size === c.ids.length,
    )
  )
    throw Error();
  const incoming = o.cases;
  for (const c of incoming) {
    if (cases.some((x) => x.id === c.id)) {
      if (cases.some((x) => JSON.stringify(x) === JSON.stringify(c))) continue;
      let n = cases.length + 1;
      while (cases.some((x) => x.id === 'CASE-' + String(n).padStart(3, '0'))) n++;
      c.id = 'CASE-' + String(n).padStart(3, '0');
    }
    cases.push(c);
  }
  caseId = incoming[0].id;
  persist();
  nav('cases');
}
function evidence(adding) {
  saveDraft();
  const ids = adding ? new Set(currentCase().ids) : new Set();
  const opts = ranked
    .filter((r) => !ids.has(r.id))
    .map((r) => [r.id, r.id + ' · ' + r.a + ' → ' + r.b + ' · ' + cash(r.v)]);
  show(
    names().cases,
    opts.length
      ? select('ev', opts, opts[0][0]) +
          btn(
            'confirm',
            adding ? T('Добавить', 'Қосу', 'Add') : T('Создать дело', 'Іс ашу', 'Open case'),
            'plus',
            'primary',
            adding ? 'add' : 'new',
          )
      : T('Все операции уже в деле', 'Барлық операция істе', 'All transfers included'),
  );
}
function replayMove(n) {
  const slider = $('#step');
  step = Math.min(schemes[idx].rows.length, Math.max(0, n));
  if (!slider) return;
  const shell = slider.closest('.card'),
    tmp = document.createElement('div');
  tmp.innerHTML = replay(schemes[idx]);
  shell.querySelector('.netbox').replaceWith(tmp.querySelector('.netbox'));
  shell.querySelector('.head').replaceWith(tmp.querySelector('.head'));
  shell.querySelector('[data-act=toggle]').replaceWith(tmp.querySelector('[data-act=toggle]'));
  slider.value = step;
  $$('.entry').forEach((x, i) => x.classList.toggle('sel', step === i + 1));
}
function toggle() {
  const l = P === 'live',
    end = l ? R.length : schemes[idx].rows.length;
  if (timer) {
    stop();
    draw();
    return;
  }
  if (l && liveN === end) liveN = 0;
  if (!l && step === end) step = 0;
  timer = setInterval(
    () => {
      if (l) {
        liveN = Math.min(liveN + speed, end);
        if (liveN === end) stop();
        draw();
      } else {
        if (step + 1 === end) stop();
        replayMove(step + 1);
      }
    },
    l ? 1000 : 1100,
  );
  draw();
}
document.addEventListener('click', async (e) => {
  const el = e.target.closest('[data-act]'),
    act = el?.dataset.act,
    v = el?.dataset.val;
  if (!D) return;
  if ($('aside.open') && !e.target.closest('aside') && act !== 'menu') {
    $('aside').classList.remove('open');
    return;
  }
  if (
    request &&
    ['caseFrom', 'saveCase', 'confirm', 'audit', 'apply', 'sample', 'pdf', 'ask', 'file', 'dossier'].includes(act)
  )
    return toast(T('Подождите пару секунд', 'Күте тұрыңыз', 'Please wait'));
  if (!act || el.disabled || el.closest('[disabled]')) return;
  if (document.fullscreenElement) await document.exitFullscreen();
  if (timer && !['toggle', 'step', 'reset'].includes(act)) {
    stop();
    draw();
  }
  if (P === 'cases' && act !== 'close') saveDraft();
  switch (act) {
    case 'close':
      modal.close();
      break;
    case 'go':
      nav(v);
      break;
    case 'menu':
      $('aside').classList.toggle('open');
      break;
    case 'search':
      searchBox();
      break;
    case 'motion':
      motion = !motion;
      document.documentElement.classList.toggle('still', !motion);
      draw();
      toast(T('Анимации', 'Анимация', 'Motion') + ' · ' + (motion ? 'ON' : 'OFF'));
      break;
    case 'riskMode':
      showAccounts = v === 'accounts';
      pageN = 0;
      query = '';
      draw();
      break;
    case 'detail':
      detail(v);
      break;
    case 'mark':
      marked = marked.includes(tid) ? marked.filter((x) => x !== tid) : [tid, ...marked];
      persist();
      draw();
      detail(tid);
      if (!window.PREVIEW) send('audit', { kind: marked.includes(tid) ? 'MARK' : 'UNMARK', item: tid });
      break;
    case 'city':
      chosen = v;
      nav('map');
      break;
    case 'passport':
    case 'network':
    case 'demoAI':
      A = v;
      aiText = '';
      zoom = depth = 1;
      nav({ passport: 'acc', network: 'graph', demoAI: 'ai' }[act]);
      break;
    case 'pair': {
      const [a, b] = JSON.parse(v);
      show(h(a) + ' → ' + h(b), table(R.filter((r) => r.a === a && r.b === b)));
      break;
    }
    case 'zoom':
      zoom = Math.max(0.6, Math.min(1.9, zoom + Number(v) * 0.15));
      draw();
      break;
    case 'full':
      try {
        await $('.netbox').requestFullscreen();
      } catch {
        show(names().graph, $('.netbox').outerHTML);
        modal.style.width = '94vw';
      }
      break;
    case 'prev':
    case 'next':
      pageN += act === 'prev' ? -1 : 1;
      draw();
      break;
    case 'scheme':
      idx = +v;
      nav('flow');
      break;
    case 'demo':
      demoStep = (demoStep + Number(v) + 5) % 5;
      step = 0;
      draw(true);
      break;
    case 'toggle':
      toggle();
      break;
    case 'step':
      stop();
      replayMove(step + 1);
      break;
    case 'reset':
      stop();
      if (P === 'live') {
        liveN = 0;
        draw();
      } else replayMove(0);
      break;
    case 'simReset':
      sim = [75, 30, 10];
      draw();
      break;
    case 'audit':
      send('audit', { kind: 'snapshot' });
      break;
    case 'official':
      th = 70;
      method = 's';
      filter = 'all';
      pageN = 0;
      draw();
      break;
    case 'method':
      method = v;
      pageN = 0;
      draw();
      break;
    case 'cutoff':
      if (method === 'ml') method = 's';
      th = +v;
      pageN = 0;
      draw();
      break;
    case 'filter':
      filter = v;
      pageN = 0;
      draw();
      $('#mistakes').scrollIntoView({ block: 'center', behavior: motion ? 'smooth' : 'auto' });
      break;
    case 'newCase':
    case 'addEvidence':
      evidence(act === 'addEvidence');
      break;
    case 'confirm': {
      const id = $('#ev').value;
      modal.close();
      if (v === 'add') {
        currentCase().ids.push(id);
        persist();
        draw();
        send('audit', { kind: 'CASE_ADD', item: caseId + ' ' + id });
      } else createCase([byId.get(id)], id);
      break;
    }
    case 'saveCase':
      saveDraft();
      draw();
      toast(T('Дело сохранено во вкладке', 'Іс қойындыда сақталды', 'Saved in this tab'));
      send('audit', { kind: 'CASE_SAVE', item: caseId + ' ' + statuses()[currentCase().status] });
      break;
    case 'case':
      caseId = v;
      draw();
      break;
    case 'caseFrom':
      createCase(
        v === 'single' ? [byId.get(tid)] : selected(v),
        v === 'single' ? tid : v === 'account' ? A : kind(schemes[idx].type) + ' · ' + schemes[idx].rows[0].id,
      );
      break;
    case 'caseExport':
      download('TRACE-cases.json', JSON.stringify({ hash: D.hash, cases }, null, 2));
      break;
    case 'export':
      exportFile(v);
      break;
    case 'citycsv':
      exportFile('city');
      break;
    case 'dossier': {
      const team = $('#team')?.value.trim() || '',
        rows = team.split('\n');
      if (rows.length > 5 || rows.some((x) => x.length > 85)) return toast($('#team').placeholder);
      send('dossier', { team });
      break;
    }
    case 'pdf': {
      const c = currentCase();
      const title =
        v === 'case'
          ? c.id + ' / ' + c.title
          : v === 'account'
            ? names().acc + ' / ' + A
            : v === 'scheme'
              ? kind(schemes[idx].type) + ' / ' + schemes[idx].rows[0].id
              : sourceTitle();
      send('report', {
        title,
        ids: selected(v).map((r) => r.id),
        note: v === 'case' ? statuses()[c.status] + '\n' + c.note : '',
      });
      break;
    }
    case 'ask': {
      const token = $('#token').value.trim(),
        consent = $('#consent').checked;
      if (!token || !consent) {
        toast(errMsg('consent'));
        break;
      }
      $('#token').value = '';
      aiText = '';
      $('#answer').textContent = '';
      send('ask', { token, consent, model: $('#model').value.trim(), question: $('#question').value, account: A });
      break;
    }
    case 'import':
      $('aside').classList.remove('open');
      importBox();
      break;
    case 'sample':
      send('sample', { sample: v });
      break;
    case 'file':
      chooseFile(v);
      break;
    case 'apply': {
      const fields = Object.keys(mapping.mapping);
      for (const k of fields) mapping.mapping[k] = $('#col_' + k).value || null;
      mapping.dayfirst = $('#dayfirst').checked;
      send('apply', { mapping: mapping.mapping, dayfirst: mapping.dayfirst });
      break;
    }
  }
});
modal.addEventListener('close', () => {
  modal.style.width = '';
});
document.addEventListener('keydown', (e) => {
  if (!D || e.target.matches('input,textarea,select,button')) return;
  if (e.key === 'Enter' && e.target.hasAttribute('data-act'))
    e.target.dispatchEvent(new MouseEvent('click', { bubbles: true }));
  if (e.key === '/' && !modal.open && !request) {
    e.preventDefault();
    stop();
    draw();
    searchBox();
  }
});
document.addEventListener('change', (e) => {
  const t = e.target,
    v = t.value;
  if (t.matches('.sim')) {
    sim[+t.dataset.index] = +v;
    draw();
    return;
  }
  switch (t.id) {
    case 'language':
      saveDraft();
      lang = +v;
      aiText = '';
      break;
    case 'account':
      A = v;
      aiText = '';
      pageN = 0;
      zoom = 1;
      break;
    case 'scheme':
      stop();
      idx = +v;
      step = P === 'play' ? 0 : schemes[idx].rows.length;
      break;
    case 'speed':
      speed = +v;
      break;
    case 'depth':
      depth = +v;
      zoom = 1;
      break;
    case 'case':
      caseId = v;
      break;
    case 'method':
      method = v;
      pageN = 0;
      break;
    case 'threshold':
      th = +v;
      pageN = 0;
      break;
    case 'step':
      stop();
      replayMove(+v);
      return;
    default:
      return;
  }
  draw();
});
document.addEventListener('input', (e) => {
  const t = e.target,
    v = t.value;
  if (t.id === 'query' || t.id === 'riskMin') {
    if (t.id === 'query') query = v;
    else {
      riskMin = +v;
      $('#floor').textContent = T('Риск', 'Тәуекел', 'Risk') + ' ≥ ' + v;
    }
    pageN = 0;
    $('#list').innerHTML = riskList();
    return;
  }
  if (t.id === 'lookup') searchResults(v);
  if (t.id === 'step') {
    stop();
    replayMove(+v);
  }
  if (t.id === 'threshold') $('#cut').textContent = v;
});
if (window.PREVIEW) {
  start(PREVIEW.main);
  draw(true);
} else {
  window.addEventListener('message', (e) => {
    if (e.source === parent && e.data.type === 'streamlit:render') render(e.data.args);
  });
  post('componentReady', { apiVersion: 1 });
  post('setFrameHeight', { height: 800 });
}
