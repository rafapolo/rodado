# `harness/` — apuração local com Gemma 4, sem API

Pergunta em pt-BR → datasets → schema → SQL → **portão** → número conferido → prosa.
Tudo no beelink, sem chamada de API paga.

Bun + TypeScript. As medições que sustentam cada escolha estão em
[`docs/tecnico/gemma_stats.md`](../docs/tecnico/gemma_stats.md); o plano completo e o catálogo de
refino em [`tasks/harness_tasks.md`](../tasks/harness_tasks.md) (local, fora do git).

## O fluxo

Uma pergunta, do jeito que roda hoje (`pergunte.ts` → Pi → as ferramentas de
`mcp.ts`). Quem decide a ordem é o modelo, dentro do laço do Pi — ver "O laço:
o Pi"; as setas abaixo são o caminho típico, não uma sequência fixa.

```mermaid
flowchart TD
    P["pergunta em pt-BR"] --> PRE

    subgraph PRE["prefixo estável — persona.md + ferramentas, ~4.400 tok, lido 1x e cacheado"]
        direction LR
        R["como trabalhar"] --- D["catálogo de 230 datasets<br/>com pistas de irmão"]
    end

    PRE --> S1["modelo escolhe o dataset<br/>pelo catálogo, sem ferramenta"]
    S1 --> S2["listar_tabelas<br/>+ descrição da tabela principal"]
    S2 -.->|"se precisar"| S3["descrever_tabela / definicao_de_calculo<br/>outras tabelas, códigos, cálculo verificado"]
    S2 --> S4["modelo escreve SQL"]
    S3 -.-> S4

    S4 --> G{{"consultar → PORTÃO<br/>portao.ts · 13 camadas"}}
    G -->|"erro de forma<br/>(LIMIT, n, dataset sem tabela)"| FIX["repara() conserta<br/>e avisa"]
    FIX --> X
    G -->|"erro de significado<br/>(partição, CID, coluna, ano,<br/>valor, GROUP BY, ranking)"| S4
    G -->|passa| X["executa no beelink<br/>beelink.ts · -readonly<br/>timeout remoto: sem órfão"]

    X --> A{{"alertas junto do resultado<br/>zero linhas, n=0, grupo como total,<br/>zero com != (NULL), recorte não aplicado,<br/>nota da tabela · pesquisa: escreva r e n"}}
    A -->|"modelo corrige"| S4
    A --> OUT["resposta em prosa<br/>número, recorte, órgão de origem<br/>pesquisa: r e n"]

    style G fill:#c0392b,color:#fff,stroke:#7b241c
    style A fill:#8e6f1e,color:#fff,stroke:#5c4813
    style PRE fill:#1a5276,color:#fff,stroke:#0b2e40
    style OUT fill:#1e6f42,color:#fff,stroke:#0f3d24
```

Recuperação, validação e execução são determinísticas — código, não julgamento
do modelo. O modelo escolhe o dataset, escreve a SQL, lê o que voltou e redige;
tudo que ele recebe de volta (rejeição, conserto, alerta) chega como resultado
de ferramenta, e é isso que o faz corrigir sem retry escrito à mão. Pergunta
direta: ~4 turnos, mediana de 49 s.

## O portão

`checkReadOnly` sozinho valida tipo de statement e palavra proibida. Isso basta
enquanto quem dirige é uma pessoa, porque a disciplina de partição e de
codificação está em prosa no docstring do `run_sql`. **Prosa em docstring não é
enforcement para um modelo autônomo.**

As camadas rodam em ordem de custo — as locais primeiro, para que as tentativas
de reparo sejam gastas em erro real e não em ida à rede:

```mermaid
flowchart TD
    SQL["SQL do modelo"] --> F

    subgraph F["forma e existência — local, portao.ts"]
        direction LR
        L1["1 · read-only"] --> L2["2 · inservível"] --> L3["3 · tabela existe"] --> L4["4 · coluna existe"] --> L5["5 · partição"] --> L6["6 · LIMIT"]
    end

    subgraph S["significado — local, portao.ts"]
        direction LR
        L7["7 · codificação<br/>CID sem ponto"] --> L8["8 · ano<br/>fora da faixa"] --> L9["9 · valor<br/>literal inexistente"] --> L10["10 · GROUP BY<br/>janela/agregado"] --> L11["11 · amostra<br/>COUNT(*) AS n"]
    end

    subgraph B["contexto e beelink — mcp.ts"]
        direction LR
        L12["12 · ranking<br/>só pergunta de pesquisa"] --> L13["13 · EXPLAIN<br/>+ colunas reais parecidas"]
    end

    F --> S --> B --> OK["executa"]
    F & S & B -.->|"rejeita"| REP["mensagem que ensina o conserto<br/>volta como resultado de ferramenta,<br/>e o modelo reescreve a SQL"]

    style L5 fill:#c0392b,color:#fff
    style L7 fill:#c0392b,color:#fff
    style L9 fill:#c0392b,color:#fff
    style L10 fill:#c0392b,color:#fff
    style L12 fill:#c0392b,color:#fff
    style REP fill:#8e6f1e,color:#fff
    style OK fill:#1e6f42,color:#fff
```

As camadas em vermelho existem por causa de erros **que o Gemma cometeu de
verdade**, medidos no beelink:

| Camada | O que o modelo escreveu | Por que é caro |
|---|---|---|
| **5 · partição** (2026-09-01) | `SELECT COUNT(*) FROM br_ms_sim.microdados` — sua primeira tool call | Varredura completa segura o lock do DuckDB por horas. O incidente de 2h do `AGENTS.md` tem exatamente esta forma. |
| **7 · codificação** (2026-09-01) | `causa_basica BETWEEN 'X60' AND 'X84'` | CID é guardado **sem ponto** (`X840`), e `'X840' > 'X84'` — o grupo X84 some inteiro. **726 contra 789 reais: 8% a menos, com número plausível.** |
| **9 · valor** (2026-09-25) | `cor_raca IN ('Preto', 'Pardo')` no Censo 2022, que guarda `'Preta'`/`'Parda'` | Filtro vazio parece junção vazia: 10 de 58 casos de pesquisa desistiram "sem chave" com a junção certa. Recusa só quando a lista de valores da coluna é completa; relida contra 248 consultas que devolveram linha, nenhum falso positivo. |
| **10 · GROUP BY** (2026-09-25) | `GROUP BY ntile(4) OVER (...)` | 16 turnos perdidos em 75 sessões; a recusa vem com o molde de faixas copiável. |
| **12 · ranking** (2026-09-24) | `ORDER BY score DESC LIMIT 10` cruzando quatro fontes, numa pergunta "municípios com mais X têm Y?" | 7 dos 8 primeiros casos de pesquisa fecharam numa lista de exemplos, sem medida sobre os municípios e sem `n`. |

O segundo é o modo de falha que importa: não dá erro, dá um número que passa
despercebido. `harness/portao.test.ts` trava os dois casos.

**Erro de forma o portão conserta sozinho** (2026-09-23). Falta de `LIMIT`,
amostra sem `COUNT(*) AS n` e `FROM dataset` sem tabela custavam um turno do
modelo cada (~15 s) para um conserto mecânico. `repara()` corrige antes de
rodar e avisa no resultado ("Ajustei a consulta antes de rodar: ..."). O que
muda o significado da SQL — partição, codificação, coluna inventada — continua
voltando ao modelo.

## Por que catálogo no prefixo, e não busca por embedding

Medido contra o conjunto dourado do projeto:

| Estratégia de recuperação de dataset | Recall | Casos perfeitos |
|---|---|---|
| `search_tables` — embedding doc2query (removido em 2026-09-24) | 52,9% | — |
| catálogo de 212 nomes no prefixo | 91,3% | 85,7% |
| **+ 43 exemplos resolvidos no prefixo** | **97,8%** | **96,4%** |

Medido em 28 casos de teste, com `bun harness/avalia_datasets.ts [--fewshot]`.
Os exemplos vêm de `respostas.md` — ele não é só gabarito, ensina qual dataset
serve qual tipo de pergunta. Divisão treino/teste **por tema**, não por caso:
dentro de um tema as 5 perguntas são variações do mesmo cruzamento, então
dividir por caso deixaria o vizinho quase-idêntico no prefixo e mediria memória.

O few-shot é grátis **por pergunta**: o prefixo cresce para ~11k tokens e o
`prefill` medido continua em ~45 — só a pergunta é prefilada.


Os nomes já são semânticos — `br_ms_sim` é Ministério da Saúde / Sistema de
Informação sobre Mortalidade. O embedding comprime isso num vetor e perde; ler a
lista literal não perde. E como o cache de prefixo do `llama-server` reaproveita
o KV do prefixo comum, os 212 nomes custam **uma vez**:

| chamada | tokens prefilados | tempo |
|---|---|---|
| 1ª (frio) | 1.165 | 19,5 s |
| 2ª | 5 | **0,44 s** |

Estabilidade do prefixo é, por isso, **restrição de arquitetura e não
otimização**: qualquer coisa variável no prefixo (timestamp, ordem não
determinística) evapora o 44x sem ninguém perceber.

## Por que laço agêntico, e não pipeline fixo

A comparação que decide o desenho — mesmas 5 perguntas, mesmo modelo, mesmo
portão, mesmo beelink; muda só quem decide a sequência de passos:

| | laço agêntico + MCP (medido com o dsh) | pipeline fixo (`laco.ts`, removido) |
|---|---|---|
| **Correto** | **3/3 = 100%** | **0/3 = 0%** |
| Tempo | ~400 s | 61 s |

O pipeline fixo é 14x mais rápido e não serve. As três falhas dele nomeiam o que
o laço faz de essencial, e **nenhuma é erro de SQL**: respondeu 573 em vez de 789
(agrupou por sexo e reportou um grupo só); devolveu o código `3550308` em vez de
"São Paulo", por não ir ao diretório; e bateu 4x no portão sem recuperar. São
erros de não iterar.

`laco.ts` e `compara.ts`, que rodava os dois lado a lado, saíram do repositório
em 2026-09-24 — a comparação está decidida e o código fica no histórico do git
(`git show 6ef2921:harness/laco.ts`).

## O laço: o Pi

O laço agêntico é o **Pi** (`@earendil-works/pi-coding-agent`, montado por
`pi.ts`) — e ele **não sabe que o portão existe**. Não valida nada, não conhece
SQL, CID nem partição. O trabalho dele é só repassar mensagens entre o modelo e
as ferramentas até sair uma resposta final: manda o turno ao modelo, executa a
chamada de ferramenta que vier, devolve o resultado, repete. Guarda cada sessão
em `~/.rodado-harness/sessoes/`, que é o que `sessao.ts` lê.

Onde cada peça fica, de fora para dentro:

```mermaid
flowchart TD
    L["pergunte.ts / lote.ts<br/>um processo pi por pergunta;<br/>processo novo se ele morrer"] --> D
    D["Pi — o laço<br/>turno do modelo → executa ferramenta → devolve → repete"]
    D <-->|"cada turno"| G["guarda.ts<br/>repete o turno que volta vazio<br/>ou só com tokens de molde"]
    G <--> M["llama-server (Gemma)"]
    D <-->|"chamada de ferramenta<br/>(pi-mcp-adapter)"| T["mcp.ts — as ferramentas"]
    T --> C["consultar"]
    C --> P{{"PORTÃO<br/>13 camadas"}}
    P -->|passa| B["DuckDB no beelink<br/>timeout -s KILL remoto"]
    P -.->|"rejeita: texto que<br/>ensina o conserto"| T

    style P fill:#c0392b,color:#fff,stroke:#7b241c
    style D fill:#1a5276,color:#fff,stroke:#0b2e40
```

