#!/usr/bin/env python3
"""ETL da Conab (mercado e custo) -> br_conab_mercado: texto baixado -> parquet tipado do espelho.

    python3 scripts/etl_conab_mercado.py <pasta dos brutos> <pasta de saída> [--retratos <pasta>]

Brutos: os .txt da Conab (o download é de scripts/scrap/conab_mercado.py, só local). --retratos:
cópias antigas dos mesmos arquivos, `<aaaammddhhmmss>_<Arquivo>.txt`, porque a Conab publica preço
em JANELA MÓVEL de 12 meses e tira planilhas de custo do ar: o espelho junta o que cada retrato tem.
Regra da junção: a chave (todas as colunas menos os valores) que existe num retrato mais novo sai
do retrato mais velho; nunca se tira a chave que só o velho tem. `retrato` diz de que arquivo veio
a linha. Nas chaves comuns os valores batem em 95-100% (medido 2026-12-01, impresso por este script).

Uma linha por tabela no fim: linhas, período, lidas, e a conferência contra ordem de grandeza
conhecida (CEAGESP-SP ~3 Mt e R$ 13-16 bi por ano; custo da soja R$ 3-6 mil/ha). Aborta se sair.

Formato da fonte: `;`, campos preenchidos com espaço, sem aspas de CSV (aspas são texto), cp1252 hoje
e UTF-8 nos retratos de 2024; decimal com vírgula nos preços e com ponto no custo e no Prohort diário.
"""
import argparse
import datetime as dt
import gzip
from pathlib import Path

import polars as pl

MOEDA = pl.Float64
# arquivo -> (tabela, {coluna da fonte: coluna do espelho}, colunas de valor do espelho)
PRECO = {"produto": "produto", "classificacao_produto": "classificacao_produto", "id_produto": "id_produto", "uf": "sigla_uf",
         "regiao": "regiao", "ano": "ano", "mes": "mes", "dsc_nivel_comercializacao": "nivel_comercializacao",
         "nivel_comercializacao": "nivel_comercializacao", "valor_produto_kg": "preco_kg", "vlr_produto_kg": "preco_kg",
         "vlr_unidade_medida": "preco_unidade", "unidade_medida": "unidade_medida", "semana": "semana",
         "data_inicial_final_semana": "_semana", "nom_municipio": "municipio"}
TABELAS = {
    "PrecosMensalUF": ("preco_uf_mes", PRECO, ["preco_kg"]),
    "PrecosSemanalUF": ("preco_uf_semana", PRECO, ["preco_kg"]),
    "PrecosMensalMunicipio": ("preco_municipio_mes", {**PRECO, "cod_ibge": "id_municipio"}, ["preco_kg"]),
    "PrecosSemanalMunicipio": ("preco_municipio_semana", {**PRECO, "cod_ibge": "id_municipio"}, ["preco_kg"]),
    "PrecosMensalRegiaoImediata": ("preco_regiao_imediata_mes", {**PRECO, "cod_ibge": "id_regiao_imediata",
                                   "nom_regiao_imediata": "regiao_imediata"}, ["preco_kg", "preco_unidade"]),
    "PrecosSemanalRegiaoImediata": ("preco_regiao_imediata_semana", {**PRECO, "cod_ibge": "id_regiao_imediata",
                                    "nom_regiao_imediata": "regiao_imediata"}, ["preco_kg", "preco_unidade"]),
    "CustoProducao": ("custo_producao", {
        "empreendimento": "empreendimento", "ano": "ano", "mes": "mes", "produto": "produto", "id_produto": "id_produto",
        "safra": "safra", "uf": "sigla_uf", "municipio": "municipio", "cod_ibge": "id_municipio",
        "unidade_comercializacao": "unidade_comercializacao", "vlr_custo_variavel_ha": "custo_variavel_ha",
        "vlr_custo_variavel_unidade": "custo_variavel_unidade", "vlr_custo_fixo_ha": "custo_fixo_ha",
        "vlr_custo_fixo_unidade": "custo_fixo_unidade", "vlr_renda_fator_ha": "renda_fatores_ha",
        "vlr_renda_fator_unidade": "renda_fatores_unidade"},
        ["custo_variavel_ha", "custo_variavel_unidade", "custo_fixo_ha", "custo_fixo_unidade", "renda_fatores_ha", "renda_fatores_unidade"]),
    "ProhortDiario": ("ceasa_preco_dia", {
        "municipio_ceasa": "municipio", "cod_ibge_municipio": "id_municipio", "uf_ceasa": "sigla_uf", "dsc_ceasa": "ceasa",
        "dsc_produto": "produto", "sig_unidade_medida": "unidade_medida", "data_preco": "data", "preco_diario": "preco"}, ["preco"]),
    "ProhortMensal": ("ceasa_comercializacao_mes", {
        "id_ano_comercializacao": "ano", "id_mes_comercializacao": "mes", "municipio_origem_produto": "municipio_origem",
        "cod_ibge_municipio_origem_produto": "id_municipio_origem", "uf_origem_produto": "sigla_uf_origem", "dsc_ceasa": "ceasa",
        "uf_ceasa": "sigla_uf_ceasa", "municipio_ceasa": "municipio_ceasa", "cod_ibge_municipio_ceasa": "id_municipio_ceasa",
        "dsc_produto": "produto", "qtd_comercializada_kg": "quantidade_kg", "valor_comercializado": "valor", "pais_origem": "pais_origem"},
        ["quantidade_kg", "valor"]),
}
# nível de comercialização: o arquivo semanal corta o texto em 20 caracteres
# custo: a Conab renumerou id_produto entre retratos (milho 4741 -> 4742, café 7498 -> 7090) com o mesmo
# valor; a chave da junção é esta, sem o id nem a unidade
CHAVE = {"CustoProducao": ["empreendimento", "ano", "mes", "produto", "safra", "id_municipio"]}
# o Prohort atual traz a série inteira: o retrato velho só acrescentaria chave reprocessada (contada duas vezes)
SEM_RETRATO = {"ProhortDiario", "ProhortMensal"}
NIVEL = {"PREÇO RECEBIDO P/ PR": "PREÇO RECEBIDO P/ PRODUTOR", "PREÇO PAGO PELO PROD": "PREÇO PAGO PELO PRODUTOR"}


