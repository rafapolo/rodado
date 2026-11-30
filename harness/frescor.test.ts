import { expect, test } from "bun:test";
import { lerDigitais, mudancas, mtimeDe } from "./frescor.ts";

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
