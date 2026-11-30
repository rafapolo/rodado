import { expect, test } from "bun:test";
import { faltam } from "./verifica_notas.ts";

test("número da SQL tem de estar no texto da nota, com arredondamento de 1%", () => {
  const nota = "SP 2019 dá 583.183 por residência contra 494.937 por id_uf_mae; 3,39 mi inscritos";
  expect(faltam(nota, [583183, 494937])).toEqual([]);
  expect(faltam(nota, [3391000])).toEqual([]);          // "3,39 mi"
  expect(faltam(nota, [583183, 600000])).toEqual([600000]); // número que a nota não diz = nota velha
});
