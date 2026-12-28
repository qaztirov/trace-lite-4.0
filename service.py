"""Analysis and command handlers shared by Streamlit and offline tests."""

import base64
import hashlib
import json
from datetime import datetime
from pathlib import Path
from urllib.error import HTTPError
import pandas as pd
from data_loader import guess, normalize, read_raw, REQUIRED
from evaluation import truth
from extras import ask, append_block, verify
from i18n import reason
from investigation import communities
from risk_engine import analyze
from executive import report

ROOT = Path(__file__).parent
LANGS = ["Русский", "Қазақша", "English"]
SAMPLES = {
    "main": "transactions.csv",
    "test": "trace_test_transactions.csv",
    "lab": "validation/challenge.csv",
}


def pack(raw, name, mapping=None, dayfirst=False, labels=None):
    frame = read_raw(raw)
    columns = mapping or guess(frame)
    clean = normalize(frame, columns, dayfirst)
    if (
        "label" in frame
        and columns.get("transaction_id")
        and "label" not in columns.values()
    ):
        if labels is None:
            lookup = frame[[columns["transaction_id"], "label"]].copy()
            lookup.columns = ["transaction_id", "label"]
            labels = lookup.to_csv(index=False).encode()
    # Do not pass labels, ID-derived features or scenario names to the scorer.
    scored, accounts, groups = analyze(clean, audit=True)
    digest = hashlib.sha256(
        clean.to_csv(index=False, lineterminator="\n").encode()
    ).hexdigest()
    records = []
    for row in scored.itertuples(index=False):
        records.append(
            dict(
                id=row.transaction_id,
                at=str(row.timestamp),
                a=row.sender_account,
                b=row.receiver_account,
                v=float(row.amount),
                ch=row.channel,
                city=row.city,
                age=(
                    None
                    if pd.isna(row.sender_account_age_days)
                    else int(row.sender_account_age_days)
                ),
                s=int(row.risk_score),
                r=int(row.rules),
                base=int(row.simple),
                ml=int(row.ml_anomaly),
                why=[
                    [int(w), *[reason(text, lang) for lang in LANGS]]
                    for w, text in row.risk_components
                ],
            )
        )
    result = dict(
        name=Path(name).name[:110],
        hash=digest,
        rows=records,
        groups=[[kind, list(ids)] for kind, ids in groups],
        communities=[sorted(g) for g in communities(scored)],
        rawCount=len(frame),
    )
    with (ROOT / "validation/metrics.csv").open(encoding="utf8") as f:
        import csv

        ref = next(
            x
            for x in csv.DictReader(f)
            if x["threshold"] == "70" and x["model"] == "risk_score"
        )
    result["reference"] = dict(
        P1=int(ref["tp"]),
        P0=int(ref["fp"]),
        N1=int(ref["fn"]),
        N0=int(ref["tn"]),
        precision=float(ref["precision"]),
        recall=float(ref["recall"]),
        f1=float(ref["f1"]),
        falseShare=float(ref["false_share"]),
    )
    if labels is not None:
        result["labels"] = truth(labels, scored.transaction_id)
    return result


def sample(which):
    path = ROOT / SAMPLES[which]
    res = pack(
        path.read_bytes(),
        path.name,
        labels=(
            (ROOT / "validation/labels.csv").read_bytes() if which == "lab" else None
        ),
    )
    res["sample"] = which
    if which == "lab":
        scenarios = pd.read_csv(ROOT / "validation/labels.csv")
        res["scenarios"] = dict(zip(scenarios.transaction_id, scenarios.scenario))
    return res


def unpack(msg):
    if len(msg["data"]) > 16 * 1024 * 1024:
        raise ValueError("oversize")
    return base64.b64decode(msg["data"], validate=True)


