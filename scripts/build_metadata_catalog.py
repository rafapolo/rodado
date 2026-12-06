#!/usr/bin/env python3
"""Build a queryable metadata catalog parquet (`_rodado_metadata/catalog.parquet`)
for all tables on beelink, merging:
  - Table/dataset listing from parquet directories
  - Row counts, file sizes and mtimes from DuckDB parquet_metadata
  - Provenance info (source URL, status, notes) from tasks/done/datasets_to_scrap_done.md
  - Base dos Dados attribution for everything that is *not* independently
    scraped — the mirrored portion of the project, whose schema snapshot lives
    in docs/context/schema_ddl.sql

Rows carry a `source` column:
  - `disk`          parquet on beelink; rows measured with parquet_metadata
  - `duckdb_native` no parquet, but the view reads a native table inside
                    basedosdados.duckdb and has rows; counted via DuckDB
  - `view_only`     no parquet and no rows — genuinely orphaned
  - `view_derivada` no parquet: the view only joins other tables that have parquet
                    (novo_bolsa_familia = pagamento JOIN favorecido); rows=0 so the
                    same rows are not counted twice

Counting tables or rows means filtering `source <> 'view_only'`, not
`source = 'disk'`: the latter drops ~93,8M real rows of br_ms_sipni.
"""

import csv
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import yaml
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BEELINK_HOST = os.environ.get("BEELINK_HOST", "beelink")

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# Schemas that exist only as DuckDB views and carry no project data: BigQuery
# leftovers, GCP audit logs, and the catalog's own views. Keeping them would
# make the table/dataset counts lie.
JUNK_SCHEMAS = {
    "main",              # _rodado_metadata / _rodado_datasets — self-reference
    "logs",              # cloudaudit_googleapis_com_* — GCP audit leftovers
    "test_dataset",      # upstream Base dos Dados test fixture
    "dataset_new_arch",  # upstream Base dos Dados test fixture
    "information_schema",
    "pg_catalog",
}

# Everything not listed in datasets_to_scrap.md is mirrored from Base dos Dados.
BD_SOURCE_NAME = "Base dos Dados"
BD_SOURCE_TYPE = "mirror"
# Per-dataset BD slugs are not derivable from the dataset id (the site resolves
# them client-side, so a guessed /dataset/<slug> URL cannot be verified). The
# search URL always resolves and lands on the right dataset.
BD_SEARCH_URL = "https://basedosdados.org/search?q={dataset}"

# One-line dataset descriptions -- edit docs/context/dataset_descriptions.yaml,
# never this file or the generated catalog.parquet/docs/catalog.md.
DATASET_DESCRIPTIONS_PATH = REPO_ROOT / "docs" / "context" / "dataset_descriptions.yaml"

# Curated dataset.table -> SQL expression for "most recent date the data
# itself covers" -- edit docs/context/dataset_freshness.yaml, never this file
# or the generated catalog.parquet. Not auto-detected: a column-name
# heuristic (anything with "data"/"ano" in it) would silently latch onto
# birthdates, election dates, per-record timestamps -- wrong signal that
# looks authoritative. Only curated, verified entries go in.
DATASET_FRESHNESS_PATH = REPO_ROOT / "docs" / "context" / "dataset_freshness.yaml"

# datasets_to_scrap.md holds several tables that all start with "Source" but
# carry different columns, so match the layout, not the keyword. Only these two
# name real beelink datasets; the `Source | Pipeline | Node Types | Auth | ...`
# ones list mcp-todo pipelines that have no data on disk.
#   value = (dataset column, format, status, date, notes) — None where absent
SCRAP_LAYOUTS = {
    ("Source", "Beelink path", "Format", "Status", "Last updated", "Notes"):
        {"dataset": 2, "source_type": 3, "status": 4, "date": 5, "notes": 6},
    ("Source", "Pipeline", "CDN slug", "Period", "Rows", "Files", "Notes"):
        {"dataset": 2, "source_type": None, "status": None, "date": None, "notes": 7},
}

SEP_RE = re.compile(r"^\|[\s:|-]*-[\s:|-]*\|?$")
URL_RE = re.compile(r"(?:https?|ftp)://[^\s)`|,;]+")
# Most notes name the endpoint as a bare backticked host rather than a full URL
# (`dadosabertos.compras.gov.br`); accept those as a fallback.
HOST_RE = re.compile(
    r"`([a-z0-9][a-z0-9.-]*\.(?:gov\.br|jus\.br|leg\.br|tc\.br|org\.br|com\.br"
    r"|mil\.br|org|com|net|io|eu|br))`"
)


# ---------------------------------------------------------------------------
# Parse docs/context/schema_ddl.sql — the Base dos Dados schema snapshot
# ---------------------------------------------------------------------------

def parse_ddl_tables(path: Path) -> set[tuple[str, str]]:
    """Return {(dataset, table)} declared in the Base dos Dados DDL snapshot.

    Used only to mark which mirrored tables have a confirmed upstream schema —
    the snapshot is partial, so absence from it does not mean a table is not
    from Base dos Dados."""
    if not path.exists():
        return set()
    out = set()
    for m in re.finditer(r"^CREATE TABLE ([a-z0-9_]+)\.([a-z0-9_]+)", path.read_text(), re.M):
        out.add((m.group(1), m.group(2)))
    return out


# ---------------------------------------------------------------------------
# Parse datasets_to_scrap.md into a lookup dict
# ---------------------------------------------------------------------------

def split_row(line: str) -> list[str]:
    """Split a markdown table row on | while respecting `backticked` cells."""
    cells = []
    current = ""
    in_backtick = False
    for ch in line:
        if ch == "`":
            in_backtick = not in_backtick
            current += ch
        elif ch == "|" and not in_backtick:
            cells.append(current.strip())
            current = ""
        else:
            current += ch
    if current.strip():
        cells.append(current.strip())
    return cells


