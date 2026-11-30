#!/usr/bin/env bun
/**
 * Confere se o que as notas e as gotchas afirmam em número ainda vale no espelho.
 *
 *     bun harness/verifica_notas.ts            # roda as verificações de tabela que mudou (ou nunca rodada)
 *     bun harness/verifica_notas.ts --todas    # roda todas
 *     bun harness/verifica_notas.ts --cobertura  # notas e gotchas com número e sem verificação
 *
 * Descobrir o que é verdade não se automatiza; descobrir o que DEIXOU de ser,
 * sim. Cada entrada de `dados/notas_verifica.yaml` aponta uma nota
 * (`nota: <dataset.tabela>:<coluna ou *>`) ou uma gotcha
 * (`gotcha: <dataset>/<id>`) e traz uma SQL de uma linha; todo número que a SQL
 * devolve tem de estar escrito no texto (tolerância de 1%, para "3,39 mi" e
 * arredondamentos). Se não está, a nota é declarada VELHA, com o número de hoje
 * — e ninguém a reescreve sozinho: nota é conhecimento, e quem decide o texto é
 * gente. 2026-11-30: a régua tinha +19,21% de óbitos onde o espelho dizia
 * +22,16%; a mesma coisa pode estar acontecendo calada numa nota.
 *
 * Roda só o que pode ter mudado: cada verificação guarda a impressão digital
 * (frescor.ts) das tabelas que lê, em `dados/notas_verifica.json`.
 */
import { existsSync, readFileSync, readdirSync, writeFileSync } from "node:fs";
import { parse } from "yaml";
import { runSqlSsh } from "./beelink.ts";
import { candidatos } from "./acerto.ts";
import { digitais, type Digitais } from "./frescor.ts";
import { tabelasDaSql, tabelasMudaram } from "./gabaritos.ts";

const RAIZ = new URL("..", import.meta.url).pathname;
const REGISTRO = `${RAIZ}harness/dados/notas_verifica.yaml`;
const ESTADO = `${RAIZ}harness/dados/notas_verifica.json`;

export interface Verificacao { nota?: string; gotcha?: string; sql: string; por_que?: string }
interface Feita { hash: string; em: string; tabelas?: Digitais; ok: boolean; valores: number[]; falta: number[] }

/** O texto que a entrada afirma: a nota do harness ou o `verificado` + `resumo` da gotcha. */
export function textoDe(v: Verificacao): string | undefined {
  if (v.nota) {
    const [tab, col] = v.nota.split(":");
    const notas = JSON.parse(readFileSync(`${RAIZ}harness/dados/notas.json`, "utf8")) as Record<string, Record<string, string>>;
    return notas[tab!.toLowerCase()]?.[(col ?? "*").toLowerCase()];
  }
  if (v.gotcha) {
    const [ds, id] = v.gotcha.split("/");
    const arq = `${RAIZ}docs/context/gotchas/${ds}.yml`;
    if (!existsSync(arq)) return undefined;
    const g = (parse(readFileSync(arq, "utf8")) as { gotchas?: { id: string; resumo?: string; verificado?: string; detalhe?: string }[] })
      .gotchas?.find((x) => x.id === id);
    return g ? [g.resumo, g.detalhe, g.verificado].filter(Boolean).join(" ") : undefined;
  }
  return undefined;
}

/** Os valores devolvidos que NÃO aparecem no texto (tolerância relativa de 1%). */
export function faltam(texto: string, valores: number[]): number[] {
  const nums = candidatos(texto);
  return valores.filter((v) => !nums.some((n) => Math.abs(n - v) <= Math.max(0.01 * Math.abs(v), 1e-9)));
}

const idDe = (v: Verificacao) => v.nota ? `nota:${v.nota}` : `gotcha:${v.gotcha}`;
const hashDe = (v: Verificacao) => String(Bun.hash(v.sql));

export interface RelatoNotas { rodadas: number; velhas: string[]; erros: string[] }