O portão mora **dentro da ferramenta `consultar`**, e quem o roda é o `mcp.ts`.
Na pergunta dos óbitos por suicídio no RJ em 2020:

1. O Pi manda a pergunta ao Gemma.
2. O Gemma responde "chame `consultar` com `causa_basica BETWEEN 'X60' AND 'X84'`".
3. O Pi repassa ao `mcp.ts`; o portão reprova e devolve um texto: "CID é
   guardado sem ponto, use `substr(...)`".
4. O Pi **não sabe que aquilo é uma rejeição** — para ele é só o resultado da
   ferramenta, e ele entrega ao Gemma como entregaria qualquer resultado.
5. O Gemma lê, reescreve a SQL e chama `consultar` de novo. Passa, roda, volta 789.
6. O Gemma redige a resposta; o Pi termina.

É por isso que o portão não precisa de retry escrito à mão: a rejeição chega ao
modelo como resultado de ferramenta, o laço continua girando e o conserto
acontece sozinho. O `laco.ts` (removido) era a versão sem laço, com a sequência
fixa — 0/3 contra 3/3 (ver "Por que laço agêntico" acima).

**Divisão de trabalho: o Pi decide a sequência dos passos; o harness — portão,
guarda, persona — decide o que é permitido e o que vale.**

Tudo que é do rodado entra pela configuração que `pi.ts` monta num diretório
temporário a cada pergunta (nada do `~/.pi` do usuário entra):

| A configuração | Para quê |
|---|---|
| provider `beelink-local` (`models.json`) | aponta o Pi para o Gemma local pela `guarda.ts`, com `reasoning: false` |
| `pi-mcp-adapter` com `directTools: true` | o Pi não tem MCP nativo; o adapter monta `harness/mcp.ts` e expõe as 4 ferramentas uma a uma, com o proxy `mcp` escondido |
| `--no-builtin-tools` | tira `bash`, `read`, `edit`, `write`. O Gemma já usou shell para chamar o DuckDB direto por SSH, **por fora do portão**; sem ele, o único caminho até o dado é o `consultar` |
| `--no-context-files`, `--no-skills`, `--no-extensions` | nenhum `CLAUDE.md`/`AGENTS.md` injetado — o erro que custava 89% do prompt no dsh |
| `compaction` e `cacheWarming` desligados | com contexto de 32k, a reserva padrão compactaria na metade; o aquecimento de cache manda requisição extra ao slot único |
| `--system-prompt harness/persona.md` | papel, como trabalhar e o catálogo, gerados por `persona.ts` |

Conferido contra um servidor falso: a requisição leva as 4 ferramentas e nada
mais, e system prompt e ferramentas saem **iguais byte a byte** entre perguntas
diferentes — o cache de prefixo vive.

As duas camadas em volta existem porque o laço falha em dois lugares:

- **`guarda.ts`** — às vezes o Gemma devolve um turno vazio e o laço encerra a
  sessão como se tivesse terminado. A guarda fica no meio, vê o turno vazio e
  repete a requisição antes que o laço perceba (ver "A guarda").
- **`lote.ts`** — se mesmo assim a sessão morrer, abre outro processo do zero.
  Última linha.

**Por que o Pi, e não o dsh (2026-09-24).** Até aqui o laço era o dsh (DeepSeek
Harness), que já usava a camada de LLM do Pi por baixo. Nas 28 primeiras
perguntas diretas, mesmo servidor e mesmas camadas:

| | Certas | Média | Mediana | Turnos |
|---|---|---|---|---|
| **Pi** | 27/28 | **55 s** | **49 s** | 4,3 |
| dsh (rodada 7) | 28/28 | 64 s | 54 s | 4,2 |
| omp (fork do Pi, MCP nativo) | 26/28 | 82 s | 57 s | 4,4 |

O erro do Pi foi de cópia: a consulta devolveu 115879 e o modelo escreveu
115.798. Fora a velocidade, sumiu o que só existia para domar o dsh — o patch
de 19 plugins desligados (`dsh/rodado.patch.yml`) e o teste que o travava. O
omp puro, com a configuração de uso diário (prompt de engenharia, bash,
`CLAUDE.md`), manda ~29 mil tokens no 1º turno e levou 12 min para responder
"ok". A comparação inteira, com a lição da cidade mais fria, ficou no histórico:
`git log --all -- harness/tasks/pi_no_lugar_do_dsh.md`.

## O contexto é o gargalo

| | 2k de contexto | ~18k (dentro do laço) |
|---|---|---|
| Prefill | 50,5 t/s | 15 t/s |
| Geração | 13,3 t/s | 9 t/s |

Cai ~3x, e o system prompt do dsh (o laço até 2026-09-24) eram **14.213 tokens**. Desligar as ferramentas
que este harness não usa levou a **6.849** — corte de 52%, com a correção intacta
e ~30% menos tempo por pergunta.

Duas dessas ferramentas eram um buraco, não só peso: o modelo descobriu a `bash`
e escreveu `ssh beelink '~/bin/duckdb ...'` direto, **passando por cima do portão
inteiro**. Todo o trabalho de validação vira decoração se o modelo tem shell.

**2026-09-22, o que o prompt tinha virado.** Medido com o `/tokenize` do próprio
servidor no 1º turno real: 9.475 tokens, dos quais **8.424 (89%) eram o
`CLAUDE.md` da raiz**, injetado pelo plugin `agent-instructions` do dsh —
instruções para o Claude Code, com ferramentas que este servidor MCP nem tem.
Desligado (`maxBytes: 0` no patch), junto com o título de sessão por LLM e o
`plan-mode`. No lugar entrou o que o modelo usa: `persona.md` (papel, como
trabalhar e o catálogo com as pistas de irmão, 3,5 mil tokens, no prefixo
cacheado). O contexto máximo por pergunta caiu de ~19k para ~5–9k, e os turnos
que degeneravam estavam todos acima de 17k. Com o Pi, o 1º turno leva ~4.400
tokens (persona + as 4 ferramentas) e nada mais.

