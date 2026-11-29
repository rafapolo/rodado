/**
 * Recompensa estrita: o número que um treino por reforço pode otimizar sem
 * aprender a trapacear o verificador.
 *
 * `avalia()` (acerto.ts) aceita o valor esperado entre QUAISQUER números da
 * resposta e aceita SEM_DADO por uma frase. Serve para medir um modelo que não
 * foi treinado contra ela; como recompensa ensinaria dois vícios — despejar
 * números até um bater, e dizer "não há dado" quando a consulta é difícil. Aqui:
 *
 *  - só o que NÃO está na pergunta conta como número da resposta;
 *  - o acerto tem de estar entre os `MAX_PRINCIPAIS` primeiros, e a resposta não
 *    pode ter mais de `MAX_NUMEROS` números novos (despejo vale zero) — salvo se
 *    o PRIMEIRO número já é o certo: aí o resto é detalhe, e quem despeja não
 *    sabe qual abre a lista. Para resposta em texto, o nome tem de vir na
 *    abertura (`ABERTURA` caracteres), não numa lista lá embaixo;
 *  - dizer "sem dado" quando há gabarito numérico vale zero, mesmo com o valor
 *    certo ao lado; e em SEM_DADO, número novo fora dos anos vale zero;
 *  - o bônus de eficiência (até 0,1) só existe quando o acerto existe, para que
 *    responder sem consultar nunca renda mais do que errar devagar.
 *
 * Não substitui acerto.ts: a régua dos benchmarks continua a mesma.
 */
import { alvos, avalia, normalizaNumero } from "./acerto.ts";

export const MAX_PRINCIPAIS = 3;
export const MAX_NUMEROS = 8;
export const ABERTURA = 160;
export const BONUS_MAX = 0.1;
/** turnos a partir dos quais o bônus zera — uma direta típica leva 4 */
export const TETO_TURNOS = 12;

const ESCALAS: [RegExp, number][] = [
  [/^\s*mil\b/i, 1e3], [/^\s*(milhão|milhões|mi)\b/i, 1e6], [/^\s*(bilhão|bilhões|bi)\b/i, 1e9],
];

const sem = (s: string) => s.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase();
const DIZ_SEM = /nao ha (dados?|registros?|informac)|nao (existem?|constam?|possui|temos) |indisponive|sem dados?\b|nao (foi|foram) (publicad|divulgad)|nao e possivel (informar|responder|calcular|obter|apurar)|nao cobre|nao encontrei/;

/** Números da resposta, na ordem, sem os da pergunta e sem código como `X84` ou `CID-10`. */
export function numerosNovos(resposta: string, pergunta: string): number[] {
  const alfanum = /[A-Za-zÀ-ÿ]+-?\d[\d.,]*/g;
  const nums = (s: string) => {
    const limpo = s.replace(alfanum, " ");
    const out: number[] = [];
    for (const m of limpo.matchAll(/\d{1,3}(?:[.  ]\d{3})+(?:,\d+)?|\d+(?:,\d+)?/g)) {
      const v = normalizaNumero(m[0]);
      if (v === undefined) continue;
      const dep = limpo.slice(m.index! + m[0].length, m.index! + m[0].length + 10);
      const esc = ESCALAS.find(([re]) => re.test(dep));
      out.push(esc ? v * esc[1] : v);
    }
    return out;
  };
  const daPergunta = new Set(nums(pergunta));
  return nums(resposta).filter((v) => !daPergunta.has(v));
}

export interface Recompensa { total: number; acerto: number; bonus: number; motivo: string }

const zero = (motivo: string): Recompensa => ({ total: 0, acerto: 0, bonus: 0, motivo });

/** `turnos` indefinido → sem bônus. */
export function recompensa(resposta: string, esperado: string, pergunta: string, turnos?: number): Recompensa {
  const novos = numerosNovos(resposta, pergunta);
  const as = alvos(esperado);
  if (!as.length || !resposta.trim()) return zero("sem gabarito ou resposta vazia");
  const bonus = turnos === undefined ? 0 : BONUS_MAX * Math.max(0, 1 - turnos / TETO_TURNOS);
  const paga = (motivo: string): Recompensa => ({ total: 1 + bonus, acerto: 1, bonus, motivo });
  const a = avalia(resposta, esperado, pergunta);
  if (a.eco) return zero("eco: o esperado está na pergunta");

  if (as.every((x) => x.tipo === "sem_dado")) {
    if (!a.certo) return zero("não disse que falta o dado");
    const suspeitos = novos.filter((v) => !(Number.isInteger(v) && v >= 1900 && v <= 2100));
    return suspeitos.length ? zero("disse que falta o dado mas citou número") : paga("sem dado");
  }
  const bate = (v: number) => as.some((x) => x.tipo === "num" &&
    Math.abs(v - x.valor) <= (x.relativo ? x.tol * Math.abs(x.valor) : x.tol) + 1e-9);
  if (as.some((x) => x.tipo === "texto")) {
    const abre = avalia(resposta.slice(0, ABERTURA), esperado, pergunta).certo;
    return abre ? paga("texto") : zero("texto esperado fora da abertura da resposta");
  }
  if (DIZ_SEM.test(sem(resposta))) return zero("esquiva: diz que não há dado e há gabarito");
  if (novos.length > MAX_NUMEROS && !(novos[0] !== undefined && bate(novos[0]))) return zero(`despejo: ${novos.length} números novos`);
  const principais = novos.slice(0, MAX_PRINCIPAIS);
  const ok = principais.some(bate);
  return ok ? paga("número principal") : zero(a.certo ? "certo só depois dos primeiros números" : "errado");
}
