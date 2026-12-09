# /// script
# requires-python = ">=3.11"
# dependencies = ["rdflib>=7.1", "polars>=1.0"]
# ///
"""Exporta a camada semântica do rodado como RDF (Turtle).

Entradas (todas já existentes no repo, mais o histórico do beelink):
  pages/atlas/ontologia.json        classes, relações e chaves (bilíngue)
  pages/atlas/schema_graph.json     datasets, tabelas, colunas, chaves de join
  _rodado_metadata/catalog.parquet  linhas, bytes, datas, hash lógico
  promocoes.jsonl / checagens.jsonl ~/rodado/_historico/ no beelink

Saídas em docs/linked-data/:
  ontology.ttl   OWL + SKOS: classes, propriedades, domínios, conceitos-chave
  catalog.ttl    DCAT 3: datasets, tabelas, distribuições, colunas
  provenance.ttl PROV-O: promoções (revisões de tabela) e checagens de frescor

Nada de URL de fonte, caminho de raspador ou dado de pessoa entra no RDF:
só metadado agregado. A shape `rdo:NoExternalAccessShape` confere isso.

  uv run scripts/rdf/build_rdf.py --historico <dir com os .jsonl>
"""

from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

import polars as pl
from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.namespace import DCAT, DCTERMS, OWL, PROV, RDF, RDFS, SKOS, XSD

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "linked-data"

BASE = "https://rodado.xyz/"
RDO = Namespace(BASE + "ns#")          # vocabulário
CLS = Namespace(BASE + "ns/class/")    # classes da ontologia
ID = Namespace(BASE + "id/")           # instâncias do catálogo
PARQUET = URIRef("https://www.iana.org/assignments/media-types/application/vnd.apache.parquet")


def slug(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]", "_", s)


def camel(s: str) -> str:
    """'HAPPENS IN' -> 'happensIn', 'regiao_ibge' -> 'RegiaoIbge'."""
    parts = re.split(r"[^A-Za-z0-9]+", s.strip())
    parts = [p for p in parts if p]
    return parts[0].lower() + "".join(p.capitalize() for p in parts[1:])


def pascal(s: str) -> str:
    c = camel(s)
    return c[:1].upper() + c[1:]


def ds_iri(ds: str) -> URIRef:
    return ID[f"dataset/{slug(ds)}"]


def tab_iri(ds: str, t: str) -> URIRef:
    return ID[f"table/{slug(ds)}/{slug(t)}"]


def col_iri(ds: str, t: str, c: str) -> URIRef:
    return ID[f"table/{slug(ds)}/{slug(t)}/column/{slug(c)}"]


def key_iri(k: str) -> URIRef:
    return ID[f"key/{slug(k)}"]


def dom_iri(d: str) -> URIRef:
    return ID[f"domain/{slug(d)}"]


URL_RE = re.compile(r"\s*\(?https?://\S+\)?")


def txt(s: str) -> str:
    """Tira URL de texto livre: endereço de fonte não entra em nada público."""
    return URL_RE.sub("", s).strip()


ESTADO_EN = {"em dia": "up-to-date", "atrasada": "behind", "manual": "manual", "erro": "error",
             "morta": "dead-source", "estática": "static", "só pela BD": "via-base-dos-dados-only",
             "sem referência": "no-reference", "derivada": "derived"}


# Rótulos internos viram códigos neutros: nome de ferramenta, tipo de raspagem
# e caminho de arquivo não saem daqui.
ORIGEM_EN = {"gate": "gate", "recarga": "reload", "consolida": "consolidate", "backfill": "backfill",
             "novo": "new-table", "raspador novo": "new-table", "raspagem": "refresh",
             "frescor": "refresh", "pncp_consulta": "refresh", "completa_cpf": "repair",
             "conserto": "repair", "restauracao": "restore"}
MODO_EN = {"substitui": "replace", "anexa": "append", "parcial": "partial",
           "consolida": "consolidate", "nova": "new"}