def parse_markdown_table(path: Path) -> dict[str, dict]:
    scraped = {}
    cols = None
    if not path.exists():
        return scraped

    with open(path) as f:
        lines = f.readlines()

    lines = [l.strip() for l in lines]
    for i, line in enumerate(lines):
        # Blank lines and loose paragraphs do not end a table: a note written
        # between two rows (datasets_to_scrap_done.md had one at line 63) used to
        # drop every row after it until the next header. Only a header row —
        # the one right above a |---| separator — switches the layout.
        if not line.startswith("|") or SEP_RE.match(line):
            continue

        cells = split_row(line)
        # cells[0] is the empty string before the leading pipe
        header = tuple(c for c in cells[1:] if c)
        nxt = next((l for l in lines[i + 1:] if l), "")
        if SEP_RE.match(nxt):
            cols = SCRAP_LAYOUTS.get(header)  # None: a table layout we do not read
            continue
        if cols is None or len(cells) <= cols["notes"]:
            continue

        beelink_path = cells[cols["dataset"]].strip("` ")
        # `~/...` marks a mirror kept outside ~/rodado, deliberately uncatalogued
        if not beelink_path or beelink_path.startswith("~") or beelink_path == "—":
            continue

        def cell(key, default=""):
            i = cols[key]
            return cells[i].strip() if i is not None and i < len(cells) else default

        notes = cell("notes")
        # datasets_to_scrap.md has no URL column — take the first URL mentioned
        # anywhere in the row, falling back to the first backticked hostname.
        urls = URL_RE.findall(line)
        if urls:
            source_url = urls[0].rstrip(".")
            # A `{FINAIS,PRELIM}` template is cut at its comma — keep the
            # prefix before an unclosed brace rather than half a template.
            if "{" in source_url and "}" not in source_url.split("{")[-1]:
                source_url = source_url[:source_url.rindex("{")]
        else:
            host = HOST_RE.search(line)
            source_url = f"https://{host.group(1)}" if host else ""
        info = {
            "source_name": cells[1].strip(),
            "source_url": source_url,
            "source_type": (cell("source_type") or "scraped").split()[0],
            "status": cell("status") or "done",
            "notes": notes[:500],
        }
        dates = re.findall(r"\d{4}-\d{2}-\d{2}", cell("date"))
        if dates:
            info["scrape_date"] = dates[-1]

        # Store by dataset name (first path segment). The cell may list several
        # paths (`a/x`, `b/y`) and brace a set of datasets (`br_ibge_{lspa,pia}/t`).
        caminhos = re.findall(r"`([^`]+)`", cells[cols["dataset"]]) or [beelink_path]
        for caminho in caminhos:
            seg = caminho.split("/")[0]
            m = re.fullmatch(r"([a-z0-9_]*)\{([a-z0-9_,]+)\}([a-z0-9_]*)", seg)
            for ds in ([m.group(1) + x + m.group(3) for x in m.group(2).split(",")] if m else [seg]):
                if re.fullmatch(r"[a-z_][a-z0-9_]+", ds):
                    scraped[ds] = info

    return scraped


# ---------------------------------------------------------------------------
# Deploy and run scan script on beelink
# ---------------------------------------------------------------------------

