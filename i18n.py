import re

D = {}


def add(r, k, e):
    D[r] = (k, e)


for line in """Разделение и повторное объединение средств|Қаражатты бөлу және қайта біріктіру|Splitting and reconverging funds
Низкий|Төмен|Low
Средний|Орташа|Medium
Высокий|Жоғары|High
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
Статистическая аномалия (Isolation Forest)|Статистикалық ауытқу (Isolation Forest)|Statistical anomaly (Isolation Forest)""".splitlines():
    add(*line.split("|"))


def t(s, LANG="Русский"):
    if LANG == "Русский":
        return s
    i = 0 if LANG == "Қазақша" else 1
    return D.get(s, (s, s))[i]


def reason(s, LANG="Русский"):
    def one(x):
        m = re.fullmatch(r"Сумма в ([\d.]+) раза выше медианы", x)
        if m and LANG != "Русский":
            return (
                ("Сома медианадан " + m[1] + " есе жоғары")
                if LANG == "Қазақша"
                else ("Amount " + m[1] + " times the median")
            )
        return t(x, LANG)

    return "; ".join(one(x) for x in s.split("; "))
