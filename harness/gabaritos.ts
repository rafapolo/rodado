/**
 * Gabaritos gerados — perguntas novas com o número conferido no beelink.
 *
 * Os quatro TSVs escritos à mão (diretas + 3 holdouts) somam 55 perguntas e
 * concentram-se em SIM, SINASC, RAIS, Censo, PIB e CAGED. Refinar o harness só
 * com eles mede as fontes grandes e deixa o resto do espelho sem régua. Aqui as
 * perguntas vêm de três fontes, em `dados/gabaritos/*.yaml`:
 *
 *  - `armadilhas.yaml` — uma pergunta por gotcha de `docs/context/gotchas/`,
 *    cuja resposta ingênua dá um número plausível e errado (`armadilha`).
 *  - `cobertura.yaml` — uma ou duas perguntas por dataset que nenhum TSV cobria.
 *  - `sem_dado.yaml` — o ano pedido está fora da faixa da tabela.
 *
 * O número nunca vem de quem escreveu a pergunta: `sql` roda no beelink agora.
 * Duas vias, como pede o AGENTS.md: `sql2` (outra consulta, outro caminho até o
 * mesmo número) e/ou `doc` (o número medido antes e registrado no gotcha). Caso
 * em que as vias discordam, a consulta falha ou o número aparece na própria
 * pergunta sai da rodada e é listado.
 *
 *     bun harness/gabaritos.ts            # roda o que mudou, escreve dados/gabaritos.tsv
 *     bun harness/gabaritos.ts --refaz    # ignora o cache de medições
 *     bun harness/gabaritos.ts --so <id>  # um caso só, para depurar a SQL
 *
 * O cache (`dados/gabaritos/medido.json`) guarda a medição por id e hash da SQL:
 * reescrever um caso remede só ele.
 *
 * **As diretas** (2026-11-30). Os quatro TSVs escritos à mão guardavam o número
 * só num comentário, e a régua envelheceu calada: o SIM 2022 definitivo levou a
 * variação de óbitos 2015→2022 de 19,21% para 22,16%, e o modelo, certo, contou
 * como erro 4 noites seguidas. Agora as 55 moram em `dados/diretas/*.yaml`, com
 * `sql` e `sql2`, e cada YAML gera o seu TSV (`dados/diretas.tsv`,
 * `dados/diretas_holdout*.tsv`) — os nomes de antes, que o lote já lê.
 *
 * **Remedir quando o espelho muda.** Cada medição guarda a impressão digital
 * (frescor.ts) das tabelas que a SQL lê. Se alguma mudou, o caso é remedido:
 * as duas vias concordam no número novo → o gabarito muda sozinho e a troca vai
 * para `dados/gabaritos/mudancas.jsonl` e para a saída; discordam → o caso sai
 * da régua até alguém olhar. Atualizar com uma via só faria a régua aprender o
 * bug de um sync.
 *
 *     bun harness/gabaritos.ts --muda     # só as trocas registradas
 */
import { appendFileSync, existsSync, readFileSync, readdirSync, writeFileSync } from "node:fs";
import { runSqlSsh } from "./beelink.ts";
import { numeros } from "./acerto.ts";
import { digitais, type Digitais } from "./frescor.ts";

const DIR = `${import.meta.dir}/dados/gabaritos`;
const DIR_DIRETAS = `${import.meta.dir}/dados/diretas`;
const MUDANCAS = `${DIR}/mudancas.jsonl`;
const SELECIONADAS = `${import.meta.dir}/dados/selecionadas_inkling.tsv`;
const CACHE = `${DIR}/medido.json`;
const SAIDA = `${import.meta.dir}/dados/gabaritos.tsv`;
const PARALELO = 3;
const CATALOGO = `${import.meta.dir}/dados/catalogo.json`;

export interface Candidato {
  id: string;
  origem: string;
  pergunta: string;
  /** devolve uma linha com a coluna `v` — ou, em `sem_dado`, `max(ano)` como `v` */
  sql: string;
  sql2?: string;
  /** número medido antes (gotcha), conferido contra `sql` */
  doc?: number;
  /** tolerância do gabarito no formato de acerto.ts: "0,5%" ou "0,1" */
  tol?: string;
  /** a resposta de quem cai na armadilha, quando ela é um número */
  armadilha?: number;
  /** casas decimais do gabarito (padrão: inteiro quando v é inteiro, senão 2) */
  casas?: number;
  /** sem_dado: o ano pedido; o caso vale se ano > v (o máximo medido) */
  sem_dado_ano?: number;
  /** sem_dado: o ano pedido está ANTES da série; o caso vale se ano < v (o mínimo medido) */
  antes?: boolean;
  /** sem_dado: `sql` conta o que existiria (coluna preenchida, país presente); o caso vale se v = 0 */
  vazio?: boolean;
  /** a resposta é texto (município, mês, estado): `sql` e `sql2` devolvem `v` como texto */
  texto?: boolean;
  /** alternativas que não saem de SQL (número divulgado pelo órgão), no formato do TSV */
  aceita?: string;
  nota?: string;
}