def get_tables_from_beelink() -> list[dict]:
    """Get all tables from beelink — both from parquet directories on disk
    AND from DuckDB views that don't have local parquet (e.g. stale views
    left over from before the local-parquet migration, or DuckDB-internal
    schemas like main, _local_rais_cnpj, politicos)."""

    # Phase 1: parquet directories on disk (with row counts from parquet_metadata)
    shell_script = """#!/bin/bash
cd ~/rodado
for dsdir in br_* global_* world_* mundo_* eu_* un_* us_*; do
  [ -d "$dsdir" ] || continue
  for tbdir in "$dsdir"/*/; do
    [ -d "$tbdir" ] || continue
    tbl=$(basename "$tbdir")
    # ** e nao * : tabelas particionadas (ex. br_ana_telemetria/series_vazao_diaria,
    # em bacia=XX/) ficavam com rows=0 e num_files=0 no catalogo. O ** tambem casa
    # arquivo direto no diretorio, entao as tabelas planas seguem contando igual.
    # data do parquet mais recente: e a unica "quando foi espelhado" que
    # existe para as tabelas do Base dos Dados, que nao tem scrape_date.
    mt=$(find "$tbdir" -name '*.parquet' -printf '%TY-%Tm-%Td %TH:%TM\n' 2>/dev/null | sort -r | head -1)
    result=$(~/bin/duckdb -csv -c "SET enable_progress_bar=false;
WITH pm AS (
  SELECT file_name, row_group_id, row_group_num_rows, total_compressed_size
  FROM parquet_metadata('${tbdir}**/*.parquet')
),
row_groups AS (
  SELECT DISTINCT file_name, row_group_id, row_group_num_rows FROM pm
)
SELECT 'disk' AS src, '${dsdir}' AS d, '${tbl}' AS t,
  (SELECT count(DISTINCT file_name) FROM pm) AS nf,
  coalesce((SELECT sum(row_group_num_rows) FROM row_groups), 0) AS r,
  coalesce((SELECT sum(total_compressed_size) FROM pm), 0) AS b;" 2>/dev/null)
    if [ $? -eq 0 ]; then
      echo "${result},${mt}"
    else
      echo "disk,${dsdir},${tbl},0,0,0,${mt}"
    fi
  done
done
"""
    local_script = os.path.join(tempfile.mkdtemp(), "scan_tables.sh")
    with open(local_script, "w") as f:
        f.write(shell_script)
    os.chmod(local_script, 0o755)
    remote_script = f"/tmp/rodado_scan_{os.getpid()}.sh"
    try:
        subprocess.run(
            ["scp", local_script, f"{BEELINK_HOST}:{remote_script}"],
            capture_output=True, timeout=15, check=True,
        )
        # 600 s deixou de bastar em 2026-10-07 (1.234 tabelas, ~8.500 arquivos só no
        # CNPJ): a varredura estourou e o catálogo saiu com tudo view_only, 0 linhas.
        proc = subprocess.run(
            ["ssh", BEELINK_HOST, f"bash {remote_script}"],
            capture_output=True, timeout=3600,
        )
        subprocess.run(["ssh", BEELINK_HOST, f"rm {remote_script}"], capture_output=True, timeout=10)
    except (subprocess.TimeoutExpired, subprocess.CalledProcessError) as e:
        # sem a varredura do disco não há catálogo: abortar, nunca publicar vazio
        sys.exit(f"varredura do disco no beelink falhou ({e}); nada foi gravado nem publicado")
    finally:
        shutil.rmtree(os.path.dirname(local_script), ignore_errors=True)

    tables = {}
    if proc.returncode == 0:
        for line in proc.stdout.decode().split("\n"):
            line = line.strip()
            if not line or not "," in line or line.startswith("src,d"):
                continue
            parts = line.split(",")
            if len(parts) < 6:
                continue
            try:
                key = (parts[1].strip(), parts[2].strip())
                if key[0] in JUNK_SCHEMAS:
                    continue
                if key not in tables:
                    tables[key] = {
                        "dataset": parts[1].strip(),
                        "table": parts[2].strip(),
                        "num_files": int(parts[3]),
                        "rows": int(parts[4]),
                        "size_bytes": int(parts[5]),
                        "mtime": parts[6].strip() if len(parts) > 6 else "",
                        "source": "disk",
                    }
            except (ValueError, IndexError):
                pass

    if not tables:
        sys.exit("varredura do disco no beelink não devolveu nenhuma tabela "
                 f"(exit {proc.returncode}); nada foi gravado nem publicado")

    # Phase 2: DuckDB schemas/views that don't have disk dirs
    sql = """
SELECT table_schema, table_name
FROM information_schema.tables
WHERE table_schema NOT IN ('pg_catalog', 'information_schema')
  AND table_type = 'VIEW'
ORDER BY table_schema, table_name;
"""
    tmp = tempfile.NamedTemporaryFile(mode="wb", suffix=".sql", delete=False)
    tmp.write(b"SET enable_progress_bar=false;\n")
    tmp.write(sql.encode("utf-8"))
    tmp.close()
    remote_tmp = f"/tmp/rodado_cat2_{os.getpid()}.sql"
    try:
        subprocess.run(["scp", tmp.name, f"{BEELINK_HOST}:{remote_tmp}"],
                       capture_output=True, timeout=15, check=True)
        proc2 = subprocess.run(
            ["ssh", BEELINK_HOST, f"~/bin/duckdb -readonly ~/rodado/basedosdados.duckdb -csv < {remote_tmp} && rm {remote_tmp}"],
            capture_output=True, timeout=30,
        )
    except subprocess.TimeoutExpired:
        print("DuckDB schema query timed out", file=sys.stderr)
        proc2 = None
    finally:
        os.unlink(tmp.name)

    if proc2 and proc2.returncode == 0:
        for line in proc2.stdout.decode().split("\n"):
            line = line.strip()
            if not line or not "," in line or line.startswith("table_schema"):
                continue
            parts = line.split(",", 1)
            if len(parts) < 2:
                continue
            ds = parts[0].strip()
            tbl = parts[1].strip()
            key = (ds, tbl)
            if ds in JUNK_SCHEMAS:
                continue
            if key not in tables:
                # View with no parquet behind it — the data it pointed at (a
                # dead bucket, a local import) is gone. Kept so the breakage
                # stays visible.
                tables[key] = {
                    "dataset": ds,
                    "table": tbl,
                    "num_files": 0,
                    "rows": 0,
                    "size_bytes": 0,
                    "mtime": "",
                    "source": "view_only",
                }


    # Phase 2b: a view with no parquet is not automatically broken.
    #
    # It used to be recorded as rows=0 / view_orfa on the assumption that its
    # data was gone. That is wrong for the `br_ms_sipni_*` and `politicos`
    # views, which read native tables stored *inside* basedosdados.duckdb —
    # `doses_agregadas` alone holds 93.785.056 rows. Counting via
    # parquet_metadata reports 0 because there is no parquet, not because there
    # is no data. So ask DuckDB instead of assuming.
    no_parquet = [k for k, v in tables.items() if v["source"] == "view_only"]
    # Uma view que só junta outras views com parquet (br_cgu_novo_bolsa_familia.novo_bolsa_familia
    # = pagamento JOIN favorecido, desde 2026-10-22) tem linhas, mas são as mesmas da
    # pagamento: contá-las somaria 840 mi de linhas duas vezes. Fica listada, com rows=0.
    derivadas = _views_derivadas(no_parquet, {k for k, v in tables.items() if v["source"] == "disk"})
    for key in derivadas:
        tables[key]["source"] = "view_derivada"
    no_parquet = [k for k in no_parquet if k not in derivadas]
    if no_parquet:
        counts = _count_via_duckdb(no_parquet)
        _guarda_contagens(counts)
        anteriores = _contagens_anteriores([k for k in no_parquet if k not in counts])
        for key in no_parquet:
            n = counts.get(key)
            if n is None and anteriores.get(key):
                # view remota que não respondeu agora (R2 do healthbr-data): vale a contagem do
                # catálogo anterior, em vez de a tabela sumir do catálogo
                tables[key]["source"] = "duckdb_native"
                tables[key]["rows"] = anteriores[key]
                tables[key]["probe"] = "anterior"
                print(f"  ! {key[0]}.{key[1]}: contagem do catálogo anterior ({anteriores[key]:,})", file=sys.stderr)
            elif n is None:
                tables[key]["probe"] = "failed"
            elif n > 0:
                tables[key]["source"] = "duckdb_native"
                tables[key]["rows"] = n
            else:
                tables[key]["probe"] = "empty"

    return list(tables.values())


