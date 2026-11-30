#!/usr/bin/env bun
/**
 * Mantém os caches do harness em dia com o espelho.
 *
 *     bun harness/frescor.ts            # confere e regera o que ficou velho
 *     bun harness/frescor.ts --confere  # só diz o que está velho; sai 1 se houver
 *
 * Por que existe (2026-11-30, noite do LoRA): dos 6 erros sistemáticos nas 55
 * golden, 2 vinham de `anos.json` sem regerar desde 27/09 — o modelo dizia "não
 * há dado" para PIB municipal 2023 e SIM 2024. Na mesma conferência, o schema
 * local tinha 261 datasets contra 353 do main. Todo cache que copia o espelho
 * envelhece calado; este módulo dá a cada um a impressão digital das tabelas de
 * onde saiu e refaz só o que saiu de tabela que mudou.
 *
 * A impressão digital de uma tabela é a dos seus parquet no beelink: quantos
 * arquivos, quantos bytes e o mtime mais novo (um `find`, ~0,3 s para ~2.500
 * tabelas). Não usa `_rodado_promocoes` nem o catálogo: o registro de promoções
 * não viu as recargas do SIM, do PIB e do SINASC, e o catálogo só muda quando
 * alguém roda `build_metadata_catalog.py`.
 *
 * O que é refeito e como:
 *  - schema local (`docs/context/rodado-schema.json`): copiado do checkout
 *    principal, que o regera a cada dataset novo (skill `dataset-novo`, passo 3);
 *  - camada semântica (gotchas, métricas, pontes, códigos): copiada do checkout
 *    principal, só o que o harness lê e só o que está no git de lá (nunca
 *    `privado/`). Arquivo que só existe aqui fica; YAML/JSON que não abre não
 *    entra. Medido em 2026-11-30 nas 55 golden: 52 com as 82 gotchas, 54 com as
 *    do main — uma rodada, dentro do ruído, sem piora;
 *  - `catalogo.json`: refeito inteiro (uma consulta) se alguma tabela entrou,
 *    saiu ou mudou — avisa se o `catalog.parquet` do beelink é mais velho que a
 *    tabela mais nova, porque aí o próprio catálogo de origem está atrasado;
 *  - `anos.json`: só as tabelas que mudaram, mais as novas;
 *  - `valores.json`: as que mudaram saem do cache e são recalculadas na próxima
 *    vez que forem descritas;
 *  - `dicionarios.json`: refeito se algum `<dataset>.dicionario` mudou;
 *  - `persona.md`: regravada se o catálogo mudou o texto (quebra o cache de
 *    prefixo uma vez — `servidor.sh aquece-laco` paga isso).
 *
 * As impressões ficam em `dados/digitais.json`. Os gabaritos têm a sua própria
 * conferência (`gabaritos.ts`), que usa `digitais()` daqui.
 */
import { existsSync, mkdirSync, readFileSync, writeFileSync, copyFileSync } from "node:fs";
import { dirname } from "node:path";
import { parse } from "yaml";
import { ssh } from "./acerto.ts";

const RAIZ = new URL("..", import.meta.url).pathname;
const ARQ = `${RAIZ}harness/dados/digitais.json`;
const SCHEMA_LOCAL = `${RAIZ}docs/context/rodado-schema.json`;
/** O checkout principal, onde `sync_mcp_schema.py` regera o schema. Sobrescrevível para teste. */
const SCHEMA_MAIN = Bun.env.HARNESS_SCHEMA_MAIN ?? `${RAIZ}../../../docs/context/rodado-schema.json`;

/** O checkout principal e o que se copia de lá: exatamente o que o harness lê de docs/context. */
const MAIN = Bun.env.HARNESS_MAIN ?? `${RAIZ}../../..`;
const CONTEXTO = ["gotchas", "metrics.yaml", "metrics.json", "bridges.yaml", "column_codes.yaml", "dicionario_coverage.json"];

export interface Copia { difere: string[]; copiados: string[]; avisos: string[] }

/** Só caminho versionado de docs/context, sem `privado/`, `..` nem nada fora da lista. */
export const entraNaCopia = (f: string) =>
  !f.split("/").includes("..") && CONTEXTO.some((c) => f === `docs/context/${c}` || (f.startsWith(`docs/context/${c}/`) && f.endsWith(".yml")));

