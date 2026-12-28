"""Self-contained, searchable PDF. All figures come from the active snapshot."""

import io
import math
import textwrap
from pathlib import Path
from datetime import datetime
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from evaluation import metrics

for family, file in [("Trace", "DejaVuSans.ttf"), ("TraceB", "DejaVuSans-Bold.ttf")]:
    pdfmetrics.registerFont(TTFont(family, str(Path(__file__).parent / "fonts" / file)))

NAVY, TEAL, LIGHT, ROSE, GRAY, WHITE = (
    "#0B1B30",
    "#007967",
    "#EAF5F3",
    "#BB3352",
    "#51667A",
    "#FFFFFF",
)
H = A4[1]


def amount(x):
    return f"{x:,.2f}".replace(",", " ").removesuffix(".00") + " KZT"


def ratio(x):
    return "—" if x is None else f"{100*x:.1f}%"


def report(d, subset, title, note, lang=0, jury=None):
    def t(*texts):
        return texts[lang]

    buf = io.BytesIO()
    c = Canvas(buf, pagesize=A4, pageCompression=1)
    c.setTitle("TRACE Lite / " + title)
    c.setAuthor("TRACE Lite 4.2")

    def box(x, y, w, h, fill, r=9):
        c.setFillColor(HexColor(fill))
        c.roundRect(x, H - y - h, w, h, r, fill=1, stroke=0)

    def line(x, y, u, v, color="#D9E6E9", width=1):
        c.setLineWidth(width)
        c.setStrokeColor(HexColor(color))
        c.line(x, H - y, u, H - v)

    def txt(x, y, s, size=10, bold=False, color=NAVY, w=515, align="left"):
        s = " ".join(str(s).split())
        f = "TraceB" if bold else "Trace"
        if pdfmetrics.stringWidth(s, f, size) > w:
            while len(s) > 1 and pdfmetrics.stringWidth(s + "…", f, size) > w:
                s = s[:-1]
            s += "…"
        c.setFont(f, size)
        c.setFillColor(HexColor(color))
        {
            "left": c.drawString,
            "right": c.drawRightString,
            "center": c.drawCentredString,
        }[align](x, H - y, s)

    def wrap(s, size=10, w=505):
        out = []
        for p in s.splitlines():
            words = [
                piece
                for word in p.split()
                for piece in textwrap.wrap(
                    word, max(1, int(w / size * 0.97)), break_long_words=True
                )
            ]
            ln = ""
            for word in words:
                if ln and pdfmetrics.stringWidth(ln + " " + word, "Trace", size) > w:
                    out.append(ln)
                    ln = ""
                ln = (ln + " " + word).strip()
            out.append(ln)
        return out

    def paragraph(y, s, lim=4, size=10):
        for i, ln in enumerate(wrap(s, size)[:lim]):
            txt(40, y + 15 * i, ln, size)

    def page(n, heading, caption):
        box(0, 0, A4[0], 131, NAVY, 0)
        box(40, 27, 8, 8, "#38E4C0", 2)
        txt(55, 35, "TRACE  Lite     /    4.2", 10, True, "#58E8CA")
        txt(
            555,
            35,
            "EXECUTIVE  REPORT     /     " + str(n).zfill(2),
            9,
            True,
            "#ADC7DF",
            align="right",
        )
        txt(40, 77, heading, 22, True, WHITE)
        txt(40, 107, caption, 10, False, "#C7DBED")
        line(40, 789, 555, 789)
        txt(40, 809, d["name"], 8, False, GRAY, 228)
        txt(
            555,
            809,
            "SHA-256   " + d["hash"][:20] + "…    /    " + str(n).zfill(2),
            8,
            False,
            GRAY,
            265,
            "right",
        )

    def tiles(y, pairs):
        w = 523 / len(pairs)
        for i, (name, val, col) in enumerate(pairs):
            x = 40 + i * w
            box(x, y, w - 8, 64, "#F0F5F8")
            txt(x + 11, y + 19, name, 8.3, False, GRAY, w - 25)
            size = 14
            while (
                size > 8 and pdfmetrics.stringWidth(str(val), "TraceB", size) > w - 25
            ):
                size -= 1
            txt(x + 11, y + 46, val, size, True, col, w - 25)

    rows = sorted(subset, key=lambda r: r["at"])
    rank = sorted(rows, key=lambda r: -r["s"])
    ids = {r["id"]: r for r in rows}
    top = rank[0]
    hits = sum(r["s"] >= 70 for r in rows)
    accounts = {a for r in rows for a in (r["a"], r["b"])}
    page(
        1, t("Итог расследования", "Тергеу қорытындысы", "Investigation summary"), title
    )
    tiles(
        151,
        [
            (t("Операции", "Операциялар", "Transfers"), len(rows), NAVY),
            (t("Счета", "Шоттар", "Accounts"), len(accounts), NAVY),
            (t("Риск ≥ 70", "Тәуекел ≥ 70", "Risk ≥ 70"), hits, ROSE),
            (
                t("Оборот", "Айналым", "Gross volume"),
                amount(sum(r["v"] for r in rows)),
                TEAL,
            ),
        ],
    )
    groups = [(k, g) for k, g in d["groups"] if set(g) <= ids.keys() and len(g) <= 6]
    k, g = max(groups, key=lambda el: len(el[1]), default=("Single", [top["id"]]))
    routes = sorted((ids[x] for x in g), key=lambda r: r["at"])
    start, end = routes[0]["a"], routes[-1]["b"]
    txt(40, 248, t("Маршрут средств", "Ақша қозғалысы", "Transfer path"), 14, True)
    txt(
        555,
        247,
        routes[0]["at"][:16] + "  –  " + routes[-1]["at"][:16],
        9,
        False,
        GRAY,
        285,
        "right",
    )
    box(40, 261, 515, 159, NAVY)
    nodes = list(dict.fromkeys(v for r in routes for v in [r["a"], r["b"]]))
    if k == "Diamond":
        others = [a for a in nodes if a not in (start, end)]
        pos = {start: (104, 338), end: (492, 338)}
        for i, a in enumerate(others):
            pos[a] = (298, 285 + 104 * i / max(1, len(others) - 1))
    elif k == "Cycle":
        pos = {a: ([102, 298, 492][j], [365, 300, 365][j]) for j, a in enumerate(nodes)}
    else:
        pos = {
            a: (106 + 382 * j / max(1, len(nodes) - 1), 335)
            for j, a in enumerate(nodes)
        }
    for r in routes:
        x, y = pos[r["a"]]
        u, v = pos[r["b"]]
        dx, dy = u - x, v - y
        dist = math.hypot(dx, dy)
        if not dist:
            continue
        sx, sy = dx / dist, dy / dist
        shift = 10 if k == "Cycle" and len(nodes) == 2 else 0
        x, y, u, v = x - sy * shift, y + sx * shift, u - sy * shift, v + sx * shift
        color = "#5BE6CD"
        a, b = u - sx * 41, v - sy * 41
        line(x + sx * 40, y + sy * 40, a, b, color, 1.3)
        for sign in (-1, 1):
            line(
                a, b, a - 6 * sx + sign * sy * 3, b - 6 * sy - sign * sx * 3, color, 1.3
            )
        txt(
            (x + u) / 2,
            (y + v) / 2 + (13 if shift and sx > 0 else -6),
            amount(r["v"])[:-4],
            7.5,
            True,
            WHITE,
            max(37, dist - 82),
            "center",
        )
    for a, (x, y) in pos.items():
        box(x - 37, y - 11, 74, 22, "#19425B", 6)
        txt(x, y + 3, a, 8.8, True, WHITE, 67, "center")
    edge_caption = ""
    if k == "Diamond":
        a = sum(r["v"] for r in routes if r["a"] == start)
        b = sum(r["v"] for r in routes if r["b"] == end)
        duration = int(
            (
                datetime.fromisoformat(routes[-1]["at"])
                - datetime.fromisoformat(routes[0]["at"])
            ).total_seconds()
        )
        edge_caption = f"{len(routes)//2} ветви за {duration//60} мин {duration%60} с. Из {amount(a)} к {end} пришло {amount(b)}."
        note1 = (
            t("Разветвление", "Тармақталу", "Split & merge")
            + "    /    "
            + amount(a)
            + "   →   "
            + amount(b)
            + "    /    "
            + ratio(b / a)
        )
    elif k == "Single":
        note1 = (
            top["id"]
            + "   /   "
            + t("Одна операция", "Бір операция", "Single transfer")
            + "   /   "
            + amount(top["v"])
        )
    else:
        note1 = (
            t("Связанные переводы", "Байланысты аударымдар", "Related transfers")
            + "   /   "
            + str(len(routes))
            + "   /   KZT"
        )
    txt(40, 438, note1, 9.6, True, TEAL)
    txt(40, 474, t("Приоритет проверки", "Тексеру кезегі", "Review queue"), 14, True)
    txt(555, 473, f"{min(6,len(rank))} / {len(rank)}", 9, False, GRAY, 90, "right")
    cols = [
        (48, "ID"),
        (135, t("Время", "Уақыт", "Time")),
        (228, t("Откуда  →  Куда", "Жіберуші  →  Алушы", "From  →  To")),
        (402, t("Сумма", "Сома", "Amount")),
        (518, t("Риск", "Балл", "Risk")),
    ]
    box(40, 488, 515, 25, LIGHT, 5)
    for x, name in cols:
        txt(x, 504, name, 8, True, TEAL)
    for i, r in enumerate(rank[:6]):
        y = 530 + 24 * i
        txt(48, y, r["id"], 9, True, NAVY, 80)
        txt(135, y, r["at"][5:16], 9, False, GRAY, 88)
        txt(228, y, r["a"] + "  →  " + r["b"], 9, False, NAVY, 166)
        txt(402, y, amount(r["v"]), 8.5, False, NAVY, 109)
        txt(520, y, r["s"], 9, True, ROSE if r["s"] >= 70 else NAVY, 32)
        line(40, y + 7, 555, y + 7)
    box(40, 685, 515, 82, LIGHT)
    txt(
        53,
        708,
        t("Почему стоит проверить", "Неге тексеру керек", "Reason for review")
        + "   /   "
        + top["id"],
        10,
        True,
        TEAL,
        485,
    )
    why = "   ·   ".join(w[lang + 1] for w in top["why"]) or t(
        "Сигналов нет", "Белгі жоқ", "No indicators"
    )
    for i, s in enumerate(wrap(why, 9.2, 480)[:3]):
        txt(53, 726 + 14 * i, s, 9.2)
    c.showPage()
    page(
        2,
        t(
            "Основания и ограничения",
            "Негіздеме мен шектеулер",
            "Evidence and limitations",
        ),
        title,
    )
    txt(
        40,
        168,
        t("Как получился балл", "Балл қалай есептеледі", "Score calculation")
        + "   /   "
        + top["id"],
        14,
        True,
    )
    v = 0
    for i, w in enumerate(top["why"]):
        delta = (100 - v) * w[0] / 100
        v += delta
        y = 198 + i * 29
        txt(40, y, str(w[0]) + "%", 10, True, TEAL)
        txt(90, y, w[lang + 1], 9.1, False, NAVY, 370)
        txt(555, y, f"+{delta:.2f}", 10, True, NAVY, 75, "right")
    txt(
        40,
        289,
        t(
            "Каждый вес применяется к остатку до 100. Округление в конце.",
            "Әр салмақ 100-ге дейінгі қалдыққа қолданылады. Соңында дөңгелектеледі.",
            "Each weight applies to the remaining points to 100. Round once at the end.",
        ),
        9,
        False,
        GRAY,
        432,
    )
    txt(555, 289, str(top["s"]) + " / 100", 11, True, TEAL, 76, "right")
    line(40, 306, 555, 306)
    txt(
        40,
        336,
        t(
            "Проверка на всём CSV",
            "Бүкіл CSV бойынша тексеру",
            "Full dataset validation",
        )
        + "   /   ≥ 70",
        13,
        True,
    )
    if d.get("labels"):
        z = metrics(
            [d["labels"][r["id"]] for r in d["rows"]], [r["s"] >= 70 for r in d["rows"]]
        )
        synthetic = d.get("sample") == "lab" and not d.get("customLabels")
        txt(
            40,
            355,
            (
                t("Синтетический тест", "Синтетикалық тест", "Synthetic benchmark")
                if synthetic
                else t(
                    "Загруженная разметка", "Жүктелген белгілер", "User-supplied labels"
                )
            ),
            9,
            False,
            GRAY,
        )
        tiles(
            368,
            [
                (k, ratio(z[key]), col)
                for k, key, col in [
                    ("Precision", "precision", TEAL),
                    ("Recall", "recall", NAVY),
                    ("F1", "f1", TEAL),
                    ("FP / (TP + FP)", "false_share", ROSE),
                ]
            ],
        )
        txt(
            40,
            454,
            "      ".join(
                k.upper() + "   " + str(z[k]) for k in ("tp", "fp", "fn", "tn")
            ),
            10,
            True,
        )
        errors = [
            r["id"] for r in d["rows"] if d["labels"][r["id"]] != int(r["s"] >= 70)
        ]
        if errors:
            txt(
                40,
                474,
                t("Примеры ошибок", "Қателер мысалы", "Example errors")
                + "   /   "
                + ", ".join(errors[:5]),
                9,
                False,
                GRAY,
            )
    else:
        paragraph(
            366,
            t(
                "Разметки нет. Достоверно оценить точность, полноту и долю ложных тревог по этому файлу нельзя. В Accuracy Lab доступна отдельная синтетическая проверка.",
                "Белгілер жоқ. Дәлдік, толықтық және жалған дабыл үлесін есептеу мүмкін емес. Accuracy Lab ішінде бөлек синтетикалық сынақ бар.",
                "Reference labels are missing. Precision, recall and false alert share cannot be established for this file. Accuracy Lab has a separate synthetic test.",
            ),
        )
    txt(
        40,
        512,
        t("Что может пойти не так", "Ықтимал қателер", "Possible errors"),
        13,
        True,
    )
    paragraph(
        537,
        t(
            "Быстрый возврат оплаты похож на цикл. Перерыв больше часа или потеря свыше 20% суммы могут скрыть цепочку. Оборот складывает все переводы, включая повторное движение средств. Риск служит подсказкой для проверки.",
            "Төлемді тез қайтару циклге ұқсайды. Бір сағаттан ұзақ үзіліс немесе соманың 20%-дан астам азаюы тізбекті жасыруы мүмкін. Айналым қайталанатын аударымдарды да қамтиды. Тәуекел тексеруге бағыт береді.",
            "A fast refund can look like a cycle. Gaps over one hour or losses above 20% can hide a relay. Volume counts every transfer, including onward payments. Risk indicates a review priority.",
        ),
    )
    txt(40, 615, t("Дальнейшая проверка", "Келесі қадам", "Review plan"), 13, True)
    paragraph(
        639,
        t(
            "Сверьте время, назначение и суммы переводов. Уточните основания возвратов и связи участников. Зафиксируйте выводы и альтернативные объяснения в деле. Решение принимает аналитик.",
            "Аударым уақытын, мақсатын және сомасын тексеріңіз. Қайтару себебі мен қатысушылар байланысын анықтаңыз. Іске түсініктеме енгізіңіз. Шешімді талдаушы қабылдайды.",
            "Verify timestamps, amounts and purpose. Check refund records and relationships. Record findings and alternative explanations in the case. An analyst makes the decision.",
        ),
    )
    box(40, 712, 515, 53, LIGHT)
    txt(
        53,
        735,
        t("Период выборки", "Іріктеме кезеңі", "Selection period"),
        9,
        True,
        TEAL,
    )
    txt(53, 752, rows[0]["at"] + "   —   " + rows[-1]["at"], 9)
    c.showPage()
    if note.strip():
        lines = wrap(note.strip(), 10)
        for i in range(0, len(lines), 38):
            page(
                3 + i // 38,
                t("Заметки аналитика", "Талдаушы жазбалары", "Analyst notes"),
                title,
            )
            for j, s in enumerate(lines[i : i + 38]):
                txt(40, 167 + 16 * j, s, 10, j == 0 and i == 0)
            c.showPage()
    # Optional jury appendix. The caller always supplies the organizer dataset
    # plus the separate synthetic benchmark. Never blend their labels.
    if jury is not None:
        lab, team = jury
        actual = [lab["labels"][r["id"]] for r in lab["rows"]]

        def measure(key, threshold):
            return metrics(actual, [r[key] >= threshold for r in lab["rows"]])

        z = measure("s", 70)
        page(
            3,
            "Проверка точности",
            "Отдельный синтетический тест    /    "
            + str(len(actual))
            + " операций    /    "
            + str(sum(actual))
            + " положительных меток",
        )
        txt(40, 162, "Что именно проверяли", 14, True)
        paragraph(
            186,
            "Генератор задаёт сценарии и метки до расчёта риска. В каждой из четырёх серий есть обычные операции, выплаты, возвраты и пять типов перевода через посредников. Метки сопоставляются по ID только после расчёта.",
            4,
        )
        tiles(
            246,
            [
                ("Precision", ratio(z["precision"]), TEAL),
                ("Recall", ratio(z["recall"]), NAVY),
                ("F1", ratio(z["f1"]), TEAL),
                ("Ложные среди тревог", ratio(z["false_share"]), ROSE),
            ],
        )
        txt(40, 347, "Сравнение на одних и тех же операциях", 14, True)
        xcoords = [49, 239, 308, 379, 448, 504]
        box(40, 364, 515, 27, LIGHT, 5)
        for x, name in zip(
            xcoords, ["Метод", "Порог", "Верные", "Ложные", "Пропуск", "F1"]
        ):
            txt(x, 382, name, 8.2, True, TEAL)
        for j, (name, key, cut) in enumerate(
            [
                ("TRACE Lite", "s", 70),
                ("Правила с графом", "r", 70),
                ("Простые правила", "base", 40),
                ("Isolation Forest", "ml", 1),
                ("TRACE Lite", "s", 55),
                ("TRACE Lite", "s", 80),
            ]
        ):
            v = measure(key, cut)
            y = 407 + j * 24
            for x, val in zip(
                xcoords,
                [
                    name,
                    "флаг" if key == "ml" else cut,
                    v["tp"],
                    v["fp"],
                    v["fn"],
                    ratio(v["f1"]),
                ],
            ):
                txt(x, y, val, 9, j == 0, TEAL if j == 0 else NAVY)
            line(40, y + 7, 555, y + 7)
        paragraph(
            557,
            "Граница жюри равна 70. Простые правила дают максимум 66 баллов, поэтому для сравнения показан порог 40. Isolation Forest ищет выбросы на самом файле без меток. При 70 его добавление не изменило число верных и ложных тревог.",
            4,
            9.6,
        )
        txt(40, 626, "На чём алгоритм ошибся", 14, True)
        fp = [
            r["id"] for r in lab["rows"] if r["s"] >= 70 and not lab["labels"][r["id"]]
        ]
        fn = [r["id"] for r in lab["rows"] if r["s"] < 70 and lab["labels"][r["id"]]]
        slow = sum(lab["scenarios"][i] == "slow_relay" for i in fn)
        paragraph(
            652,
            f"При пороге 70 ложные сигналы дали быстрые возвраты, например {fp[0]}. Из {len(fn)} пропусков {slow} связаны с долгими паузами, остальные с уменьшением суммы. Пример пропуска — {fn[0]}. Результаты зависят от генератора. На новых данных качество может отличаться.",
            5,
        )
        box(40, 724, 515, 43, LIGHT)
        txt(
            52,
            750,
            "Проверка    /    python evaluation.py     →     validation/metrics.csv",
            10,
            True,
            TEAL,
        )
        c.showPage()
        page(
            4,
            "Как устроен TRACE Lite",
            "CSV    /    Python    /    NetworkX    /    Isolation Forest    /    Streamlit",
        )
        txt(40, 165, "Задача и решение", 14, True)
        paragraph(
            190,
            "Помочь аналитику увидеть связанные операции, которые трудно заметить по одной строке выписки. После проверки CSV система строит ориентированные связи, вычисляет признаки риска и показывает до трёх главных причин для каждой оценки.",
        )
        txt(40, 270, "Собственный признак    /    разветвление", 14, True)
        paragraph(
            295,
            "С одного счёта деньги уходят за 30 минут к нескольким посредникам. В течение часа после получения каждый переводит 80–105% поступления одному общему адресату. Совпадение по времени, сумме и получателю даёт основание изучить эти платежи вместе.",
        )
        box(40, 358, 515, 70, NAVY)
        txt(
            52,
            382,
            f"{top['id']}     /     {top['base']} баллов без графа и ML     →     {top['s']} баллов в TRACE",
            11,
            True,
            "#5CE6CA",
        )
        txt(52, 407, edge_caption or note1, 9.5, False, WHITE)
        txt(40, 463, "Зачем нужны разные веса", 14, True)
        paragraph(
            488,
            "Связанные маршруты получают 75–80 баллов за сочетание нескольких условий. Одиночные признаки слабее. Например, необычная сумма даёт 30%, ночное время — 10%, а выброс модели — 12% от остатка. Веса заданы экспертно и не выражают вероятность.",
            5,
        )
        txt(40, 569, "Запуск    /    Python 3.11", 14, True)
        txt(40, 594, "python -m pip install -r requirements.txt", 10, True, TEAL)
        txt(40, 614, "python -m streamlit run app.py", 10, True, TEAL)
        if team:
            txt(40, 650, "Роли в команде", 14, True)
            for j, entry in enumerate(team[:5]):
                size = min(9.8, 510 / max(1, pdfmetrics.stringWidth(entry, "Trace", 1)))
                txt(40, 675 + j * 20, entry, size, False, NAVY)
        else:
            txt(40, 659, "Как повторить демонстрацию", 14, True)
            paragraph(
                685,
                "Загрузите transactions.csv, откройте T000804 и нажмите «Разветвление». Перемотайте к нулю и запустите воспроизведение. Сохраните дело и откройте проверку точности. Используйте только вымышленные данные.",
                4,
            )
        c.showPage()
    c.save()
    return buf.getvalue()