CONTAGENS_VIEWS = "~/rodado/_rodado_metadata/contagens_views.json"


def _contagens_anteriores(keys):
    """Última contagem boa de cada view sem parquet ({"ds.tab": linhas}, gravada a cada contagem que dá certo)."""
    if not keys:
        return {}
    proc = subprocess.run(["ssh", BEELINK_HOST, f"cat {CONTAGENS_VIEWS} 2>/dev/null || echo {{}}"],
                          capture_output=True, text=True, timeout=30)
    try:
        d = json.loads(proc.stdout or "{}")
    except json.JSONDecodeError:
        return {}
    return {k: d[f"{k[0]}.{k[1]}"] for k in keys if d.get(f"{k[0]}.{k[1]}")}


def _guarda_contagens(counts):
    if not counts:
        return
    proc = subprocess.run(["ssh", BEELINK_HOST, f"cat {CONTAGENS_VIEWS} 2>/dev/null || echo {{}}"],
                          capture_output=True, text=True, timeout=30)
    try:
        d = json.loads(proc.stdout or "{}")
    except json.JSONDecodeError:
        d = {}
    d.update({f"{k[0]}.{k[1]}": n for k, n in counts.items() if n > 0})
    subprocess.run(["ssh", BEELINK_HOST, f"cat > {CONTAGENS_VIEWS}"], input=json.dumps(d, indent=1, sort_keys=True),
                   text=True, timeout=30)


def _views_derivadas(keys, com_parquet):
    """As views de `keys` cujo SQL não lê arquivo e só cita, em FROM/JOIN, tabelas com parquet."""
    if not keys:
        return set()
    lista = ", ".join(f"('{d}', '{t}')" for d, t in keys)
    proc = subprocess.run(
        ["ssh", BEELINK_HOST, "~/bin/duckdb -readonly -json ~/rodado/basedosdados.duckdb"],
        input=("SET enable_progress_bar=false;\nSELECT schema_name AS d, view_name AS t, sql FROM duckdb_views() "
               f"WHERE (schema_name, view_name) IN ({lista});\n").encode(), capture_output=True, timeout=60)
    try:
        views = json.loads(proc.stdout.decode()[proc.stdout.decode().index("["):])
    except ValueError:
        return set()
    out = set()
    for v in views:
        sql = v["sql"] or ""
        alvos = re.findall(r"\b(?:FROM|JOIN)\s+\"?(\w+)\"?\.\"?(\w+)\"?", sql, flags=re.I)
        if "read_parquet" not in sql and alvos and all(a in com_parquet for a in alvos):
            out.add((v["d"], v["t"]))
    return out


def _count_via_duckdb(keys):
    """Row counts for tables DuckDB can reach but parquet_metadata cannot.

    Returns {(dataset, table): rows}; a key is absent when its count failed, so
    the caller can tell "no data" from "could not ask" instead of writing a
    confident zero over both.

    Uma sessão por view, cada uma com tempo próprio: até 2026-12-06 era um UNION ALL só, e a view
    remota br_ms_sipni_microdados.vacinacao_2020 (R2 público), quando travava, levava junto a
    contagem de politicos e _local_rais_cnpj, que sumiam do catálogo.
    """
    out = {}
    for ds, tbl in keys:
        sql = f"SET enable_progress_bar=false;\nSELECT count(*) AS n FROM \"{ds}\".\"{tbl}\";\n"
        try:
            proc = subprocess.run(
                ["ssh", BEELINK_HOST, "timeout 240 ~/bin/duckdb -readonly ~/rodado/basedosdados.duckdb -csv -noheader"],
                input=sql.encode("utf-8"), capture_output=True, timeout=300,
            )
        except subprocess.TimeoutExpired:
            print(f"  ! row-count {ds}.{tbl}: tempo esgotado", file=sys.stderr)
            continue
        linhas = [l.strip() for l in proc.stdout.decode().splitlines() if l.strip().isdigit()]
        if proc.returncode == 0 and linhas:
            out[(ds, tbl)] = int(linhas[-1])
        else:
            print(f"  ! row-count {ds}.{tbl} falhou: {proc.stderr.decode()[:160]}", file=sys.stderr)
    return out


