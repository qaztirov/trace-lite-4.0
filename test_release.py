"""Run with python -m unittest -v. No network, no private data, no API key."""

import base64
import copy
import csv
import io
import unittest
from unittest.mock import patch

from evaluation import metrics, truth
from extras import verify
from risk_engine import score_of
from service import ROOT, sample, handle, pack


class Release(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.main = sample("main")
        cls.lab = sample("lab")
        cls.test = sample("test")

    def test_submission(self):
        with (ROOT / "results.csv").open(encoding="utf8") as f:
            reader = csv.DictReader(f)
            self.assertEqual(reader.fieldnames, ["transaction_id", "risk_score"])
            entries = list(reader)
        self.assertEqual(len(entries), 1000)
        rows = self.main["rows"]
        self.assertEqual(len(rows), 1000)
        self.assertEqual(
            {r["transaction_id"]: int(r["risk_score"]) for r in entries},
            {r["id"]: r["s"] for r in rows},
        )
        self.assertEqual(sum(r["s"] >= 70 for r in rows), 28)
        self.assertNotIn("labels", self.main)
        self.assertNotIn("labels", self.test)

    def test_explanations(self):
        for d in (self.main, self.lab, self.test):
            for r in d["rows"]:
                self.assertIn(r["s"], range(101))
                self.assertLessEqual(len(r["why"]), 3)
                self.assertTrue(all(len(w) == 4 and all(w) for w in r["why"]))
                self.assertEqual(score_of([(w[0], w[1]) for w in r["why"]]), r["s"])
                if r["s"] >= 70:
                    self.assertTrue(r["why"])

    def test_graph(self):
        self.assertEqual(len(self.test["rows"]), 290)
        self.assertEqual(
            {t for t, g in self.test["groups"]}, {"Chain", "Cycle", "Diamond"}
        )
        by_id = {r["id"]: r for r in self.main["rows"]}
        group = max(self.main["groups"], key=lambda p: len(p[1]))
        self.assertEqual(group[0], "Diamond")
        self.assertEqual(
            sum(by_id[key]["v"] for key in group[1] if by_id[key]["b"] == "ACC0137"),
            846900,
        )
        self.assertEqual(by_id["T000804"]["base"], 40)
        self.assertEqual(by_id["T000804"]["s"], 88)

    def test_label_validation(self):
        for rows in ["x,0", "x,1\nx,0", "y,0\nz,1", "x,1\ny,2"]:
            with self.assertRaises(ValueError):
                truth(("transaction_id,label\n" + rows).encode(), ["x", "y"])
        self.assertEqual(
            truth(b"transaction_id,label\ny,0\nx,1", ["x", "y"]), {"x": 1, "y": 0}
        )

    def test_saved_metrics_and_predictions(self):
        labels = self.lab["labels"]
        rows = self.lab["rows"]
        self.assertEqual(len(rows), 1308)
        with (ROOT / "validation/predictions.csv").open(encoding="utf8") as f:
            expected = list(csv.DictReader(f))
        self.assertEqual(len(expected), len(rows))
        for p, r in zip(expected, rows):
            self.assertEqual(p["transaction_id"], r["id"])
            self.assertEqual(
                [
                    int(p[k])
                    for k in ["risk_score", "rules", "simple", "ml_anomaly", "label"]
                ],
                [r["s"], r["r"], r["base"], r["ml"], labels[r["id"]]],
            )
        methods = {
            "risk_score": "s",
            "rules": "r",
            "simple": "base",
            "ml_anomaly": "ml",
        }
        with (ROOT / "validation/metrics.csv").open(encoding="utf8") as f:
            for entry in csv.DictReader(f):
                scores = metrics(
                    [labels[r["id"]] for r in rows],
                    [
                        r[methods[entry["model"]]] >= int(entry["threshold"])
                        for r in rows
                    ],
                )
                for k, v in scores.items():
                    if v is None:
                        self.assertEqual(entry[k], "")
                    else:
                        self.assertAlmostEqual(v, float(entry[k]))
        self.assertEqual(
            [self.lab["reference"][k] for k in ("P1", "P0", "N1", "N0")],
            [55, 4, 21, 1228],
        )

    def test_wrong_labels_do_not_change_scores(self):
        rows = self.test["rows"]
        lines = ["transaction_id,label"] + [r["id"] + ",1" for r in rows]
        labels = base64.b64encode(("\n".join(lines)).encode()).decode()
        s = {"data": copy.deepcopy(self.test)}
        handle(dict(cmd="labels", hash=self.test["hash"], data=labels), s)
        self.assertEqual(rows, s["data"]["rows"])
        self.assertEqual(sum(s["data"]["labels"].values()), 290)
        self.assertNotIn("labels", self.test)

    def test_unknown_csv(self):
        raw = "дата;отправитель;получатель;сумма;id;label\n25.01.2026 16:02;001;002;100,55;003;0\n"
        result = pack(raw.encode("cp1251"), "demo.csv", dayfirst=True)
        row = result["rows"][0]
        self.assertEqual(
            (row["a"], row["b"], row["id"], row["v"]), ("001", "002", "003", 100.55)
        )
        self.assertEqual(result["labels"], {"003": 0})
        self.assertEqual(result["groups"], [])
        self.assertEqual(
            result["rows"],
            pack(raw.replace(";003;0", ";003;1").encode(), "two.csv", dayfirst=True)[
                "rows"
            ],
        )

    def test_manual_csv(self):
        raw = b"when,s,t,money\n2026-12-01,003,004,45\n"
        state = {"data": self.main}
        preview = handle(
            dict(
                cmd="inspect",
                hash=self.main["hash"],
                name="tiny.csv",
                data=base64.b64encode(raw).decode(),
            ),
            state,
        )
        self.assertEqual(preview["count"], 1)
        mapping = dict(
            timestamp="when", sender_account="s", receiver_account="t", amount="money"
        )
        handle(dict(cmd="apply", mapping=mapping, hash=self.main["hash"]), state)
        self.assertEqual(state["data"]["rows"][0]["id"], "T000001")
        with self.assertRaisesRegex(ValueError, "stale"):
            handle(dict(cmd="report", hash=self.main["hash"]), state)

    def test_invalid_csv(self):
        prefix = "id,date,from,to,amount\n"
        for data in [
            "x,wrong,a,b,50",
            "x,2026-01-01,,b,45",
            "x,2026-01-01,a,b,0",
            "x,2026-01-01,a,b,7\nx,2026-01-01,a,b,5",
        ]:
            with self.assertRaises(ValueError):
                pack((prefix + data).encode(), "bad.csv")
        with self.assertRaises(ValueError):
            pack(b"bad,file\nx,y\n", "bad.csv")

    def test_journal_and_scopes(self):
        s = {"data": self.main}
        command = {"cmd": "audit", "hash": self.main["hash"]}
        handle(command, s)
        log = handle(command, s)["chain"]
        self.assertTrue(verify(log))
        forged = copy.deepcopy(log)
        forged[0]["event"]["high"] += 1
        self.assertFalse(verify(forged))
        with self.assertRaisesRegex(ValueError, "integrity"):
            handle(dict(command, cmd="restore", chain=forged), s)
        with self.assertRaisesRegex(ValueError, "scope"):
            handle(dict(command, cmd="report", ids=["missing"]), s)

    def test_pdf(self):
        for lang in range(3):
            m = dict(
                hash=self.lab["hash"],
                cmd="report",
                lang=lang,
                ids=[self.lab["rows"][0]["id"]],
                note="Тексеру\nҚазақша\nПроверка",
            )
            out = base64.b64decode(handle(m, {"data": self.lab})["pdf"])
            self.assertTrue(out.startswith(b"%PDF") and b"%%EOF" in out)

    @patch("service.ask", side_effect=TimeoutError())
    def test_no_online_without_consent(self, ask):
        m = dict(
            hash=self.main["hash"],
            cmd="ask",
            account="ACC0223",
            question="?",
            token="dummy",
            model="gemini-mock",
        )
        with self.assertRaisesRegex(ValueError, "consent"):
            handle(m, {"data": self.main})
        ask.assert_not_called()
        self.assertEqual(
            handle(dict(m, consent=True), {"data": self.main})["error"], "network"
        )
        ask.assert_called_once()
        self.assertNotIn("city", str(ask.call_args[0][3]))


if __name__ == "__main__":
    unittest.main()