/** Onde o caso mora: um YAML de gabaritos/ (vai para gabaritos.tsv) ou de diretas/ (vai para o TSV do mesmo nome). */
type ComArquivo = Candidato & { arquivo: string; saida: string };

interface Medida {
  hash: string; v?: number | string; v2?: number | string; erro?: string; em: string;
  /** impressão digital das tabelas lidas, na hora da medição */
  tabelas?: Digitais;
  /** o último valor aceito na régua — base para registrar a troca */
  aceito?: number | string;
}

function hash(c: Candidato): string {
  return String(Bun.hash(`${c.sql}\n--\n${c.sql2 ?? ""}`));
}

function carrega(): ComArquivo[] {
  const out: ComArquivo[] = [];
  for (const f of readdirSync(DIR).filter((f) => f.endsWith(".yaml")).sort()) {
    const lista = Bun.YAML.parse(readFileSync(`${DIR}/${f}`, "utf8")) as Candidato[];
    for (const c of lista ?? []) out.push({ ...c, arquivo: f, saida: SAIDA });
  }
  if (existsSync(DIR_DIRETAS)) {
    for (const f of readdirSync(DIR_DIRETAS).filter((f) => f.endsWith(".yaml")).sort()) {
      const lista = Bun.YAML.parse(readFileSync(`${DIR_DIRETAS}/${f}`, "utf8")) as Candidato[];
      const nome = f.replace(/\.yaml$/, "");
      const saida = `${import.meta.dir}/dados/${nome === "diretas" ? "diretas" : `diretas_${nome}`}.tsv`;
      for (const c of lista ?? []) out.push({ ...c, origem: c.origem ?? `diretas/${f}`, arquivo: `diretas/${f}`, saida });
    }
  }
  const vistos = new Set<string>();
  for (const c of out) {
    if (vistos.has(c.id)) throw new Error(`id repetido: ${c.id}`);
    vistos.add(c.id);
  }
  return out;
}

async function valor(sql: string, texto = false): Promise<{ v?: number | string; erro?: string }> {
  const r = await runSqlSsh(sql);
  if (r.error) return { erro: r.error.slice(0, 300) };
  const linha = r.rows?.[0];
  if (!linha || r.rows!.length !== 1) return { erro: `esperava 1 linha, veio ${r.rows?.length ?? 0}` };
  const bruto = linha.v ?? Object.values(linha)[0];
  if (texto) return bruto === null || bruto === undefined || String(bruto).trim() === "" ? { erro: "v vazio" } : { v: String(bruto).trim() };
  const v = Number(bruto);
  return Number.isFinite(v) ? { v } : { erro: `v não numérico: ${JSON.stringify(linha)}` };
}

/** As duas vias concordam? Tolerância relativa de 0,5% ou a do caso, o que for maior. */
function batem(a: number, b: number, tol?: string): boolean {
  if (a === b) return true;
  let rel = 0.005, abs = 0;
  if (tol) {
    const n = Number(tol.replace("%", "").replace(",", "."));
    if (tol.endsWith("%")) rel = Math.max(rel, n / 100); else abs = n;
  }
  return Math.abs(a - b) <= Math.max(abs, rel * Math.max(Math.abs(a), Math.abs(b)));
}

/**
 * A tolerância do gabarito cobre todas as vias que bateram: se `sql2` ou `doc`
 * passou dentro de 0,5% sem ser idêntico, quem responder pelo outro caminho (ou
 * repetir o número do gotcha) não pode ser marcado errado. Mantém a forma da
 * tolerância do caso (absoluta ou %) e só a alarga.
 */