def _probe_freshness_dates(freshness_map):
    """Curated dataset.table -> SQL expression from dataset_freshness.yaml,
    resolved to `SELECT max(<expr>)` per entry, batched into one DuckDB
    session. Returns {(dataset, table): "YYYY-MM-DD"}; an entry absent from
    the result (query failed, or expression is null in the YAML) means "we
    don't know", not "no gap" -- never write a confident date over that.
    """
    entries = [(k, expr) for k, expr in freshness_map.items() if expr]
    if not entries:
        return {}
    selects = []
    for key, expr in entries:
        ds, tbl = key.split(".", 1)
        selects.append(
            f"SELECT '{ds}' AS d, '{tbl}' AS t, "
            f"CAST(max({expr}) AS VARCHAR) AS last_date FROM \"{ds}\".\"{tbl}\""
        )
    union = "\nUNION ALL ".join(selects)
    tmp = tempfile.NamedTemporaryFile(mode="wb", suffix=".sql", delete=False)
    tmp.write(b"SET enable_progress_bar=false;\n")
    tmp.write((union + ";\n").encode("utf-8"))
    tmp.close()
    remote = f"/tmp/rodado_cat4_{os.getpid()}.sql"
    out = {}
    try:
        subprocess.run(["scp", tmp.name, f"{BEELINK_HOST}:{remote}"],
                       capture_output=True, timeout=15, check=True)
        proc = subprocess.run(
            ["ssh", BEELINK_HOST,
             f"~/bin/duckdb -readonly ~/rodado/basedosdados.duckdb -csv < {remote}; rm -f {remote}"],
            capture_output=True, timeout=120,
        )
    except (subprocess.TimeoutExpired, subprocess.CalledProcessError) as exc:
        print(f"  ! freshness probe failed: {exc}", file=sys.stderr)
        return out
    finally:
        os.unlink(tmp.name)
    if proc.returncode != 0:
        print(f"  ! freshness probe failed: {proc.stderr.decode()[:200]}", file=sys.stderr)
        return out
    for line in proc.stdout.decode().split("\n"):
        parts = line.strip().split(",")
        if len(parts) == 3 and parts[0] and parts[2]:
            out[(parts[0], parts[1])] = parts[2][:10]  # date part only
    return out


# ---------------------------------------------------------------------------
# Merge and write
# ---------------------------------------------------------------------------

def load_fontes_bd() -> dict:
    """docs/context/privado/fontes_originais_bd.json (só local, fora do git): {dataset: {tabelas, fontes: [{url, tabelas|None}]}}."""
    path = REPO_ROOT / "docs" / "context" / "privado" / "fontes_originais_bd.json"
    return json.loads(path.read_text()) if path.exists() else {}


def _na_bd(fontes_bd: dict, ds: str, tabela: str) -> bool:
    """A tabela existe no Base dos Dados? Pelo JSON da API; vale só com o JSON presente."""
    return tabela in fontes_bd.get(ds, {}).get("tabelas", [])


def fonte_original_bd(fontes_bd: dict, ds: str, tabela: str) -> str:
    """A primeira fonte declarada para a tabela; a ligada à tabela vence a do dataset todo."""
    d = fontes_bd.get(ds)
    if not d or tabela not in d.get("tabelas", []):
        return ""
    fs = d.get("fontes", [])
    for f in fs:
        if f.get("tabelas") and tabela in f["tabelas"]:
            return f["url"]
    for f in fs:
        if not f.get("tabelas"):
            return f["url"]
    return ""


def load_fontes() -> dict:
    """{(dataset, tabela): url} e {(dataset, None): url} do campo `fonte` de
    docs/context/privado/source_freshness_checks.yaml — a fonte original de onde o dado é
    baixado hoje. Chave `dataset.tabela` vale para a tabela; chave `dataset.*`
    vale para todas as tabelas do dataset."""
    import yaml
    path = REPO_ROOT / "docs" / "context" / "privado" / "source_freshness_checks.yaml"
    if not path.exists():
        return {}
    out = {}
    for chave, c in (yaml.safe_load(path.read_text()) or {}).items():
        if not isinstance(c, dict) or not c.get("fonte"):
            continue
        ds, _, tb = chave.partition(".")
        out[(ds, None if tb in ("", "*") else tb)] = c["fonte"]
        out.setdefault((ds, None), c["fonte"])
    return out


def load_atualizacoes() -> tuple[dict, dict]:
    """Última promoção de cada tabela (~/rodado/_historico/promocoes.jsonl: gate, consolida do PNCP,
    recarga do TSE desde 2026-11-26, retroativo pelos carimbos desde 2026-10-07) e o último hash
    lógico (~/rodado/_integridade/hashes.jsonl). Fora do ar, colunas vazias."""
    r = subprocess.run(["ssh", BEELINK_HOST, "cat ~/rodado/_historico/promocoes.jsonl; echo ---; "
                        "cat ~/rodado/_integridade/hashes.jsonl"], capture_output=True, text=True, timeout=120)
    prom, _, hashes = r.stdout.partition("---")
    ult, hs = {}, {}
    for linha in prom.splitlines():
        try:
            x = json.loads(linha)
        except ValueError:
            continue
        k = (x["dataset"], x["tabela"])
        if x["em"] >= ult.get(k, {}).get("em", ""):
            ult[k] = x
    for linha in hashes.splitlines():
        try:
            x = json.loads(linha)
        except ValueError:
            continue
        ds, _, tab = x["tabela"].partition(".")
        if x.get("calculado_em", "") >= hs.get((ds, tab), {}).get("calculado_em", ""):
            hs[(ds, tab)] = x
    return ult, hs