def le(p: Path) -> tuple[pl.DataFrame, int]:
    """Lê o bruto como texto. Linha com mais `;` que o cabeçalho (nome de agrotóxico com `;`) é contada e fica fora."""
    b = p.read_bytes()
    if b[:2] == b"\x1f\x8b":
        b = gzip.decompress(b)
    try:
        t = b.decode("utf8")
    except UnicodeDecodeError:
        t = b.decode("cp1252", errors="strict")
    linhas = t.replace("\r\n", "\n").rstrip("\n").split("\n")
    n = linhas[0].count(";")
    boas = [x for x in linhas if x.count(";") == n]
    df = pl.read_csv("\n".join(boas).encode(), separator=";", infer_schema_length=0, quote_char=None)
    assert df.height == len(boas) - 1
    return df.with_columns(pl.all().str.strip_chars()).with_columns(pl.all().replace("", None)), len(linhas) - len(boas)


def tipa(df, mapa, valores):
    df = df.drop([c for c in df.columns if c not in mapa]).rename(mapa_ok(df, mapa))
    ops = [pl.col(v).str.replace(",", ".").cast(MOEDA, strict=True) for v in valores if v in df.columns]
    for c in ("ano", "mes", "semana"):
        if c in df.columns:
            ops.append(pl.col(c).cast(pl.Int32))
    df = df.with_columns(ops)
    if "_semana" in df.columns:
        s = pl.col("_semana").str.split(" - ")
        df = df.with_columns(s.list.get(0).str.to_date("%d-%m-%Y").alias("data_inicio"),
                             s.list.get(1).str.to_date("%d-%m-%Y").alias("data_fim")).drop("_semana")
    if "data" in df.columns:
        df = df.with_columns(pl.col("data").str.slice(0, 10).str.to_date("%Y/%m/%d"))
    if "nivel_comercializacao" in df.columns:
        df = df.with_columns(pl.col("nivel_comercializacao").replace(NIVEL))
    if "regiao" in df.columns:      # as tabelas de região imediata trazem a sigla
        df = df.with_columns(pl.col("regiao").replace({"N": "NORTE", "NE": "NORDESTE", "CO": "CENTRO-OESTE", "SE": "SUDESTE",
                                                       "SU": "SUL", "S": "SUL"}))
    if "id_municipio_origem" in df.columns:     # 9999999 / NI = não informado
        df = df.with_columns(pl.when(pl.col("id_municipio_origem") != "9999999").then("id_municipio_origem").alias("id_municipio_origem"),
                             pl.when(pl.col("sigla_uf_origem") != "NI").then("sigla_uf_origem").alias("sigla_uf_origem"),
                             pl.col("municipio_origem").replace({"NÃO INFORMADO": None}))
    return df