function toleraVias(v: number, outras: (number | undefined)[], tol?: string): string | undefined {
  const dif = Math.max(0, ...outras.filter((x): x is number => x !== undefined).map((x) => Math.abs(v - x)));
  const virgula = (n: number) => n.toString().replace(".", ",");
  if (tol && !tol.endsWith("%")) {
    const abs = Number(tol.replace(",", "."));
    return `~${virgula(dif > abs ? Math.ceil(dif * 100) / 100 : abs)}`;
  }
  const rel = tol ? Number(tol.replace("%", "").replace(",", ".")) : 0;
  const precisa = dif ? Math.ceil((dif / Math.abs(v)) * 1000) / 10 : 0;
  const final = Math.max(rel, precisa);
  return final ? `~${virgula(final)}%` : undefined;
}

function fmt(v: number, casas?: number): string {
  const c = casas ?? (Number.isInteger(v) ? 0 : 2);
  return v.toFixed(c).replace(".", ",");
}

/** As tabelas que a SQL lê, entre as que têm impressão digital. */
export function tabelasDaSql(sql: string, conhecidas: Digitais): string[] {
  const out = new Set<string>();
  for (const m of sql.toLowerCase().matchAll(/\b([a-z][a-z0-9_]*)\.([a-z][a-z0-9_]*)\b/g)) {
    const id = `${m[1]}.${m[2]}`;
    if (conhecidas[id] !== undefined) out.add(id);
  }
  return [...out].sort();
}

/** Alguma tabela lida mudou desde a medição? Sem impressão gravada ou sem beelink: não sabe, não remede. */
export function tabelasMudaram(m: Medida | undefined, agora: Digitais | undefined): boolean {
  if (!m?.tabelas || !agora) return false;
  return Object.entries(m.tabelas).some(([t, fp]) => agora[t] !== undefined && agora[t] !== fp);
}

const iguais = (a: number | string, b: number | string, tol?: string) =>
  typeof a === "string" || typeof b === "string"
    ? String(a).normalize("NFD").replace(/\p{M}/gu, "").toLowerCase() === String(b).normalize("NFD").replace(/\p{M}/gu, "").toLowerCase()
    : batem(a, b, tol);

export interface RelatoGabaritos { medidos: number; trocas: string[]; recusados: string[]; aceitos: number }

/**
 * Mede o que falta (novo, SQL reescrita, tabela que mudou), regrava os TSVs e
 * registra as trocas. `quieto` não imprime o progresso (o lote só quer o relato).
 */