def build_catalog():
    # Resolved rows (done/mcp-live/excluded) live in the done/ split file, not
    # the active one (see its 2026-08-24 split header) — merge both, or every
    # dataset moved there falls through to the `info is None` branch below and
    # gets silently misattributed as a Base dos Dados mirror. Caught live
    # 2026-08-25: br_ok_queridodiario (Querido Diário, a project scrape long
    # since marked `done`) was showing source_name='Base dos Dados' in
    # _rodado_metadata for exactly this reason. Active file wins on a key
    # collision (shouldn't happen — a dataset lives in one file at a time).
    scraped_info = parse_markdown_table(REPO_ROOT / "tasks" / "done" / "datasets_to_scrap_done.md")
    # The open queue lives in tasks/routine/ since 2026-11-04 (tasks/plans/
    # before) and uses pt-BR headers that this parser skips; tasks/ is
    # gitignored, so a fresh clone has neither file.
    for queue in (REPO_ROOT / "tasks" / "routine" / "datasets_to_scrap.md",
                  REPO_ROOT / "tasks" / "plans" / "datasets_to_scrap.md"):
        if queue.exists():
            scraped_info.update(parse_markdown_table(queue))
            break
    ddl_tables = parse_ddl_tables(REPO_ROOT / "docs" / "context" / "schema_ddl.sql")
    fontes = load_fontes()
    fontes_bd = load_fontes_bd()
    beelink_tables = get_tables_from_beelink()

    if not beelink_tables:
        print("ERROR: no tables from beelink", file=sys.stderr)
        sys.exit(1)

    print(f"Got {len(beelink_tables)} tables from beelink", file=sys.stderr)
    print(f"  {len(scraped_info)} scraped datasets in datasets_to_scrap.md + done/datasets_to_scrap_done.md", file=sys.stderr)
    print(f"  {len(ddl_tables)} tables in the Base dos Dados DDL snapshot", file=sys.stderr)
    total_rows = sum(t["rows"] for t in beelink_tables)
    print(f"Total rows: {total_rows:,}", file=sys.stderr)


    import pyarrow as pa
    import pyarrow.parquet as pq

    schema = pa.schema([
        ("dataset", pa.string()),
        ("table", pa.string()),
        ("description", pa.string()),
        ("source_name", pa.string()),
        ("source_url", pa.string()),
        ("source_type", pa.string()),
        ("rows", pa.int64()),
        ("num_files", pa.int64()),
        ("size_bytes", pa.int64()),
        ("scrape_date", pa.string()),
        ("primeira_coleta", pa.string()),
        ("last_date", pa.string()),
        ("status", pa.string()),
        ("provenance_notes", pa.string()),
        ("source", pa.string()),
        ("updated_at", pa.string()),
        ("original_source_url", pa.string()),
        # monitorar atualizações: última promoção (promocoes.jsonl) e último hash lógico
        ("ultima_promocao", pa.string()),
        ("ultima_promocao_origem", pa.string()),
        ("ultima_promocao_linhas_novas", pa.int64()),
        ("ultima_promocao_saiu", pa.int64()),
        ("hash_logico", pa.string()),
        ("hash_calculado_em", pa.string()),
    ])
    atualizacoes, hashes = load_atualizacoes()
    print(f"  {len(atualizacoes)} tabelas com promoção registrada, {len(hashes)} com hash lógico", file=sys.stderr)

    with open(DATASET_DESCRIPTIONS_PATH) as f:
        dataset_descriptions = yaml.safe_load(f) or {}
    print(f"  {len(dataset_descriptions)} dataset descriptions loaded from "
          f"{DATASET_DESCRIPTIONS_PATH.relative_to(REPO_ROOT)}", file=sys.stderr)

    with open(DATASET_FRESHNESS_PATH) as f:
        freshness_map = yaml.safe_load(f) or {}
    freshness_dates = _probe_freshness_dates(freshness_map)
    print(f"  {len(freshness_dates)}/{len(freshness_map)} freshness dates resolved from "
          f"{DATASET_FRESHNESS_PATH.relative_to(REPO_ROOT)}", file=sys.stderr)

    arrays = {f.name: [] for f in schema}
    n_bd = 0
    missing_descriptions = set()
    for t in beelink_tables:
        ds = t["dataset"]
        info = scraped_info.get(ds)
        # A provenance row names a dataset, not a table: a dataset that got a
        # scraped table next to mirrored ones (br_cgu_emendas_parlamentares,
        # br_tse_eleicoes) would relabel the mirrored ones as scraped. A table
        # confirmed in the Base dos Dados snapshot stays mirrored.
        if (ds, t["table"]) in ddl_tables:
            info = None

        if (info is None and fontes_bd and not _na_bd(fontes_bd, ds, t["table"])
                and (ds, t["table"]) not in ddl_tables):
            # Nem linha no done/ nem tabela na BD (pela API de metadados): ou é nossa
            # (os *_historico, br_rodado_*) ou a BD a tirou do ar. Antes caía como
            # espelho da BD, que é a única coisa que se sabe que ela não é hoje.
            info = {
                "source_name": "Sem procedência registrada",
                "source_url": "",
                "source_type": "desconhecido",
                "status": "sem_procedencia",
                "scrape_date": t.get("mtime", "")[:10],
                "notes": ("Não existe hoje no Base dos Dados (API de metadados) nem tem linha em "
                          "tasks/done/datasets_to_scrap_done.md: tabela nossa sem registro ou "
                          "tirada da BD depois de espelhada. Registrar a fonte lá."),
            }

        if info is None:
            # Not independently scraped => mirrored from Base dos Dados.
            # schema_ddl.sql is a partial snapshot of that mirror, so it can
            # confirm a table but never rule one out.
            n_bd += 1
            confirmed = (ds, t["table"]) in ddl_tables
            info = {
                "source_name": BD_SOURCE_NAME,
                "source_url": BD_SEARCH_URL.format(dataset=ds),
                "source_type": BD_SOURCE_TYPE,
                "status": "mirrored",
                "scrape_date": t.get("mtime", "")[:10],
                "notes": (
                    "Espelho do Base dos Dados; schema confirmado em "
                    "docs/context/schema_ddl.sql."
                    if confirmed else
                    "Espelho do Base dos Dados; fora do recorte de "
                    "docs/context/schema_ddl.sql."
                ),
            }

        status = info.get("status", "mirrored")
        notes = info.get("notes", "")
        if t["source"] == "view_only":
            # Asked DuckDB and it really is empty (or unreachable) — never
            # report it as mirrored data.
            status = "view_orfa"
            notes = ("View DuckDB sem parquet local e sem linhas. " + notes).strip()
        elif t["source"] == "view_derivada":
            notes = ("View que junta outras tabelas deste dataset (sem parquet próprio); as linhas "
                     "estão contadas na tabela de fatos, aqui ficam 0 para não somar duas vezes. " + notes).strip()
        elif t["source"] == "duckdb_native":
            # Real data, just not stored as parquet: the view reads a native
            # table inside basedosdados.duckdb. Counted via DuckDB, not
            # parquet_metadata.
            notes = ("Tabela nativa dentro de basedosdados.duckdb, sem parquet "
                     "em ~/rodado. Consulte pela view, nao por read_parquet. " + notes).strip()

        description = dataset_descriptions.get(ds, "")
        if not description:
            missing_descriptions.add(ds)

        arrays["dataset"].append(ds)
        arrays["table"].append(t["table"])
        arrays["description"].append(description)
        arrays["source_name"].append(info.get("source_name", ""))
        # a fonte original declarada no YAML versionado vence a primeira URL achada na
        # linha do datasets_to_scrap_done.md (local, fora do git, e com a última linha
        # do dataset vencendo — o que deixava fonte morta no catálogo depois de uma troca)
        # o padrão de dataset não vale para tabela espelhada do Base dos Dados no mesmo dataset
        padrao_ds = None if info.get("status") == "mirrored" else fontes.get((ds, None))
        arrays["source_url"].append(fontes.get((ds, t["table"])) or padrao_ds or info.get("source_url", ""))
        arrays["source_type"].append(info.get("source_type", ""))
        arrays["rows"].append(t["rows"])
        arrays["num_files"].append(t["num_files"])
        arrays["size_bytes"].append(t["size_bytes"])
        # scrape_date = a coleta mais recente: a última promoção (promocoes.jsonl) quando é mais nova que a
        # data registrada na procedência, que é a 1ª coleta e não anda (decidido 2026-12-05, a pedido).
        # A 1ª coleta fica em primeira_coleta.
        primeira = info.get("scrape_date", "") or t.get("mtime", "")[:10]
        promo = atualizacoes.get((ds, t["table"]), {}).get("em", "")[:10]
        arrays["scrape_date"].append(max(primeira, promo))
        arrays["primeira_coleta"].append(primeira)
        arrays["last_date"].append(freshness_dates.get((ds, t["table"]), ""))
        arrays["status"].append(status)
        arrays["provenance_notes"].append(notes[:500])
        arrays["source"].append(t["source"])
        # quando NÓS regravamos a tabela pela última vez: data e hora do parquet mais
        # novo no beelink (muda no sync do BD, na raspagem e no gate do
        # atualiza_fonte.py, que não mexe no scrape_date). Até 2026-10-08 isto era a
        # data da regeneração do catálogo, igual em todas as linhas. Sem parquet
        # (tabela nativa do .duckdb), o scrape_date.
        arrays["updated_at"].append(t.get("mtime") or info.get("scrape_date", "") or "")
        # de onde a BD diz que o dado vem, para tabela que também existe na BD
        # (docs/context/privado/fontes_originais_bd.json, só local, gerado por scripts/gera_fontes_bd.ts)
        arrays["original_source_url"].append(fonte_original_bd(fontes_bd, ds, t["table"]))
        u, h = atualizacoes.get((ds, t["table"]), {}), hashes.get((ds, t["table"]), {})
        arrays["ultima_promocao"].append(u.get("em", ""))
        arrays["ultima_promocao_origem"].append(u.get("origem", ""))
        arrays["ultima_promocao_linhas_novas"].append(u.get("linhas_novas"))
        arrays["ultima_promocao_saiu"].append(u.get("saiu"))
        arrays["hash_logico"].append(h.get("hash", ""))
        arrays["hash_calculado_em"].append(h.get("calculado_em", ""))

    print(f"  {n_bd} tables attributed to {BD_SOURCE_NAME}", file=sys.stderr)
    if missing_descriptions:
        print(f"  {len(missing_descriptions)} dataset(s) missing a description "
              f"in {DATASET_DESCRIPTIONS_PATH.relative_to(REPO_ROOT)}: "
              f"{', '.join(sorted(missing_descriptions)[:10])}"
              f"{' ...' if len(missing_descriptions) > 10 else ''}", file=sys.stderr)

    pa_table = pa.table(arrays, schema=schema)

    outdir = REPO_ROOT / "_rodado_metadata"
    outdir.mkdir(exist_ok=True)
    outpath = outdir / "catalog.parquet"
    pq.write_table(pa_table, outpath)
    print(f"Wrote {len(beelink_tables)} rows to {outpath} ({outpath.stat().st_size / 1024:.0f} KB)", file=sys.stderr)

    # Rsync to beelink
    subprocess.run(
        ["ssh", BEELINK_HOST, "mkdir -p ~/rodado/_rodado_metadata"],
        capture_output=True, timeout=10,
    )
    subprocess.run(
        ["rsync", "-avz", str(outpath), f"{BEELINK_HOST}:~/rodado/_rodado_metadata/catalog.parquet"],
        capture_output=True, timeout=120, check=True,
    )
    print(f"Pushed to beelink: ~/rodado/_rodado_metadata/catalog.parquet", file=sys.stderr)

    write_datasets_md(beelink_tables, arrays)
    refresh_views()


