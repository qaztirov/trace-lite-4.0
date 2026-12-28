"""Build an offline demo from the three included synthetic CSVs only."""

import json
from pathlib import Path
from service import ROOT, sample, handle


def build(target):
    data = {name: sample(name) for name in ["main", "lab", "test"]}
    base = data["main"]
    pdf = handle(
        {"cmd": "dossier", "hash": base["hash"]}, {"data": base}, data.__getitem__
    )["pdf"]
    web = ROOT / "web"
    html = (web / "index.html").read_text(encoding="utf8")
    css = (web / "design.css").read_text(encoding="utf8")
    html = html.replace(
        '<link rel="stylesheet" href="design.css" />', "<style>" + css + "</style>"
    )
    encoded = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace(
        "<", "\\u003c"
    )
    script = (
        "<script>window.PREVIEW=" + encoded + ';window.DOSSIER="' + pdf + '";</script>'
    )
    html = html.replace("</head>", script + "</head>")
    for name in ("kz", "core", "views", "work", "events"):
        js = (web / (name + ".js")).read_text(encoding="utf8")
        html = html.replace(
            f'<script src="{name}.js"></script>', "<script>" + js + "</script>"
        )
    target.write_text(html, encoding="utf8")
    return pdf


if __name__ == "__main__":
    build(Path("TRACE-Lite-4.2.html"))