def handle(msg, session, load=sample):
    d = session["data"]
    cmd = msg["cmd"]
    if msg.get("hash") != d["hash"]:
        raise ValueError("stale")
    lang = int(msg.get("lang", 0))
    rows = d["rows"]
    ids = {r["id"] for r in rows}
    if cmd == "inspect":
        raw = unpack(msg)
        frame = read_raw(raw)
        if frame.empty or len(frame) > 10000 or len(frame.columns) > 125:
            raise ValueError("rows")
        session["pending_csv"] = (raw, msg["name"])
        return dict(
            columns=list(frame),
            preview=frame.head(3).values.tolist(),
            mapping=guess(frame),
            count=len(frame),
        )
    if cmd in ("apply", "sample"):
        if cmd == "apply":
            raw, name = session["pending_csv"]
            mapping = {k: msg["mapping"].get(k) for k in REQUIRED}
            new = pack(raw, name, mapping, bool(msg.get("dayfirst")))
        else:
            new = load(msg["sample"])
        session["data"] = new
        session.pop("pending_csv", None)
        return dict(changed=True)
    if cmd == "labels":
        values = truth(unpack(msg), ids)
        session["data"] = {**d, "labels": values, "scenarios": {}, "customLabels": True}
        return dict(labeled=True)
    if cmd == "dossier":
        main = load("main")
        lab = load("lab")
        team = [
            x.strip()[:85] for x in str(msg.get("team", "")).splitlines() if x.strip()
        ][:5]
        pdf = report(
            main,
            main["rows"],
            "QUATATHON    /    Данные организаторов    /    Кейс 2",
            "",
            0,
            jury=(lab, team),
        )
        return dict(pdf=base64.b64encode(pdf).decode())
    if cmd == "report":
        selected = set(msg.get("ids", []))
        if not selected or not selected <= ids:
            raise ValueError("scope")
        subset = [r for r in rows if r["id"] in selected]
        pdf = report(
            d,
            subset,
            str(msg.get("title", ""))[:110],
            str(msg.get("note", ""))[:3500],
            lang,
        )
        return dict(pdf=base64.b64encode(pdf).decode())
    if cmd == "ask":
        if msg.get("consent") is not True or not msg.get("token", "").strip():
            raise ValueError("consent")
        account = msg["account"]
        related = [r for r in rows if account in (r["a"], r["b"])]
        if not related:
            raise ValueError("scope")
        top = sorted(related, key=lambda r: -r["s"])[:20]
        context = {
            "count": len(related),
            "high_risk": sum(r["s"] >= 70 for r in related),
            "transfers": [
                dict(
                    id=r["id"],
                    direction="out" if r["a"] == account else "in",
                    amount=r["v"],
                    score=r["s"],
                    signals=[w[lang + 1] for w in r["why"]],
                )
                for r in top
            ],
        }
        try:
            out = ask(
                msg["token"].strip(),
                msg["model"].strip(),
                msg["question"][:1500],
                context,
                LANGS[lang],
            )
            return dict(answer=out)
        except HTTPError as err:
            return dict(error="http", status=err.code)
        except Exception:
            return dict(error="network")
    if cmd == "audit":
        chain = session.setdefault("journals", {}).setdefault(d["hash"], [])
        if not verify(chain):
            raise ValueError("integrity")
        event = {
            "dataset": d["hash"],
            "kind": msg.get("kind", "snapshot")[:40],
            "transactions": len(rows),
            "high": sum(r["s"] >= 70 for r in rows),
        }
        if msg.get("item"):
            event["item"] = str(msg["item"])[:120]
        append_block(chain, event)
        return dict(chain=chain)
    if cmd == "restore":
        chain = msg["chain"]
        if (
            len(chain) > 5000
            or not verify(chain)
            or any(x["event"]["dataset"] != d["hash"] for x in chain)
        ):
            raise ValueError("integrity")
        existing = session.setdefault("journals", {}).setdefault(d["hash"], [])
        if chain[: len(existing)] != existing:
            raise ValueError("integrity")
        session["journals"][d["hash"]] = chain
        return dict(chain=chain)
    raise ValueError("command")