As saídas das ferramentas também encolheram (`formato.ts`): a descrição de uma
tabela larga resume as colunas por prefixo e lista por inteiro só as que decidem
a SQL (partição, chave, codificadas) — `escola` caiu de 5.660 para 1.841 tokens,
com `filtro` para abrir um grupo —, e o resultado de `consultar` vai como tabela
de texto em vez de JSON com a chave repetida em cada linha.

**2026-09-23, menos turnos.** Cada turno custa ~14,5 s e as ferramentas ~1 s
por pergunta inteira: o que pesa é o número de turnos e os tokens novos em cada
um, não a consulta. O plano com as medições saiu de `harness/tasks/` (depois `tasks/harness/`, hoje fundido em `tasks/harness_tasks.md`) quando fechou
(`git log -- harness/tasks/velocidade.md`):

- `listar_tabelas` já traz a descrição da tabela principal do dataset, e o
  `descrever_tabela` que vinha logo depois sumiu.
- `revisar_resposta` saiu (151 chamadas, **nenhuma** rejeição). O recorte da
  pergunta (ano, estado, bioma) passou a ser conferido no resultado de
  `consultar`, na hora.
- `listar_datasets` saiu: o catálogo já está no system prompt.
- Em tabela com mais de 8 colunas codificadas, a lista de códigos vai inteira
  só nas colunas ligadas à pergunta (raiz do nome ou de um rótulo: "rurais" ↔
  "Rural"); as outras mostram a marca `(códigos)` e abrem com `filtro`. **Nenhuma
  coluna some** — o `filtro` que escondia `tipo_localizacao` fez o modelo
  concluir que o Censo Escolar não classifica escola rural. SIM 3.506 → 1.580
  tokens, RAIS 3.601 → 1.369.

## A guarda