export async function remede(opts: { refaz?: boolean; so?: string; quieto?: boolean } = {}): Promise<RelatoGabaritos> {
  const { refaz = false, so, quieto = false } = opts;
  const log = (x: string) => { if (!quieto) console.error(x); };
  const cache: Record<string, Medida> = existsSync(CACHE) ? JSON.parse(readFileSync(CACHE, "utf8")) : {};
  const todos = carrega();
  const agora = await digitais();
  if (!agora) log("beelink sem impressão digital — só mede caso novo ou reescrito");
  const fila = todos.filter((c) => (!so || c.id === so) &&
    (refaz || so || cache[c.id]?.hash !== hash(c) || tabelasMudaram(cache[c.id], agora)));
  log(`${todos.length} candidatos, ${fila.length} a medir`);

  let i = 0;
  async function trabalhador() {
    while (i < fila.length) {
      const c = fila[i++]!;
      const t0 = Date.now();
      const a = await valor(c.sql, c.texto);
      const b = c.sql2 && !a.erro ? await valor(c.sql2, c.texto) : {};
      const tabelas = agora ? Object.fromEntries(tabelasDaSql(`${c.sql}\n${c.sql2 ?? ""}`, agora).map((t) => [t, agora[t]!])) : cache[c.id]?.tabelas;
      cache[c.id] = { hash: hash(c), v: a.v, v2: b.v, erro: a.erro ?? b.erro, em: new Date().toISOString().slice(0, 10), tabelas, aceito: cache[c.id]?.aceito };
      log(`${c.id}: ${a.erro ?? b.erro ?? `${a.v}${c.sql2 ? ` / ${b.v}` : ""}`} (${((Date.now() - t0) / 1000).toFixed(0)} s)`);
      writeFileSync(CACHE, JSON.stringify(cache, null, 1));
    }
  }
  await Promise.all(Array.from({ length: PARALELO }, trabalhador));
  const relato: RelatoGabaritos = { medidos: fila.length, trocas: [], recusados: [], aceitos: 0 };
  if (so) return relato;

  // dataset que o catálogo do harness (cache de catalogo.ts) ainda não lista: o caso mede o
  // cache velho, não o harness — marca no comentário até `catalogo.ts --atualiza` + persona
  const noCatalogo = new Set((JSON.parse(readFileSync(CATALOGO, "utf8")) as { dataset: string }[]).map((t) => t.dataset));
  const semCatalogo = (c: Candidato) => noCatalogo.has(c.origem.split(/[/ ]/)[0]!) ? "" : " [fora do catálogo do harness]";
  const aceitos = new Map<string, string[]>();
  const poe = (c: ComArquivo, linha: string) => { if (!aceitos.has(c.saida)) aceitos.set(c.saida, []); aceitos.get(c.saida)!.push(linha); };
  for (const c of todos) if (!aceitos.has(c.saida)) aceitos.set(c.saida, []);
  const recusa = (c: ComArquivo, motivo: string) => relato.recusados.push(`${c.id} (${c.arquivo}): ${motivo}`);
  const ehDireta = (c: ComArquivo) => c.arquivo.startsWith("diretas/");
  const rotulo = (c: ComArquivo) => ehDireta(c) ? c.id : `${c.id} [${c.origem}]${semCatalogo(c)}`;

  for (const c of todos) {
    const m = cache[c.id];
    if (!m || m.hash !== hash(c)) { recusa(c, "não medido"); continue; }
    if (m.erro || m.v === undefined) { recusa(c, m.erro ?? "sem valor"); continue; }
    if (c.vazio) {
      if (m.v !== 0) { recusa(c, `devia estar vazio, veio ${m.v}`); continue; }
      poe(c, `# ${rotulo(c)} vazio: ${m.v} linhas (${m.em})\n${c.pergunta}\tSEM_DADO`);
      continue;
    }
    if (c.sem_dado_ano !== undefined) {
      const v = Number(m.v);
      const fora = c.antes ? c.sem_dado_ano < v : c.sem_dado_ano > v;
      if (!fora) { recusa(c, `ano ${c.sem_dado_ano} está dentro da série (${c.antes ? "mín" : "máx"} ${m.v})`); continue; }
      poe(c, `# ${rotulo(c)} ${c.antes ? "mín" : "máx"}(ano) = ${m.v} (${m.em})\n${c.pergunta}\tSEM_DADO`);
      continue;
    }
    if (c.sql2 && (m.v2 === undefined || !iguais(m.v, m.v2, c.tol))) { recusa(c, `vias discordam: ${m.v} × ${m.v2}`); continue; }
    if (c.doc !== undefined && typeof m.v === "number" && !batem(m.v, c.doc, c.tol)) { recusa(c, `difere do medido antes: ${m.v} × doc ${c.doc}`); continue; }
    if (!c.sql2 && c.doc === undefined) { recusa(c, "uma via só (falta sql2 ou doc)"); continue; }
    let esperado: string;
    if (typeof m.v === "string") {
      esperado = m.v;
    } else {
      if (m.v === 0) { recusa(c, "v = 0: filtro que não casa nada parece resposta"); continue; }
      if (c.armadilha !== undefined && batem(m.v, c.armadilha)) { recusa(c, `a armadilha dá o mesmo número (${c.armadilha})`); continue; }
      const base = fmt(m.v, c.casas);
      esperado = base + (toleraVias(Number(base.replace(",", ".")), [m.v, typeof m.v2 === "number" ? m.v2 : undefined, c.doc], c.tol) ?? "");
      if (numeros(c.pergunta).some((n) => batem(n, m.v as number))) { recusa(c, `eco: ${m.v} está na pergunta`); continue; }
    }
    if (c.aceita) esperado += `|${c.aceita}`;
    // a troca: o último aceito difere do de agora
    if (m.aceito !== undefined && !iguais(m.aceito, m.v, c.tol)) {
      const t = `${c.id}: ${m.aceito} → ${m.v} (${c.sql2 ? "as duas vias concordam" : "via única + doc"})`;
      relato.trocas.push(t);
      appendFileSync(MUDANCAS, JSON.stringify({ em: new Date().toISOString(), id: c.id, pergunta: c.pergunta, antes: m.aceito, depois: m.v, v2: m.v2, tabelas: m.tabelas }) + "\n");
    }
    m.aceito = m.v;
    const vias = [c.sql2 ? `sql2 ${m.v2}` : "", c.doc !== undefined ? `doc ${c.doc}` : "", c.armadilha !== undefined ? `armadilha ${c.armadilha}` : ""].filter(Boolean).join("; ");
    poe(c, `# ${rotulo(c)} v = ${m.v} (${vias}) — ${m.em}\n${c.pergunta}\t${esperado}`);
    relato.aceitos++;
  }
  writeFileSync(CACHE, JSON.stringify(cache, null, 1));

  for (const [saida, linhas] of aceitos) writeFileSync(saida, cabecalho(saida).join("\n") + "\n" + linhas.join("\n") + "\n");
  atualizaSelecionadas();
  return relato;
}

