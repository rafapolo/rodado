# /// script
# requires-python = ">=3.11"
# dependencies = ["rdflib>=7.1", "pyshacl>=0.29"]
# ///
"""Valida os .ttl de docs/linked-data contra shapes.ttl e resume por shape.

  uv run scripts/rdf/validate.py            # resumo
  uv run scripts/rdf/validate.py --report r.ttl   # relatório SHACL completo
"""
import argparse
import sys
from collections import Counter
from pathlib import Path

from pyshacl import validate
from rdflib import Graph, Namespace
from rdflib.namespace import RDF, RDFS, OWL

SH = Namespace("http://www.w3.org/ns/shacl#")
DIR = Path(__file__).resolve().parents[2] / "docs" / "linked-data"

ap = argparse.ArgumentParser()
ap.add_argument("--report", type=Path)
a = ap.parse_args()

data = Graph()
for f in ("ontology.ttl", "catalog.ttl", "provenance.ttl"):
    data.parse(DIR / f)
shapes = Graph().parse(DIR / "shapes.ttl")
# rdfs: a classe de cada nó vem também da hierarquia (rdo:Table ⊑ dcat:Dataset)
conforms, report, _ = validate(data, shacl_graph=shapes, inference="rdfs",
                               advanced=True, allow_warnings=True)
print(f"triples: {len(data):,}  conforms: {conforms}")
by = Counter()
example = {}
for r in report.subjects(RDF.type, SH.ValidationResult):
    shape = report.value(r, SH.sourceShape)
    # shapes de propriedade são nós anônimos: subir até a NodeShape nomeada
    owner = next(shapes.subjects(SH.property, shape), shape) if shape is not None else None
    sev = report.value(r, SH.resultSeverity).split("#")[-1]
    key = (sev, str(owner).split("#")[-1], str(report.value(r, SH.resultPath) or "").split("/")[-1].split("#")[-1])
    by[key] += 1
    example.setdefault(key, (report.value(r, SH.focusNode), report.value(r, SH.resultMessage)))
for (sev, shape, path), n in by.most_common():
    focus, msg = example[(sev, shape, path)]
    print(f"{sev:9} {shape:24} {path:16} {n:6}  e.g. {focus}\n{'':52}{msg}")
if a.report:
    report.serialize(a.report, format="turtle")
sys.exit(0 if not any(s == "Violation" for s, _, _ in by) else 1)
