# /// script
# requires-python = ">=3.11"
# ///
"""Roda docs/linked-data/queries/*.rq num endpoint SPARQL e imprime cada resultado
como tabela Markdown, com o tempo que o QLever informa.

  uv run scripts/rdf/run_queries.py [--endpoint http://localhost:7019] [--rows 10]
"""
import argparse
import json
import urllib.parse
import urllib.request
from pathlib import Path

Q = Path(__file__).resolve().parents[2] / "docs" / "linked-data" / "queries"
ap = argparse.ArgumentParser()
ap.add_argument("--endpoint", default="http://localhost:7019")
ap.add_argument("--rows", type=int, default=10)
a = ap.parse_args()


def cell(b):
    if b is None:
        return ""
    v = b["value"]
    if b["type"] == "uri":
        v = v.replace("https://rodado.xyz/ns/class/", "rdc:").replace("https://rodado.xyz/id/", "id:")
    dt = b.get("datatype", "")
    if dt.endswith(("#long", "#integer", "#int")):
        v = f"{int(v):,}"
    return v.replace("|", "\\|")


for f in sorted(Q.glob("*.rq")):
    q = f.read_text()
    req = urllib.request.Request(a.endpoint, data=urllib.parse.urlencode({"query": q}).encode(),
                                 headers={"Accept": "application/sparql-results+json"})
    with urllib.request.urlopen(req) as r:
        res = json.load(r)
        ms = r.headers.get("X-Time", "")
    cols = res["head"]["vars"]
    rows = res["results"]["bindings"]
    print(f"### {f.name}  ({len(rows)} rows)\n")
    print("| " + " | ".join(cols) + " |")
    print("|" + "---|" * len(cols))
    for b in rows[: a.rows]:
        print("| " + " | ".join(cell(b.get(c)) for c in cols) + " |")
    print()
