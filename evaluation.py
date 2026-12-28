"""Evaluate after inference only. Never infer a negative label from absence."""

import io
import csv
import pandas as pd
from benchmark import BASE
from data_loader import load_data
from risk_engine import analyze


def truth(raw, ids):
    frame = pd.read_csv(
        io.BytesIO(raw),
        sep=None,
        engine="python",
        encoding="utf-8-sig",
        dtype=str,
        keep_default_na=False,
    )
    if not {"transaction_id", "label"}.issubset(frame):
        raise ValueError("labels")
    keys = frame.transaction_id.str.strip()
    labels = frame.label.str.strip()
    if (
        keys.duplicated().any()
        or len(frame) != len(ids)
        or set(keys) != set(ids)
        or not labels.isin(["0", "1"]).all()
    ):
        raise ValueError("labels")
    return dict(zip(keys, labels.astype(int)))


def metrics(target, predicted):
    if not len(target) or len(target) != len(predicted):
        raise ValueError("alignment")
    tp, fp, fn, tn = [
        sum(int(y) == a and int(p) == b for y, p in zip(target, predicted))
        for a, b in [(1, 1), (0, 1), (1, 0), (0, 0)]
    ]
    div = lambda n, d: n / d if d else None
    return dict(
        tp=tp,
        fp=fp,
        fn=fn,
        tn=tn,
        precision=div(tp, tp + fp),
        recall=div(tp, tp + fn),
        f1=div(2 * tp, 2 * tp + fp + fn),
        false_share=div(fp, tp + fp),
    )


def run():
    df = analyze(load_data(BASE / "challenge.csv"), audit=True)[0]
    labels = truth((BASE / "labels.csv").read_bytes(), df.transaction_id)
    y = df.transaction_id.map(labels)
    out = df[["transaction_id", "risk_score", "rules", "simple", "ml_anomaly"]].copy()
    out["label"] = y
    out.to_csv(BASE / "predictions.csv", index=False)
    report = []
    for method in ("risk_score", "rules", "simple", "ml_anomaly"):
        for cut in (
            [1] if method == "ml_anomaly" else [40, 55, 65, 70, 75, 80, 85, 90]
        ):
            r = metrics(y, (df[method] >= cut))
            report.append(dict(model=method, threshold=cut, **r))
            if cut in (70, 1):
                print(method, r)
    pd.DataFrame(report).to_csv(BASE / "metrics.csv", index=False)
    return report


if __name__ == "__main__":
    run()