/** Copia a camada semântica de `main` para `raiz`. Não apaga nada em `raiz`. */
export function copiaContexto(main: string, raiz: string, regera = true): Copia {
  const r: Copia = { difere: [], copiados: [], avisos: [] };
  const git = Bun.spawnSync(["git", "-C", main, "ls-files", "-z", "docs/context"]);
  if (git.exitCode !== 0) { r.avisos.push(`sem o checkout principal em ${main} — docs/context não conferido`); return r; }
  for (const f of git.stdout.toString().split("\0").filter(entraNaCopia)) {
    const de = `${main}/${f}`, para = `${raiz}/${f}`;
    if (!existsSync(de)) continue;
    const novo = readFileSync(de, "utf8");
    if (existsSync(para) && readFileSync(para, "utf8") === novo) continue;
    r.difere.push(f);
    try { f.endsWith(".json") ? JSON.parse(novo) : parse(novo); }
    catch (e) { r.avisos.push(`${f} do main não abre (${String(e).split("\n")[0]!.slice(0, 80)}) — mantido o daqui`); continue; }
    if (regera) { mkdirSync(dirname(para), { recursive: true }); writeFileSync(para, novo); r.copiados.push(f); }
  }
  return r;
}

export type Digitais = Record<string, string>;

/** `dataset.tabela` -> "arquivos:bytes:mtime" dos parquet no beelink. `undefined` se o ssh falhou. */
export async function digitais(): Promise<Digitais | undefined> {
  const cmd = `cd ~/rodado && find . -mindepth 3 -name '*.parquet' -printf '%h %s %T@\\n' | ` +
    `awk '{split($1,p,"/"); k=p[2]"."p[3]; n[k]++; s[k]+=$2; t=int($3); if(t>m[k])m[k]=t} END{for(k in n) printf "%s %d %d %d\\n",k,n[k],s[k],m[k]}'`;
  const out = await ssh(cmd);
  if (!out?.trim()) return undefined;
  return lerDigitais(out);
}

/** Separado do ssh para ser testável. Ignora pastas de serviço (`_historico`, `_rodado_metadata`…). */
export function lerDigitais(texto: string): Digitais {
  const d: Digitais = {};
  for (const linha of texto.trim().split("\n")) {
    const [k, n, s, m] = linha.trim().split(/\s+/);
    if (!k || k.startsWith("_") || !m) continue;
    d[k.toLowerCase()] = `${n}:${s}:${m}`;
  }
  return d;
}

/** Tabelas que entraram, saíram ou mudaram entre duas impressões. */
export function mudancas(antes: Digitais, agora: Digitais): { mudaram: string[]; novas: string[]; sairam: string[] } {
  const mudaram = Object.keys(agora).filter((k) => antes[k] !== undefined && antes[k] !== agora[k]);
  const novas = Object.keys(agora).filter((k) => antes[k] === undefined);
  const sairam = Object.keys(antes).filter((k) => agora[k] === undefined);
  return { mudaram, novas, sairam };
}

export const mtimeDe = (fp?: string) => Number(fp?.split(":")[2] ?? 0);

interface Estado { em: string; tabelas: Digitais }
function lerEstado(): Estado | undefined {
  return existsSync(ARQ) ? JSON.parse(readFileSync(ARQ, "utf8")) : undefined;
}

export interface Relato { velho: string[]; feito: string[]; avisos: string[] }

/**
 * Confere tudo e, se `regera`, refaz o que ficou velho. Sem impressão anterior
 * (primeira vez), refaz tudo e grava a impressão.
 */