CHECK_EN = {"regex": "automatic", "http_json": "automatic", "http_last_modified": "automatic",
            "retrato": "snapshot", "manual": "manual", "dead": "dead-source", "estatico": "static",
            "bd": "upstream-mirror", "derivado": "derived"}


# formato de origem, sem dizer como foi obtido
SOURCE_TYPE_EN = {"mirror": "upstream-mirror", "BD": "upstream-mirror", "desconhecido": "unknown",
                  "API": "web", "scraped": "web", "OData": "web", "parquet": "Parquet",
                  "BigQuery": "upstream-mirror", "derivação": "derived", "derivado": "derived"}


def SCOPE_EN(e: str | None) -> str:
    e = (e or "tabela").split(" ")[0]
    return {"tabela": "table", "arquivo": "file", "arquivos": "file"}.get(e, "partition")


def new_graph() -> Graph:
    g = Graph()
    for p, ns in [("rdo", RDO), ("rdc", CLS), ("id", ID), ("dcat", DCAT), ("dcterms", DCTERMS),
                  ("owl", OWL), ("prov", PROV), ("skos", SKOS), ("xsd", XSD)]:
        g.bind(p, ns)
    return g


def dt(s: str | None) -> Literal | None:
    if not s:
        return None
    s = s.strip().replace(" ", "T")
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        return Literal(s, datatype=XSD.date)
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}", s):
        s += ":00"
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}", s):
        return Literal(s, datatype=XSD.dateTime)
    return None


