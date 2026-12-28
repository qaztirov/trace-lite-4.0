import pandas as pd
import numpy as np
import io

CORE = ["timestamp", "sender_account", "receiver_account", "amount"]
REQUIRED = ["transaction_id"] + CORE + ["channel", "city", "sender_account_age_days"]
ALIASES = {
    "timestamp": [
        "date",
        "datetime",
        "time",
        "transaction_date",
        "күні",
        "дата",
        "дата и время",
    ],
    "sender_account": [
        "sender",
        "from",
        "source",
        "from_account",
        "sender_id",
        "жіберуші",
        "отправитель",
    ],
    "receiver_account": [
        "receiver",
        "to",
        "target",
        "to_account",
        "receiver_id",
        "алушы",
        "получатель",
    ],
    "amount": ["sum", "value", "сумма", "transaction_amount", "сома"],
    "transaction_id": ["id", "transaction", "операция"],
    "channel": ["канал"],
    "city": ["город"],
    "sender_account_age_days": ["age", "account_age", "возраст счёта"],
}


def read_raw(raw):
    for enc in (
        ["utf-16"]
        if raw.startswith((b"\xff\xfe", b"\xfe\xff"))
        else ["utf-8-sig", "cp1251"]
    ):
        try:
            return pd.read_csv(
                io.BytesIO(raw),
                sep=None,
                engine="python",
                dtype=str,
                encoding=enc,
                keep_default_na=False,
                nrows=10001,
            )
        except UnicodeDecodeError:
            continue
    raise ValueError("Unsupported encoding")


def guess(df):
    cols = {str(c).strip().lower(): c for c in df.columns}
    return {
        k: next((cols[a] for a in [k] + ALIASES.get(k, []) if a in cols), None)
        for k in REQUIRED
    }


def normalize(raw, mapping=None, dayfirst=False):
    if raw.empty or len(raw) > 10000 or len(raw.columns) > 125:
        raise ValueError("rows")
    mapping = guess(raw) if mapping is None else mapping
    if any(not mapping.get(k) for k in CORE):
        raise ValueError("Map date, sender, receiver and amount")
    used = [v for v in mapping.values() if v is not None]
    if len(set(used)) != len(used):
        raise ValueError("Each source column must be unique")
    df = pd.DataFrame({k: raw[v] for k, v in mapping.items() if v is not None})
    if "transaction_id" not in df:
        df["transaction_id"] = ["T%06d" % (i + 1) for i in range(len(df))]
    for k in ["channel", "city"]:
        if k not in df:
            df[k] = "Unknown"
        df[k] = df[k].replace("", "Unknown").fillna("Unknown")
    if "sender_account_age_days" not in df:
        df["sender_account_age_days"] = np.nan
    df["timestamp"] = pd.to_datetime(
        df.timestamp, format="mixed", errors="coerce", dayfirst=dayfirst, utc=True
    ).dt.tz_convert(None)
    df["amount"] = pd.to_numeric(
        df.amount.str.replace(r"\s", "", regex=True).str.replace(",", ".", regex=False),
        errors="coerce",
    )
    provided_age = df.sender_account_age_days.fillna("").astype(str).str.strip().ne("")
    df["sender_account_age_days"] = pd.to_numeric(
        df.sender_account_age_days, errors="coerce"
    )
    if (provided_age & df.sender_account_age_days.isna()).any() or (
        df.sender_account_age_days.dropna() % 1 != 0
    ).any():
        raise ValueError("range")
    for k in ["transaction_id", "sender_account", "receiver_account"]:
        df[k] = df[k].str.strip()
    if df.transaction_id.str.match(r"^[=+@-]").any():
        raise ValueError("Invalid transaction ID")
    if (df.sender_account_age_days.dropna() > 1000000).any() or (
        df.amount > 1e16
    ).any():
        raise ValueError("range")
    if any(
        df[k].str.len().max() > 120
        for k in [
            "transaction_id",
            "sender_account",
            "receiver_account",
            "channel",
            "city",
        ]
    ):
        raise ValueError("length")
    bad = (
        df[CORE + ["transaction_id"]].isna().any(axis=1)
        | (~np.isfinite(df.amount))
        | (df.amount <= 0)
        | (df[["transaction_id", "sender_account", "receiver_account"]] == "").any(
            axis=1
        )
        | (df.sender_account_age_days < 0)
    )
    if bad.any():
        raise ValueError("Invalid rows: " + str(int(bad.sum())))
    df = df.drop_duplicates()
    if df.empty or df.transaction_id.duplicated().any():
        raise ValueError("Empty file or conflicting transaction IDs")
    if len(df) > 10000:
        raise ValueError("Prototype limit: 10,000 rows")
    return df[REQUIRED].sort_values("timestamp", kind="stable").reset_index(drop=True)


def load_data(source):
    raw = source.read() if hasattr(source, "read") else open(source, "rb").read()
    return normalize(read_raw(raw))