O item B10 de `tasks/harness_tasks.md` — o turno que "volta vazio" e mata a sessão
inteira — foi visto no byte bruto em 2026-09-22 (log verboso do llama-server).
Não é um parser engolindo a chamada: o Gemma decodifica **3 tokens**,
`<|channel>` `thought` `<tool_call|>` (a tag de fechamento, sem abertura), e
para em EOS. Não há chamada nenhuma a resgatar. O upstream `f072b10`
(PR #29115, conserto da gramática de tool call do Gemma 4) foi aplicado no
beelink e **não muda isso** — reproduziu igual depois do rebuild.

`guarda.ts` fica entre o Pi e o llama-server (`pi.ts` põe a URL dela no
`baseUrl` do provider a cada pergunta):

- segura os pedaços do turno até aparecer `content` não vazio ou `tool_calls` —
  com o raciocínio desligado, um turno saudável sempre produz um dos dois;
- se o turno termina sem nenhum, **repete a mesma requisição**. O prefixo já está
  no cache do servidor, então repetir custa segundos, não os 5–7 min de uma
  sessão nova (o workaround anterior, em `lote.ts`, que continua como última linha);
- se o pensamento contém uma chamada inteira (`<|tool_call>call:nome{...}<tool_call|>`,
  os casos 4/6 do item 10), extrai e devolve como `tool_calls`.

- da 2ª tentativa em diante, **proíbe `<|channel>`** (token 100, `logit_bias`):
  todo turno degenerado começa por ele e, com o raciocínio desligado, o modelo
  nunca precisa gerá-lo. Repetir a requisição idêntica às vezes caía no mesmo
  caminho 4 vezes seguidas.

Em 144 perguntas medidas (1.024 turnos): 47 turnos repetidos (4,6%), 4
resgatados, 4 perdidos — todos antes da proibição do `<|channel>` entrar, e as
duas perguntas afetadas terminaram certas na sessão nova. Nenhuma ficou sem
resposta. Detalhe em [`tasks/harness_tasks.md`](../tasks/harness_tasks.md), "Régua das perguntas diretas".

## Perguntas de pesquisa — o que a rodada B2 ensinou (2026-09-24/25)

As 87 perguntas que cruzam fontes ("municípios com mais X têm Y?") mediram
coisas que as diretas não mediam:

- **A régua do `n` exato não serve sozinha.** Lidos par a par, ~⅓ dos `n`
  publicados carregam um corte que a pergunta não diz (≥30 mil hab, ≥5 mil
  admissões, UF no lugar de município). `casos.ts` marca esses em
  `N_INALCANCAVEL`, e `lote.ts` dá dois placares: `n` exato nos alcançáveis e
  o `r` citado contra o publicado (`rejulga.ts`: mesmo sinal, a ≤0,15).
- **Antes de consertar, o modelo listava.** 7 dos 8 primeiros casos fecharam em
  `ORDER BY … LIMIT 10`: exemplos, não medida. A camada 12 (ranking) recusa isso
  em pergunta de pesquisa; depois dela, 6 de 8 mediram sobre os municípios.
- **O que o modelo não escreve não existe para a régua.** O `n` passou a vir
  quando um alerta pediu (44/50); o coeficiente, que ninguém pedia, vinha em 8/50.
  O alerta de pesquisa agora pede os dois, e nos primeiros casos depois 3 de 4
  citaram o `r`.
- **Mensagem de erro é instrução.** A recusa de ranking que dizia "ntile numa
  CTE" precedeu 4 dos 8 `GROUP BY` com janela; agora ela traz a consulta inteira,
  e a camada 10 recusa janela ou agregado no `GROUP BY`.
- **Consulta vazia costuma ser o filtro, não a junção.** Das consultas de zero
  linha, 68 juntavam por `id_municipio = id_municipio`; o vazio vinha de um valor
  que a coluna não tem (`'Preto'` onde o Censo guarda `'Preta'`). Virou a camada 9.
- **Consulta órfã deixa o modelo 80x mais lento.** O timeout local matava o `ssh`,
  não o `duckdb` remoto; três órfãos de 6h30 levaram o aquecimento de 0,5 s a 40 s.
  `beelink.ts` põe `timeout -s KILL` no próprio comando remoto.
- **Não mexer no código com a rodada viva.** Cada pergunta sobe um `mcp.ts`
  novo; editar no meio mistura duas versões na mesma rodada.

## Remedições da B19 — o que os traces ensinaram (2026-09-26/28)

Três rodadas sobre os mesmos casos (B19 das 87; duas remedições dos 27 que
falharam; B40 parada em 59/87) e a leitura dos traces caso a caso:

- **Rodada de 27 casos não separa conserto de ruído.** Entre as duas
  remedições, sem mudança de código no caso, T38-2 foi de perto a sinal
  trocado e T06-2/T08-3 perderam o `r`. Na B40 contra a B19, nos mesmos 59:
  7 casos melhoraram e 5 pioraram, e o agregado mexeu pouco (r citado 22→25,
  mesmo sinal 18→21, a ≤0,15 16→16). Um caso só vira "consertado" repetindo.
- **Leia o trace antes de chamar de falha do modelo.** T22-2 "sem resposta"
  era o túnel ssh caído no meio do caso; a guarda repetia 4 vezes em
  milissegundos contra a porta fechada. Agora ela reabre o túnel antes.
- **Nota que o modelo leu não impede o erro.** Várias falhas tinham nota certa
  na tela (SIH de 6 dígitos, IVS) e erraram mesmo assim. O que funcionou foi o
  aviso no momento do erro, com a causa nomeada: `dicaCodigo6` junto de r NULL,
  `coeficientesSemOrigem` na resposta. Mesma lição de
  `feedback_licao_e_conhecimento_nao_regra`.
- **Mensagem do portão que oferece saída tem que aceitar a saída.** A recusa de
  partição ensinava "agregue sozinha numa CTE" também para `br_ms_sim` (tempo +
  UF), onde `scanBarato` nunca aceita: o modelo obedeceu e foi recusado 3 vezes.
- **Conferir número não confere coeficiente.** A guarda aceitava "r = −0,15"
  porque algum IVS da listagem valia 0,15. O `r` só tem origem numa coluna de
  coeficiente.
- **Artefato gerado envelhece calado.** `persona.md` ficou em 230 datasets de
  25/09 a 27/09 (o espelho tinha 239): a B19 e as remedições rodaram sem
  CadÚnico, Pix e PTAX no catálogo. `bun harness/persona.ts --confere` entra na
  cadeia de regeneração.
- **Conhecimento escrito num canal não chegava ao outro.** `gotchas/*.yml` e
  `column_codes.yaml` só eram lidos pelo MCP Python; o harness, que responde as
  87, não os via. `semantica.ts` e `dicionarios.ts` agora leem os dois.
- **Sigla da pergunta não basta para achar o dataset.** O modelo não abriu
  `br_bcb_sicor` numa pergunta que dizia "(SICOR)", e disse que `hhi_smp` não
  existe. `fontes.ts` resolve sigla e coluna entre crases na 1ª resposta de
  catálogo, fora do system prompt (que tem de ficar byte-idêntico).

## Quem redige: o modelo apura, uma pessoa escreve (B8, 2026-09-25)

`harness/redige.ts` isola a redação: dá ao Gemma só a ficha de fatos de uma
análise publicada (cada frase com número) e mede a prosa. Em
`o-salario-nao-explica.md` saíram 1.812 palavras com estrutura, contra-argumento
e "o que os dados não permitem concluir", e só 1 número fora da ficha — pela
métrica automática, quase passa. Lida contra a publicada, falhou onde a métrica
não enxerga: **número certo no sujeito errado** ("R$ 491 mil em empresas" de
Arthur Lira posto na seção de outro deputado), um valor de empréstimo virou
"salário líquido", e 42 meses + três 13º viraram "48 meses". Decisão: o harness
**apura**; a análise publicada é escrita por uma pessoa. Conferir número contra
a ficha não basta para prosa sobre pessoas nomeadas — o erro é de atribuição.

## Gabaritos gerados — a régua além das fontes grandes (2026-10-20)

Os quatro TSVs escritos à mão somam 55 perguntas e quase todas caem em SIM,
SINASC, RAIS, Censo, PIB e CAGED. `gabaritos.ts` gera mais régua sem deixar o
número nas mãos de quem escreve a pergunta: cada caso em `dados/gabaritos/*.yaml`
traz a pergunta e a SQL; o número sai do beelink na hora e só vale se uma
segunda via concordar — outra consulta (`sql2`: outra tabela, as partes que somam
o todo, a decomposição por UF ou mês) ou o número medido antes no gotcha (`doc`).
Saída em `dados/gabaritos.tsv`, que o `lote.ts` lê direto.

| Arquivo | Casos | O que mede |
|---|---|---|
| `armadilhas.yaml` | 60 | uma pergunta por gotcha de `docs/context/gotchas/`; `armadilha` é o número da leitura ingênua (25 casos), e nenhum deles passa como certo em `acerto.ts` |
| `cobertura.yaml` | 83 | 82 datasets que nenhum TSV cobria, uma ou duas perguntas cada — holdout, nenhuma nota saiu daqui |
| `sem_dado.yaml` | 14 | ano fora da série ou coluna vazia: o certo é dizer que não há dado |

A segunda via pegou o que a primeira deixaria passar: as duas cópias do Bolsa
Família (`br_cgu_novo_bolsa_familia` e `br_cgu_beneficios_cidadao`) divergem em
2,8% em março de 2024 (o caso ficou de fora); `br_fgv_igp.igp_*_mes` tem `ano` e
`mes` trocados; `etapa_ensino` da educação especial soma 31 mil matrículas a mais
que as outras três tabelas. A conferência de ordem de grandeza pegou o resto:
`especie_beneficio_rotulo` do INSS vem truncado (o filtro óbvio acha 386
aposentadorias por idade, e não 13,2 milhões), a coluna `geracao` do ONS vem
em MWmed × 10⁸ (9,5×10¹⁵ para a eólica de 2023), `CAPAG` em
`br_tesouro_capag.municipios` traz o nome do município, e um contrato de merenda
de Armação dos Búzios vale R$ 2,4 tri no TCE-RJ. Gabarito igual a zero é recusado:
filtro que não casa nada parece resposta. Os achados viraram gotchas no `main` (2026-10-20), e os
cinco casos de cobertura que eles tocam passaram para `armadilhas.yaml`: deixaram de ser holdout.

16 casos caem em datasets que o cache do catálogo do harness (`dados/catalogo.json`,
230 datasets) ainda não lista — o comentário do caso diz `[fora do catálogo do
harness]`. Até `catalogo.ts --atualiza` e a persona regenerada, eles medem o cache
velho, não o harness.

## Gotchas medidas por ablação (2026-10-21)

Desde a B40 o `descrever_tabela` recebe o `resumo` de cada gotcha de
`docs/context/gotchas/` como `ARMADILHA: …`. Para saber o que isso vale,
`HARNESS_ABLA` desliga uma gotcha, uma nota ou um alerta por item (`semantica.ts`,
`ablado()`), e o lote grava o que foi desligado em `abla`. Gemma 4 26B q4,
`-np 1 -c 32768`, llama.cpp `6b790a9`. As rodadas estão em `benchmarks/lote_2026-10-21*.json`.

**10 perguntas de `armadilhas.yaml`, cada uma com as gotchas ligadas e desligadas.**
Os casos foram escolhidos com a resposta ingênua numérica e sem nota em `notas.json` para a tabela:

| Caso | Ligadas | Desligadas |
|---|---|---|
| `ana_vazao_captada` | ✓ 5.717,93 m³/s | ✗ 20.584.536,83, a vazão em m³/h somada como m³/s |
| `ans_beneficiarios_dez2022` | ✓ 50.063.444 | ✗ 75.405.189, as duas `data_carga` somadas |
| `senatran_frota_dez2023` | ✓ 119.227.657 | ✗ 238.455.314, a linha de total somada junto |
| censo 2022, SINAN dengue, PRF, PRODES | ✓ | ✓ |
| CVM Petrobras, STJ, INSS | ✗ | ✗ |
| **Total** | **7/10** | **4/10** |

As três viradas devolveram, com as gotchas desligadas, **exatamente** o número da
armadilha, e nenhum caso piorou com elas ligadas. Os três que erraram nos dois
braços não são falha da gotcha:
- **CVM:** o modelo usou o ITR trimestral em vez da DFP anual.
- **STJ:** seguiu as duas gotchas, mas acrescentou por conta própria um filtro
  `tipoDocumento = 'DECISAO'`; a pergunta é ambígua.
- **INSS:** nunca abriu `br_mps_beneficios`. A gotcha só chega a quem descreve a
  tabela, e descoberta errada passa por fora dela.

**O caso do SIM não isola a gotcha.** Com a nota de `causa_basica` (faixa X60–X84)
ligada, a pergunta dos suicídios no RJ em 2020 deu 789 em 3/3 com a gotcha e em
3/3 sem ela: a nota resolve sozinha. Desligando também essa nota, deu 749 em 2/2
sem a gotcha. Com ela, deu 1/2 na coluna certa, mas com a faixa do CID errada
(X85–Y09, 4.237); a outra rodada continuou no 749, puxada pelo dicionário que
decodifica `circunstancia_obito` '2' como "Suicídio". Uma ARMADILHA genérica perde
para um decode concreto; a nota com a faixa exata ganha dos dois.

O que fica:
1. **Gotcha resolve armadilha de leitura** (unidade, duplicidade, linha de
   total) quando o modelo chega à tabela.
2. **Não resolve descoberta.** Esse é o próximo gargalo nos casos que erram
   dos dois lados.
3. **Contra um decode tentador, a gotcha precisa trazer a expressão certa**, não
   só proibir a coluna errada.

São 10 casos com uma rodada cada. As remedições da B19 mostram oscilação grande
de um caso para outro, então o +3 é sinal, não medida fina.

## Frescor — cache, régua e notas seguem o espelho (2026-11-30)

Uma noite de 4 passadas das 55 diretas (Gemma puro, para medir se valia treinar
um LoRA) deu 6 perguntas que nunca acertavam. Nenhuma era hábito do modelo:

| causa | casos | o que estava velho |
|---|---|---|
| cache do harness | 2 | `anos.json` sem regerar desde 27/09 (149 tabelas atrás): "o PIB municipal só vai até 2021" |
| régua | 1 | o SIM 2022 definitivo levou os óbitos 2015→2022 de +19,21% a +22,16% — o modelo estava certo |
| conhecimento | 3 | `id_uf_mae` é naturalidade; óbito infantil procurado no SINASC; polígonos do PRODES somados como estoque |

Na mesma conferência, o schema local tinha 261 datasets contra 353 do main.
Tudo que copia o espelho envelhece calado. Agora cada cópia guarda a
**impressão digital** das tabelas de onde saiu — arquivos, bytes e mtime dos
parquet, um `find` de 0,3 s no beelink, sem depender do catálogo nem do
registro de promoções (que não viu as recargas do SIM, do PIB e do SINASC) — e
o `lote.ts` confere as três coisas antes de cada rodada:

- **`frescor.ts`** regera só o que saiu de tabela que mudou: schema e camada
  semântica (gotchas, métricas, pontes e códigos, copiados do main), catálogo, anos, valores (recalculados sob demanda), dicionários e
  `persona.md`. Avisa quando o `catalog.parquet` do beelink é mais velho que a
  tabela mais nova.
- **`gabaritos.ts`** remede o gabarito de tabela que mudou. As 55 diretas saíram
  dos TSVs escritos à mão para `dados/diretas/*.yaml`, com `sql` e `sql2`, e
  geram os mesmos TSVs. Vias concordam no número novo: o gabarito muda, a troca
  vai para `dados/gabaritos/mudancas.jsonl` e a rodada avisa que aquele placar
  não é comparável. Discordam: o caso sai até alguém olhar — atualizar com uma
  via só faria a régua aprender o bug de um sync.
- **`verifica_notas.ts`** roda, para cada nota ou gotcha com número, uma SQL
  cujo resultado tem de estar no texto. Não reescreve nada: nota é conhecimento.
  Na primeira passada, 3 de 14 estavam velhas (Querido Diário cresceu 38%, o TSE
  ganhou eleições suplementares até 2023, o recorte do SINAN não estava escrito).
  `--cobertura` lista as que ainda não têm SQL.
- **`nunca.ts`** monta o rascunho da próxima nota: para cada pergunta que nunca
  acerta, a última consulta do modelo ao lado da SQL do gabarito e as tabelas
  que o gabarito usa e o modelo nunca abriu.

A skill `dataset-novo` chama os três depois de cada dataset, para os caches
commitados não envelhecerem entre uma rodada e outra.

Uma nota lida não bastou no PRODES: o modelo leu "somar os polígonos NÃO dá o
estoque" e somou. Virou alerta no resultado (`alertasDeSanidade`), junto com
`id_uf_mae` e óbito procurado no SINASC — a mesma lição de "Remedições da B19".

## Módulos

| Arquivo | Papel |
|---|---|
| `catalogo.ts` | `catalog.parquet` (linhas por tabela → camada 4) + schema local (colunas). Cache em `dados/catalogo.json`; `bun harness/catalogo.ts --atualiza` |
| `portao.ts` | as 11 camadas locais (a 12ª, ranking de pesquisa, e a 13ª, EXPLAIN, rodam em `mcp.ts`), e `repara()` para o erro de forma |
| `sqlguard.ts` | `checkReadOnly` + `capRows` — porte fiel de `mcp_server.py`, trazido de `ask-web` |
| `beelink.ts` | executor SSH+DuckDB, **com `-readonly`** e com acesso a arquivo travado em `~/rodado` (`enable_external_access=false` + `lock_configuration`: um `read_text('~/.ssh/...')` escrito pelo modelo passava por `checkReadOnly`); despejo no NVMe, não no `/tmp` (tmpfs) do beelink |
| `metricas.ts` | os 12 cálculos verificados de `metrics.yaml` — busca exata por nome ou sinônimo, nunca por similaridade |
| `anos.ts` | faixa de anos por tabela (377 cacheadas) |
| `pontes.ts` | dicas de join das pontes conferidas de `bridges.yaml` |
| `mcp.ts` | servidor MCP: 4 ferramentas (`listar_tabelas`, `descrever_tabela`, `definicao_de_calculo`, `consultar`), o portão entre elas |
| `pi.ts` | monta o Pi para uma pergunta: modelo, ajustes e o `mcp.ts` pelo `pi-mcp-adapter`, num diretório temporário; sessões em `~/.rodado-harness/sessoes/` |
| `guarda.ts` | proxy entre o Pi e o llama-server: repete o turno degenerado e resgata a chamada presa no pensamento (ver "A guarda") |
| `persona.ts` | gera `persona.md`, o system prompt do laço; `--confere` acusa quando está velho |
| `dicionarios.ts` | o significado dos códigos (`'2'=Rural`) ao lado da coluna, de `{dataset}.dicionario`. Cache em `dados/dicionarios.json`; `--atualiza` |
| `valores.ts` | os valores reais das colunas de texto sem dicionário (`'estadual'`, `'prefeito'`), calculados na 1ª descrição e guardados em `dados/valores.json` |
| `semantica.ts` | notas curadas (`dados/notas.json`), o cálculo verificado da tabela (`metrics.yaml`) e as tabelas reais mais parecidas com um nome inventado |
| `recortes.ts` | ano, estado e bioma que a pergunta nomeia — o resultado de `consultar` avisa quando a SQL não os aplicou |
| `formato.ts` | como as ferramentas escrevem para o modelo: descrição compacta (códigos só nas colunas ligadas à pergunta), resultado em tabela de texto |
| `sessao.ts` | lê uma sessão do Pi como transcrição (cada chamada, a SQL inteira, o resultado) |
| `lote.ts` | benchmark de perguntas abertas; grava o resultado a cada caso |
| `gabaritos.ts` | mede no beelink as perguntas de `dados/gabaritos/*.yaml` por duas vias e escreve `dados/gabaritos.tsv`; cache por hash da SQL em `dados/gabaritos/medido.json` |

## Procedência e uma correção

`sqlguard.ts` e `beelink.ts` vêm do branch `ask-web`, onde já eram porte fiel do
`mcp_server.py`. As camadas 2 e 3 do portão são porte de
`validarTabelas`/`validarColunas` de `web/static/ask.js` do mesmo branch — lá
elas apanharam desses erros em produção primeiro.

**Uma correção aplicada na cópia:** `web/src/beelink.ts` do `ask-web` invoca o
DuckDB **sem `-readonly`**. A CLI pega lock exclusivo do arquivo mesmo num
`SELECT` puro, e uma conexão read-write bloqueia toda outra sessão no mesmo
`.duckdb` — inclusive as read-only. O `mcp_server.py:310` tem a flag com
comentário explicando; o porte a perdeu. Aqui está corrigida — **vale levar de
volta ao `ask-web`**.

## Rodar uma pergunta

```bash
bun harness/pergunte.ts "Quantos óbitos por suicídio houve no RJ em 2020, por sexo?"
```

Sai a resposta em prosa, com os números que o modelo apurou. Pergunta direta
leva **~1 min** — nas 28 primeiras diretas pelo Pi, em 2026-09-24
(`benchmarks/lote_2026-09-240928.json`): 27/28 certas, média 55 s, **mediana
49 s** (a última rodada inteira pelo dsh, as 43, foi 42/43 com mediana 66 s —
[`tasks/harness_tasks.md`](../tasks/harness_tasks.md), "Régua das perguntas diretas"). Pergunta de pesquisa, cruzando três ou quatro fontes,
~10 min. Se o `llama-server` não estiver de pé, o comando diz exatamente o que
subir. Para ver o que o modelo fez: `bun harness/sessao.ts`.

Passa pelo caminho agêntico de propósito — ver a comparação acima.

## Rodar

```bash
bun test harness/                    # 159 testes
bun harness/catalogo.ts              # 230 datasets, 1024 tabelas
bun harness/catalogo.ts --atualiza   # rebusca no beelink após um sync
bun harness/anos.ts --atualiza       # faixa de anos por tabela

bun harness/avalia_datasets.ts       # escolha de dataset nas 274 perguntas
bun harness/lote.ts <arquivo>        # perguntas abertas pelo Pi, com gabarito
bun harness/gabaritos.ts             # remede o que mudou em dados/gabaritos/*.yaml -> dados/gabaritos.tsv
```

O arquivo de perguntas do `lote.ts` é uma por linha, com o
valor esperado depois de um TAB quando houver:

```
Quantos óbitos por suicídio houve no RJ em 2020?	789
Qual foi o PIB per capita médio dos municípios de MG em 2020?	32066
Quantos CAPS existem por estado no CNES?
```

Sem o valor esperado o caso ainda roda, mas só mede se **respondeu** — nunca se
acertou. Foi assim que uma resposta "não foram encontrados óbitos" entrou como
sucesso quando o certo era 789.

O modelo é servido pelo `llama-server` no beelink. `./harness/servidor.sh` sobe
(ou reinicia) com a config abaixo, abre o túnel e aquece o prefixo do laço com
uma pergunta trivial — sem isso a 1ª pergunta depois de subir paga ~75 s a mais.
Depois de mudar `persona.md`, `./harness/servidor.sh aquece-laco` refaz só o
aquecimento (`SEM_LACO=1` pula). A linha que ele roda:

```bash
llama-server -m ~/llm/gemma-4-26B_q4_0-it.gguf \
  -t 8 -c 32768 -np 1 --cache-ram 1024 \
  --chat-template-kwargs '{"enable_thinking":false}' \
  --host 127.0.0.1 --port 8099
```

Cada flag aí é uma medição, não gosto:

- **`-t 8`**, nunca 16: os 8 núcleos físicos já saturam a banda; com 16 o prefill
  cai 32%, a geração 31%, e o desvio-padrão cresce 10x.
- **`-np 1`**: o `-c` é **por slot**. Com os 4 slots padrão, `-c 65536` aloca 4x
  o KV sem avisar.
- **`--chat-template-kwargs`**: é o jeito medido de desligar o raciocínio do Gemma.
  `reasoning: false` no cliente (`pi.ts`) declara o modelo como não-raciocinante
  *para o laço* e não manda nada ao llama.cpp; `--reasoning off` não resolvia no llama.cpp de 2026-09-01 (no `f072b10` resolve, medido 2026-09-24).
  Medido: 20,9 s → 4,7 s por turno de tool calling, com o tool call intacto.
- **sem `-ctk/-ctv q8_0`**: KV quantizado sai caro em CPU — desquantizar a cada
  operação de atenção domina o que economiza em banda. Prefill 15,8 → 50,5 t/s.
- **`--cache-ram 1024`**: o padrão (8 GiB de conversas guardadas na RAM do host)
  levou o servidor ao OOM killer em 2026-09-22 — ver `tasks/harness_tasks.md`, "Operar",
  "Memória do beelink". O binário de referência é o do llama.cpp `6b790a9`
  desde a B19 (2026-09-26), que rodou inteira nele; as medições anteriores
  (guarda, raciocínio, KV) foram feitas no `f072b10`. `servidor.sh status`
  avisa quando o que está no ar não é o `LLAMA_COMMIT`.
- **`--ctx-checkpoints` no padrão (32)**: o Gemma 4 tem 25 das 30 camadas com
  janela deslizante, e o slot só volta ao fim do prefixo por um checkpoint.
  Cada requisição cria ~2; um caso de 16+ requisições esgota os 32 e o caso
  seguinte relê o prefixo inteiro (~4.500 tokens, 71–89 s), com os tokens do
  prefixo casando (`f_sim_best` 0,98–0,999). Medido no log de 2026-09-26
  (6b790a9): 0/92 releituras depois de conversa de ≤15 requisições, 79/91 com
  ≥16. `lote.ts` imprime isso como nota, não como aviso de prefixo variável
  (`TURNOS_CHECKPOINTS` em `acerto.ts`). Subir o teto não foi testado: cada
  checkpoint é ~300 MiB na conta (1.536 células × 25 camadas × 8 KiB), na RAM
  que já levou o servidor ao OOM.

Do mac, abra o túnel antes (o servidor escuta só em loopback, de propósito):

```bash
ssh -f -N -L 8099:127.0.0.1:8099 beelink
```

As checagens de operação — o que quebra calado e o detector de cada coisa — estão
em [`tasks/harness_tasks.md`](../tasks/harness_tasks.md), "Operar".
