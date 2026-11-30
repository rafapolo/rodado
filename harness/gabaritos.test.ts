import { expect, test } from "bun:test";
import { tabelasDaSql, tabelasMudaram } from "./gabaritos.ts";

const conhecidas = { "br_ms_sim.microdados": "1:1:1", "br_ibge_populacao.uf": "1:1:1" };

test("acha as tabelas lidas pela SQL, só entre as conhecidas", () => {
  const sql = "SELECT count(*)/max(p.populacao) AS v FROM br_ms_sim.microdados m JOIN br_ibge_populacao.uf p ON m.sigla_uf = p.sigla_uf WHERE m.ano = 2019";
  expect(tabelasDaSql(sql, conhecidas)).toEqual(["br_ibge_populacao.uf", "br_ms_sim.microdados"]);
  expect(tabelasDaSql("SELECT p.populacao FROM x", conhecidas)).toEqual([]);
});

test("remede só quando uma tabela lida mudou de impressão", () => {
  const m = { hash: "h", em: "2026-11-30", tabelas: { "br_ms_sim.microdados": "1:1:1" } };
  expect(tabelasMudaram(m, { "br_ms_sim.microdados": "1:1:1" })).toBe(false);
  expect(tabelasMudaram(m, { "br_ms_sim.microdados": "1:2:3" })).toBe(true);
  // sem impressão gravada ou sem beelink, não sabe — não remede por conta própria
  expect(tabelasMudaram({ hash: "h", em: "x" }, { "br_ms_sim.microdados": "1:2:3" })).toBe(false);
  expect(tabelasMudaram(m, undefined)).toBe(false);
});