def tamanho_legivel(n):
    """Bytes em texto legível (base 1000, como o "521 GB" do AGENTS.md; vírgula decimal): 1,5 GB."""
    n = float(n or 0)
    for un in ("B", "KB", "MB", "GB", "TB"):
        if n < 1000 or un == "TB":
            return f"{int(n)} B" if un == "B" else f"{n:.1f} {un}".replace(".", ",")
        n /= 1000


def write_datasets_md(beelink_tables, arrays):
    """Emite docs/context/datasets.md — um dataset por linha, com a data da última
    atualização. Substitui o all_tables.txt (lista chapada de `dataset.tabela`).

    `last_update` é o mtime do parquet mais recente do dataset: muda quando um
    arquivo é trocado de verdade, inclusive pelo gate de scripts/scrap/atualiza_fonte.py,
    que não mexe no `scrape_date`. Sem parquet (tabela nativa do `.duckdb`), vale o
    `scrape_date` do catálogo."""
    por_ds = {}
    # infra interna, não é dado do espelho (docs/context/README.md já a deixa fora do schema)
    fora = {"_local_rais_cnpj"}
    scrape = {(d, t): sd for d, t, sd in zip(arrays["dataset"], arrays["table"], arrays["scrape_date"])}
    for t in beelink_tables:
        if t["source"] == "view_only" or t["dataset"] in fora:
            continue
        d = por_ds.setdefault(t["dataset"], {"tabelas": 0, "bytes": 0, "linhas": 0, "updated_at": ""})
        d["tabelas"] += 1
        d["bytes"] += t.get("size_bytes") or 0
        d["linhas"] += t.get("rows") or 0
        data = (t.get("mtime") or scrape.get((t["dataset"], t["table"])) or "")[:10]
        d["updated_at"] = max(d["updated_at"], data)
    linhas = [
        "# Datasets do espelho",
        "",
        "Gerado por `scripts/build_metadata_catalog.py` a cada regeneração do catálogo — não editar à mão.",
        "`updated_at` é quando NÓS gravamos o dataset pela última vez: data do parquet mais recente no",
        "beelink (tabela nativa do `.duckdb`, sem parquet: o `scrape_date` do catálogo). Não diz até que",
        "data o dado vai (isso é `last_date` em `docs/mapa/catalog.md`, coluna \"Dado até\"), nem quando",
        "conferimos a fonte (esse registro não existe).",
        "`tamanho` é a soma dos bytes comprimidos dos dados dos parquets (`size_bytes` do catálogo, GB decimal);",
        "o arquivo em disco é ~1% maior (rodapé e índices), e muito mais em dataset minúsculo.",
        "`0 B` = só view ou tabela nativa do `.duckdb`, sem parquet.",
        "",
        f"{len(por_ds)} datasets, {sum(d['tabelas'] for d in por_ds.values())} tabelas.",
        "",
        "| dataset | tabelas | tamanho | linhas | updated_at |",
        "|---|---:|---:|---:|---|",
    ]
    for ds in sorted(por_ds):
        d = por_ds[ds]
        linhas.append(f"| `{ds}` | {d['tabelas']} | {tamanho_legivel(d['bytes'])} | {format(d['linhas'], ',').replace(',', '.')} | {d['updated_at'] or '—'} |")
    out = REPO_ROOT / "docs" / "context" / "datasets.md"
    out.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(f"Wrote {len(por_ds)} datasets to {out}", file=sys.stderr)


