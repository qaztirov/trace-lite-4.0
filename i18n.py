import re
LANG='Русский'
D={}
def add(r,k,e): D[r]=(k,e)
for line in '''Источник данных|Деректер көзі|Data source
По умолчанию — учебный датасет.|Әдепкі оқу деректері.|Default: demo dataset.
Только синтетические данные • Human in the loop|Тек синтетикалық деректер • Адам бақылауы|Synthetic data only • Human in the loop
Риск-скор — сигнал для проверки, не доказательство мошенничества. Решение принимает человек.|Тәуекел бағасы — тексеру белгісі, алаяқтық дәлелі емес. Шешімді адам қабылдайды.|Risk score is a screening signal, not proof of fraud. Humans decide.
Поиск по ID операции или счёта|Операция немесе шот ID бойынша іздеу|Search transaction or account ID
Минимальный риск|Ең төменгі тәуекел|Minimum risk
Открыть операцию|Операцияны ашу|Open transaction
Риск операции|Операция тәуекелі|Transaction risk
Отметить / снять отметку|Белгілеу / алып тастау|Toggle review flag
Показать связи|Байланыстарды көрсету|Show connections
Риск счетов|Шот тәуекелі|Account risk
Счёт|Шот|Account
Глубина|Тереңдік|Depth
Зелёный 0–39 · Жёлтый 40–69 · Красный 70–100|Жасыл 0–39 · Сары 40–69 · Қызыл 70–100|Green 0–39 · Yellow 40–69 · Red 70–100
Структурных совпадений не найдено.|Құрылымдық сәйкестік табылмады.|No structural matches found.
Обнаруженная схема|Табылған схема|Detected pattern
Тип|Түрі|Type
Операции|Операциялар|Transactions
Длительность, мин|Ұзақтығы, мин|Duration, min
Разделение и повторное объединение средств|Қаражатты бөлу және қайта біріктіру|Splitting and reconverging funds
Возврат средств на исходный счёт|Қаражаттың бастапқы шотқа қайтуы|Funds returning to origin
Последовательное движение сходных сумм через посредников|Ұқсас сомалардың делдалдар арқылы өтуі|Sequential transfers of similar amounts
Скачать схему CSV|Схеманы CSV жүктеу|Download pattern CSV
Группа|Топ|Group
Счетов в группе|Топтағы шоттар|Accounts in group
Скачать results.csv для жюри|Қазыларға results.csv жүктеу|Download results.csv for judges
Отчёт по счёту|Шот есебі|Account report
Автоматическая справка|Автоматты анықтама|Automatic summary
Скачать отчёт по счёту|Шот есебін жүктеу|Download account report
Скачать отмеченные операции|Белгіленген операцияларды жүктеу|Download flagged transactions
Транзакции|Транзакциялар|Transactions
Счета|Шоттар|Accounts
Объём, ₸|Көлем, ₸|Volume, ₸
Высокий риск|Жоғары тәуекел|High risk
Распределение риска|Тәуекел үлестірімі|Risk distribution
Операции высокого риска по дням|Күндер бойынша жоғары тәуекел|High-risk transactions by day
Дата|Күн|Date
Количество|Саны|Count
Приоритет расследования|Тергеу басымдығы|Investigation priority
Низкий|Төмен|Low
Средний|Орташа|Medium
Высокий|Жоғары|High
Операция|Операция|Transaction
Дата и время|Күн және уақыт|Timestamp
Отправитель|Жіберуші|Sender
Получатель|Алушы|Receiver
Сумма, ₸|Сома, ₸|Amount, ₸
Риск|Тәуекел|Risk
Уровень|Деңгей|Level
Причины|Себептер|Reasons
Канал|Арна|Channel
Город|Қала|City
Возраст счёта, дни|Шот жасы, күн|Account age, days
Ночная операция|Түнгі операция|Night transaction
Признаки риска не обнаружены|Тәуекел белгілері табылмады|No risk indicators detected
Циклический перевод (Cycle)|Циклдік аударым (Cycle)|Circular transfer (Cycle)
Разделение и повторное объединение средств (Diamond)|Қаражатты бөлу және біріктіру (Diamond)|Split and reconvergence (Diamond)
Цепочка из трёх последовательных переводов|Үш тізбекті аударым|Three sequential transfers
Быстрый перевод большей части поступившей суммы|Келген соманың көп бөлігін жылдам аудару|Rapid forwarding of most incoming funds
Не менее 4 отправителей за час|Бір сағатта кемінде 4 жіберуші|At least 4 senders in one hour
Не менее 3 переводов за 10 минут|10 минутта кемінде 3 аударым|At least 3 transfers in 10 minutes
Сумма чуть ниже круглого порога|Сома дөңгелек шектен сәл төмен|Amount just below round threshold
Возраст счёта не более 30 дней|Шот жасы 30 күннен аспайды|Account age at most 30 days
Статистическая аномалия (Isolation Forest)|Статистикалық ауытқу (Isolation Forest)|Statistical anomaly (Isolation Forest)
Журнал аудита|Аудит журналы|Audit ledger
Блоки|Блоктар|Blocks
Сохранить снимок анализа|Талдау нәтижесін сақтау|Record analysis snapshot
Целостность подтверждена|Тұтастық расталды|Integrity verified
Целостность нарушена|Тұтастық бұзылды|Integrity failed
Экспорт журнала|Журналды жүктеу|Export ledger
Предыдущий хеш|Алдыңғы хеш|Previous hash
Хеш блока|Блок хеші|Block hash
Локальная цепочка SHA-256. Записи действуют в рамках сессии; полная перезапись цепочки не обнаруживается независимо.|Жергілікті SHA-256 тізбегі. Жазбалар сессияда сақталады; толық қайта жазу тәуелсіз анықталмайды.|Local SHA-256 chain. Session only; full rewrites cannot be independently detected.
Вопрос|Сұрақ|Question
Объясни основные признаки риска этого счёта.|Осы шоттың негізгі тәуекел белгілерін түсіндір.|Explain the main risk indicators for this account.
Спросить ИИ|ЖИ-ден сұрау|Ask AI
Анализируем…|Талдау жүріп жатыр…|Analyzing…
Разрешаю отправить сводку счёта и вопрос в OpenAI.|Шоттың қысқаша деректері мен сұрақты OpenAI-ға жіберуге рұқсат беремін.|I authorize sending the account summary and question to OpenAI.
Внешний API: только синтетические или разрешённые данные. Возможна оплата.|Сыртқы API: тек синтетикалық немесе рұқсат етілген деректер. Ақылы болуы мүмкін.|External API: synthetic or authorized data only. Charges may apply.
Модель|Модель|Model
Уменьшить анимации|Анимацияны азайту|Reduce motion'''.splitlines(): add(*line.split('|'))
def t(s):
    if LANG=='Русский': return s
    i=0 if LANG=='Қазақша' else 1
    return D.get(s,(s,s))[i]
def reason(s):
    def one(x):
        m=re.fullmatch(r'Сумма в ([\d.]+) раза выше медианы',x)
        if m and LANG!='Русский': return ('Сома медианадан '+m[1]+' есе жоғары') if LANG=='Қазақша' else ('Amount '+m[1]+' times the median')
        return t(x)
    return '; '.join(one(x) for x in s.split('; '))
