# TRACE Lite 4.0
Помощник аналитика банка для учебных синтетических данных. Не определяет виновность.

## Запуск Windows / VS Code
Откройте эту папку в VS Code. Python 3.8–3.11 (рекомендуется 3.10).
```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```
Для пересчёта конкурсного файла: `.venv\Scripts\python.exe risk_engine.py`.

## Метод
Chain: три последовательных перевода между четырьмя разными счетами, каждый следующий в течение часа, отношение сумм 0.8–1.05. Diamond: минимум два разных посредника, исходящие переводы в пределах 30 минут, затем сходящиеся переводы по тем же временным и суммовым ограничениям. Транзит — пара таких последовательных переводов. Дополнительные признаки: сумма >=5 медиан (по отправителю при >=5 операциях, иначе общая), >=4 отправителей за час, >=3 переводов за 10 минут, сумма в пределах 3% ниже выбранного круглого порога, возраст <=30 дней, час 0–4. Окна симметричны для групповых признаков: анализ ретроспективный.
Веса 80/75/40 для Diamond/Chain/транзита (взаимоисключающие), 30/35/25/20/15/10 для остальных. Три наиболее сильных признака объединяются формулой S=100*(1-product(1-w/100)), округление до целого. Это эвристика, не вероятность; веса предварительные. Риск счёта — максимум по связанным операциям, не оценка виновности. Порог 70, средний 40–69. Объяснения — три ведущих признака.

## Возможности
Обзор, поиск, риск, граф соседей, отдельный граф схемы, Louvain по числу связей, CSV-отчёты, локальные шаблонные справки. Отметки хранятся в сессии. LLM не подключена. Схемы могут пересекаться. Возможны ложные тревоги при законных крупных переводах и пропуски при других временных/суммовых закономерностях. Скрытая разметка недоступна.

## Проверка
На исходном CSV: 1000 операций, 205 счетов, 14 структурных совпадений, 28 операций с риском >=70, 13 сообществ. Это не метрики точности. Перед сдачей проверьте запуск на другом ПК, все вкладки, ошибочный CSV и совпадение results.csv с интерфейсом. Подготовьте отдельный PDF и видео согласно условию.

## Version 3.0
Run `python -m venv .venv`, then `.venv\Scripts\python.exe -m pip install -r requirements.txt`, then `.venv\Scripts\python.exe -m streamlit run app.py` on Windows.
Smart import supports comma/semicolon and manual column mapping; positive amounts, timestamps, sender and receiver required. Optional age is unknown if absent. Dates normalized to UTC; naive dates assumed UTC. Prototype limit 10,000 rows. Amounts assumed to be in one currency (dashboard labels KZT). Exact duplicates with IDs removed; conflicting IDs rejected.
Isolation Forest flags approximately 3% of records, not fraud labels; score combines heuristic signals, not calibrated probability. Cycle detection covers 2–4 transfers within three hours and similar amounts. No labeled validation available.
AI Copilot requires a separately billed OpenAI API key and explicit consent; only send synthetic/authorized data. Model configurable. Navigation and page titles translated; other UI and reasons remain mainly Russian; PDF is English. Ledger is a local session hash chain, not distributed blockchain or immutable storage. Export before closing. Replay is stepwise, with play/pause.

## 3.1 Polish update
Animated headings/cards and hover transitions; reduce-motion toggle. Visual audit chain; session-only. CSV review exports use UTF-8 BOM and semicolon, judge results unchanged. API secret key validation and HTTP status diagnostics. Localization expanded but not complete (some dynamic summaries, PDF, error messages and chart labels remain untranslated). Browser and live API not tested.

## 3.2
Cyber theme, nine local SVG illustrations, CSS motion and reduced motion support.

## 3.4 Cyber Workspace
Button navigation with active state, grouped sections and diagnostics / review queue. Existing algorithms and API integration unchanged. Diagnostics describes the normalized dataset, not discarded raw rows.

## 3.4 Stability Update
Запуск из папки проекта: `python -m pip install -r requirements.txt`, затем `python -m streamlit run app.py` (Python 3.9–3.11). Для проверки загрузите `trace_test_transactions.csv`: 290 строк, Chain, Diamond, Cycle. Excel CSV использует UTF-8 BOM и точку с запятой; results.csv сохраняет два конкурсных столбца и запятую. Auto использует API только с ключом и согласием, иначе показывает локальную справку по правилам, не ответ языковой модели на произвольный вопрос. Online AI требует действующей квоты. SQLite ledger.sqlite3 хранится локально между запусками; не является распределённым блокчейном. Не публикуйте базу с конфиденциальными данными. Импорт поддерживает ручное сопоставление столбцов, UTF-8, UTF-16 BOM и CP1251; максимум 10000 строк. Алгоритм риск-скора сохранён, точность на реальных данных не измерена.

## 4.0
Account Passport is computed from the active CSV, including receiver-only accounts. Risk shown is maximum linked transaction risk, not an independent account score. Risk Simulator is illustrative and does not change results.csv. Replay arrows are trace markers, not persistent annotations. Online AI requires an authorized API key and quota; local fallback is not an LLM.