# ── vocabulário próprio (TBox mínima) ───────────────────────────────────────
def vocab(g: Graph) -> None:
    ont = URIRef(BASE + "ns")
    g.add((ont, RDF.type, OWL.Ontology))
    g.add((ont, RDFS.label, Literal("rodado ontology", lang="en")))
    g.add((ont, RDFS.comment, Literal(
        "Entities that the join keys of the rodado mirror of Brazilian public data identify, "
        "and how the mirror's tables reach them.", lang="en")))
    g.add((ont, OWL.versionInfo, Literal("1.0")))

    def cls(c, label, comment, sup=None):
        g.add((c, RDF.type, OWL.Class))
        g.add((c, RDFS.label, Literal(label, lang="en")))
        g.add((c, RDFS.comment, Literal(comment, lang="en")))
        if sup is not None:
            g.add((c, RDFS.subClassOf, sup))

    cls(RDO.Entity, "Entity", "A thing in the world that a key column identifies (municipality, company, school).")
    cls(RDO.Fact, "Fact", "Something that happens to an entity at a place and time (death, hospital stay, contract), "
        "recorded one per row and not identified by any single key column.", RDO.Entity)
    cls(RDO.Domain, "Domain", "Thematic domain of the catalog; used as dcat:theme.", SKOS.Concept)
    cls(RDO.KeyConcept, "Key concept", "A join key of the mirror: one column name, with its spellings, types and "
        "the canonical directory column it resolves to.", SKOS.Concept)
    cls(RDO.JoinPath, "Join path", "How one class reaches another inside the mirror: through which column or rule.")
    cls(RDO.Table, "Table", "One physical table of the mirror (a folder of Parquet files).", DCAT.Dataset)
    cls(RDO.Column, "Column", "A column of a mirror table.")
    cls(RDO.TableRevision, "Table revision", "The state of a table after one promotion.", PROV.Entity)
    cls(RDO.Promotion, "Promotion", "A swap that replaced or appended data in a mirror table, after the "
        "loss guard and the change log ran.", PROV.Activity)
    cls(RDO.FreshnessCheck, "Freshness check", "A comparison of the newest date at the source with the newest "
        "date in the mirror.", PROV.Activity)

    def prop(p, label, kind, dom=None, rng=None, comment=None):
        g.add((p, RDF.type, kind))
        g.add((p, RDFS.label, Literal(label, lang="en")))
        if comment:
            g.add((p, RDFS.comment, Literal(comment, lang="en")))
        if dom is not None:
            g.add((p, RDFS.domain, dom))
        if rng is not None:
            g.add((p, RDFS.range, rng))

    OP, DP = OWL.ObjectProperty, OWL.DatatypeProperty
    prop(RDO.relatedTo, "related to", OP, RDO.Entity, RDO.Entity, "Top property of every relation between classes.")
    prop(RDO.inDomain, "in domain", OP, None, RDO.Domain)
    prop(RDO.identifies, "identifies", OP, RDO.KeyConcept, OWL.Class,
         "The ontology class whose instances the key's values name.")
    prop(RDO.resolvesTo, "resolves to", DP, RDO.KeyConcept, XSD.string,
         "dataset.table.column of the directory that holds the canonical values.")
    prop(RDO.fromClass, "from class", OP, RDO.JoinPath, OWL.Class)
    prop(RDO.toClass, "to class", OP, RDO.JoinPath, OWL.Class)
    prop(RDO.property, "property", OP, RDO.JoinPath, OWL.ObjectProperty)
    prop(RDO.via, "via", DP, RDO.JoinPath, RDF.langString)
    prop(RDO.conceptualOnly, "conceptual only", DP, RDO.JoinPath, XSD.boolean,
         "True when the link exists in the world but the mirror cannot make it "
         "(de-identified microdata, masked tax ID, free text).")
    prop(RDO.column, "column", OP, RDO.Table, RDO.Column)
    prop(RDO.columnName, "column name", DP, RDO.Column, XSD.string)
    prop(RDO.position, "position", DP, RDO.Column, XSD.integer)
    prop(RDO.physicalType, "physical type", DP, RDO.Column, XSD.string)
    prop(RDO.joinKey, "join key", OP, RDO.Column, RDO.KeyConcept)
    prop(RDO.refersTo, "refers to", OP, RDO.Column, OWL.Class,
         "The class whose instances the column's values name or describe.")
    prop(RDO.rowCount, "row count", DP, None, XSD.long)
    prop(RDO.fileCount, "file count", DP, RDO.Table, XSD.integer)
    prop(RDO.logicalHash, "logical hash", DP, None, XSD.string,
         "Order-independent hash of the table's rows (adh120-v1).")
    prop(RDO.hashComputedAt, "hash computed at", DP, RDO.Table, XSD.dateTime)
    prop(RDO.sourceType, "source type", DP, RDO.Table, XSD.string)
    prop(RDO.coverageEnd, "coverage end", DP, None, XSD.string, "Latest period present in the data.")
    prop(RDO.lastPromotion, "last promotion", OP, None, RDO.Promotion)
    prop(RDO.origin, "origin", DP, RDO.Promotion, XSD.string,
         "Which pipeline promoted it: gate, reload, consolidate, backfill; other values are one-off paths.")
    prop(RDO.mode, "mode", DP, RDO.Promotion, XSD.string)
    prop(RDO.scope, "scope", DP, RDO.Promotion, XSD.string,
         "table, file or partition: what the row counts of the promotion refer to.")
    prop(RDO.partsSwapped, "parts swapped", DP, RDO.Promotion, XSD.integer)
    prop(RDO.rowsBefore, "rows before", DP, RDO.Promotion, XSD.long)
    prop(RDO.rowsAfter, "rows after", DP, RDO.Promotion, XSD.long)
    prop(RDO.netRowChange, "net row change", DP, RDO.Promotion, XSD.long,
         "rowsAfter - rowsBefore. Not the rows that entered: a changed row leaves and enters.")
    prop(RDO.rowsRemoved, "rows removed", DP, RDO.Promotion, XSD.long,
         "Old row versions that left the table (gone or changed), multiset comparison; "
         "they are kept in the change log, not lost.")
    prop(RDO.rowsDownloaded, "rows downloaded", DP, RDO.Promotion, XSD.long)
    prop(RDO.downloadHash, "download hash", DP, RDO.Promotion, XSD.string)
    prop(RDO.checkKind, "check kind", DP, RDO.FreshnessCheck, XSD.string)
    prop(RDO.state, "state", DP, RDO.FreshnessCheck, XSD.string)
    prop(RDO.sourceDate, "source date", DP, RDO.FreshnessCheck, XSD.string)
    prop(RDO.mirrorDate, "mirror date", DP, RDO.FreshnessCheck, XSD.string)
    prop(RDO.delayDays, "delay in days", DP, RDO.FreshnessCheck, XSD.integer)