export async function verifica(todas = false): Promise<RelatoNotas> {
  const lista = existsSync(REGISTRO) ? (parse(readFileSync(REGISTRO, "utf8")) as Verificacao[]) ?? [] : [];
  const estado: Record<string, Feita> = existsSync(ESTADO) ? JSON.parse(readFileSync(ESTADO, "utf8")) : {};
  const agora = await digitais();
  const r: RelatoNotas = { rodadas: 0, velhas: [], erros: [] };
  for (const v of lista) {
    const id = idDe(v);
    const texto = textoDe(v);
    if (!texto) { r.erros.push(`${id}: a nota ou gotcha não existe mais`); continue; }
    const feita = estado[id];
    const precisa = todas || !feita || feita.hash !== hashDe(v) || tabelasMudaram(feita, agora);
    if (!precisa) {
      // o texto pode ter sido reescrito depois da medição: confere de novo contra os valores guardados, sem rodar a SQL
      const falta = faltam(texto, feita.valores);
      estado[id] = { ...feita, ok: !falta.length, falta };
      if (falta.length) r.velhas.push(`${id}: afirma o que o espelho não confirma (${falta.join(", ")} hoje)`);
      continue;
    }
    const q = await runSqlSsh(v.sql);
    r.rodadas++;
    if (q.error || q.rows?.length !== 1) { r.erros.push(`${id}: ${q.error?.slice(0, 150) ?? `esperava 1 linha, veio ${q.rows?.length}`}`); continue; }
    const valores = Object.values(q.rows[0]!).map(Number).filter(Number.isFinite);
    const falta = faltam(texto, valores);
    const tabelas = agora ? Object.fromEntries(tabelasDaSql(v.sql, agora).map((t) => [t, agora[t]!])) : feita?.tabelas;
    estado[id] = { hash: hashDe(v), em: new Date().toISOString().slice(0, 10), tabelas, ok: !falta.length, valores, falta };
    if (falta.length) r.velhas.push(`${id}: o texto não traz ${falta.join(", ")} (hoje) — reescreva a nota com o número atual`);
  }
  writeFileSync(ESTADO, JSON.stringify(estado, null, 1));
  return r;
}

/** Notas e gotchas que citam número (fora ano) e não têm verificação: onde a régua das notas ainda não chega. */
export function cobertura(): string[] {
  const lista = existsSync(REGISTRO) ? (parse(readFileSync(REGISTRO, "utf8")) as Verificacao[]) ?? [] : [];
  const tem = new Set(lista.map(idDe));
  const comNumero = (t: string) => candidatos(t).some((n) => !(Number.isInteger(n) && n >= 1900 && n <= 2100) && n >= 100);
  const out: string[] = [];
  const notas = JSON.parse(readFileSync(`${RAIZ}harness/dados/notas.json`, "utf8")) as Record<string, Record<string, string>>;
  for (const [tab, cols] of Object.entries(notas)) {
    if (tab.startsWith("_")) continue;
    for (const [col, txt] of Object.entries(cols)) if (comNumero(txt) && !tem.has(`nota:${tab}:${col}`)) out.push(`nota:${tab}:${col}`);
  }
  const dir = `${RAIZ}docs/context/gotchas`;
  if (existsSync(dir)) for (const f of readdirSync(dir).filter((x) => x.endsWith(".yml"))) {
    const y = parse(readFileSync(`${dir}/${f}`, "utf8")) as { dataset?: string; gotchas?: { id: string; verificado?: string }[] };
    for (const g of y?.gotchas ?? []) if (g.verificado && comNumero(g.verificado) && !tem.has(`gotcha:${y.dataset}/${g.id}`)) out.push(`gotcha:${y.dataset}/${g.id}`);
  }
  return out;
}

if (import.meta.main) {
  if (Bun.argv.includes("--cobertura")) {
    const c = cobertura();
    console.log(`${c.length} nota(s)/gotcha(s) com número e sem verificação:\n  ${c.join("\n  ")}`);
  } else {
    const r = await verifica(Bun.argv.includes("--todas"));
    console.log(`${r.rodadas} verificação(ões) rodadas`);
    for (const x of r.velhas) console.log(`VELHA  ${x}`);
    for (const x of r.erros) console.log(`ERRO   ${x}`);
    if (!r.velhas.length && !r.erros.length) console.log("notas conferidas em dia");
  }
}
