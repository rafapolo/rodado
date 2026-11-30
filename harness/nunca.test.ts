import { expect, test } from "bun:test";
import { passosDaSessao, tabelasCitadas } from "./nunca.ts";

test("lê chamadas e resultados da sessão do Pi", () => {
  const jsonl = [
    JSON.stringify({ message: { role: "assistant", content: [{ type: "toolCall", name: "consultar", arguments: { sql: "SELECT 1 FROM br_ms_sinasc.microdados" } }] } }),
    JSON.stringify({ message: { role: "toolResult", content: [{ type: "text", text: "1 linha(s)\n| v |" }] } }),
  ].join("\n");
  const p = passosDaSessao(jsonl);
  expect(p.map((x) => x.tipo)).toEqual(["chamada", "resultado"]);
  expect(tabelasCitadas(p[0]!.texto)).toEqual(["br_ms_sinasc.microdados"]);
});
