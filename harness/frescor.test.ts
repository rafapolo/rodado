import { expect, test } from "bun:test";
import { mkdtempSync, mkdirSync, writeFileSync, readFileSync, existsSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { lerDigitais, mudancas, mtimeDe, copiaContexto, entraNaCopia } from "./frescor.ts";

test("lê a saída do find agrupada por tabela e ignora pastas de serviço", () => {
  const d = lerDigitais("br_ms_sim.microdados 146 1197231179 1793000000\n_historico.x 3 10 1\nbr_ibge_pib.municipio 1 5000 1790000000\n");
  expect(d).toEqual({ "br_ms_sim.microdados": "146:1197231179:1793000000", "br_ibge_pib.municipio": "1:5000:1790000000" });
  expect(mtimeDe(d["br_ms_sim.microdados"])).toBe(1793000000);
});

test("separa o que mudou, o que entrou e o que saiu", () => {
  const antes = { a: "1:10:1", b: "1:10:1", c: "1:10:1" };
  const agora = { a: "1:10:1", b: "2:20:2", d: "1:5:3" };
  expect(mudancas(antes, agora)).toEqual({ mudaram: ["b"], novas: ["d"], sairam: ["c"] });
});

test("recarga com o mesmo número de arquivos ainda muda a impressão (bytes e mtime)", () => {
  // o SIM 2022 definitivo trocou 1.507.077 por 1.544.266 linhas sem mudar a contagem de arquivos
  expect(mudancas({ s: "146:1190000000:1790000000" }, { s: "146:1197231179:1793000000" }).mudaram).toEqual(["s"]);
});

test("copia só o contexto versionado que o harness lê, sem privado, e não apaga o que só existe aqui", () => {
  const base = mkdtempSync(`${tmpdir()}/frescor-`), main = `${base}/main`, raiz = `${base}/raiz`;
  try {
    for (const d of ["gotchas", "privado"]) mkdirSync(`${main}/docs/context/${d}`, { recursive: true });
    mkdirSync(`${raiz}/docs/context/gotchas`, { recursive: true });
    const g = `${main}/docs/context`;
    writeFileSync(`${g}/gotchas/br_a.yml`, "gotchas: []\n");
    writeFileSync(`${g}/gotchas/br_fora.yml`, "gotchas: []\n"); // não versionado
    writeFileSync(`${g}/privado/x.yml`, "segredo: 1\n");
    writeFileSync(`${g}/bridges.yaml`, 'a: "sem fim\n');
    writeFileSync(`${raiz}/docs/context/bridges.yaml`, "a: 1\n");
    writeFileSync(`${raiz}/docs/context/gotchas/br_so_aqui.yml`, "gotchas: []\n");
    Bun.spawnSync(["git", "init", "-q", main]);
    Bun.spawnSync(["git", "-C", main, "add", "-f", "docs/context/gotchas/br_a.yml", "docs/context/privado/x.yml", "docs/context/bridges.yaml"]);
    expect(copiaContexto(main, raiz, false).copiados).toEqual([]);
    const r = copiaContexto(main, raiz);
    expect(r.copiados).toEqual(["docs/context/gotchas/br_a.yml"]);
    expect(r.avisos.length).toBe(1);
    expect(readFileSync(`${raiz}/docs/context/bridges.yaml`, "utf8")).toBe("a: 1\n");
    expect(existsSync(`${raiz}/docs/context/gotchas/br_so_aqui.yml`)).toBe(true);
    expect(existsSync(`${raiz}/docs/context/gotchas/br_fora.yml`)).toBe(false);
    expect(existsSync(`${raiz}/docs/context/privado`)).toBe(false);
    expect(copiaContexto(`${base}/nao_existe`, raiz).avisos.length).toBe(1);
  } finally { rmSync(base, { recursive: true, force: true }); }
});

test("entraNaCopia recusa privado e caminho com ..", () => {
  expect(entraNaCopia("docs/context/gotchas/br_x.yml")).toBe(true);
  expect(entraNaCopia("docs/context/privado/x.yml")).toBe(false);
  expect(entraNaCopia("docs/context/gotchas/../privado/x.yml")).toBe(false);
});
