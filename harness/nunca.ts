#!/usr/bin/env bun
/**
 * Rascunho de nota a partir das perguntas que nunca acertam.
 *
 *     bun harness/nunca.ts benchmarks/lote_a.json benchmarks/lote_b.json …   # > rascunho.md
 *     bun harness/nunca.ts --as-vezes …                                    # inclui as que oscilam
 *
 * Em 2026-11-30, ler as 6 "nunca" de 4 passadas à mão deu 2 bugs de cache, 1
 * gabarito velho e 3 fatos sobre o dado (coluna e tabela erradas). O trabalho
 * foi sempre o mesmo: achar a sessão, ver que tabela e que filtro o modelo
 * usou, e pôr ao lado da SQL do gabarito. Este script faz essa parte. Escrever
 * a nota continua sendo decisão de gente — e a lição de sempre vale: nota com a
 * expressão certa e exemplo de outro recorte, não a resposta da pergunta.
 */
import { existsSync, readFileSync, readdirSync, statSync } from "node:fs";
import { parse } from "yaml";
import { SESSOES } from "./pi.ts";

const DADOS = new URL("dados", import.meta.url).pathname;

interface Caso { pergunta: string; resposta: string; correto?: boolean; esperado?: string }

/** pergunta -> sql/sql2 do gabarito, de dados/diretas/*.yaml e dados/gabaritos/*.yaml */
function gabaritosSql(): Map<string, { sql: string; sql2?: string; id: string }> {
  const out = new Map<string, { sql: string; sql2?: string; id: string }>();
  for (const dir of [`${DADOS}/diretas`, `${DADOS}/gabaritos`]) {
    if (!existsSync(dir)) continue;
    for (const f of readdirSync(dir).filter((x) => x.endsWith(".yaml"))) {
      for (const c of (parse(readFileSync(`${dir}/${f}`, "utf8")) as { id: string; pergunta: string; sql: string; sql2?: string }[]) ?? []) {
        out.set(c.pergunta.replace(/\s+/g, " ").trim(), { sql: c.sql, sql2: c.sql2, id: c.id });
      }
    }
  }
  return out;
}

/** A sessão mais nova do Pi cuja 1ª mensagem do usuário é a pergunta. */
function sessaoDe(pergunta: string): string | undefined {
  if (!existsSync(SESSOES)) return undefined;
  const alvo = pergunta.replace(/\s+/g, " ").trim();
  const arqs = readdirSync(SESSOES).filter((a) => a.endsWith(".jsonl"))
    .map((a) => ({ a: `${SESSOES}/${a}`, m: statSync(`${SESSOES}/${a}`).mtimeMs })).sort((x, y) => y.m - x.m);
  for (const { a } of arqs) {
    const primeira = readFileSync(a, "utf8").split("\n").find((l) => l.includes('"role":"user"'));
    if (primeira && primeira.includes(JSON.stringify(alvo).slice(1, 60))) return a;
  }
  return undefined;
}

export interface Passo { tipo: "chamada" | "resultado"; texto: string }

/** As chamadas de ferramenta e o começo de cada resultado. */
export function passosDaSessao(jsonl: string): Passo[] {
  const out: Passo[] = [];
  for (const l of jsonl.split("\n")) {
    if (!l.trim()) continue;
    let e: { message?: { role?: string; content?: unknown } };
    try { e = JSON.parse(l); } catch { continue; }
    const m = e.message;
    if (!m || !Array.isArray(m.content)) continue;
    for (const c of m.content as { type?: string; arguments?: unknown; text?: string; name?: string }[]) {
      if (c.type === "toolCall") out.push({ tipo: "chamada", texto: `${c.name ?? "?"} ${JSON.stringify(c.arguments)}` });
      else if (c.type === "text" && m.role === "toolResult") out.push({ tipo: "resultado", texto: (c.text ?? "").replace(/\s+/g, " ").slice(0, 400) });
    }
  }
  return out;
}

export const tabelasCitadas = (txt: string) =>
  [...new Set([...txt.toLowerCase().matchAll(/\b((?:br|world|us)_[a-z0-9_]+\.[a-z0-9_]+)\b/g)].map((m) => m[1]!))].sort();

if (import.meta.main) {
  const asVezes = Bun.argv.includes("--as-vezes");
  const arquivos = Bun.argv.slice(2).filter((a) => !a.startsWith("--"));
  if (!arquivos.length) { console.error("uso: bun harness/nunca.ts [--as-vezes] lote_*.json …"); process.exit(1); }
  const por = new Map<string, Caso[]>();
  for (const f of arquivos) {
    const bruto = JSON.parse(readFileSync(f, "utf8"));
    for (const c of (Array.isArray(bruto) ? bruto : bruto.casos) as Caso[]) {
      if (c.correto === undefined) continue;
      por.set(c.pergunta, [...(por.get(c.pergunta) ?? []), c]);
    }
  }
  const gab = gabaritosSql();
  const alvo = [...por].filter(([, v]) => !v.some((c) => c.correto) || (asVezes && !v.every((c) => c.correto)));
  console.log(`# Rascunho: ${alvo.length} pergunta(s) ${asVezes ? "que nunca ou nem sempre acertam" : "que nunca acertam"} em ${arquivos.length} rodada(s)\n`);
  console.log("Para cada uma: o que o modelo fez, o gabarito e as tabelas de cada lado. Decida se é bug do harness, gabarito velho ou nota que falta.\n");
  for (const [p, casos] of alvo) {
    const g = gab.get(p.replace(/\s+/g, " ").trim());
    const sess = sessaoDe(p);
    const passos = sess ? passosDaSessao(readFileSync(sess, "utf8")) : [];
    const doModelo = tabelasCitadas(passos.filter((x) => x.tipo === "chamada").map((x) => x.texto).join(" "));
    const doGabarito = g ? tabelasCitadas(`${g.sql} ${g.sql2 ?? ""}`) : [];
    const so = doGabarito.filter((t) => !doModelo.includes(t));
    console.log(`## ${p}\n`);
    console.log(`- acertou ${casos.filter((c) => c.correto).length}/${casos.length}; esperado \`${casos[0]!.esperado}\``);
    console.log(`- respostas: ${[...new Set(casos.map((c) => c.resposta.replace(/\s+/g, " ").slice(0, 140)))].map((r) => `"${r}"`).join(" · ")}`);
    console.log(`- tabelas do modelo: ${doModelo.join(", ") || "nenhuma"} · do gabarito: ${doGabarito.join(", ") || "sem SQL no gabarito"}`);
    if (so.length) console.log(`- **o gabarito usa e o modelo nunca abriu:** ${so.join(", ")} → recuperação (nota/ponte no catálogo ou alerta)`);
    else if (g) console.log(`- mesmas tabelas: a diferença está no filtro, na coluna ou no cálculo → compare as SQL abaixo`);
    if (g) console.log(`\n\`\`\`sql\n-- gabarito (${g.id})\n${g.sql.trim()}\n\`\`\``);
    const sqls = passos.filter((x) => x.tipo === "chamada" && x.texto.startsWith("consultar"));
    if (sqls.length) console.log(`\nÚltima consulta do modelo${sess ? ` (${sess.split("/").pop()})` : ""}:\n\n\`\`\`\n${sqls.at(-1)!.texto.slice(0, 800)}\n\`\`\``);
    else if (!sess) console.log("\n(sessão não encontrada)");
    console.log("");
  }
}
