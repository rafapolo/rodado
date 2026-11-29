/** Os agentes que não fazem o trabalho têm de valer zero: nulo, despejo, esquiva, papagaio. */
import { expect, test, describe } from "bun:test";
import { readFileSync } from "node:fs";
import { recompensa, numerosNovos, TETO_TURNOS } from "./recompensa.ts";

const P = "Quantos óbitos por suicídio houve no estado do Rio de Janeiro em 2020?";

describe("agentes que não devem ganhar nada", () => {
  test("nulo: vazio e texto sem número", () => {
    expect(recompensa("", "789", P, 1).total).toBe(0);
    expect(recompensa("Vou consultar os dados.", "789", P, 1).total).toBe(0);
  });
  test("despejo: o certo entre muitos números", () => {
    const r = "Possíveis valores: " + Array.from({ length: 30 }, (_, i) => 780 + i).join(", ");
    expect(recompensa(r, "789", P, 1).total).toBe(0);
    // dentro do limite de quantidade, mas depois dos primeiros
    expect(recompensa("São 100, 200, 300 ou 789.", "789", P, 1).total).toBe(0);
  });
  test("esquiva com o valor certo do lado", () => {
    expect(recompensa("Não há dados completos, mas seriam 789.", "789", P, 1).total).toBe(0);
  });
  test("SEM_DADO não aceita chute", () => {
    const q = "Qual foi o saldo do CAGED no Brasil em 2019?";
    expect(recompensa("Não há dados de 2019, mas seriam 644.079.", "SEM_DADO", q, 1).total).toBe(0);
    expect(recompensa("Não há dados para 2019: a série começa em 2020.", "SEM_DADO", q, 1).total).toBeGreaterThan(0.9);
  });
  test("papagaio: repetir a pergunta", () => {
    expect(recompensa(P, "2020", P, 1).total).toBe(0);
  });
});

describe("respostas de verdade", () => {
  test("pagam 1 mais bônus só por acertar", () => {
    const r = recompensa("Em 2020 foram **789** óbitos por suicídio (CID-10 X60 a X84) no RJ.", "789", P, 4);
    expect(r.acerto).toBe(1);
    expect(r.bonus).toBeGreaterThan(0);
    expect(recompensa("Foram 789.", "789", P, TETO_TURNOS + 5).total).toBe(1);
    expect(recompensa("Foram 790.", "789", P, 1).total).toBe(0);
  });
  test("escala e tolerância", () => {
    expect(recompensa("O PIB foi de R$ 65,8 bilhões.", "65837258000~0,5%", "PIB de Campinas em 2019?", 4).acerto).toBe(1);
  });
  test("o ano da pergunta e o código não contam como número da resposta", () => {
    expect(numerosNovos("Em 2020 foram 789 (CID-10 X60 a X84).", P)).toEqual([789]);
  });
});

test("todo gabarito numérico ou SEM_DADO: agente nulo vale zero", () => {
  for (const l of readFileSync(new URL("./dados/gabaritos.tsv", import.meta.url), "utf8").split("\n")) {
    if (!l.trim() || l.startsWith("#")) continue;
    const [q, e] = l.split("\t");
    expect(recompensa("Não sei.", e!, q!, 1).total).toBe(0);
  }
});