export async function confere(regera = true): Promise<Relato> {
  const r: Relato = { velho: [], feito: [], avisos: [] };

  // 1. schema local — não precisa do beelink
  if (existsSync(SCHEMA_MAIN)) {
    const igual = existsSync(SCHEMA_LOCAL) && readFileSync(SCHEMA_LOCAL, "utf8") === readFileSync(SCHEMA_MAIN, "utf8");
    if (!igual) {
      r.velho.push("schema local difere do checkout principal");
      if (regera) { copyFileSync(SCHEMA_MAIN, SCHEMA_LOCAL); r.feito.push("schema copiado do checkout principal"); }
    }
  } else r.avisos.push(`sem o schema do checkout principal em ${SCHEMA_MAIN} — schema local não conferido`);

  const ctx = copiaContexto(MAIN, RAIZ.replace(/\/$/, ""), regera);
  if (ctx.difere.length) r.velho.push(`docs/context: ${ctx.difere.length} arquivo(s) diferem do checkout principal`);
  if (ctx.copiados.length) r.feito.push(`docs/context: ${ctx.copiados.length} arquivo(s) copiados do checkout principal`);
  r.avisos.push(...ctx.avisos);

  const agora = await digitais();
  if (!agora) { r.avisos.push("beelink inalcançável — caches não conferidos"); return r; }
  const estado = lerEstado();
  const primeira = !estado;
  const { mudaram, novas, sairam } = mudancas(estado?.tabelas ?? {}, agora);
  const tocadas = primeira ? Object.keys(agora) : [...mudaram, ...novas];
  if (!primeira && !tocadas.length && !sairam.length && !r.velho.length) return r;
  if (!primeira) {
    if (mudaram.length) r.velho.push(`${mudaram.length} tabela(s) mudaram: ${mudaram.slice(0, 8).join(", ")}${mudaram.length > 8 ? "…" : ""}`);
    if (novas.length) r.velho.push(`${novas.length} tabela(s) novas: ${novas.slice(0, 8).join(", ")}${novas.length > 8 ? "…" : ""}`);
    if (sairam.length) r.velho.push(`${sairam.length} tabela(s) saíram: ${sairam.slice(0, 8).join(", ")}${sairam.length > 8 ? "…" : ""}`);
  } else r.velho.push("sem impressão anterior: tudo é refeito uma vez");
  if (!regera) return r;

  // 2. catálogo (e o aviso de catálogo de origem atrasado)
  const cat = await import("./catalogo.ts");
  const nCat = await cat.atualiza();
  r.feito.push(`catálogo refeito (${nCat} tabelas)`);
  const tCat = await ssh("stat -c %Y ~/rodado/_rodado_metadata/catalog.parquet");
  const maisNova = Math.max(0, ...tocadas.map((k) => mtimeDe(agora[k])));
  if (Number(tCat) && maisNova > Number(tCat)) {
    r.avisos.push("o catalog.parquet do beelink é mais velho que a tabela mais nova: rode build_metadata_catalog.py (skill dataset-novo, passo 3) e depois este script de novo");
  }

  // 3. anos: só as tocadas (as que têm `ano` são medidas; as outras saem e voltam por atualizaOutras)
  const anos = await import("./anos.ts");
  if (primeira) {
    await anos.atualiza(); await anos.atualizaOutras();
    r.feito.push("anos refeitos inteiros");
  } else {
    anos.esquece(tocadas);
    const n = await anos.atualiza(tocadas);
    const m = await anos.atualizaOutras();
    r.feito.push(`anos refeitos para ${tocadas.length} tabela(s) (cache com ${n}; +${m} por outra coluna)`);
  }

  // 4. valores: recalculados sob demanda
  const val = await import("./valores.ts");
  // na primeira vez não há evidência de que algum valor envelheceu: recalcular os
  // 180 custaria uma ida ao beelink por tabela no meio da 1ª rodada
  const nVal = primeira ? 0 : val.esqueceValores(tocadas);
  if (nVal) r.feito.push(`valores esquecidos em ${nVal} tabela(s) — recalculados na próxima descrição`);

  // 5. dicionários: se algum <dataset>.dicionario foi tocado
  if (primeira || tocadas.some((k) => k.endsWith(".dicionario"))) {
    const dic = await import("./dicionarios.ts");
    await dic.atualiza();
    r.feito.push("dicionários refeitos");
  }

  // 6. persona (catálogo com pistas)
  const per = await import("./persona.ts");
  const nova = per.montaPersona();
  if (!existsSync(per.ARQUIVO) || readFileSync(per.ARQUIVO, "utf8") !== nova) {
    writeFileSync(per.ARQUIVO, nova);
    r.feito.push("persona.md regravada — o 1º turno paga o prefixo de novo (servidor.sh aquece-laco)");
  }

  writeFileSync(ARQ, JSON.stringify({ em: new Date().toISOString(), tabelas: agora } satisfies Estado));
  return r;
}

export function textoRelato(r: Relato): string {
  if (!r.velho.length && !r.avisos.length) return "frescor: caches em dia";
  return [
    ...r.velho.map((x) => `frescor: velho — ${x}`),
    ...r.feito.map((x) => `frescor: feito — ${x}`),
    ...r.avisos.map((x) => `frescor: AVISO — ${x}`),
  ].join("\n");
}

if (import.meta.main) {
  const so = Bun.argv.includes("--confere");
  const r = await confere(!so);
  console.log(textoRelato(r));
  if (so && r.velho.length) process.exit(1);
}