def mapa_ok(df, mapa):
    return {c: mapa[c] for c in df.columns if c in mapa}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("brutos", type=Path)
    ap.add_argument("saida", type=Path)
    ap.add_argument("--retratos", type=Path)
    a = ap.parse_args()
    for arq, (tab, mapa, valores) in TABELAS.items():
        fontes = []
        atual = a.brutos / f"{arq}.txt"
        fontes.append((dt.date.fromtimestamp(atual.stat().st_mtime), atual))    # -R do curl: Last-Modified da fonte
        if a.retratos and arq not in SEM_RETRATO:
            for p in a.retratos.glob(f"[0-9]*_{arq}.txt"):
                fontes.append((dt.date.fromisoformat(f"{p.name[:4]}-{p.name[4:6]}-{p.name[6:8]}"), p))
        junto = None
        for dia, p in sorted(fontes, reverse=True):
            bruto, ruins = le(p)
            df = tipa(bruto, mapa, valores).with_columns(pl.lit(dia).alias("retrato"))
            if arq == "ProhortDiario":      # PEPINO, MACA e MAMAO HAWAY vêm duas vezes, idênticas, na fonte
                n = df.height
                df = df.unique(maintain_order=True)
                print(f"    {dia} linhas idênticas tiradas: {n - df.height:,}")
            chave = CHAVE.get(arq) or [c for c in df.columns if c not in valores and c != "retrato"]
            if junto is None:
                junto = df
                print(f"  {arq} {dia}: {df.height:,} linhas, {ruins} fora (`;` a mais)")
                continue
            if arq == "CustoProducao":
                print(f"    {dia}: {df.height - df.unique(chave).height} linhas repetem a chave dentro do retrato")
            comuns = df.unique(chave, keep="any").join(junto.unique(chave, keep="any"), on=chave, how="inner", nulls_equal=True, suffix="_n")
            iguais = comuns.filter(pl.all_horizontal(pl.col(v).eq_missing(pl.col(v + "_n")) for v in valores)).height
            so = df.join(junto, on=chave, how="anti", nulls_equal=True)
            print(f"  {arq} {dia}: {df.height:,} linhas, {ruins} fora; chaves comuns {comuns.height:,} (iguais {iguais:,}); só neste retrato {so.height:,}")
            junto = pl.concat([junto, so.select(junto.columns)])
        ordem = [c for c in ("ano", "mes", "data", "data_inicio", "sigla_uf", "sigla_uf_ceasa", "id_municipio", "id_municipio_ceasa",
                             "id_regiao_imediata", "ceasa", "produto", "id_produto") if c in junto.columns]
        junto = junto.sort(ordem + [c for c in junto.columns if c not in ordem])
        d = a.saida / tab
        d.mkdir(parents=True, exist_ok=True)
        junto.write_parquet(d / "data.parquet", compression="zstd", compression_level=9, row_group_size=122_880)
        confere(tab, junto)


def confere(tab, df):
    t = df.select((pl.col("data").dt.year() if "data" in df.columns else pl.col("ano")).alias("a"))["a"]
    print(f"{tab}: {df.height:,} linhas, {t.min()}-{t.max()}, retratos {df['retrato'].value_counts().sort('retrato').rows()}")
    if tab == "ceasa_comercializacao_mes":
        sp = df.filter((pl.col("id_municipio_ceasa") == "3550308") & (pl.col("ano").is_in([2022, 2023, 2024, 2025]))) \
            .group_by("ano").agg(pl.sum("quantidade_kg") / 1e9, pl.sum("valor") / 1e9).sort("ano")
        print(sp)
        assert sp["quantidade_kg"].is_between(2.6, 3.6).all() and sp["valor"].is_between(10, 20).all()
    if tab == "custo_producao":
        m = df.filter((pl.col("produto") == "SOJA") & (pl.col("ano") >= 2022))["custo_variavel_ha"].median()
        assert 3000 < m < 6500, m
    if tab == "preco_uf_mes":
        # a fonte publica R$/kg: soja a R$ 110-140/saca = R$ 1,8-2,4/kg
        m = df.filter((pl.col("produto") == "SOJA") & (pl.col("nivel_comercializacao") == "PREÇO RECEBIDO P/ PRODUTOR"))["preco_kg"].median()
        print("    soja recebido R$/kg", m)
        assert 1.4 < m < 3, m


if __name__ == "__main__":
    main()