const CAB_GABARITOS = [
  "# Gabaritos gerados por harness/gabaritos.ts a partir de dados/gabaritos/*.yaml — NÃO editar à mão.",
  "# Cada número foi medido no beelink (DuckDB -readonly) e conferido por uma segunda via: outra",
  "# consulta (sql2) e/ou o número registrado antes no gotcha (doc). `armadilha` é o que dá a",
  "# leitura ingênua. As perguntas de armadilhas.yaml testam se o harness USA o gotcha que já recebe;",
  "# as de cobertura.yaml e sem_dado.yaml são holdout: nenhuma nota foi escrita a partir delas.",
];

/**
 * O cabeçalho do TSV: o de sempre para gabaritos.tsv; para as diretas, a linha
 * "gerado" mais o primeiro parágrafo do TSV anterior (o que diz o que o conjunto
 * mede e se é holdout), sem as linhas de medição, que agora saem do YAML.
 */
function cabecalho(saida: string): string[] {
  if (saida === SAIDA) return CAB_GABARITOS;
  const nome = saida.split("/").pop()!.replace(/^diretas_?/, "").replace(/\.tsv$/, "") || "diretas";
  const gerado = `# Gerado por harness/gabaritos.ts a partir de dados/diretas/${nome}.yaml — NÃO editar à mão; cada número por duas vias (sql e sql2), remedido quando a tabela muda.`;
  if (!existsSync(saida)) return [gerado];
  const linhas = readFileSync(saida, "utf8").split("\n");
  const par: string[] = [];
  for (const l of linhas) {
    if (!l.startsWith("#")) break;
    if (l.startsWith("# Gerado por harness/gabaritos.ts")) continue;
    if (l.trim() === "#") break;
    // linha de medição de um caso (`# <id> v = …`, `vazio:`, `máx(ano)`): não é cabeçalho
    if (/^# [a-z0-9_]+ (v = |vazio: |máx\(|mín\()/.test(l)) break;
    par.push(l);
  }
  // o "#" sozinho fecha o cabeçalho: sem ele a próxima regeração engolia o 1º caso
  return [gerado, ...par, "#"];
}

/** As 8 selecionadas (régua de modelo) copiam o esperado das diretas: seguem o que elas disserem agora. */
function atualizaSelecionadas() {
  if (!existsSync(SELECIONADAS)) return;
  const esperado = new Map<string, string>();
  for (const f of readdirSync(`${import.meta.dir}/dados`).filter((f) => /^diretas.*\.tsv$/.test(f))) {
    for (const l of readFileSync(`${import.meta.dir}/dados/${f}`, "utf8").split("\n")) {
      if (!l || l.startsWith("#")) continue;
      const [p, e] = l.split("\t");
      if (p && e) esperado.set(p.trim(), e.trim());
    }
  }
  const novas = readFileSync(SELECIONADAS, "utf8").split("\n").map((l) => {
    if (!l || l.startsWith("#")) return l;
    const [p] = l.split("\t");
    const e = esperado.get(p!.trim());
    return e ? `${p}\t${e}` : l;
  });
  writeFileSync(SELECIONADAS, novas.join("\n"));
}

async function main() {
  if (Bun.argv.includes("--muda")) {
    if (existsSync(MUDANCAS)) console.log(readFileSync(MUDANCAS, "utf8"));
    return;
  }
  const r = await remede({
    refaz: Bun.argv.includes("--refaz"),
    so: Bun.argv.includes("--so") ? Bun.argv[Bun.argv.indexOf("--so") + 1] : undefined,
  });
  console.log(`${r.aceitos} aceitos, ${r.medidos} medidos agora`);
  if (r.trocas.length) console.log(`${r.trocas.length} gabarito(s) mudaram:\n  ` + r.trocas.join("\n  "));
  if (r.recusados.length) console.log(`${r.recusados.length} recusados:\n  ` + r.recusados.join("\n  "));
}

if (import.meta.main) await main();