def build(historico: Path) -> dict[str, Graph]:
    onto = json.loads((ROOT / "pages/atlas/ontologia.json").read_text())
    sg = json.loads((ROOT / "pages/atlas/schema_graph.json").read_text())
    cat = pl.read_parquet(ROOT / "_rodado_metadata/catalog.parquet")

    # ── ontology.ttl ────────────────────────────────────────────────────────
    go = new_graph()
    vocab(go)
    scheme = ID["domain"]
    go.add((scheme, RDF.type, SKOS.ConceptScheme))
    go.add((scheme, SKOS.prefLabel, Literal("Domains of the rodado catalog", lang="en")))
    # dois esquemas de domínio coexistem: o do atlas (12 temas do catálogo) e o da
    # ontologia (12 domínios de classe); os que coincidem no id viram um só conceito
    for d, nome in sg["domains"].items():
        go.add((dom_iri(d), RDF.type, RDO.Domain))
        go.add((dom_iri(d), SKOS.inScheme, scheme))
        go.add((dom_iri(d), SKOS.prefLabel, Literal(nome, lang="pt")))
    for d, v in onto["dominios"].items():
        go.add((dom_iri(d), RDF.type, RDO.Domain))
        go.add((dom_iri(d), SKOS.inScheme, scheme))
        if (dom_iri(d), SKOS.prefLabel, None) not in go:
            go.add((dom_iri(d), SKOS.prefLabel, Literal(v["nome"], lang="pt")))
        go.add((dom_iri(d), SKOS.prefLabel, Literal(v["nome_en"], lang="en")))
        if v["cor"] != d:
            go.add((dom_iri(d), SKOS.broadMatch, dom_iri(v["cor"])))

    classes = onto["classes"]
    cls_iri = [CLS[pascal(c["id"])] for c in classes]
    col2cls: dict[str, int] = {}   # nome de coluna -> índice da classe (primeira vence)
    for i, c in enumerate(classes):
        u = cls_iri[i]
        go.add((u, RDF.type, OWL.Class))
        go.add((u, RDFS.subClassOf, RDO.Fact if c["fato"] else RDO.Entity))
        go.add((u, RDFS.label, Literal(c["nome"], lang="pt")))
        go.add((u, RDFS.label, Literal(c["nome_en"], lang="en")))
        go.add((u, RDFS.comment, Literal(c["desc"], lang="pt")))
        go.add((u, RDFS.comment, Literal(c["desc_en"], lang="en")))
        go.add((u, RDO.inDomain, dom_iri(c["dom"])))
        go.add((u, RDO.rowCount, Literal(c["linhas"], datatype=XSD.long)))
        for nome, _n, _k in c["chaves"]:
            col2cls.setdefault(nome, i)
        for nome, _ref in c["conceitos"]:
            col2cls.setdefault(nome, i)

    props: dict[str, URIRef] = {}
    for j, r in enumerate(onto["relacoes"]):
        a, b = cls_iri[r["de"]], cls_iri[r["para"]]
        if r["tipo_en"] == "IS A":
            p = RDFS.subClassOf
            go.add((a, RDFS.subClassOf, b))
        else:
            p = props.get(r["tipo_en"])
            if p is None:
                p = props[r["tipo_en"]] = RDO[camel(r["tipo_en"])]
                go.add((p, RDF.type, OWL.ObjectProperty))
                go.add((p, RDFS.subPropertyOf, RDO.relatedTo))
                go.add((p, RDFS.label, Literal(r["tipo_en"].lower(), lang="en")))
                go.add((p, RDFS.label, Literal(r["tipo"].replace("_", " ").lower(), lang="pt")))
            # "todo A tem algum B por p": restrição existencial, não domínio/alcance,
            # porque a mesma propriedade liga pares diferentes de classes
            rs = BNode(f"r{j}")
            go.add((rs, RDF.type, OWL.Restriction))
            go.add((rs, OWL.onProperty, p))
            go.add((rs, OWL.someValuesFrom, b))
            go.add((a, RDFS.subClassOf, rs))
        jp = ID[f"joinpath/{j}"]
        go.add((jp, RDF.type, RDO.JoinPath))
        go.add((jp, RDO.fromClass, a))
        go.add((jp, RDO.toClass, b))
        go.add((jp, RDO.property, p))
        go.add((jp, RDO.via, Literal(r["via"], lang="pt")))
        go.add((jp, RDO.via, Literal(r["via_en"], lang="en")))
        go.add((jp, RDO.conceptualOnly, Literal(bool(r["conceito"]))))

    keys = sg["keys"]
    kscheme = ID["key"]
    go.add((kscheme, RDF.type, SKOS.ConceptScheme))
    go.add((kscheme, SKOS.prefLabel, Literal("Join keys of the rodado mirror", lang="en")))
    for k in keys:
        u = key_iri(k["n"])
        go.add((u, RDF.type, RDO.KeyConcept))
        go.add((u, SKOS.inScheme, kscheme))
        go.add((u, SKOS.prefLabel, Literal(k["n"])))
        for sp in k["sp"]:
            if sp != k["n"]:
                go.add((u, SKOS.altLabel, Literal(sp)))
        if k.get("desc"):
            go.add((u, SKOS.definition, Literal(k["desc"], lang="en")))
        if k.get("ref") and k["ref"] not in ("—", "-"):
            go.add((u, RDO.resolvesTo, Literal(k["ref"])))
        if k["cat"]:
            go.add((u, DCAT.theme, dom_iri(k["cat"])))
        if k["n"] in col2cls:
            go.add((u, RDO.identifies, cls_iri[col2cls[k["n"]]]))

    # ── catalog.ttl ─────────────────────────────────────────────────────────
    gc = new_graph()
    catalog = ID["catalog"]
    gc.add((catalog, RDF.type, DCAT.Catalog))
    gc.add((catalog, DCTERMS.title, Literal("rodado — a mirror of Brazilian public data", lang="en")))
    gc.add((catalog, DCTERMS.description, Literal(
        "Parquet+zstd mirror of Base dos Dados and directly scraped Brazilian public sources, "
        "queried with DuckDB.", lang="en")))
    gc.add((catalog, DCAT.themeTaxonomy, scheme))
    gc.add((catalog, FOAF_HOMEPAGE, URIRef(BASE)))

    meta = {(r["dataset"], r["table"]): r for r in cat.iter_rows(named=True)}
    keyset = {k["n"] for k in keys}

    for i, d in enumerate(sg["datasets"]):
        du = ds_iri(d["n"])
        gc.add((catalog, DCAT.dataset, du))
        gc.add((du, RDF.type, DCAT.Dataset))
        gc.add((du, DCTERMS.identifier, Literal(d["n"])))
        gc.add((du, DCTERMS.title, Literal(txt(d.get("fn") or d["n"]))))
        if d.get("de"):
            gc.add((du, DCTERMS.description, Literal(txt(d["de"]), lang="pt")))
        if d.get("dom"):
            gc.add((du, DCAT.theme, dom_iri(d["dom"])))
        gc.add((du, RDO.rowCount, Literal(d["r"], datatype=XSD.long)))
        if d.get("ate"):
            gc.add((du, RDO.coverageEnd, Literal(d["ate"])))

    for t in sg["tables"]:
        ds = sg["datasets"][t["ds"]]["n"]
        tu, du = tab_iri(ds, t["n"]), ds_iri(ds)
        m = meta.get((ds, t["n"]), {})
        gc.add((tu, RDF.type, RDO.Table))
        gc.add((tu, DCTERMS.identifier, Literal(f"{ds}.{t['n']}")))
        gc.add((tu, DCTERMS.title, Literal(t["n"])))
        gc.add((tu, DCTERMS.isPartOf, du))
        gc.add((du, DCTERMS.hasPart, tu))
        if m.get("description"):
            gc.add((tu, DCTERMS.description, Literal(txt(m["description"]), lang="pt")))
        gc.add((tu, RDO.rowCount, Literal(t["r"], datatype=XSD.long)))
        if t.get("ate"):
            gc.add((tu, RDO.coverageEnd, Literal(t["ate"])))
        for p, field in [(DCTERMS.issued, "primeira_coleta"), (DCTERMS.modified, "updated_at")]:
            v = dt(m.get(field))
            if v is not None:
                gc.add((tu, p, v))
        if m.get("source_type"):
            st = m["source_type"]
            st = SOURCE_TYPE_EN.get(st, SOURCE_TYPE_EN.get(st.lower(), st))
            gc.add((tu, RDO.sourceType, Literal(st)))
        if m.get("num_files"):
            gc.add((tu, RDO.fileCount, Literal(m["num_files"], datatype=XSD.integer)))
        if m.get("hash_logico"):
            gc.add((tu, RDO.logicalHash, Literal(m["hash_logico"])))
            v = dt(m.get("hash_calculado_em"))
            if v is not None:
                gc.add((tu, RDO.hashComputedAt, v))

        dist = ID[f"table/{slug(ds)}/{slug(t['n'])}/parquet"]
        gc.add((tu, DCAT.distribution, dist))
        gc.add((dist, RDF.type, DCAT.Distribution))
        gc.add((dist, DCAT.mediaType, PARQUET))
        gc.add((dist, DCTERMS.title, Literal(f"{ds}.{t['n']} (Parquet, zstd)")))
        gc.add((dist, DCAT.byteSize, Literal(t["b"], datatype=XSD.nonNegativeInteger)))
        gc.add((dist, DCAT.accessURL, URIRef("https://db.rodado.xyz/")))

        refers = set()
        for pos, (cn, ctype) in enumerate(t["c"], 1):
            cu = col_iri(ds, t["n"], cn)
            gc.add((tu, RDO.column, cu))
            gc.add((cu, RDF.type, RDO.Column))
            gc.add((cu, RDO.columnName, Literal(cn)))
            gc.add((cu, RDO.position, Literal(pos, datatype=XSD.integer)))
            gc.add((cu, RDO.physicalType, Literal(ctype)))
            if cn in keyset:
                gc.add((cu, RDO.joinKey, key_iri(cn)))
            if cn in col2cls:
                gc.add((cu, RDO.refersTo, cls_iri[col2cls[cn]]))
                refers.add(col2cls[cn])
        for ci in refers:
            gc.add((tu, DCTERMS.subject, cls_iri[ci]))

    # ── provenance.ttl ──────────────────────────────────────────────────────
    gp = new_graph()
    promos = [json.loads(x) for x in (historico / "promocoes.jsonl").read_text().splitlines() if x.strip()]
    # uma troca = (dataset, tabela, instante): a recarga do TSE grava uma linha por
    # arquivo trocado no mesmo segundo; isso é uma promoção só, uma revisão só
    groups: dict[tuple, list] = defaultdict(list)
    for p in promos:
        groups[(p["dataset"], p["tabela"], p["em"])].append(p)
    last_rev: dict[tuple, URIRef] = {}
    last_act: dict[tuple, URIRef] = {}
    seq = defaultdict(int)
    for (ds, tb, em), ps in sorted(groups.items(), key=lambda kv: kv[0][2]):
        k = (ds, tb)
        tu = tab_iri(*k)
        seq[k] += 1
        n = seq[k]
        act = ID[f"promotion/{slug(ds)}/{slug(tb)}/{n}"]
        rev = ID[f"table/{slug(ds)}/{slug(tb)}/revision/{n}"]
        scopes = {SCOPE_EN(p.get("escopo")) for p in ps}
        scope = "table" if scopes == {"table"} else ("file" if "file" in scopes else sorted(scopes)[0])
        origin = {ORIGEM_EN.get(p.get("origem"), "other") for p in ps}
        gp.add((act, RDF.type, RDO.Promotion))
        gp.add((act, PROV.endedAtTime, Literal(em, datatype=XSD.dateTime)))
        gp.add((act, RDO.origin, Literal(sorted(origin)[0])))
        gp.add((act, RDO.scope, Literal(scope)))
        if scope != "table":
            gp.add((act, RDO.partsSwapped, Literal(len(ps), datatype=XSD.integer)))
        modes = {MODO_EN.get(p.get("modo")) for p in ps} - {None}
        if modes:
            gp.add((act, RDO.mode, Literal(sorted(modes)[0])))
        # contagens somadas sobre as partes; com escopo "file" são linhas dos
        # arquivos trocados, não da tabela inteira
        for f, prop in [("linhas_antes", RDO.rowsBefore), ("linhas_depois", RDO.rowsAfter),
                        ("linhas_novas", RDO.netRowChange), ("saiu", RDO.rowsRemoved),
                        ("linhas_baixadas", RDO.rowsDownloaded)]:
            vals = [p[f] for p in ps if p.get(f) is not None]
            if len(vals) == len(ps):
                gp.add((act, prop, Literal(sum(vals), datatype=XSD.long)))
        if len(ps) == 1 and ps[0].get("hash_baixado"):
            gp.add((act, RDO.downloadHash, Literal(ps[0]["hash_baixado"])))
        gp.add((rev, RDF.type, RDO.TableRevision))
        gp.add((rev, PROV.specializationOf, tu))
        gp.add((rev, PROV.wasGeneratedBy, act))
        gp.add((rev, PROV.generatedAtTime, Literal(em, datatype=XSD.dateTime)))
        gp.add((act, PROV.generated, rev))
        if scope == "table" and len(ps) == 1 and ps[0].get("linhas_depois") is not None:
            gp.add((rev, RDO.rowCount, Literal(ps[0]["linhas_depois"], datatype=XSD.long)))
        if k in last_rev:
            gp.add((rev, PROV.wasRevisionOf, last_rev[k]))
            gp.add((act, PROV.used, last_rev[k]))
        last_rev[k], last_act[k] = rev, act
    for k, act in last_act.items():
        gp.add((tab_iri(*k), RDO.lastPromotion, act))

    checks = [json.loads(x) for x in (historico / "checagens.jsonl").read_text().splitlines() if x.strip()]
    cseq = defaultdict(int)
    for c in sorted(checks, key=lambda c: c["em"]):
        if not c.get("dataset"):
            continue
        k = (c["dataset"], c.get("tabela") or "_")
        cseq[k] += 1
        act = ID[f"check/{slug(k[0])}/{slug(k[1])}/{cseq[k]}"]
        gp.add((act, RDF.type, RDO.FreshnessCheck))
        gp.add((act, PROV.endedAtTime, Literal(c["em"], datatype=XSD.dateTime)))
        gp.add((act, PROV.used, tab_iri(*k) if c.get("tabela") else ds_iri(k[0])))
        if c.get("estado"):
            gp.add((act, RDO.state, Literal(ESTADO_EN.get(c["estado"], "other"))))
        if c.get("check"):
            gp.add((act, RDO.checkKind, Literal(CHECK_EN.get(c["check"], "other"))))
        for f, prop in [("data_fonte", RDO.sourceDate), ("data_espelho", RDO.mirrorDate)]:
            if c.get(f) and re.fullmatch(r"\d{4}(-\d{2}(-\d{2})?)?", str(c[f])):
                gp.add((act, prop, Literal(str(c[f]))))
        if isinstance(c.get("atraso_dias"), int):
            gp.add((act, RDO.delayDays, Literal(c["atraso_dias"], datatype=XSD.integer)))

    return {"ontology.ttl": go, "catalog.ttl": gc, "provenance.ttl": gp}


FOAF_HOMEPAGE = URIRef("http://xmlns.com/foaf/0.1/homepage")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--historico", type=Path, required=True,
                    help="pasta com promocoes.jsonl e checagens.jsonl (cópia de ~/rodado/_historico)")
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    for name, g in build(a.historico).items():
        g.serialize(a.out / name, format="turtle")
        print(f"{name}: {len(g):,} triples")


if __name__ == "__main__":
    main()