# ---------------------------------------------------------------------------
# Views over the catalog, kept here so they follow the parquet schema
# ---------------------------------------------------------------------------

VIEWS_SQL = """
CREATE OR REPLACE VIEW _rodado_metadata AS
SELECT * FROM read_parquet('~/rodado/_rodado_metadata/catalog.parquet');

CREATE OR REPLACE VIEW _rodado_datasets AS
SELECT
  dataset,
  any_value(source_name)          AS source_name,
  any_value(source_url)           AS source_url,
  any_value(source_type)          AS source_type,
  count(*)                        AS total_tables,
  sum("rows")                     AS total_rows,
  sum(num_files)                  AS total_files,
  sum(size_bytes)                 AS total_size_bytes,
  max(scrape_date)                AS scrape_date,
  string_agg(DISTINCT status, ', ' ORDER BY status) AS status,
  count(*) FILTER (WHERE source = 'view_only') AS orphan_views
FROM read_parquet('~/rodado/_rodado_metadata/catalog.parquet')
GROUP BY dataset;

-- histórico de atualizações (só no beelink; o motivo do registro de mudanças cita o raspador):
-- uma linha por troca promovida, e o que a fonte apagou ou alterou em cada troca
CREATE OR REPLACE VIEW _rodado_promocoes AS
SELECT * REPLACE (CAST(em AS TIMESTAMP) AS em)
FROM read_json('~/rodado/_historico/promocoes.jsonl', format = 'newline_delimited', sample_size = -1);

CREATE OR REPLACE VIEW _rodado_checagens AS
SELECT * REPLACE (CAST(em AS TIMESTAMP) AS em)
FROM read_json('~/rodado/_historico/checagens.jsonl', format = 'newline_delimited', sample_size = -1);

CREATE OR REPLACE VIEW _rodado_mudancas AS
SELECT * FROM read_json('~/rodado/_historico/mudancas.jsonl', format = 'newline_delimited', sample_size = -1);
"""


def refresh_views():
    """Recreate _rodado_metadata / _rodado_datasets on beelink.

    _rodado_datasets groups by dataset alone — grouping by the descriptive
    columns too used to split a dataset into several rows whenever its tables
    disagreed on scrape_date or status."""
    proc = subprocess.run(
        ["ssh", BEELINK_HOST, "~/bin/duckdb ~/rodado/basedosdados.duckdb"],
        input=("SET enable_progress_bar=false;\n" + VIEWS_SQL).encode(),
        capture_output=True, timeout=120,
    )
    if proc.returncode != 0:
        print(f"WARN: could not refresh views: {proc.stderr.decode()[:300]}", file=sys.stderr)
        return
    print("Refreshed views: _rodado_metadata, _rodado_datasets, _rodado_promocoes, _rodado_checagens, _rodado_mudancas", file=sys.stderr)


if __name__ == "__main__":
    build_catalog()
