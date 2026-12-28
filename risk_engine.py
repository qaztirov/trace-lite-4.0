import pandas as pd
from patterns import detect_patterns
from extras import cycles, anomalies


def score_of(flags):
    score = 0.0
    for w, _ in flags[:3]:
        score += (100 - score) * w / 100
    return round(score)


def analyze(df, audit=False):
    df = df.sort_values("timestamp", kind="stable").reset_index(drop=True).copy()
    chains, diamonds, transit, examples = detect_patterns(df)
    cycle_examples = cycles(df)
    cycle_ids = {i for _, ids in cycle_examples for i in ids}
    examples += cycle_examples
    df["ml_anomaly"] = anomalies(df)
    global_median = df.amount.median()
    medians = df.groupby("sender_account").amount.median()
    counts = df.sender_account.value_counts()
    # Compute centered window counts once per dataset.
    from collections import Counter

    def in_window(group, minutes, distinct):
        left = right = 0
        counts = Counter()
        times = group.timestamp.tolist()
        senders = group.sender_account.tolist()
        limit = pd.Timedelta(minutes=minutes)
        for i, ts in zip(group.index, times):
            while right < len(times) and times[right] <= ts + limit:
                counts[senders[right]] += 1
                right += 1
            while times[left] < ts - limit:
                counts[senders[left]] -= 1
                if not counts[senders[left]]:
                    del counts[senders[left]]
                left += 1
            yield i, (len(counts) if distinct else right - left)

    incoming = {
        i: n
        for _, g in df.groupby("receiver_account")
        for i, n in in_window(g, 30, True)
    }
    outgoing = {
        i: n for _, g in df.groupby("sender_account") for i, n in in_window(g, 5, False)
    }
    scores = []
    reasons = []
    breakdowns = []
    rules = []
    simple = []
    for index, r in enumerate(df.itertuples(index=False)):
        flags = []

        def add(weight, reason):
            flags.append((weight, reason))

        if r.transaction_id in cycle_ids:
            add(78, "Циклический перевод (Cycle)")
        elif r.transaction_id in diamonds:
            add(80, "Разделение и повторное объединение средств (Diamond)")
        elif r.transaction_id in chains:
            add(75, "Цепочка из трёх последовательных переводов")
        elif r.transaction_id in transit:
            add(40, "Быстрый перевод большей части поступившей суммы")
        baseline = (
            medians[r.sender_account]
            if counts[r.sender_account] >= 5
            else global_median
        )
        if r.amount >= 5 * baseline:
            add(30, f"Сумма в {r.amount/baseline:.1f} раза выше медианы")
        if incoming[index] >= 4:
            add(35, "Не менее 4 отправителей за час")
        if outgoing[index] >= 3:
            add(25, "Не менее 3 переводов за 10 минут")
        if any(
            0.97 * p <= r.amount < p for p in [50000, 100000, 200000, 500000, 1000000]
        ):
            add(20, "Сумма чуть ниже круглого порога")
        if r.sender_account_age_days <= 30:
            add(15, "Возраст счёта не более 30 дней")
        if r.timestamp.hour < 5:
            add(10, "Ночная операция")
        if r.ml_anomaly:
            add(12, "Статистическая аномалия (Isolation Forest)")
        flags.sort(reverse=True)
        if audit:
            # Remove the ML flag before truncation so the next indicator is included.
            rules.append(score_of([p for p in flags if p[0] != 12]))
            simple.append(
                score_of([p for p in flags if p[0] not in (12, 40, 75, 78, 80)])
            )
        breakdowns.append(tuple(flags[:3]))
        scores.append(score_of(flags))
        reasons.append(
            "; ".join(t for _, t in flags[:3]) or "Признаки риска не обнаружены"
        )
    if audit:
        df["rules"] = rules
        df["simple"] = simple
    df["risk_components"] = breakdowns
    df["risk_score"] = scores
    df["reasons"] = reasons
    df["risk_level"] = df.risk_score.map(level)
    accounts = pd.concat(
        [
            df.rename(columns={"sender_account": "account"}),
            df.rename(columns={"receiver_account": "account"}),
        ],
        ignore_index=True,
    )
    accounts = accounts.sort_values("risk_score", ascending=False).drop_duplicates(
        "account"
    )[["account", "risk_score", "risk_level", "reasons", "transaction_id"]]
    return df, accounts, examples


def level(score):
    return "Высокий" if score >= 70 else "Средний" if score >= 40 else "Низкий"


if __name__ == "__main__":
    from data_loader import load_data

    df, _, _ = analyze(load_data("transactions.csv"))
    df[["transaction_id", "risk_score"]].sort_values("transaction_id").to_csv(
        "results.csv", index=False
    )
