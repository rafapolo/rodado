# ERD — como o espelho se conecta

🇬🇧 [English version](ERD_EN.md)

Mapa de entidades e relações das 2406 tabelas (356 datasets) do espelho. Gerado por `scripts/gera_erd.py` a partir de `schemas.json` em 2026-12-01 — não edite à mão, regenere.

As expressões de join, o formato de cada chave e as pegadinhas estão em [`docs/context/join_keys.md`](docs/context/join_keys.md). Este arquivo é o mapa; aquele é o manual.

## Como ler

Um único `erDiagram` com 2406 tabelas seria ilegível, então o modelo sobe um nível:

- **entidade = dataset**; **atributo = uma das tabelas** dele;
- o *tipo* do atributo lista as chaves que aquela tabela carrega (`mun`, `uf`, `cnpj`, `cnes`, `escola`, `setor`, `cep`, `cpf`, `cnae`, `cbo`, `cid`, `ncm`, `pais`, `partido`, `orgao`, `ug`, `funcprog`, `ano`, `mes`), ou `sem_chave` quando não há nenhuma;
- o comentário é a contagem de linhas do `_rodado_metadata`;
- **aresta = chave de join** que chega a um hub de referência:

| aresta | significado |
|---|---|
| `HUB \|\|--o{ dataset` | (sólida) a chave está lá com o nome canônico — join direto |
| `HUB \|\|..o{ dataset` | (tracejada) a chave está lá com outro nome ou formato — normalize antes, receita em [`docs/context/join_keys.md`](docs/context/join_keys.md) |

Dataset sem nenhuma aresta aparece como caixa solta no diagrama do seu domínio: está no espelho, mas nada documentado o liga a mais nada.

## Os hubs

| hub | tabela de referência | chave | observação |
|---|---|---|---|
| `MUNICIPIO` | `br_bd_diretorios_brasil.municipio` | `id_municipio` (7) | 5.571 municípios; carrega também `id_municipio_6/_tse/_rf/_bcb` |
| `UF` | `br_bd_diretorios_brasil.uf` | `sigla_uf` / `id_uf` | 27 unidades da federação |
| `SETOR_CENSITARIO` | `br_bd_diretorios_brasil.setor_censitario_2022` | `id_setor_censitario` (15) | as malhas de 2010 e 2022 não são compatíveis |
| `CEP` | `br_bd_diretorios_brasil.cep` | `cep` (8) | 905 mil CEPs — a única tabela de diretório sem duplicação |
| `EMPRESA_CNPJ` | `br_me_cnpj.estabelecimentos` / `.empresas` | `cnpj` (14) / `cnpj_basico` (8) | 43 snapshots mensais — fixe `ano`/`mes` |
| `PESSOA_CPF` | — | `cpf` (11) | sem diretório; quase sempre mascarado |
| `ESCOLA` | `br_bd_diretorios_brasil.escola` | `id_escola` | 218 mil escolas |
| `IES` | `br_bd_diretorios_brasil.instituicao_ensino_superior` | `id_ies` |  |
| `CNES` | `br_ms_cnes.estabelecimento` | `id_estabelecimento_cnes` | snapshots mensais; chaveado por `id_municipio_6` |
| `CNAE` | `br_bd_diretorios_brasil.cnae_2` | `subclasse` (7) |  |
| `CBO` | `br_bd_diretorios_brasil.cbo_2002` | `cbo_2002` |  |
| `CID10` | `br_bd_diretorios_brasil.cid_10` | `categoria` / `subcategoria` |  |
| `NCM_SH` | `br_bd_diretorios_mundo.nomenclatura_comum_mercosul` | `id_ncm`, `id_sh4` |  |
| `PAIS` | `br_bd_diretorios_mundo.pais` | `sigla_pais_iso3`, `id_pais` |  |
| `ORGAO` | `br_cgu_licitacao_contrato.licitacao` | `id_orgao` | órgão do SIAFI; `id_orgao_superior` é o nível acima. O `id_orgao` da Câmara é outra numeração (comissões) e não entra aqui |
| `UNIDADE_GESTORA` | `br_cgu_licitacao_contrato.licitacao` | `id_unidade_gestora` | UG — o nível a que o gasto é efetivamente atribuído |
| `FUNCAO_PROGRAMA` | `br_cgu_orcamento_publico.orcamento` | `id_funcao`, `id_subfuncao`, `id_acao`, `id_programa` | classificação funcional-programática do orçamento federal |
| `PARTIDO` | `br_tse_eleicoes.partidos` | `sigla_partido` | siglas mudam entre eleições |

```mermaid
erDiagram
    UF ||--o{ MUNICIPIO : "id_municipio comeca com id_uf"
    MUNICIPIO ||--o{ SETOR_CENSITARIO : "7 primeiros digitos"
    MUNICIPIO ||--o{ CEP : "id_municipio"
    MUNICIPIO ||--o{ ESCOLA : "id_municipio"
    MUNICIPIO ||--o{ IES : "id_municipio"
    MUNICIPIO ||--o{ CNES : "id_municipio_6"
    MUNICIPIO ||--o{ EMPRESA_CNPJ : "id_municipio_rf"
    CEP ||--o{ EMPRESA_CNPJ : "cep"
    EMPRESA_CNPJ ||--o{ PESSOA_CPF : "socios"
    EMPRESA_CNPJ }o--|| CNAE : "cnae_fiscal_principal"
    PESSOA_CPF }o--o{ CBO : "vinculo RAIS/CAGED"
    PESSOA_CPF }o--o{ CID10 : "diagnostico SIH/SIM/SINAN"
    CNES ||--o{ CID10 : "diagnostico"
    PAIS ||--o{ NCM_SH : "comercio exterior"
    PARTIDO }o--o{ MUNICIPIO : "eleicoes, via id_municipio_tse"
    ORGAO ||--o{ UNIDADE_GESTORA : "id_orgao"
    UNIDADE_GESTORA }o--o{ FUNCAO_PROGRAMA : "classificacao do gasto"
```

`ano`/`mes`/`data` são a dimensão temporal de quase toda tabela — ficam como atributo, nunca como aresta, senão o diagrama vira um novelo.

---

## Cobertura

| domínio | datasets | tabelas | conectados |
|---|---|---|---|
| Diretórios e tabelas de referência | 11 | 90 | 10 |
| Saúde | 75 | 139 | 74 |
| Educação e ciência | 20 | 144 | 17 |
| Trabalho, empresas e economia | 57 | 594 | 48 |
| Governo, orçamento e compras | 41 | 187 | 36 |
| Política e eleições | 9 | 132 | 9 |
| Justiça, segurança e sanções | 24 | 66 | 15 |
| Território, ambiente e infraestrutura | 33 | 133 | 28 |
| Demografia e indicadores sociais | 32 | 286 | 30 |
| Internacional, cultura e esporte | 10 | 26 | 3 |
| Outros | 44 | 609 | 39 |
| **total** | **356** | **2406** | **309** |

47 datasets não têm chave documentada alguma; 665 tabelas individuais não carregam chave nenhuma (ambas as listas no fim).

---

## Diretórios e tabelas de referência

11 datasets · 90 tabelas

**1/2**

```mermaid
erDiagram
    CBO ||--o{ br_bd_diretorios_brasil : "cbo_2002 +1"
    CEP ||--o{ br_bd_diretorios_brasil : "cep"
    CID10 ||..o{ br_bd_diretorios_brasil : "categoria +1"
    CNAE ||--o{ br_bd_diretorios_brasil : "cnae_1 +2"
    EMPRESA_CNPJ ||--o{ br_bd_diretorios_brasil : "cnpj +3"
    ESCOLA ||--o{ br_bd_diretorios_brasil : "id_escola"
    IES ||--o{ br_bd_diretorios_brasil : "id_ies"
    MUNICIPIO ||--o{ br_bd_diretorios_brasil : "id_municipio +4"
    SETOR_CENSITARIO ||--o{ br_bd_diretorios_brasil : "id_setor_censitario"
    UF ||--o{ br_bd_diretorios_brasil : "sigla_uf +1"
    NCM_SH ||--o{ br_bd_diretorios_mundo : "id_ncm +3"
    UF ||..o{ br_bd_diretorios_mundo : "sigla"
    MUNICIPIO ||..o{ br_bd_diretorios_us : "city"
    br_bd_diretorios_brasil {
        sem_chave area_conhecimento "875 linhas"
        cbo cbo_1994 "2.4k linhas"
        cbo cbo_2002 "2.8k linhas"
        mun_uf_cep cep "905.2k linhas"
        cid cid_10 "14.9k linhas"
        cid cid_9 "886 linhas"
        cnae cnae_1 "581 linhas"
        cnae cnae_2 "1.4k linhas"
        sem_chave curso_superior "255 linhas"
        mun_uf distrito_1991 "8.9k linhas"
        mun_uf distrito_2000 "9.8k linhas"
        mun_uf distrito_2010 "10.3k linhas"
        mun_uf_cep_cnpj_cnae empresa "vazia"
        mun_uf_escola escola "299.5k linhas"
        sem_chave etnia_indigena "264 linhas"
        mun_uf_ies instituicao_ensino_superior "6.6k linhas"
        mun_uf municipio "5.6k linhas"
        sem_chave natureza_juridica "103 linhas"
        uf regiao "5 linhas"
        mun_uf_setor setor_censitario_2010 "310.1k linhas"
        mun_uf_setor setor_censitario_2022 "452.3k linhas"
        sem_chave subatividade_ibge "286 linhas"
        uf uf "27 linhas"
    }
    br_bd_diretorios_data_tempo {
        ano ano "10k linhas"
        sem_chave bimestre "6 linhas"
        ano_mes data "1.8M linhas"
        sem_chave dia "31 linhas"
        sem_chave hora "24 linhas"
        mes mes "12 linhas"
        sem_chave minuto "60 linhas"
        sem_chave segundo "60 linhas"
        sem_chave semestre "2 linhas"
        sem_chave tempo "86.4k linhas"
        sem_chave trimestre "4 linhas"
    }
    br_bd_diretorios_mundo {
        uf continente "7 linhas"
        ncm nomenclatura_comum_mercosul "13.7k linhas"
        sem_chave pais "277 linhas"
        ncm sistema_harmonizado "6.6k linhas"
    }
    br_bd_diretorios_us {
        sem_chave cbsa_2023 "937 linhas"
        sem_chave census_tract_2020 "85.4k linhas"
        sem_chave congress_member "12.8k linhas"
        sem_chave congressional_district_119 "440 linhas"
        sem_chave county "3.2k linhas"
        mun higher_education_institution "6.1k linhas"
        sem_chave naics_2022 "2.1k linhas"
        sem_chave place "32.4k linhas"
        sem_chave puma_2020 "2.5k linhas"
        sem_chave school "102.3k linhas"
        sem_chave school_district "19.6k linhas"
    }
```

**2/2**

```mermaid
erDiagram
    CID10 ||..o{ br_bd_execucao_estadual : "categoria"
    EMPRESA_CNPJ ||..o{ br_bd_execucao_estadual : "documento"
    FUNCAO_PROGRAMA ||..o{ br_bd_execucao_estadual : "nome_acao +3"
    MUNICIPIO ||--o{ br_bd_execucao_estadual : "id_municipio"
    ORGAO ||--o{ br_bd_execucao_estadual : "id_orgao"
    UF ||--o{ br_bd_execucao_estadual : "sigla_uf"
    UNIDADE_GESTORA ||--o{ br_bd_execucao_estadual : "id_unidade_gestora"
    UF ||..o{ br_bd_metadados : "state"
    MUNICIPIO ||--o{ br_bd_vizinhanca : "id_municipio_1 +1"
    UF ||--o{ br_bd_vizinhanca : "sigla_uf_1 +1"
    MUNICIPIO ||..o{ br_brasilapi : "city"
    UF ||..o{ br_brasilapi : "state"
    CID10 ||..o{ br_datasus_cid10 : "CAT"
    MUNICIPIO ||--o{ br_ibge_amc : "id_municipio"
    CBO ||--o{ br_ibge_cbo_2002 : "cbo_2002"
    br_bd_execucao_estadual {
        uf_ug_ano contrato "281.2k linhas"
        uf_ug_ano contrato_fiscal "94k linhas"
        uf_ano contrato_item "84.1k linhas"
        uf_orgao_ug_ano_mes despesa "125.4M linhas"
        uf_orgao_ug_ano despesa_anual "4.8M linhas"
        uf_orgao_ug_funcprog_ano_mes despesa_dotacao "176.5k linhas"
        uf_orgao_ug_ano_mes despesa_mensal "2.2M linhas"
        uf dicionario "10.4k linhas"
        uf_ano_mes empenho_credor "1.1M linhas"
        uf_orgao_ug_ano fornecedor_sancionado "2.1k linhas"
        uf_cid_orgao_ano_mes licitacao "601.3k linhas"
        uf_ano licitacao_item "3.5M linhas"
        uf_cnpj_cid_ano licitacao_participante "2.5M linhas"
        uf_ug_ano_mes liquidacao "17.1M linhas"
        uf_ug_ano_mes nota_fiscal "1.4M linhas"
        uf_ano_mes nota_fiscal_item "2M linhas"
        uf_ug_ano_mes pagamento "32.3M linhas"
        mun_uf_orgao_ano plano_contratacao_item "1.6M linhas"
        uf relacionamentos "1.4M linhas"
    }
    br_bd_metadados {
        sem_chave bigquery_tables "1.9k linhas"
        sem_chave external_links "1.3k linhas"
        sem_chave information_requests "389 linhas"
        sem_chave organizations "554 linhas"
        uf prefect_flow_runs "117.1k linhas"
        sem_chave resources "1.7k linhas"
        sem_chave tables "470 linhas"
    }
    br_bd_vizinhanca {
        mun_ano municipio "522.8k linhas"
        uf_ano uf "1.1k linhas"
    }
    br_brasilapi {
        sem_chave bancos "473 linhas"
        mun_uf ddd_cidades "5.6k linhas"
        sem_chave feriados "108 linhas"
        sem_chave taxas_referencia "3 linhas"
    }
    br_datasus_cid10 {
        sem_chave capitulos "22 linhas"
        cid cid_o_categorias "816 linhas"
        sem_chave cid_o_grupos "63 linhas"
        cid codigos "2k linhas"
        sem_chave grupos "275 linhas"
        sem_chave subcategorias "12.5k linhas"
    }
    br_ibge_amc {
        mun_ano municipio_de_para "434.1k linhas"
    }
    br_ibge_cbo_2002 {
        cbo perfil_ocupacional "169.8k linhas"
        cbo sinonimo "7.7k linhas"
    }
```

## Saúde

75 datasets · 139 tabelas

**1/3**

```mermaid
erDiagram
    EMPRESA_CNPJ ||--o{ br_ans_beneficiario : "cnpj"
    MUNICIPIO ||--o{ br_ans_beneficiario : "id_municipio"
    UF ||--o{ br_ans_beneficiario : "sigla_uf"
    EMPRESA_CNPJ ||..o{ br_ans_operadoras : "CNPJ"
    MUNICIPIO ||..o{ br_ans_operadoras : "CD_MUNICIPIO +5"
    UF ||..o{ br_ans_operadoras : "UF +1"
    EMPRESA_CNPJ ||--o{ br_anvisa_cmed : "cnpj"
    EMPRESA_CNPJ ||..o{ br_anvisa_consultas : "NU_CNPJ_EMPRESA"
    MUNICIPIO ||--o{ br_anvisa_medicamentos_industrializados : "id_municipio"
    UF ||--o{ br_anvisa_medicamentos_industrializados : "sigla_uf +1"
    MUNICIPIO ||--o{ br_ieps_saude : "id_municipio"
    UF ||--o{ br_ieps_saude : "sigla_uf"
    MUNICIPIO ||--o{ br_ms_atencao_basica : "id_municipio +1"
    UF ||--o{ br_ms_atencao_basica : "sigla_uf"
    CBO ||--o{ br_ms_cnes : "cbo_2002 +2"
    CEP ||--o{ br_ms_cnes : "cep"
    CNES ||--o{ br_ms_cnes : "id_estabelecimento_cnes"
    EMPRESA_CNPJ ||--o{ br_ms_cnes : "cnpj_mantenedora"
    IES ||..o{ br_ms_cnes : "cnpj_mantenedora"
    MUNICIPIO ||--o{ br_ms_cnes : "id_municipio +2"
    PESSOA_CPF ||..o{ br_ms_cnes : "cpf_cnpj"
    UF ||--o{ br_ms_cnes : "sigla_uf"
    MUNICIPIO ||--o{ br_ms_imunizacoes : "id_municipio"
    UF ||--o{ br_ms_imunizacoes : "sigla_uf"
    CNES ||--o{ br_ms_mais_medicos : "id_estabelecimento_cnes"
    MUNICIPIO ||--o{ br_ms_mais_medicos : "id_municipio"
    UF ||..o{ br_ms_mais_medicos : "uf"
    UF ||--o{ br_ms_pns : "sigla_uf"
    MUNICIPIO ||--o{ br_ms_populacao : "id_municipio"
    EMPRESA_CNPJ ||..o{ br_ms_pro_residencia : "nu_cnpj"
    MUNICIPIO ||--o{ br_ms_pro_residencia : "id_municipio"
    UF ||--o{ br_ms_pro_residencia : "sigla_uf"
    CID10 ||--o{ br_ms_sia : "cid_principal_categoria +5"
    CNES ||--o{ br_ms_sia : "id_estabelecimento_cnes +1"
    MUNICIPIO ||--o{ br_ms_sia : "id_municipio +1"
    UF ||--o{ br_ms_sia : "sigla_uf"
    br_ans_beneficiario {
        mun_uf_cnpj_ano_mes informacao_consolidada "2.5B linhas"
    }
    br_ans_operadoras {
        sem_chave caracteristicas_produtos "166.5k linhas"
        mun_uf caracteristicas_produtos_municipios "885.1k linhas"
        mun_ano_mes demandas_nip "2.7M linhas"
        sem_chave demonstracoes_contabeis "52.5M linhas"
        sem_chave historico_planos "355.1k linhas"
        sem_chave igr "130.2k linhas"
        sem_chave igr_reclamacoes_operadora "261.4k linhas"
        uf_cnpj operadoras_ativas "1.1k linhas"
        uf_cnpj operadoras_canceladas "3.1k linhas"
        ano painel_precificacao "32.2M linhas"
        cnpj penalidades "111.9k linhas"
        sem_chave ressarcimento_sus_atendimentos "10.7M linhas"
        mun_ano ressarcimento_sus_beneficiarios "10.7M linhas"
        sem_chave ressarcimento_sus_cobranca_arrecadacao "1 linhas"
        sem_chave ressarcimento_sus_hc "306.9k linhas"
        sem_chave ressarcimento_sus_indice_pagamento "232.5k linhas"
        sem_chave sip_mapa_assistencial "156.8k linhas"
        sem_chave tiss_planos "166.1k linhas"
    }
    br_anvisa_cmed {
        cnpj precos "53.4k linhas"
    }
    br_anvisa_consultas {
        sem_chave agrotoxicos "9.7k linhas"
        cnpj alimentos "49k linhas"
        sem_chave registros "42.8k linhas"
    }
    br_anvisa_medicamentos_industrializados {
        mun_uf_ano_mes microdados "615.8M linhas"
    }
    br_ieps_saude {
        ano brasil "12 linhas"
        uf_ano macrorregiao "1.4k linhas"
        mun_uf_ano municipio "66.8k linhas"
        uf_ano regiao_saude "5.4k linhas"
        uf_ano uf "324 linhas"
    }
    br_ms_atencao_basica {
        mun_uf_ano_mes municipio "901.9k linhas"
    }
    br_ms_cnes {
        mun_uf_cnes_ano_mes dados_complementares "2.8M linhas"
        sem_chave dicionario "1.7k linhas"
        mun_uf_cnes_ano_mes equipamento "169.1M linhas"
        mun_uf_cnes_ano_mes equipe "15.6M linhas"
        mun_uf_cep_cnpj_cpf_ies_cnes_ano_mes estabelecimento "74.9M linhas"
        mun_uf_cnes_ano_mes estabelecimento_ensino "26.7k linhas"
        mun_uf_cnes_ano_mes estabelecimento_filantropico "167.4k linhas"
        mun_uf_cnes_ano_mes gestao_metas "163.4k linhas"
        mun_uf_cnes_ano_mes habilitacao "5.1M linhas"
        mun_uf_cnes_ano_mes incentivos "1.4M linhas"
        mun_uf_cnes_ano_mes leito "12.4M linhas"
        mun_uf_cnes_cbo_ano_mes profissional "6.5M linhas"
        mun_uf_cnes_cbo profissional_historico "73M linhas"
        mun_uf_cnes_ano_mes regra_contratual "2.2M linhas"
        mun_uf_cnes_ano_mes servico_especializado "161M linhas"
    }
    br_ms_imunizacoes {
        mun_uf_ano municipio "149.1k linhas"
    }
    br_ms_mais_medicos {
        mun_uf consolidado "5.6k linhas"
        mun_uf_cnes especialistas_consolidado "1.3k linhas"
        mun_uf_cnes especialistas_serie_historica "9.9k linhas"
        mun_uf serie_historica "844.7k linhas"
    }
    br_ms_pns {
        sem_chave dicionario "4.9k linhas"
        uf microdados_2013 "222.4k linhas"
        uf microdados_2019 "293.7k linhas"
    }
    br_ms_populacao {
        mun_ano municipio "4.9M linhas"
    }
    br_ms_pro_residencia {
        uf_ano indicadores_uf "4.6k linhas"
        mun_uf_cnpj_ano residencia_area_profissional "1.5k linhas"
        mun_uf_cnpj_ano residencia_medica "5.8k linhas"
    }
    br_ms_sia {
        sem_chave dicionario "5.9k linhas"
        mun_uf_cnes_cid_ano_mes producao_ambulatorial "7.1B linhas"
        mun_uf_cnes_cid_ano_mes psicossocial "170.2M linhas"
    }
```

**2/3**

```mermaid
erDiagram
    CBO ||--o{ br_ms_sih : "cbo_2002_paciente +1"
    CID10 ||--o{ br_ms_sih : "cid_principal_categoria +27"
    CNES ||--o{ br_ms_sih : "id_estabelecimento_cnes"
    EMPRESA_CNPJ ||--o{ br_ms_sih : "cnpj_mantenedora +1"
    IES ||..o{ br_ms_sih : "cnpj_mantenedora"
    MUNICIPIO ||--o{ br_ms_sih : "id_municipio_gestor +3"
    PESSOA_CPF ||--o{ br_ms_sih : "cpf_gestor"
    UF ||--o{ br_ms_sih : "sigla_uf"
    CNES ||..o{ br_ms_sim : "codigo_estabelecimento"
    MUNICIPIO ||--o{ br_ms_sim : "id_municipio +5"
    UF ||--o{ br_ms_sim : "sigla_uf"
    CNES ||--o{ br_ms_sinan : "id_estabelecimento_cnes"
    MUNICIPIO ||--o{ br_ms_sinan : "id_municipio_infeccao +6"
    UF ||--o{ br_ms_sinan : "sigla_uf +4"
    CID10 ||..o{ br_ms_sinan_acidente_trabalho_grave : "CAT"
    MUNICIPIO ||..o{ br_ms_sinan_acidente_trabalho_grave : "ID_MUNICIP"
    UF ||..o{ br_ms_sinan_acidente_trabalho_grave : "SG_UF"
    CID10 ||..o{ br_ms_sinan_acidente_trabalho_material_biologico : "CAT"
    MUNICIPIO ||..o{ br_ms_sinan_acidente_trabalho_material_biologico : "ID_MUNICIP"
    UF ||..o{ br_ms_sinan_acidente_trabalho_material_biologico : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_animais_peconhentos : "ANT_MUNIC_ +1"
    UF ||..o{ br_ms_sinan_animais_peconhentos : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_atendimento_antirrabico : "ID_MUNICIP"
    UF ||..o{ br_ms_sinan_atendimento_antirrabico : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_botulismo : "ID_MUNICIP"
    UF ||..o{ br_ms_sinan_botulismo : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_chagas : "ID_MUNICIP"
    UF ||..o{ br_ms_sinan_chagas : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_chikungunya : "MUNICIPIO +1"
    UF ||..o{ br_ms_sinan_chikungunya : "UF +1"
    MUNICIPIO ||..o{ br_ms_sinan_colera : "ID_MUNICIP +1"
    UF ||..o{ br_ms_sinan_colera : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_coqueluche : "ID_MUNICIP"
    UF ||..o{ br_ms_sinan_coqueluche : "SG_UF"
    CID10 ||..o{ br_ms_sinan_dermatoses_ocupacionais : "CAT"
    MUNICIPIO ||..o{ br_ms_sinan_dermatoses_ocupacionais : "ID_MUNICIP"
    UF ||..o{ br_ms_sinan_dermatoses_ocupacionais : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_difteria : "ATE_MUNICI +1"
    UF ||..o{ br_ms_sinan_difteria : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_doenca_creutzfeldt_jakob : "ID_MUNICIP"
    UF ||..o{ br_ms_sinan_doenca_creutzfeldt_jakob : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_esporotricose : "ID_MUNICIP"
    MUNICIPIO ||..o{ br_ms_sinan_esquistossomose : "ID_MUNICIP"
    UF ||..o{ br_ms_sinan_esquistossomose : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_febre_amarela : "ID_MUNICIP"
    UF ||..o{ br_ms_sinan_febre_amarela : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_febre_maculosa : "ID_MUNICIP"
    UF ||..o{ br_ms_sinan_febre_maculosa : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_febre_tifoide : "MUNICIPIO +1"
    UF ||..o{ br_ms_sinan_febre_tifoide : "UF +1"
    MUNICIPIO ||..o{ br_ms_sinan_hanseniase : "ID_MUNICIP"
    UF ||..o{ br_ms_sinan_hanseniase : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_hantavirose : "CLI_MUNICI +2"
    UF ||..o{ br_ms_sinan_hantavirose : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_hepatites : "ID_MUNICIP"
    UF ||..o{ br_ms_sinan_hepatites : "SG_UF"
    CID10 ||..o{ br_ms_sinan_intoxicacao_exogena : "CAT"
    MUNICIPIO ||..o{ br_ms_sinan_intoxicacao_exogena : "ID_MUNICIP"
    UF ||..o{ br_ms_sinan_intoxicacao_exogena : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_leishmaniose_tegumentar : "CON_MUNICI +1"
    UF ||..o{ br_ms_sinan_leishmaniose_tegumentar : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_leishmaniose_visceral : "ID_MUNICIP"
    UF ||..o{ br_ms_sinan_leishmaniose_visceral : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_leptospirose : "ATE_MUNICI +1"
    UF ||..o{ br_ms_sinan_leptospirose : "SG_UF"
    CID10 ||..o{ br_ms_sinan_ler_dort : "CAT"
    MUNICIPIO ||..o{ br_ms_sinan_ler_dort : "ID_MUNICIP"
    UF ||..o{ br_ms_sinan_ler_dort : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_malaria : "ID_MUNICIP"
    UF ||..o{ br_ms_sinan_malaria : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_meningite : "ATE_MUNICI +1"
    UF ||..o{ br_ms_sinan_meningite : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_notificacao_negativa_trabalho : "ID_MUNICIP"
    CID10 ||..o{ br_ms_sinan_pair_trabalho : "CAT"
    MUNICIPIO ||..o{ br_ms_sinan_pair_trabalho : "ID_MUNICIP"
    UF ||..o{ br_ms_sinan_pair_trabalho : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_paralisia_flacida_aguda : "ATE_MUNICI +1"
    UF ||..o{ br_ms_sinan_paralisia_flacida_aguda : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_peste : "ID_MUNICIP"
    UF ||..o{ br_ms_sinan_peste : "SG_UF"
    CID10 ||..o{ br_ms_sinan_pneumoconioses : "CAT"
    MUNICIPIO ||..o{ br_ms_sinan_pneumoconioses : "ID_MUNICIP"
    UF ||..o{ br_ms_sinan_pneumoconioses : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_raiva_humana : "MUNICIPIO +1"
    UF ||..o{ br_ms_sinan_raiva_humana : "UF +1"
    MUNICIPIO ||..o{ br_ms_sinan_rotavirus : "ID_MUNICIP"
    UF ||..o{ br_ms_sinan_rotavirus : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_sifilis_adquirida : "ID_MUNICIP"
    UF ||..o{ br_ms_sinan_sifilis_adquirida : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_sifilis_congenita : "ID_MUNICIP"
    UF ||..o{ br_ms_sinan_sifilis_congenita : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_sifilis_gestante : "ID_MUNICIP"
    UF ||..o{ br_ms_sinan_sifilis_gestante : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_surto_dta : "ID_MUNICIP"
    UF ||..o{ br_ms_sinan_surto_dta : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_tetano_acidental : "ID_MUNICIP +1"
    UF ||..o{ br_ms_sinan_tetano_acidental : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_tetano_neonatal : "ID_MUNICIP"
    UF ||..o{ br_ms_sinan_tetano_neonatal : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_toxoplasmose_congenita : "ID_MUNICIP"
    UF ||..o{ br_ms_sinan_toxoplasmose_congenita : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_toxoplasmose_gestacional : "ID_MUNICIP"
    UF ||..o{ br_ms_sinan_toxoplasmose_gestacional : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_tracoma : "ID_MUNICIP"
    UF ||..o{ br_ms_sinan_tracoma : "SG_UF"
    CID10 ||..o{ br_ms_sinan_transtornos_mentais_trabalho : "CAT"
    MUNICIPIO ||..o{ br_ms_sinan_transtornos_mentais_trabalho : "ID_MUNICIP"
    UF ||..o{ br_ms_sinan_transtornos_mentais_trabalho : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_tuberculose : "ID_MUNICIP +2"
    UF ||..o{ br_ms_sinan_tuberculose : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_varicela : "ID_MUNICIP"
    UF ||..o{ br_ms_sinan_varicela : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_violencia : "ID_MUNICIP"
    UF ||..o{ br_ms_sinan_violencia : "SG_UF"
    MUNICIPIO ||..o{ br_ms_sinan_zika : "ID_MUNICIP"
    UF ||..o{ br_ms_sinan_zika : "SG_UF"
    br_ms_sih {
        mun_uf_cnpj_cpf_ies_cnes_cbo_cid_ano_mes aihs_reduzidas "215.7M linhas"
        sem_chave dicionario "34.4k linhas"
        mun_uf_cnes_cbo_ano_mes servicos_profissionais "2.6B linhas"
    }
    br_ms_sim {
        sem_chave dicionario "569 linhas"
        mun_uf_cnes_ano microdados "36.7M linhas"
        mun_uf_ano municipio "172k linhas"
        mun_uf_ano municipio_causa "11.4M linhas"
        mun_uf_ano municipio_causa_idade "27.5M linhas"
        mun_uf_ano municipio_causa_idade_sexo_raca "31.4M linhas"
    }
    br_ms_sinan {
        sem_chave dicionario "818 linhas"
        mun_uf_cnes_ano microdados_dengue "33.5M linhas"
        mun_uf_cnes_ano microdados_influenza_srag "3.7M linhas"
    }
    br_ms_sinan_acidente_trabalho_grave {
        mun_uf_cid_ano microdados_acidente_trabalho_grave "3.7M linhas"
    }
    br_ms_sinan_acidente_trabalho_material_biologico {
        mun_uf_cid_ano microdados_acidente_trabalho_material_biologico "1.1M linhas"
    }
    br_ms_sinan_animais_peconhentos {
        mun_uf_ano microdados_animais_peconhentos "4.4M linhas"
    }
    br_ms_sinan_atendimento_antirrabico {
        mun_uf_ano microdados_atendimento_antirrabico "12.8M linhas"
    }
    br_ms_sinan_botulismo {
        mun_uf_ano microdados_botulismo "618 linhas"
    }
    br_ms_sinan_chagas {
        mun_uf_ano microdados_chagas "87.6k linhas"
    }
    br_ms_sinan_chikungunya {
        mun_uf_ano microdados_chikungunya "2.5M linhas"
    }
    br_ms_sinan_colera {
        mun_uf_ano microdados_colera "3 linhas"
    }
    br_ms_sinan_coqueluche {
        mun_uf_ano microdados_coqueluche "170.2k linhas"
    }
    br_ms_sinan_dermatoses_ocupacionais {
        mun_uf_cid_ano microdados_dermatoses_ocupacionais "12.9k linhas"
    }
    br_ms_sinan_difteria {
        mun_uf_ano microdados_difteria "1.2k linhas"
    }
    br_ms_sinan_doenca_creutzfeldt_jakob {
        mun_uf_ano microdados_doenca_creutzfeldt_jakob "2.1k linhas"
    }
    br_ms_sinan_esporotricose {
        mun_ano microdados_esporotricose "32.5k linhas"
    }
    br_ms_sinan_esquistossomose {
        mun_uf_ano microdados_esquistossomose "169.7k linhas"
    }
    br_ms_sinan_febre_amarela {
        mun_uf_ano microdados_febre_amarela "82.8k linhas"
    }
    br_ms_sinan_febre_maculosa {
        mun_uf_ano microdados_febre_maculosa "82.8k linhas"
    }
    br_ms_sinan_febre_tifoide {
        mun_uf_ano microdados_febre_tifoide "9.5k linhas"
    }
    br_ms_sinan_hanseniase {
        mun_uf_ano microdados_hanseniase "1M linhas"
    }
    br_ms_sinan_hantavirose {
        mun_uf_ano microdados_hantavirose "24.6k linhas"
    }
    br_ms_sinan_hepatites {
        mun_uf_ano microdados_hepatites "664.7k linhas"
    }
    br_ms_sinan_intoxicacao_exogena {
        mun_uf_cid_ano microdados_intoxicacao_exogena "2.7M linhas"
    }
    br_ms_sinan_leishmaniose_tegumentar {
        mun_uf_ano microdados_leishmaniose_tegumentar "554.3k linhas"
    }
    br_ms_sinan_leishmaniose_visceral {
        mun_uf_ano microdados_leishmaniose_visceral "207.1k linhas"
    }
    br_ms_sinan_leptospirose {
        mun_uf_ano microdados_leptospirose "431.6k linhas"
    }
    br_ms_sinan_ler_dort {
        mun_uf_cid_ano microdados_ler_dort "164.8k linhas"
    }
    br_ms_sinan_malaria {
        mun_uf_ano microdados_malaria "71.2k linhas"
    }
    br_ms_sinan_meningite {
        mun_uf_ano microdados_meningite "529.2k linhas"
    }
    br_ms_sinan_notificacao_negativa_trabalho {
        mun_ano microdados_notificacao_negativa_trabalho "37.5k linhas"
    }
    br_ms_sinan_pair_trabalho {
        mun_uf_cid_ano microdados_pair_trabalho "11.6k linhas"
    }
    br_ms_sinan_paralisia_flacida_aguda {
        mun_uf_ano microdados_paralisia_flacida_aguda "10.4k linhas"
    }
    br_ms_sinan_peste {
        mun_uf_ano microdados_peste "158 linhas"
    }
    br_ms_sinan_pneumoconioses {
        mun_uf_cid_ano microdados_pneumoconioses "7.2k linhas"
    }
    br_ms_sinan_raiva_humana {
        mun_uf_ano microdados_raiva_humana "1.7k linhas"
    }
    br_ms_sinan_rotavirus {
        mun_uf_ano microdados_rotavirus "22.3k linhas"
    }
    br_ms_sinan_sifilis_adquirida {
        mun_uf_ano microdados_sifilis_adquirida "1.9M linhas"
    }
    br_ms_sinan_sifilis_congenita {
        mun_uf_ano microdados_sifilis_congenita "334.3k linhas"
    }
    br_ms_sinan_sifilis_gestante {
        mun_uf_ano microdados_sifilis_gestante "804.9k linhas"
    }
    br_ms_sinan_surto_dta {
        mun_uf_ano microdados_surto_dta "15k linhas"
    }
    br_ms_sinan_tetano_acidental {
        mun_uf_ano microdados_tetano_acidental "11.7k linhas"
    }
    br_ms_sinan_tetano_neonatal {
        mun_uf_ano microdados_tetano_neonatal "52 linhas"
    }
    br_ms_sinan_toxoplasmose_congenita {
        mun_uf_ano microdados_toxoplasmose_congenita "36.3k linhas"
    }
    br_ms_sinan_toxoplasmose_gestacional {
        mun_uf_ano microdados_toxoplasmose_gestacional "87.5k linhas"
    }
    br_ms_sinan_tracoma {
        mun_uf_ano microdados_tracoma "181.5k linhas"
    }
    br_ms_sinan_transtornos_mentais_trabalho {
        mun_uf_cid_ano microdados_transtornos_mentais_trabalho "38.2k linhas"
    }
    br_ms_sinan_tuberculose {
        mun_uf_ano microdados_tuberculose "2.3M linhas"
    }
    br_ms_sinan_varicela {
        mun_uf_ano microdados_varicela "1.5M linhas"
    }
    br_ms_sinan_violencia {
        mun_uf_ano microdados_violencia "5.4M linhas"
    }
    br_ms_sinan_zika {
        mun_uf_ano microdados_zika "608.3k linhas"
    }
```

**3/3**

```mermaid
erDiagram
    CNES ||..o{ br_ms_sinasc : "codigo_estabelecimento"
    MUNICIPIO ||--o{ br_ms_sinasc : "id_municipio_mae +2"
    UF ||--o{ br_ms_sinasc : "sigla_uf"
    MUNICIPIO ||--o{ br_ms_siops : "id_municipio +1"
    UF ||--o{ br_ms_siops : "sigla_uf +1"
    MUNICIPIO ||..o{ br_ms_sipni_cobertura_historica : "MUNIC"
    UF ||..o{ br_ms_sipni_cobertura_historica : "UF +1"
    MUNICIPIO ||..o{ br_ms_sipni_doses_historicas : "MUNIC"
    UF ||..o{ br_ms_sipni_doses_historicas : "UF +1"
    MUNICIPIO ||..o{ br_ms_sipni_microdados : "co_municipio_paciente +3"
    UF ||..o{ br_ms_sipni_microdados : "uf"
    MUNICIPIO ||--o{ br_ms_sisvan : "id_municipio"
    UF ||--o{ br_ms_sisvan : "sigla_uf"
    CNES ||..o{ br_ms_vacinacao_covid19 : "id_estabelecimento"
    MUNICIPIO ||--o{ br_ms_vacinacao_covid19 : "id_municipio"
    UF ||--o{ br_ms_vacinacao_covid19 : "sigla_uf"
    EMPRESA_CNPJ ||--o{ br_saude_bps : "cnpj_do_fabricante +2"
    MUNICIPIO ||..o{ br_saude_bps : "nome_do_munica­pio_da_instituicao"
    EMPRESA_CNPJ ||..o{ br_saude_farmaciapopular : "numero_cnpj +1"
    MUNICIPIO ||--o{ br_saude_farmaciapopular : "id_municipio"
    UF ||--o{ br_saude_farmaciapopular : "sigla_uf"
    br_ms_sinasc {
        sem_chave dicionario "414 linhas"
        mun_uf_cnes_ano microdados "93.3M linhas"
    }
    br_ms_siops {
        mun_uf_ano indicadores_municipio "143.8k linhas"
        uf_ano indicadores_uf "648 linhas"
    }
    br_ms_sipni_cobertura_historica {
        mun_uf_ano cobertura_agregada "2.8M linhas"
    }
    br_ms_sipni_dicionarios {
        sem_chave cobertura_indicadores "26 linhas"
        sem_chave doses_tipo "12 linhas"
        sem_chave faixa_etaria "101 linhas"
        sem_chave vacinas "85 linhas"
    }
    br_ms_sipni_doses_historicas {
        mun_uf_ano_mes doses_agregadas "93.8M linhas"
    }
    br_ms_sipni_microdados {
        mun_uf_ano_mes vacinacao_2020 "102.4M linhas"
    }
    br_ms_sisvan {
        sem_chave dicionario "55 linhas"
        mun_uf_ano_mes microdados "406.3M linhas"
    }
    br_ms_vacinacao_covid19 {
        sem_chave dicionario "114 linhas"
        mun_uf_cnes microdados_estabelecimento "805.8k linhas"
    }
    br_saude_bps {
        mun_cnpj_ano dados "376.5k linhas"
    }
    br_saude_farmaciapopular {
        mun_uf_cnpj estabelecimentos "32.6k linhas"
        sem_chave pessoas_atendidas_catalogo "14 linhas"
        mun_uf_ano pessoas_atendidas_municipio "490.2k linhas"
    }
```

## Educação e ciência

20 datasets · 144 tabelas

**1/3**

```mermaid
erDiagram
    PESSOA_CPF ||--o{ br_capes_bolsas : "cpf"
    MUNICIPIO ||..o{ br_cnpq_bolsas : "municipio_destino"
    UF ||--o{ br_cnpq_bolsas : "sigla_uf_origem +1"
    ESCOLA ||--o{ br_inep_ana : "id_escola"
    MUNICIPIO ||--o{ br_inep_ana : "id_municipio"
    UF ||--o{ br_inep_ana : "id_uf"
    ESCOLA ||--o{ br_inep_avaliacao_alfabetizacao : "id_escola"
    MUNICIPIO ||--o{ br_inep_avaliacao_alfabetizacao : "id_municipio"
    UF ||--o{ br_inep_avaliacao_alfabetizacao : "sigla_uf"
    CEP ||--o{ br_inep_censo_educacao_superior : "cep"
    IES ||--o{ br_inep_censo_educacao_superior : "id_ies"
    MUNICIPIO ||--o{ br_inep_censo_educacao_superior : "id_municipio"
    UF ||--o{ br_inep_censo_educacao_superior : "sigla_uf"
    EMPRESA_CNPJ ||--o{ br_inep_censo_escolar : "cnpj_mantenedora +1"
    ESCOLA ||--o{ br_inep_censo_escolar : "id_escola +1"
    IES ||..o{ br_inep_censo_escolar : "cnpj_mantenedora"
    MUNICIPIO ||--o{ br_inep_censo_escolar : "id_municipio"
    UF ||--o{ br_inep_censo_escolar : "sigla_uf"
    MUNICIPIO ||--o{ br_inep_educacao_especial : "id_municipio"
    UF ||--o{ br_inep_educacao_especial : "sigla_uf"
    br_capes_bolsas {
        cpf_ano_mes mobilidade_internacional "146k linhas"
    }
    br_cnpq_bolsas {
        sem_chave dicionario "99 linhas"
        mun_uf_ano microdados "2.8M linhas"
    }
    br_inep_ana {
        sem_chave dicionario "224 linhas"
        mun_uf_escola_ano escola "98.1k linhas"
        ano prova "480 linhas"
    }
    br_inep_avaliacao_alfabetizacao {
        mun_escola_ano alunos "3.9M linhas"
        sem_chave dicionario "27 linhas"
        ano meta_alfabetizacao_brasil "3 linhas"
        mun_ano meta_alfabetizacao_municipio "10.7k linhas"
        uf_ano meta_alfabetizacao_uf "81 linhas"
        mun_ano municipio "24k linhas"
        uf_ano uf "145 linhas"
    }
    br_inep_censo_educacao_superior {
        mun_uf_ies_ano curso "3.9M linhas"
        sem_chave dicionario "43 linhas"
        mun_uf_cep_ies_ano ies "39.4k linhas"
    }
    br_inep_censo_escolar {
        sem_chave dicionario "375 linhas"
        mun_uf_cnpj_escola_ies_ano escola "4.3M linhas"
        mun_uf_escola_ano turma "39.1M linhas"
    }
    br_inep_educacao_especial {
        ano brasil_distorcao_idade_serie "45 linhas"
        ano brasil_taxa_rendimento "45 linhas"
        uf_ano distorcao_idade_serie "1.2k linhas"
        mun_uf_ano docente_aee "16.7k linhas"
        mun_uf_ano docente_formacao "230.4k linhas"
        mun_uf_ano etapa_ensino "2.8M linhas"
        mun_uf_ano faixa_etaria "1.2M linhas"
        mun_uf_ano localizacao "1.6M linhas"
        uf_ano matricula_aee "216 linhas"
        mun_uf_ano sexo_raca_cor "2.4M linhas"
        uf_ano taxa_rendimento "1.2k linhas"
        mun_uf_ano tempo_ensino "1.6M linhas"
        mun_uf_ano tipo_deficiencia "2.4M linhas"
        uf_ano uf_distorcao_idade_serie "1.2k linhas"
        uf_ano uf_taxa_rendimento "1.2k linhas"
    }
```

**2/3**

```mermaid
erDiagram
    ESCOLA ||--o{ br_inep_enem : "id_escola"
    MUNICIPIO ||--o{ br_inep_enem : "id_municipio_prova +2"
    UF ||--o{ br_inep_enem : "sigla_uf_prova +3"
    UF ||--o{ br_inep_formacao_docente : "sigla_uf"
    ESCOLA ||--o{ br_inep_ideb : "id_escola"
    MUNICIPIO ||--o{ br_inep_ideb : "id_municipio"
    UF ||--o{ br_inep_ideb : "sigla_uf"
    ESCOLA ||--o{ br_inep_indicador_nivel_socioeconomico : "id_escola"
    MUNICIPIO ||--o{ br_inep_indicador_nivel_socioeconomico : "id_municipio"
    UF ||--o{ br_inep_indicador_nivel_socioeconomico : "sigla_uf"
    ESCOLA ||--o{ br_inep_indicadores_educacionais : "id_escola"
    MUNICIPIO ||--o{ br_inep_indicadores_educacionais : "id_municipio"
    UF ||--o{ br_inep_indicadores_educacionais : "sigla_uf"
    br_inep_enem {
        sem_chave dicionario "13.5k linhas"
        mun_uf_ano microdados "108.1M linhas"
        mun_uf_ano participantes "9.1M linhas"
        sem_chave questionario_socioeconomico_1998 "150.9k linhas"
        sem_chave questionario_socioeconomico_1999 "309k linhas"
        sem_chave questionario_socioeconomico_2000 "378.4k linhas"
        sem_chave questionario_socioeconomico_2001 "1.6M linhas"
        sem_chave questionario_socioeconomico_2002 "1.8M linhas"
        sem_chave questionario_socioeconomico_2003 "1.9M linhas"
        sem_chave questionario_socioeconomico_2004 "1.5M linhas"
        sem_chave questionario_socioeconomico_2005 "3M linhas"
        sem_chave questionario_socioeconomico_2006 "3.7M linhas"
        sem_chave questionario_socioeconomico_2007 "3.6M linhas"
        sem_chave questionario_socioeconomico_2008 "4M linhas"
        sem_chave questionario_socioeconomico_2009 "4.1M linhas"
        sem_chave questionario_socioeconomico_2010 "4.6M linhas"
        sem_chave questionario_socioeconomico_2011 "5.4M linhas"
        sem_chave questionario_socioeconomico_2012 "5.8M linhas"
        sem_chave questionario_socioeconomico_2013 "7.2M linhas"
        sem_chave questionario_socioeconomico_2014 "8.7M linhas"
        sem_chave questionario_socioeconomico_2015 "7.7M linhas"
        sem_chave questionario_socioeconomico_2016 "8.6M linhas"
        sem_chave questionario_socioeconomico_2017 "6.7M linhas"
        sem_chave questionario_socioeconomico_2018 "5.5M linhas"
        sem_chave questionario_socioeconomico_2019 "5.1M linhas"
        sem_chave questionario_socioeconomico_2020 "5.8M linhas"
        sem_chave questionario_socioeconomico_2021 "3.4M linhas"
        sem_chave questionario_socioeconomico_2022 "3.5M linhas"
        sem_chave questionario_socioeconomico_2023 "3.9M linhas"
        sem_chave questionario_socioeconomico_2024 "4.3M linhas"
        sem_chave questionario_socioeconomico_2025 "4.8M linhas"
        mun_uf_escola_ano resultados "9.1M linhas"
    }
    br_inep_formacao_docente {
        ano brasil "5k linhas"
        sem_chave dicionario "25 linhas"
        ano regiao "25.2k linhas"
        uf_ano uf "133.8k linhas"
    }
    br_inep_ideb {
        ano brasil "154 linhas"
        mun_uf_escola_ano escola "1.3M linhas"
        mun_uf_ano municipio "364.7k linhas"
        ano regiao "605 linhas"
        uf_ano uf "3.3k linhas"
    }
    br_inep_indicador_nivel_socioeconomico {
        ano brasil "63 linhas"
        sem_chave dicionario "55 linhas"
        mun_uf_escola_ano escola "355.6k linhas"
        mun_uf_ano municipio "169.3k linhas"
        uf_ano uf "3.4k linhas"
    }
    br_inep_indicadores_educacionais {
        ano brasil "360 linhas"
        ano brasil_remuneracao_docentes "120 linhas"
        ano brasil_taxa_transicao "120 linhas"
        mun_escola_ano escola "3.3M linhas"
        mun_escola_ano escola_nivel_socioeconomico "136.8k linhas"
        mun_ano municipio "1.3M linhas"
        mun_ano municipio_taxa_transicao "357.7k linhas"
        ano regiao "1.8k linhas"
        ano regiao_taxa_transicao "600 linhas"
        uf_ano uf "9k linhas"
        uf_ano uf_remuneracao_docentes "1.9k linhas"
        uf_ano uf_taxa_transicao "2k linhas"
    }
```

**3/3**

```mermaid
erDiagram
    ESCOLA ||--o{ br_inep_saeb : "id_escola"
    MUNICIPIO ||--o{ br_inep_saeb : "id_municipio"
    UF ||--o{ br_inep_saeb : "sigla_uf"
    MUNICIPIO ||--o{ br_inep_sinopse_estatistica_educacao_basica : "id_municipio"
    UF ||--o{ br_inep_sinopse_estatistica_educacao_basica : "sigla_uf"
    IES ||--o{ br_mec_sisu : "id_ies"
    MUNICIPIO ||--o{ br_mec_sisu : "id_municipio_campus +1"
    PESSOA_CPF ||--o{ br_mec_sisu : "cpf"
    UF ||--o{ br_mec_sisu : "sigla_uf_ies +2"
    ESCOLA ||--o{ br_simet_educacao_conectada : "id_escola"
    MUNICIPIO ||--o{ br_simet_educacao_conectada : "id_municipio"
    UF ||--o{ br_simet_educacao_conectada : "sigla_uf"
    MUNICIPIO ||..o{ world_oecd_pisa : "wle_intercultural_communication_awareness"
    br_inep_saeb {
        mun_uf_escola_ano aluno_ef_2ano "305.4k linhas"
        mun_uf_escola_ano_mes aluno_ef_5ano "47.1M linhas"
        mun_uf_escola_ano_mes aluno_ef_9ano "54.6M linhas"
        mun_uf_escola_ano aluno_em_34ano "2.9M linhas"
        ano brasil "1.1k linhas"
        ano brasil_taxa_alfabetizacao "63 linhas"
        sem_chave dicionario "6.6k linhas"
        mun_uf_ano municipio "2.4M linhas"
        mun_uf_escola_ano proficiencia "94M linhas"
        uf_ano uf "24.9k linhas"
        uf_ano uf_taxa_alfabetizacao "1.5k linhas"
    }
    br_inep_sinopse_estatistica_educacao_basica {
        sem_chave dicionario "88 linhas"
        mun_uf_ano docente_deficiencia "1.4M linhas"
        mun_uf_ano docente_escolaridade "8.1M linhas"
        mun_uf_ano docente_etapa_ensino "16.1M linhas"
        mun_uf_ano docente_faixa_etaria_sexo "16.3M linhas"
        mun_uf_ano docente_localizacao "18.8M linhas"
        mun_uf_ano docente_regime_contrato "10.7M linhas"
        mun_uf_ano educacao_especial_etapa_ensino "2.6M linhas"
        mun_uf_ano educacao_especial_faixa_etaria "1.1M linhas"
        mun_uf_ano educacao_especial_localizacao "1.5M linhas"
        mun_uf_ano educacao_especial_sexo_raca_cor "2.2M linhas"
        mun_uf_ano educacao_especial_tempo_ensino "1.5M linhas"
        mun_uf_ano educacao_especial_tipo_deficiencia "2.3M linhas"
        mun_uf_ano etapa_ensino_serie "9.8M linhas"
        mun_uf_ano faixa_etaria "3.8M linhas"
        mun_uf_ano localizacao "7.6M linhas"
        mun_uf_ano sexo_raca_cor "11.2M linhas"
        mun_uf_ano tempo_ensino "5.9M linhas"
    }
    br_mec_prouni {
        sem_chave dicionario "20 linhas"
    }
    br_mec_sisu {
        mun_uf_cpf_ies_ano microdados "34.7M linhas"
    }
    br_simet_educacao_conectada {
        mun_uf_escola_ano escola "137.9k linhas"
    }
    world_iea_pirls {
        sem_chave dictionary "7.7k linhas"
        sem_chave home_context "413.4k linhas"
        sem_chave school_context "14k linhas"
        sem_chave student_achievement "413.4k linhas"
        sem_chave student_context "413.4k linhas"
        sem_chave student_teacher_link "414.7k linhas"
        sem_chave teacher_context "21.6k linhas"
        sem_chave within_country_scoring_reliability "243.7k linhas"
    }
    world_iea_timss {
        sem_chave dictionary "4.4k linhas"
        sem_chave home_context_grade_4 "396k linhas"
        sem_chave school_context_grade_4 "13k linhas"
        sem_chave school_context_grade_8 "9.4k linhas"
        sem_chave student_achievement_grade_4 "396k linhas"
        sem_chave student_achievement_grade_8 "323.9k linhas"
        sem_chave student_context_grade_4 "396k linhas"
        sem_chave student_context_grade_8 "323.9k linhas"
        sem_chave teacher_context_grade_4 "27.1k linhas"
        sem_chave teacher_mathematics_grade_8 "15.1k linhas"
        sem_chave teacher_science_grade_8 "24.9k linhas"
    }
    world_oecd_pisa {
        mun student "2.5M linhas"
    }
```

## Trabalho, empresas e economia

57 datasets · 594 tabelas

**1/8**

```mermaid
erDiagram
    CEP ||--o{ br_anp_combustiveis : "cep"
    EMPRESA_CNPJ ||--o{ br_anp_combustiveis : "cnpj"
    MUNICIPIO ||..o{ br_anp_combustiveis : "municipio"
    UF ||..o{ br_anp_combustiveis : "estado"
    CEP ||--o{ br_anp_dados_abertos : "cep"
    EMPRESA_CNPJ ||--o{ br_anp_dados_abertos : "cnpj +1"
    MUNICIPIO ||..o{ br_anp_dados_abertos : "municipio +3"
    PESSOA_CPF ||..o{ br_anp_dados_abertos : "cnpj_cpf"
    UF ||--o{ br_anp_dados_abertos : "sigla_uf"
    br_anp_combustiveis {
        mun_uf_cep_cnpj precos "2.2M linhas"
    }
    br_anp_dados_abertos {
        mun_uf_cnpj_cpf_ano_mes acoes_fiscalizacao "651.4k linhas"
        mun_uf_cep_cnpj cadastro_revendas_glp "57.4k linhas"
        mun_uf_cep_cnpj cadastro_revendedores_combustiveis "45.9k linhas"
        ano_mes comercializacao_gas_comercializadores "58 linhas"
        ano_mes comercializacao_gas_distribuidoras "425 linhas"
        ano_mes comercializacao_gas_entre_produtores "255 linhas"
        ano_mes importacao_exportacao_derivados "9.7k linhas"
        ano_mes importacao_exportacao_etanol "712 linhas"
        ano_mes importacao_exportacao_petroleo "644 linhas"
        ano_mes importacao_gas_natural "322 linhas"
        mun_cnpj_ano_mes incidentes "32.1k linhas"
        sem_chave incidentes_classificacao "47.4k linhas"
        sem_chave incidentes_feridos "32.1k linhas"
        sem_chave incidentes_substancias "33k linhas"
        sem_chave incidentes_tipo "37.5k linhas"
        mun_uf_ano_mes movimentacao_gas_gasodutos "10.8M linhas"
        mun_uf_ano_mes movimentacao_terminais_aquaviarios "184.6k linhas"
        cnpj_cpf_ano_mes multas_aplicadas "35.9k linhas"
        ano_mes participacao_especial_campo "1.3k linhas"
        uf_ano_mes participacao_especial_distribuicao "693 linhas"
        uf_ano_mes participacao_especial_estado "417 linhas"
        mun_uf_ano_mes participacao_especial_municipio "2k linhas"
        ano_mes participacao_especial_uniao "197 linhas"
        ano_mes preco_minimo_petroleo "41.1k linhas"
        ano_mes preco_referencia_gas_natural "72.8k linhas"
        ano_mes preco_referencia_petroleo "38.7k linhas"
        uf_ano_mes processamento_petroleo "23.5k linhas"
        uf_ano_mes producao_biodiesel "23.9k linhas"
        ano_mes producao_biodiesel_regiao "170 linhas"
        ano_mes producao_derivados_outros_produtores "5.1k linhas"
        uf_ano_mes producao_derivados_petroquimica "2.8k linhas"
        uf_ano_mes producao_derivados_refinaria "115.3k linhas"
        uf_ano_mes producao_derivados_xisto "1.6k linhas"
        uf_ano_mes producao_etanol "9.6k linhas"
        uf_ano_mes producao_gas_combustivel "4.5k linhas"
        uf_ano_mes royalties_estados "5.3k linhas"
        mun_uf_ano_mes royalties_municipios "186.5k linhas"
        ano_mes royalties_uniao "1.4k linhas"
        mun_uf_cnpj_ano_mes tancagem_terminais "466.9k linhas"
        ano_mes vendas_biodiesel_b100 "2k linhas"
        uf_ano_mes vendas_combustiveis_mensal "95.5k linhas"
        uf_ano_mes vendas_combustiveis_segmento "43.3k linhas"
        ano_mes vendas_diesel_produtores "594 linhas"
        uf_ano_mes vendas_diesel_tipo "22.4k linhas"
        uf_ano vendas_estado_historico_1947_1989 "7.9k linhas"
        uf_ano_mes vendas_glp_vasilhame "12.9k linhas"
        mun_uf_ano vendas_municipio_anual "760.7k linhas"
    }
```

**2/8**

```mermaid
erDiagram
    CID10 ||..o{ br_anp_geo : "categoria"
    EMPRESA_CNPJ ||..o{ br_anp_geo : "CNPJ_CPF"
    MUNICIPIO ||..o{ br_anp_geo : "MUNICIPIO +1"
    PESSOA_CPF ||..o{ br_anp_geo : "CNPJ_CPF"
    UF ||..o{ br_anp_geo : "UF +3"
    br_anp_geo {
        sem_chave basemap_batimetria_sirgas2000 "15.6k linhas"
        sem_chave bd_anp_bacias_sedimentares2 "72 linhas"
        sem_chave bd_anp_bacias_sedimentares_sirgas "72 linhas"
        sem_chave bd_anp_blcs_arr_opp4 "7 linhas"
        sem_chave bd_anp_blcs_arrm_cessao_onerosa1 "2 linhas"
        sem_chave bd_anp_blcs_arrm_cessao_onerosa2 "2 linhas"
        sem_chave bd_anp_blcs_arrm_opc1 "33 linhas"
        sem_chave bd_anp_blcs_arrm_opc2 "17 linhas"
        sem_chave bd_anp_blcs_arrm_opc3 "59 linhas"
        sem_chave bd_anp_blcs_arrm_opc4 "192 linhas"
        sem_chave bd_anp_blcs_arrm_opc5 "34 linhas"
        sem_chave bd_anp_blcs_arrm_opp1 "4 linhas"
        sem_chave bd_anp_blcs_arrm_opp2 "1 linhas"
        sem_chave bd_anp_blcs_arrm_r10_sirgas "54 linhas"
        sem_chave bd_anp_blcs_arrm_r11_sirgas "142 linhas"
        sem_chave bd_anp_blcs_arrm_r12_sirgas "72 linhas"
        sem_chave bd_anp_blcs_arrm_r13_sirgas "37 linhas"
        sem_chave bd_anp_blcs_arrm_r14_sirgas "37 linhas"
        sem_chave bd_anp_blcs_arrm_r15_sirgas "22 linhas"
        sem_chave bd_anp_blcs_arrm_r16_sirgas "12 linhas"
        sem_chave bd_anp_blcs_arrm_r17_sirgas "5 linhas"
        sem_chave bd_anp_blcs_arrm_r5_sirgas "101 linhas"
        sem_chave bd_anp_blcs_arrm_r6_sirgas "154 linhas"
        sem_chave bd_anp_blcs_arrm_r7_sirgas "251 linhas"
        sem_chave bd_anp_blcs_arrm_r9_sirgas "117 linhas"
        sem_chave bd_anp_blcs_ofer_cessao_onerosa_lveco1 "4 linhas"
        sem_chave bd_anp_blcs_ofer_cessao_onerosa_lveco2 "2 linhas"
        sem_chave bd_anp_blcs_ofer_opc1 "273 linhas"
        sem_chave bd_anp_blcs_ofer_opc2 "327 linhas"
        sem_chave bd_anp_blcs_ofer_opc3 "379 linhas"
        sem_chave bd_anp_blcs_ofer_opc4 "602 linhas"
        sem_chave bd_anp_blcs_ofer_opc5 "172 linhas"
        sem_chave bd_anp_blcs_ofer_r0 "115 linhas"
        sem_chave bd_anp_blcs_ofer_r1 "27 linhas"
        sem_chave bd_anp_blcs_ofer_r2 "23 linhas"
        sem_chave bd_anp_blcs_ofer_r3 "53 linhas"
        sem_chave bd_anp_blcs_ofer_r4 "54 linhas"
        sem_chave bd_anp_blcs_ofer_r5_sirgas "908 linhas"
        sem_chave bd_anp_blcs_ofer_r6_sirgas "913 linhas"
        sem_chave bd_anp_bloc_ofer_r10_sirgas "130 linhas"
        sem_chave bd_anp_bloc_ofer_r11_sirgas "289 linhas"
        sem_chave bd_anp_bloc_ofer_r12_sirgas "240 linhas"
        sem_chave bd_anp_bloc_ofer_r13_sirgas "266 linhas"
        sem_chave bd_anp_bloc_ofer_r14_sirgas "287 linhas"
        sem_chave bd_anp_bloc_ofer_r15_sirgas "68 linhas"
        sem_chave bd_anp_bloc_ofer_r16_sirgas "36 linhas"
        sem_chave bd_anp_bloc_ofer_r17_sirgas "92 linhas"
        sem_chave bd_anp_bloc_ofer_r7_sirgas "1.1k linhas"
        sem_chave bd_anp_bloc_ofer_r9_sirgas "271 linhas"
        sem_chave bd_anp_blocos_arrematados_partilha_1 "1 linhas"
        sem_chave bd_anp_blocos_arrematados_partilha_2 "3 linhas"
        sem_chave bd_anp_blocos_arrematados_partilha_3 "3 linhas"
        sem_chave bd_anp_blocos_arrematados_partilha_4 "3 linhas"
        sem_chave bd_anp_blocos_arrematados_partilha_5 "4 linhas"
        sem_chave bd_anp_blocos_arrematados_partilha_6 "1 linhas"
        sem_chave bd_anp_blocos_arrematados_r0 "115 linhas"
        sem_chave bd_anp_blocos_arrematados_r1 "12 linhas"
        sem_chave bd_anp_blocos_arrematados_r2 "21 linhas"
        sem_chave bd_anp_blocos_arrematados_r3 "34 linhas"
        sem_chave bd_anp_blocos_arrematados_r4 "21 linhas"
        sem_chave bd_anp_blocos_exploratorios_sirgas "408 linhas"
        sem_chave bd_anp_campos_producao_sirgas "427 linhas"
        mun_uf bd_anp_centrais_petroquimicas "4 linhas"
        sem_chave bd_anp_dados_tecnicos_nao_sismicos "767 linhas"
        sem_chave bd_anp_dados_tecnicos_sismica_2d "2.4k linhas"
        sem_chave bd_anp_dados_tecnicos_sismica_3d "3.8k linhas"
        mun_uf bd_anp_formuladores_de_combustiveis "2 linhas"
        sem_chave bd_anp_gasodutos_transporte "108 linhas"
        uf_mes bd_anp_pocos_confidenciais "606 linhas"
        uf_mes bd_anp_pocos_publicos "30.6k linhas"
        uf_mes bd_anp_pocos_sirgas "31.3k linhas"
        sem_chave bd_anp_poligono_presal_plsirgas "1 linhas"
        mun_uf_cnpj_cpf bd_anp_postos_combustiveis "39.1k linhas"
        mun_uf bd_anp_ppgn "14 linhas"
        mun_uf bd_anp_produtores_de_solventes "3 linhas"
        mun_uf bd_anp_refinarias_sirgas "17 linhas"
        sem_chave bd_anp_setores_maritimos "135 linhas"
        sem_chave bd_anp_setores_terra "64 linhas"
        mun_uf bd_anp_terminais_gnl "7 linhas"
        mun_uf bd_anp_terminaisliq "137 linhas"
        mun_uf bd_anp_upgn "30 linhas"
        mun_uf bd_anp_usinas_de_biodiesel "59 linhas"
        mun_uf bd_anp_usinas_de_biometano "21 linhas"
        mun_uf bd_anp_usinas_de_etanol "374 linhas"
        sem_chave geoanp_10_rodada_de_licitacoes_de_blocos "54 linhas"
        sem_chave geoanp_10_rodada_de_licitacoes_de_blocos_b "54 linhas"
        sem_chave geoanp_11_rodada_de_licitacoes_de_blocos "142 linhas"
        sem_chave geoanp_12_rodada_de_licitacoes_de_blocos "72 linhas"
        sem_chave geoanp_13_rodada_de_licitacoes_de_blocos "37 linhas"
        sem_chave geoanp_14a_rodada_de_licitacoes_de_blocos "37 linhas"
        sem_chave geoanp_15a_rodada_de_licitacoes_de_blocos "22 linhas"
        sem_chave geoanp_16a_rodada_de_licitacoes_de_blocos "12 linhas"
        sem_chave geoanp_17a_rodada_de_licitacoes_de_blocos "5 linhas"
        sem_chave geoanp_1_rodada_de_licitacoes_de_blocos_ofer "27 linhas"
        sem_chave geoanp_1a_rodada_de_licitacoes_de_blocos "12 linhas"
        sem_chave geoanp_1deg_rodada_excedentes_da_cessao_onerosa "2 linhas"
        sem_chave geoanp_2a_rodada_de_licitacoes_de_blocos "21 linhas"
        sem_chave geoanp_2a_rodada_de_licitacoes_de_blocos_ofer "23 linhas"
        sem_chave geoanp_2deg_rodada_excedentes_da_cessao_onerosa "2 linhas"
        sem_chave geoanp_3a_rodada_de_licitacoes_de_blocos "34 linhas"
        sem_chave geoanp_4a_rodada_de_licitacoes_de_blocos "21 linhas"
        sem_chave geoanp_5_rodada_de_licitacoes_de_blocos "101 linhas"
        sem_chave geoanp_5a_rodada_de_licitacoes_de_blocos "101 linhas"
        sem_chave geoanp_5a_rodada_de_licitacoes_de_blocos_teste "101 linhas"
        sem_chave geoanp_6_rodada_de_licitacoes_de_blocos "154 linhas"
        sem_chave geoanp_7_rodada_de_licitacoes_de_blocos "251 linhas"
        sem_chave geoanp_9a_rodada_de_licitacoes_de_blocos "117 linhas"
        sem_chave geoanp_blocos_arrematados_opc_4deg_ciclo "192 linhas"
        sem_chave geoanp_blocos_arrematados_opc_5deg_ciclo "34 linhas"
        sem_chave geoanp_blocos_arrematados_opc_6deg_ciclo "49 linhas"
        sem_chave geoanp_blocos_arrematados_opp_2deg_ciclo "1 linhas"
        sem_chave geoanp_blocos_arrematados_opp_3deg_ciclo "5 linhas"
        sem_chave geoanp_blocos_arrematados_opp_4deg_ciclo "7 linhas"
        sem_chave geoanp_blocos_em_audiencia_publica_oferta_permanente_de_partilha "23 linhas"
        sem_chave geoanp_blocos_em_estudo_oferta_permanente "1.6k linhas"
        sem_chave geoanp_blocos_exploratorios_devolvidos "1.2k linhas"
        sem_chave geoanp_blocos_judicializados "129 linhas"
        sem_chave geoanp_blocos_ofertados_lveco1 "4 linhas"
        sem_chave geoanp_blocos_ofertados_lveco2 "2 linhas"
        sem_chave geoanp_blocos_ofertados_opc_1deg_ciclo "273 linhas"
        sem_chave geoanp_blocos_ofertados_opc_2deg_ciclo "327 linhas"
        sem_chave geoanp_blocos_ofertados_opc_3deg_ciclo "379 linhas"
        sem_chave geoanp_blocos_ofertados_opc_4deg_ciclo "602 linhas"
        sem_chave geoanp_blocos_ofertados_opp1_ciclo "11 linhas"
        sem_chave geoanp_blocos_ofertados_opp_2deg_ciclo "6 linhas"
        sem_chave geoanp_blocos_ofertados_r10 "130 linhas"
        sem_chave geoanp_blocos_ofertados_r11 "289 linhas"
        sem_chave geoanp_blocos_ofertados_r12 "240 linhas"
        sem_chave geoanp_blocos_ofertados_r13 "266 linhas"
        sem_chave geoanp_blocos_ofertados_r14 "287 linhas"
        sem_chave geoanp_blocos_ofertados_r15 "68 linhas"
        sem_chave geoanp_blocos_ofertados_r16 "36 linhas"
        sem_chave geoanp_blocos_ofertados_r17 "92 linhas"
        sem_chave geoanp_blocos_ofertados_r3 "53 linhas"
        sem_chave geoanp_blocos_ofertados_r4 "54 linhas"
        sem_chave geoanp_blocos_ofertados_r5 "908 linhas"
        sem_chave geoanp_blocos_ofertados_r6 "913 linhas"
        sem_chave geoanp_blocos_ofertados_r7 "1.1k linhas"
        sem_chave geoanp_blocos_ofertados_r9 "271 linhas"
        sem_chave geoanp_campos_de_producao_devolvidos "141 linhas"
        mun_uf geoanp_centrais_petroquimicas "4 linhas"
        mun_uf geoanp_formuladores_de_combustiveis "2 linhas"
        sem_chave geoanp_gasodutos_de_escoamento "33 linhas"
        sem_chave geoanp_gasodutos_de_transporte "108 linhas"
        sem_chave geoanp_nao_sismico "767 linhas"
        sem_chave geoanp_oferta_permanente_de_concessao_1deg_ciclo "33 linhas"
        sem_chave geoanp_oferta_permanente_de_concessao_2deg_ciclo "17 linhas"
        sem_chave geoanp_oferta_permanente_de_concessao_3deg_ciclo "59 linhas"
        sem_chave geoanp_oferta_permanente_de_partilha_de_producao_1deg_ciclo "4 linhas"
        uf geoanp_oleodutos_de_escoamento "320 linhas"
        sem_chave geoanp_oleodutos_de_transferencia "136 linhas"
        sem_chave geoanp_oleodutos_de_transporte "59 linhas"
        sem_chave geoanp_opc_areas_am_em_estudo "5 linhas"
        sem_chave geoanp_opc_areas_am_ofertadas_6o_ciclo "5 linhas"
        sem_chave geoanp_opc_areas_com_acumulacoes_marginais_disponiveis_no_edital "5 linhas"
        sem_chave geoanp_opc_blocos_em_oferta "490 linhas"
        sem_chave geoanp_opc_blocos_ofertados_5deg_ciclo "172 linhas"
        sem_chave geoanp_opc_blocos_ofertados_6o_ciclo "308 linhas"
        sem_chave geoanp_opc_setores_em_estudo "92 linhas"
        sem_chave geoanp_opc_setores_em_oferta "38 linhas"
        sem_chave geoanp_opc_setores_ofertados_5deg_ciclo "16 linhas"
        sem_chave geoanp_opc_setores_ofertados_6o_ciclo "22 linhas"
        sem_chave geoanp_opp_blocos_em_estudo "3 linhas"
        sem_chave geoanp_opp_blocos_ofertados_3o_ciclo "7 linhas"
        sem_chave geoanp_opp_blocos_ofertados_4o_ciclo "13 linhas"
        sem_chave geoanp_pad "26 linhas"
        mun_uf_cnpj_cpf geoanp_postos_de_combustivel "39.1k linhas"
        mun_uf geoanp_refinarias "17 linhas"
        sem_chave geoanp_rodada_zero_de_licitacoes_de_blocos "115 linhas"
        sem_chave geoanp_rodada_zero_de_licitacoes_de_blocos_ofert "115 linhas"
        sem_chave geoanp_seismic2d_all "2.4k linhas"
        sem_chave geoanp_setores_maritimos "135 linhas"
        sem_chave geoanp_setores_terrestres "64 linhas"
        sem_chave geoanp_sismica_3d "3.8k linhas"
        sem_chave geoanp_sismica_3d_old "3.8k linhas"
        mun_uf geoanp_terminais_gnl "7 linhas"
        mun geoanp_terminais_limite "55 linhas"
        mun_uf geoanp_unidade_de_processamento_de_gas_natural "36 linhas"
        sem_chave geoanp_unidade_de_producao "183 linhas"
        mun_uf geoanp_usinas_de_biodiesel "59 linhas"
        mun_uf geoanp_usinas_de_biometano "21 linhas"
        mun_uf geoanp_usinas_de_etanol "374 linhas"
        sem_chave geoanp_well_all "30.1k linhas"
        sem_chave geoanp_well_shp_geoanp "30.1k linhas"
        sem_chave sisroc_bacias_gishub_db "72 linhas"
        sem_chave sisroc_basin_shp_geoanp "72 linhas"
        sem_chave sisroc_basin_view "35 linhas"
        sem_chave sisroc_basin_view_geoanp_old "35 linhas"
        sem_chave sisroc_block_shp_geoanp "408 linhas"
        sem_chave sisroc_bloco_view "308 linhas"
        sem_chave sisroc_bloco_view_geoanp "308 linhas"
        sem_chave sisroc_campo_view "438 linhas"
        sem_chave sisroc_campo_view_geoanp "438 linhas"
        sem_chave sisroc_campo_view_geoanp_old "438 linhas"
        uf sisroc_campos_gishub_db "427 linhas"
        sem_chave sisroc_estado_view "27 linhas"
        sem_chave sisroc_estado_view_geoanp "27 linhas"
        sem_chave sisroc_field_shp_geoanp "432 linhas"
        cid sisroc_naosismico_view_geoanp "726 linhas"
        cid_mes sisroc_pocos_gishub_db "31.3k linhas"
        sem_chave sisroc_presal_shp_geoanp "1 linhas"
        cid sisroc_sismica2d_view_geoanp "2.4k linhas"
        cid sisroc_sismica3d_view_geoanp "3.8k linhas"
        sem_chave sisroc_survey_shape "3 linhas"
        sem_chave sisroc_survey_shape_geoanp "3 linhas"
        sem_chave sisroc_well_view "28.6k linhas"
        cid sisroc_well_view2 "31.3k linhas"
        cid sisroc_well_view_geoanp "31.3k linhas"
        sem_chave sisroc_well_view_geoanp_old "28.6k linhas"
    }
```

**3/8**

```mermaid
erDiagram
    EMPRESA_CNPJ ||--o{ br_anp_precos_combustiveis : "cnpj_revenda"
    MUNICIPIO ||--o{ br_anp_precos_combustiveis : "id_municipio"
    UF ||--o{ br_anp_precos_combustiveis : "sigla_uf"
    UF ||..o{ br_anp_producao : "uf +1"
    CEP ||--o{ br_bcb_agencia : "cep"
    EMPRESA_CNPJ ||--o{ br_bcb_agencia : "cnpj +3"
    MUNICIPIO ||..o{ br_bcb_agencia : "municipio +2"
    UF ||..o{ br_bcb_agencia : "uf +1"
    EMPRESA_CNPJ ||--o{ br_bcb_estban : "cnpj_basico +1"
    MUNICIPIO ||--o{ br_bcb_estban : "id_municipio"
    UF ||--o{ br_bcb_estban : "sigla_uf"
    EMPRESA_CNPJ ||--o{ br_bcb_ifdata : "cnpj_instituicao_lider"
    MUNICIPIO ||--o{ br_bcb_ifdata : "id_municipio"
    UF ||--o{ br_bcb_ifdata : "sigla_uf"
    MUNICIPIO ||..o{ br_bcb_pix_municipio : "Municipio +2"
    UF ||..o{ br_bcb_pix_municipio : "Estado"
    CNAE ||--o{ br_bcb_scrdata : "cnae_ocupacao"
    UF ||..o{ br_bcb_scrdata : "uf"
    EMPRESA_CNPJ ||--o{ br_bcb_sicor : "cnpj +6"
    FUNCAO_PROGRAMA ||--o{ br_bcb_sicor : "id_programa"
    MUNICIPIO ||--o{ br_bcb_sicor : "id_municipio"
    PESSOA_CPF ||--o{ br_bcb_sicor : "cpf +2"
    UF ||--o{ br_bcb_sicor : "sigla_uf"
    MUNICIPIO ||--o{ br_bndes_desembolsos : "id_municipio"
    UF ||--o{ br_bndes_desembolsos : "sigla_uf"
    CID10 ||..o{ br_bndes_operacoes_contratadas : "categoria"
    EMPRESA_CNPJ ||--o{ br_bndes_operacoes_contratadas : "cnpj_cliente +3"
    MUNICIPIO ||--o{ br_bndes_operacoes_contratadas : "id_municipio"
    UF ||--o{ br_bndes_operacoes_contratadas : "sigla_uf"
    EMPRESA_CNPJ ||--o{ br_brasilio_holdings : "cnpj +1"
    UF ||..o{ br_caixa_sinapi : "uf"
    MUNICIPIO ||--o{ br_clp_ranking_competitividade : "id_municipio"
    UF ||--o{ br_clp_ranking_competitividade : "sigla_uf"
    br_anp_precos_combustiveis {
        mun_uf_cnpj_ano microdados "16.9M linhas"
    }
    br_anp_producao {
        uf_ano_mes gas_natural_consumo_proprio_estado "7k linhas"
        uf_ano_mes gas_natural_disponivel_estado "7k linhas"
        uf_ano_mes gas_natural_queima_perda_estado "7k linhas"
        uf_ano_mes gas_natural_reinjecao_estado "7k linhas"
        uf_ano_mes poco_mes "2.3M linhas"
        uf_ano_mes producao_gas_natural_estado "7.8k linhas"
        uf_ano_mes producao_lgn_estado "3.6k linhas"
        uf_ano_mes producao_petroleo_estado "7.9k linhas"
    }
    br_bcb_agencia {
        mun_uf_cep_cnpj_ano_mes agencia "4.1M linhas"
        mun_uf_cep_cnpj agencia_olinda "40.7k linhas"
    }
    br_bcb_desenrola {
        sem_chave dados "14.1k linhas"
    }
    br_bcb_estban {
        mun_uf_cnpj_ano_mes agencia "443.8M linhas"
        sem_chave dicionario "114 linhas"
        mun_uf_cnpj_ano_mes municipio "335.2M linhas"
    }
    br_bcb_ifdata {
        mun_uf_cnpj_ano_mes cadastro "512.9k linhas"
        ano_mes coluna "48.5k linhas"
        sem_chave dicionario "56 linhas"
        mun_ano_mes instituicao "440.4k linhas"
        ano_mes relatorio "54.7M linhas"
    }
    br_bcb_pix_municipio {
        mun_uf_ano transacoes "401k linhas"
    }
    br_bcb_ptax {
        sem_chave cotacao_dolar_dia "10.5k linhas"
        sem_chave cotacao_moeda_dia "796.2k linhas"
        sem_chave moedas "10 linhas"
    }
    br_bcb_scrdata {
        uf_cnae dados "43.7M linhas"
    }
    br_bcb_sgs {
        sem_chave series "35.9k linhas"
    }
    br_bcb_sicor {
        sem_chave dicionario "573 linhas"
        sem_chave empreendimento "3.3k linhas"
        sem_chave fonte_recurso "37 linhas"
        cnpj instituicao_financeira "650 linhas"
        ano_mes liberacao "22.4M linhas"
        uf_cnpj_funcprog_ano_mes operacao "30.1M linhas"
        ano_mes operacoes_desclassificadas "16.1k linhas"
        cnpj_cpf_ano_mes proagro_complemento_cop "1M linhas"
        cnpj_cpf_ano_mes proagro_complemento_rcp "857.5k linhas"
        ano_mes proagro_cop "1M linhas"
        ano_mes proagro_parcela "13.5M linhas"
        ano_mes proagro_rcp "857.5k linhas"
        ano_mes proagro_rcp_gleba "1.8M linhas"
        ano_mes proagro_sumula_julgamento "845.2k linhas"
        mun_cnpj_ano_mes recurso_publico_complemento_operacao "23M linhas"
        cnpj_cpf_funcprog_ano_mes recurso_publico_cooperado "164.3k linhas"
        ano_mes recurso_publico_gleba "7.3M linhas"
        cnpj_cpf_ano_mes recurso_publico_mutuario "17.9M linhas"
        cnpj_cpf_ano_mes recurso_publico_propriedade "26.6M linhas"
        ano_mes saldo "673.8M linhas"
    }
    br_bndes_desembolsos {
        mun_uf_ano_mes mensal "3.8M linhas"
    }
    br_bndes_operacoes_contratadas {
        mun_uf_ano operacoes_administracao_publica "4.7k linhas"
        uf_cnpj_cid_ano operacoes_exportacao_bens "2.4k linhas"
        uf_cnpj_cid_ano operacoes_exportacao_servicos "652 linhas"
        mun_uf_cnpj_ano operacoes_indiretas_automaticas "2.4M linhas"
        mun_uf_cnpj_ano operacoes_nao_automaticas "23.9k linhas"
        mun_uf_cnpj_ano operacoes_pre_embarque "7.7k linhas"
    }
    br_brasilio_holdings {
        cnpj holdings "515.2k linhas"
    }
    br_caixa_sinapi {
        uf_mes insumos "2.3M linhas"
    }
    br_caixa_sorteios {
        sem_chave megasena "18.6k linhas"
    }
    br_clp_ranking_competitividade {
        mun_uf_ano nota_geral_municipio "7.1k linhas"
        uf_ano nota_geral_uf "3.6k linhas"
    }
```

**4/8**

```mermaid
erDiagram
    MUNICIPIO ||--o{ br_conab_mercado : "id_municipio +2"
    UF ||--o{ br_conab_mercado : "sigla_uf +2"
    CEP ||--o{ br_cvm_administradores_carteira : "cep"
    EMPRESA_CNPJ ||--o{ br_cvm_administradores_carteira : "cnpj"
    MUNICIPIO ||..o{ br_cvm_administradores_carteira : "municipio"
    UF ||--o{ br_cvm_administradores_carteira : "sigla_uf"
    br_conab_mercado {
        mun_uf_ano_mes ceasa_comercializacao_mes "1.7M linhas"
        mun_uf ceasa_preco_dia "1M linhas"
        mun_uf_ano_mes custo_producao "4.2k linhas"
        mun_uf_ano_mes preco_municipio_mes "118.3k linhas"
        mun_uf_ano_mes preco_municipio_semana "529.5k linhas"
        uf_ano_mes preco_regiao_imediata_mes "11.1k linhas"
        uf_ano_mes preco_regiao_imediata_semana "49.9k linhas"
        uf_ano_mes preco_uf_mes "40.4k linhas"
        uf_ano_mes preco_uf_semana "261.5k linhas"
    }
    br_cvm_administradores_carteira {
        sem_chave pessoa_fisica "6.7k linhas"
        mun_uf_cep_cnpj pessoa_juridica "3k linhas"
        cnpj responsavel "6.8k linhas"
    }
```

**5/8**

```mermaid
erDiagram
    EMPRESA_CNPJ ||..o{ br_cvm_cia_aberta : "CNPJ +12"
    MUNICIPIO ||..o{ br_cvm_cia_aberta : "Municipio +1"
    PESSOA_CPF ||..o{ br_cvm_cia_aberta : "CPF +9"
    UF ||..o{ br_cvm_cia_aberta : "UF"
    br_cvm_cia_aberta {
        uf_cnpj cadastro "2.7k linhas"
        cnpj cgvn_documentos "3k linhas"
        cnpj cgvn_praticas "157.4k linhas"
        cnpj dfp_bpa_con "824.2k linhas"
        cnpj dfp_bpa_ind "1.4M linhas"
        cnpj dfp_bpp_con "1.4M linhas"
        cnpj dfp_bpp_ind "2.3M linhas"
        cnpj dfp_composicao_capital "4.4k linhas"
        cnpj dfp_dfc_md_con "8.6k linhas"
        cnpj dfp_dfc_md_ind "13.2k linhas"
        cnpj dfp_dfc_mi_con "615.9k linhas"
        cnpj dfp_dfc_mi_ind "857k linhas"
        cnpj dfp_dmpl_con "3.1M linhas"
        cnpj dfp_dmpl_ind "3.7M linhas"
        cnpj dfp_documentos "14k linhas"
        cnpj dfp_dra_con "88.4k linhas"
        cnpj dfp_dra_ind "95.3k linhas"
        cnpj dfp_dre_con "451.3k linhas"
        cnpj dfp_dre_ind "698.1k linhas"
        cnpj dfp_dva_con "546.4k linhas"
        cnpj dfp_dva_ind "889.8k linhas"
        cnpj dfp_parecer "52.4k linhas"
        cnpj_cpf fca_auditor "14.4k linhas"
        cnpj fca_canal_divulgacao "25k linhas"
        cnpj fca_departamento_acionistas "7.8k linhas"
        cnpj fca_documentos "25.8k linhas"
        uf_cnpj_cpf fca_dri "14.3k linhas"
        cnpj fca_endereco "23.3k linhas"
        cnpj fca_escriturador "8.4k linhas"
        cnpj_mes fca_geral "11.6k linhas"
        cnpj fca_pais_estrangeiro_negociacao "1.7k linhas"
        cnpj fca_valor_mobiliario "13.1k linhas"
        cnpj fre_acao_entregue "5k linhas"
        cnpj fre_administrador_declaracao_genero "13.8k linhas"
        cnpj fre_administrador_declaracao_raca "13.8k linhas"
        cnpj_cpf fre_administrador_membro_conselho_fiscal "144.9k linhas"
        cnpj fre_administrador_pcd "7.8k linhas"
        mun_uf_cnpj fre_ativo_imobilizado "125k linhas"
        cnpj fre_ativo_intangivel "174.7k linhas"
        cnpj_cpf fre_auditor "19.9k linhas"
        uf_cnpj_cpf fre_auditor_responsavel "18.5k linhas"
        cnpj fre_capital_social "45.7k linhas"
        cnpj fre_capital_social_aumento "32k linhas"
        cnpj fre_capital_social_aumento_classe_acao "2.1k linhas"
        cnpj fre_capital_social_classe_acao "6.9k linhas"
        cnpj fre_capital_social_desdobramento "2.7k linhas"
        cnpj fre_capital_social_desdobramento_classe_acao "453 linhas"
        cnpj fre_capital_social_reducao "1.9k linhas"
        cnpj fre_capital_social_reducao_classe_acao "109 linhas"
        cnpj fre_capital_social_titulo_conversivel "469 linhas"
        cnpj fre_direito_acao "10.8k linhas"
        cnpj fre_distribuicao_capital "11.4k linhas"
        cnpj fre_distribuicao_capital_classe_acao "4.4k linhas"
        cnpj fre_distribuicao_dividendos "16.3k linhas"
        cnpj fre_distribuicao_dividendos_classe_acao "41.9k linhas"
        cnpj fre_documentos "73.5k linhas"
        cnpj fre_empregado_local_declaracao_genero "12.4k linhas"
        cnpj fre_empregado_local_declaracao_raca "12.4k linhas"
        cnpj fre_empregado_local_faixa_etaria "12.4k linhas"
        cnpj fre_empregado_pcd "2.3k linhas"
        cnpj fre_empregado_posicao_declaracao_genero "4.1k linhas"
        cnpj fre_empregado_posicao_declaracao_raca "4.1k linhas"
        cnpj fre_empregado_posicao_faixa_etaria "4.1k linhas"
        cnpj fre_empregado_posicao_local "4.1k linhas"
        cnpj fre_endividamento "9.7k linhas"
        cnpj fre_grupo_economico_reestruturacao "11.1k linhas"
        cnpj fre_historico_emissor "8.6k linhas"
        cnpj fre_informacao_financeira "167.5k linhas"
        cnpj_cpf fre_membro_comite "58.4k linhas"
        cnpj fre_mercado_estrangeiro "885 linhas"
        cnpj fre_obrigacao "16.3k linhas"
        cnpj fre_outro_valor_mobiliario "41.8k linhas"
        mun_cnpj fre_participacao_sociedade "76.2k linhas"
        cnpj fre_participacao_sociedade_valorizacao_acao "203.1k linhas"
        cnpj fre_plano_recompra "3.9k linhas"
        cnpj fre_plano_recompra_classe_acao "4.5k linhas"
        cnpj fre_politica_negociacao "4.8k linhas"
        cnpj fre_politica_negociacao_cargo "9.5k linhas"
        cnpj_cpf fre_posicao_acionaria "425.5k linhas"
        cnpj fre_posicao_acionaria_classe_acao "54.1k linhas"
        cnpj_cpf fre_relacao_familiar "20.8k linhas"
        cnpj_cpf fre_relacao_subordinacao "150.2k linhas"
        cnpj fre_remuneracao_acao "6.2k linhas"
        cnpj fre_remuneracao_maxima_minima_media "50.8k linhas"
        cnpj fre_remuneracao_total_orgao "86.5k linhas"
        cnpj fre_remuneracao_variavel "14.9k linhas"
        cnpj fre_responsavel "20k linhas"
        cnpj fre_titular_valor_mobiliario "2.9k linhas"
        cnpj fre_titulo_exterior "1.9k linhas"
        cnpj fre_transacao_parte_relacionada "173.1k linhas"
        cnpj fre_valor_mobiliario_tesouraria_movimentacao "6.6k linhas"
        cnpj fre_valor_mobiliario_tesouraria_ultimo_exercicio "7.7k linhas"
        cnpj fre_volume_valor_mobiliario "64.7k linhas"
        cnpj ipe_documentos "750.1k linhas"
        cnpj itr_bpa_con "2.4M linhas"
        cnpj itr_bpa_ind "4.1M linhas"
        cnpj itr_bpp_con "4M linhas"
        cnpj itr_bpp_ind "6.8M linhas"
        cnpj itr_composicao_capital "14.3k linhas"
        cnpj itr_dfc_md_con "21.1k linhas"
        cnpj itr_dfc_md_ind "29.3k linhas"
        cnpj itr_dfc_mi_con "1.6M linhas"
        cnpj itr_dfc_mi_ind "2.3M linhas"
        cnpj itr_dmpl_con "8.1M linhas"
        cnpj itr_dmpl_ind "10.3M linhas"
        cnpj itr_documentos "35.9k linhas"
        cnpj itr_dra_con "396k linhas"
        cnpj itr_dra_ind "435.3k linhas"
        cnpj itr_dre_con "2.1M linhas"
        cnpj itr_dre_ind "3.4M linhas"
        cnpj itr_dva_con "1.5M linhas"
        cnpj itr_dva_ind "2.6M linhas"
        cnpj itr_parecer "95.1k linhas"
        cnpj recompra_acoes "1.9k linhas"
        cnpj recompra_acoes_intermediarios "4.3k linhas"
        sem_chave recompra_acoes_quantidades "2.4k linhas"
        cnpj vlmo_con "420.4k linhas"
        cnpj vlmo_documentos "43.2k linhas"
    }
```

**6/8**

```mermaid
erDiagram
    CNAE ||..o{ br_cvm_fundos : "id_subclasse"
    EMPRESA_CNPJ ||--o{ br_cvm_fundos : "cnpj_admin +10"
    PAIS ||..o{ br_cvm_fundos : "pais"
    PESSOA_CPF ||..o{ br_cvm_fundos : "CPF_CNPJ_GESTOR +9"
    EMPRESA_CNPJ ||--o{ br_cvm_oferta_publica_distribuicao : "cnpj_lider +2"
    MUNICIPIO ||..o{ br_cvm_oferta_publica_distribuicao : "data_comunicado +1"
    UF ||..o{ br_datahackers_state_data : "p1_i_1"
    MUNICIPIO ||--o{ br_firjan_ifgf : "id_municipio"
    UF ||--o{ br_firjan_ifgf : "sigla_uf"
    CID10 ||..o{ br_ibge_inpc : "categoria"
    MUNICIPIO ||--o{ br_ibge_inpc : "id_municipio"
    UF ||--o{ br_ibge_inpc : "sigla_uf"
    CID10 ||..o{ br_ibge_ipca : "categoria"
    MUNICIPIO ||--o{ br_ibge_ipca : "id_municipio"
    UF ||--o{ br_ibge_ipca : "sigla_uf"
    br_cvm_fundos {
        cnpj balancete "316.6M linhas"
        cnpj cadastro_historico_admin "85.8k linhas"
        cnpj cadastro_historico_auditor "104.2k linhas"
        cnpj cadastro_historico_classe "62.1k linhas"
        cnpj cadastro_historico_condom "63.7k linhas"
        cnpj cadastro_historico_controlador "72.2k linhas"
        cnpj cadastro_historico_custodiante "73k linhas"
        cnpj cadastro_historico_denom_comerc "81.1k linhas"
        cnpj cadastro_historico_denom_social "152.4k linhas"
        cnpj cadastro_historico_diretor_resp "179k linhas"
        cnpj cadastro_historico_exclusivo "65.4k linhas"
        cnpj cadastro_historico_exerc_social "507.4k linhas"
        cnpj cadastro_historico_fic "64.5k linhas"
        cnpj_cpf cadastro_historico_gestor "99.8k linhas"
        cnpj cadastro_historico_publico_alvo "43k linhas"
        cnpj cadastro_historico_rentab "60.2k linhas"
        cnpj cadastro_historico_sit "145.7k linhas"
        cnpj cadastro_historico_taxa_adm "87.8k linhas"
        cnpj cadastro_historico_taxa_perfm "43.6k linhas"
        cnpj cadastro_historico_trib_lprazo "56.5k linhas"
        cnpj carteira_blc_1 "2M linhas"
        cnpj_cnae carteira_blc_2 "6.8M linhas"
        cnpj carteira_blc_3 "11.3k linhas"
        cnpj carteira_blc_4 "10.8M linhas"
        cnpj carteira_blc_5 "3.1M linhas"
        cnpj_cpf carteira_blc_6 "474.4k linhas"
        cnpj_pais carteira_blc_7 "3M linhas"
        cnpj_cpf carteira_blc_8 "10M linhas"
        cnpj carteira_confid "187.2k linhas"
        cnpj_cpf_pais carteira_fie "447.7k linhas"
        cnpj carteira_fie_confid "1.8k linhas"
        cnpj carteira_pl "1.2M linhas"
        cnpj extrato "149.5k linhas"
        cnpj_cpf fundos "46.8k linhas"
        cnpj_cnae informe_diario "81.5M linhas"
        cnpj_cpf perfil_mensal "2M linhas"
        cnpj registro_classe "36.8k linhas"
        cnpj_cpf registro_fundo "90.5k linhas"
        sem_chave registro_subclasse "10.3k linhas"
    }
    br_cvm_oferta_publica_distribuicao {
        mun_cnpj dia "64.2k linhas"
    }
    br_datahackers_state_data {
        uf microdados "4.3k linhas"
    }
    br_fgv_igp {
        ano_mes igp_10_mes "398 linhas"
        ano igp_di_ano "82 linhas"
        ano_mes igp_di_mes "994 linhas"
        ano igp_m_ano "37 linhas"
        ano_mes igp_m_mes "449 linhas"
        ano igp_og_ano "53 linhas"
        ano_mes igp_og_mes "652 linhas"
    }
    br_fipe_veiculos {
        sem_chave precos "11.5k linhas"
    }
    br_firjan_ifgf {
        mun_uf_ano ranking "55.7k linhas"
    }
    br_ibge_inpc {
        ano_mes mes_brasil "572 linhas"
        cid_ano_mes mes_categoria_brasil "36.7k linhas"
        mun_uf_cid_ano_mes mes_categoria_municipio "319.2k linhas"
        uf_cid_ano_mes mes_categoria_rm "366.5k linhas"
    }
    br_ibge_ipca {
        ano_mes mes_brasil "563 linhas"
        cid_ano_mes mes_categoria_brasil "37.5k linhas"
        mun_uf_cid_ano_mes mes_categoria_municipio "327.7k linhas"
        uf_cid_ano_mes mes_categoria_rm "374.7k linhas"
    }
```

**7/8**

```mermaid
erDiagram
    CID10 ||..o{ br_ibge_ipca15 : "categoria"
    MUNICIPIO ||--o{ br_ibge_ipca15 : "id_municipio"
    UF ||--o{ br_ibge_ipca15 : "sigla_uf"
    MUNICIPIO ||--o{ br_ibge_pam : "id_municipio"
    UF ||--o{ br_ibge_pam : "sigla_uf"
    MUNICIPIO ||--o{ br_ibge_pevs : "id_municipio"
    MUNICIPIO ||--o{ br_ibge_pib : "id_municipio"
    UF ||--o{ br_ibge_pib : "sigla_uf +1"
    MUNICIPIO ||--o{ br_ibge_ppm : "id_municipio"
    UF ||--o{ br_ibge_ppm : "sigla_uf"
    MUNICIPIO ||--o{ br_mapa_psr : "id_municipio"
    UF ||--o{ br_mapa_psr : "sigla_uf"
    MUNICIPIO ||--o{ br_mapa_zarc : "id_municipio"
    UF ||--o{ br_mapa_zarc : "sigla_uf"
    MUNICIPIO ||--o{ br_mc_indicadores : "id_municipio"
    CBO ||--o{ br_me_caged : "cbo_2002 +2"
    CID10 ||..o{ br_me_caged : "categoria"
    CNAE ||--o{ br_me_caged : "cnae_2_subclasse +4"
    MUNICIPIO ||--o{ br_me_caged : "id_municipio +1"
    UF ||--o{ br_me_caged : "sigla_uf"
    CNAE ||..o{ br_me_clima_organizacional : "subclasse"
    CNAE ||--o{ br_me_cno : "cnae_2"
    CEP ||--o{ br_me_cnpj : "cep"
    CNAE ||--o{ br_me_cnpj : "cnae_fiscal_principal +1"
    EMPRESA_CNPJ ||--o{ br_me_cnpj : "cnpj +3"
    MUNICIPIO ||--o{ br_me_cnpj : "id_municipio +1"
    PAIS ||--o{ br_me_cnpj : "id_pais"
    PESSOA_CPF ||--o{ br_me_cnpj : "cpf_representante_legal"
    UF ||--o{ br_me_cnpj : "sigla_uf"
    MUNICIPIO ||--o{ br_me_comex_stat : "id_municipio"
    NCM_SH ||--o{ br_me_comex_stat : "id_ncm +1"
    PAIS ||--o{ br_me_comex_stat : "sigla_pais_iso3 +1"
    UF ||--o{ br_me_comex_stat : "sigla_uf +1"
    CBO ||--o{ br_me_rais : "cbo_2002 +1"
    CEP ||--o{ br_me_rais : "cep"
    CNAE ||--o{ br_me_rais : "cnae_2_subclasse +2"
    MUNICIPIO ||--o{ br_me_rais : "id_municipio +1"
    UF ||--o{ br_me_rais : "sigla_uf"
    CNAE ||--o{ br_me_rais_identificada : "cnae_fiscal_principal"
    EMPRESA_CNPJ ||--o{ br_me_rais_identificada : "cnpj_basico +1"
    MUNICIPIO ||--o{ br_me_rais_identificada : "id_municipio"
    UF ||--o{ br_me_rais_identificada : "sigla_uf"
    br_ibge_ipca15 {
        ano_mes mes_brasil "319 linhas"
        cid_ano_mes mes_categoria_brasil "36.7k linhas"
        mun_uf_cid_ano_mes mes_categoria_municipio "73.3k linhas"
        uf_cid_ano_mes mes_categoria_rm "329.9k linhas"
    }
    br_ibge_ipp {
        ano_mes mes_categoria_economica "775 linhas"
        ano_mes mes_grupo_industrial "2.2k linhas"
        ano_mes mes_industria_atividade "4.7k linhas"
        ano_mes mes_industria_extrativa "155 linhas"
        ano_mes mes_industria_geral "155 linhas"
        ano_mes mes_industria_transformacao "203 linhas"
    }
    br_ibge_pam {
        mun_uf_ano lavoura_permanente "11M linhas"
        mun_uf_ano lavoura_temporaria "9.6M linhas"
    }
    br_ibge_pevs {
        mun_ano producao_extracao_vegetal "474.3k linhas"
        mun_ano producao_silvicultura "102.3k linhas"
    }
    br_ibge_pib {
        ano brasil_antigo "14 linhas"
        ano contas_nacionais "24k linhas"
        uf_ano gini "520 linhas"
        mun_ano municipio "122.5k linhas"
        mun_ano municipio_antigo "77.9k linhas"
        ano regiao_antigo "70 linhas"
        uf_ano uf "513 linhas"
        uf_ano uf_antigo "378 linhas"
    }
    br_ibge_ppm {
        mun_uf_ano efetivo_rebanhos "2M linhas"
        mun_uf_ano producao_aquicultura "117.3k linhas"
        mun_uf_ano producao_origem_animal "763k linhas"
        mun_uf_ano producao_pecuaria "257.3k linhas"
    }
    br_mapa_psr {
        mun_uf_ano apolice "1.7M linhas"
        sem_chave dicionario "37 linhas"
    }
    br_mapa_zarc {
        sem_chave dicionario "31 linhas"
        mun_uf tabua_risco "9.6M linhas"
    }
    br_mc_indicadores {
        mun_ano_mes transferencias_municipio "1.1M linhas"
    }
    br_me_caged {
        sem_chave dicionario "5.5k linhas"
        mun_uf_cnae_cbo_ano_mes microdados_antigos "438.6M linhas"
        mun_uf_cnae_cbo_ano_mes microdados_antigos_ajustes "29.4M linhas"
        mun_uf_cnae_cbo_cid_ano_mes microdados_movimentacao "292.8M linhas"
        mun_uf_cnae_cbo_cid_ano_mes microdados_movimentacao_excluida "703.3k linhas"
        mun_uf_cnae_cbo_cid_ano_mes microdados_movimentacao_fora_prazo "9.3M linhas"
    }
    br_me_clima_organizacional {
        cnae microdados "16.4k linhas"
    }
    br_me_cno {
        sem_chave dicionario "19 linhas"
        cnae microdados_cnae "911.4k linhas"
        sem_chave microdados_vinculo "109.4k linhas"
    }
    br_me_cnpj {
        sem_chave dicionario "853 linhas"
        cnpj_ano_mes empresas "71.1M linhas"
        cnpj empresas_historico "81.3M linhas"
        mun_uf_cep_cnpj_cnae_pais_ano_mes estabelecimentos "74.4M linhas"
        mun_uf_cep_cnpj_cnae_pais estabelecimentos_historico "199.5M linhas"
        cnpj simples "50.4M linhas"
        cnpj_cpf_pais_ano_mes socios "28.7M linhas"
        cnpj_cpf_pais socios_historico "35.5M linhas"
    }
    br_me_comex_stat {
        sem_chave dicionario "1.7k linhas"
        mun_uf_ncm_pais_ano_mes municipio_exportacao "22.8M linhas"
        mun_uf_ncm_pais_ano_mes municipio_importacao "35.3M linhas"
        uf_ncm_pais_ano_mes ncm_exportacao "32.2M linhas"
        uf_ncm_pais_ano_mes ncm_importacao "47.3M linhas"
    }
    br_me_exportadoras_importadoras {
        sem_chave dicionario "3 linhas"
    }
    br_me_rais {
        sem_chave dicionario "6.9k linhas"
        mun_uf_cep_cnae_ano microdados_estabelecimentos "245.3M linhas"
        mun_uf_cnae_cbo_ano_mes microdados_vinculos "2.2B linhas"
    }
    br_me_rais_identificada {
        mun_uf_cnpj_cnae_ano estabelecimentos "36.2M linhas"
    }
```

**8/8**

```mermaid
erDiagram
    UF ||--o{ br_mme_consumo_energia_eletrica : "sigla_uf"
    MUNICIPIO ||--o{ br_mme_luz_para_todos : "id_municipio"
    UF ||--o{ br_mme_luz_para_todos : "sigla_uf"
    MUNICIPIO ||--o{ br_rf_arrecadacao : "id_municipio"
    UF ||--o{ br_rf_arrecadacao : "sigla_uf"
    CEP ||--o{ br_rf_cafir : "cep"
    MUNICIPIO ||--o{ br_rf_cafir : "id_municipio"
    UF ||--o{ br_rf_cafir : "sigla_uf"
    CEP ||--o{ br_rf_cno : "cep"
    CID10 ||..o{ br_rf_cno : "categoria"
    CNAE ||--o{ br_rf_cno : "cnae_2_subclasse"
    MUNICIPIO ||--o{ br_rf_cno : "id_municipio"
    PAIS ||--o{ br_rf_cno : "id_pais"
    UF ||--o{ br_rf_cno : "sigla_uf"
    EMPRESA_CNPJ ||--o{ br_rf_dirpf : "cnpj_fundo"
    MUNICIPIO ||--o{ br_rf_dirpf : "id_municipio"
    UF ||..o{ br_rf_dirpf : "UF +1"
    MUNICIPIO ||--o{ br_rf_simples_estatisticas : "id_municipio +1"
    UF ||--o{ br_rf_simples_estatisticas : "sigla_uf"
    EMPRESA_CNPJ ||--o{ br_trase_supply_chain : "cnpj +1"
    MUNICIPIO ||..o{ br_trase_supply_chain : "municipality_id +4"
    PESSOA_CPF ||..o{ br_trase_supply_chain : "cnpj_cpf"
    UF ||..o{ br_trase_supply_chain : "state"
    br_me_sic {
        sem_chave dicionario "647 linhas"
        ano_mes transferencia "29.4k linhas"
    }
    br_mme_consumo_energia_eletrica {
        uf_ano_mes uf "38.9k linhas"
    }
    br_mme_luz_para_todos {
        mun_uf_ano_mes domicilios_atendidos "623.2k linhas"
        uf_ano_mes recursos_aplicados "424 linhas"
    }
    br_rf_arrecadacao {
        ano_mes cnae "2.5k linhas"
        ano_mes ir_ipi "408 linhas"
        mun_uf_ano_mes itr "516.4k linhas"
        ano_mes natureza_juridica "8.2k linhas"
        uf_ano_mes uf "7.9k linhas"
    }
    br_rf_cafir {
        sem_chave dicionario "30 linhas"
        mun_uf_cep imoveis_rurais "180M linhas"
    }
    br_rf_cno {
        cid areas "4.5M linhas"
        cid areas_historico "12.2M linhas"
        cnae cnaes "3.9M linhas"
        cnae cnaes_historico "4M linhas"
        sem_chave dicionario "40 linhas"
        mun_uf_cep_pais microdados "3.3M linhas"
        mun_uf_cep_pais microdados_historico "6.8M linhas"
        sem_chave vinculos "431.2k linhas"
        sem_chave vinculos_historico "4.3M linhas"
    }
    br_rf_dirpf {
        mun_uf_cnpj_ano fundos_habilitados "6.5k linhas"
        mun_uf_cnpj_ano repasses "28.9k linhas"
    }
    br_rf_simples_estatisticas {
        ano_mes eventos_mes "32.9k linhas"
        mun_uf optantes_municipio "4.3M linhas"
    }
    br_trase_supply_chain {
        mun beef "1.5M linhas"
        mun_uf beef_slaughterhouses "7.7k linhas"
        mun soy_beans "311.4k linhas"
        mun_uf_cnpj soy_beans_crushing_facilities "973 linhas"
        mun_uf soy_beans_refining_facilities "504 linhas"
        mun_uf_cnpj_cpf soy_beans_storage_facilities "3.2k linhas"
        mun_uf_cnpj_cpf soy_beans_storage_facilities_original "3.2k linhas"
    }
```

## Governo, orçamento e compras

41 datasets · 187 tabelas

**1/4**

```mermaid
erDiagram
    CID10 ||..o{ br_ba_feiradesantana_camara_leis : "categoria"
    MUNICIPIO ||--o{ br_cgu_beneficios_cidadao : "id_municipio"
    PESSOA_CPF ||--o{ br_cgu_beneficios_cidadao : "cpf_favorecido +3"
    UF ||--o{ br_cgu_beneficios_cidadao : "sigla_uf"
    EMPRESA_CNPJ ||--o{ br_cgu_cartao_pagamento : "cnpj_cpf_favorecido"
    ORGAO ||--o{ br_cgu_cartao_pagamento : "codigo_orgao +1"
    PESSOA_CPF ||--o{ br_cgu_cartao_pagamento : "cpf_portador"
    UNIDADE_GESTORA ||--o{ br_cgu_cartao_pagamento : "codigo_unidade_gestora"
    MUNICIPIO ||--o{ br_cgu_dados_abertos : "id_municipio"
    UF ||--o{ br_cgu_dados_abertos : "sigla_uf"
    FUNCAO_PROGRAMA ||..o{ br_cgu_despesas_publicas : "nome_acao +4"
    MUNICIPIO ||..o{ br_cgu_despesas_publicas : "municipio +1"
    ORGAO ||--o{ br_cgu_despesas_publicas : "codigo_orgao +2"
    UF ||--o{ br_cgu_despesas_publicas : "sigla_uf"
    UNIDADE_GESTORA ||--o{ br_cgu_despesas_publicas : "codigo_unidade_gestora"
    MUNICIPIO ||--o{ br_cgu_ebt : "id_municipio"
    UF ||--o{ br_cgu_ebt : "sigla_uf"
    MUNICIPIO ||--o{ br_cgu_fef : "id_municipio"
    UF ||--o{ br_cgu_fef : "sigla_uf"
    MUNICIPIO ||..o{ br_cgu_garantia_safra : "nome_municipio +1"
    UF ||..o{ br_cgu_garantia_safra : "uf"
    EMPRESA_CNPJ ||--o{ br_cgu_gas_do_povo : "cnpj_estabelecimento"
    MUNICIPIO ||..o{ br_cgu_gas_do_povo : "nome_municipio +1"
    PESSOA_CPF ||--o{ br_cgu_gas_do_povo : "cpf_beneficiario"
    UF ||..o{ br_cgu_gas_do_povo : "uf"
    EMPRESA_CNPJ ||..o{ br_cgu_licitacao_contrato : "cpf_cnpj_vencedor +2"
    MUNICIPIO ||--o{ br_cgu_licitacao_contrato : "id_municipio"
    ORGAO ||--o{ br_cgu_licitacao_contrato : "id_orgao +1"
    PESSOA_CPF ||..o{ br_cgu_licitacao_contrato : "cpf_cnpj_vencedor +2"
    UF ||--o{ br_cgu_licitacao_contrato : "sigla_uf"
    UNIDADE_GESTORA ||--o{ br_cgu_licitacao_contrato : "id_unidade_gestora +1"
    MUNICIPIO ||..o{ br_cgu_novo_bolsa_familia : "nome_municipio +1"
    PESSOA_CPF ||--o{ br_cgu_novo_bolsa_familia : "cpf_favorecido"
    UF ||..o{ br_cgu_novo_bolsa_familia : "uf"
    FUNCAO_PROGRAMA ||--o{ br_cgu_orcamento_publico : "id_funcao +3"
    ORGAO ||--o{ br_cgu_orcamento_publico : "id_orgao_superior +1"
    UNIDADE_GESTORA ||--o{ br_cgu_orcamento_publico : "id_unidade_orcamentaria"
    MUNICIPIO ||..o{ br_cgu_pe_de_meia : "nome_municipio +1"
    PESSOA_CPF ||--o{ br_cgu_pe_de_meia : "cpf_responsavel +1"
    UF ||..o{ br_cgu_pe_de_meia : "uf"
    EMPRESA_CNPJ ||--o{ br_cgu_pessoal_executivo_federal : "cnpj_empresa"
    ORGAO ||..o{ br_cgu_pessoal_executivo_federal : "nome_orgao_trabalho"
    PESSOA_CPF ||--o{ br_cgu_pessoal_executivo_federal : "cpf"
    UNIDADE_GESTORA ||--o{ br_cgu_pessoal_executivo_federal : "codigo_unidade_gestora"
    ORGAO ||--o{ br_cgu_receitas_publicas : "id_orgao +1"
    UNIDADE_GESTORA ||--o{ br_cgu_receitas_publicas : "codigo_unidade_gestora"
    EMPRESA_CNPJ ||--o{ br_cgu_sancoes : "cnpj_entidade +1"
    PESSOA_CPF ||..o{ br_cgu_sancoes : "cpf_cnpj_sancionado"
    UF ||--o{ br_cgu_sancoes : "sigla_uf_orgao"
    MUNICIPIO ||..o{ br_cgu_seguro_defeso : "nome_municipio +1"
    PESSOA_CPF ||--o{ br_cgu_seguro_defeso : "cpf_favorecido"
    UF ||..o{ br_cgu_seguro_defeso : "uf"
    PESSOA_CPF ||--o{ br_cgu_servidores_executivo_federal : "cpf +2"
    UF ||--o{ br_cgu_servidores_executivo_federal : "sigla_uf"
    FUNCAO_PROGRAMA ||..o{ br_cgu_transferencias : "nome_acao +3"
    MUNICIPIO ||..o{ br_cgu_transferencias : "nome_municipio +1"
    ORGAO ||--o{ br_cgu_transferencias : "codigo_orgao_siafi"
    UF ||..o{ br_cgu_transferencias : "uf"
    UNIDADE_GESTORA ||--o{ br_cgu_transferencias : "codigo_unidade_gestora"
    br_ba_feiradesantana_camara_leis {
        cid microdados "6k linhas"
    }
    br_cgu_beneficios_cidadao {
        mun_uf_cpf_ano_mes auxilio_brasil "294M linhas"
        mun_uf_cpf_ano_mes auxilio_emergencial "491.1M linhas"
        mun_uf_cpf_ano_mes bolsa_familia_pagamento "1.5B linhas"
        mun_uf_cpf_ano_mes bpc "509.8M linhas"
        mun_uf_ano_mes garantia_safra "32.5M linhas"
        mun_uf_cpf_ano_mes novo_bolsa_familia "588.5M linhas"
    }
    br_cgu_cartao_pagamento {
        sem_chave dicionario "43 linhas"
        cnpj_cpf_orgao_ug_ano_mes microdados_compras_centralizadas "1.3M linhas"
        cnpj_cpf_orgao_ug_ano_mes microdados_defesa_civil "133.5k linhas"
        cnpj_cpf_orgao_ug_ano_mes microdados_governo_federal "1.9M linhas"
    }
    br_cgu_dados_abertos {
        sem_chave conjunto "12.7k linhas"
        mun_uf organizacao "254 linhas"
        sem_chave recurso "76.8k linhas"
    }
    br_cgu_despesas_publicas {
        mun_uf_orgao_ug_funcprog_ano execucao "10.5M linhas"
        mun_uf_orgao_ug_ano favorecido "120.6M linhas"
    }
    br_cgu_ebt {
        mun_uf_ano municipio "1.3k linhas"
        uf_ano uf "54 linhas"
    }
    br_cgu_fef {
        mun_uf_ano microdados "82.7k linhas"
        mun_uf municipios_sorteados "2.2k linhas"
        sem_chave sorteio "40 linhas"
    }
    br_cgu_garantia_safra {
        sem_chave favorecido "2.7M linhas"
        mun_uf_mes garantia_safra "vazia"
        mun_uf_mes pagamento "33.6M linhas"
    }
    br_cgu_gas_do_povo {
        mun_uf_cnpj_cpf_ano_mes gas_do_povo "24.5M linhas"
    }
    br_cgu_licitacao_contrato {
        orgao_ug_ano_mes contrato_apostilamento "9.7k linhas"
        cnpj_cpf_orgao_ug_ano_mes contrato_compra "510.1k linhas"
        orgao_ano_mes contrato_item "1.7M linhas"
        orgao_ano_mes contrato_termo_aditivo "424.5k linhas"
        mun_uf_orgao_ug_ano_mes licitacao "1.7M linhas"
        ug_ano_mes licitacao_empenho "7.4M linhas"
        cnpj_cpf_orgao_ug_ano_mes licitacao_item "14.1M linhas"
        cnpj_cpf_orgao_ug_ano_mes licitacao_participante "74.4M linhas"
    }
    br_cgu_novo_bolsa_familia {
        cpf favorecido "30.5M linhas"
        mun_uf_cpf_ano_mes novo_bolsa_familia "vazia"
        mun_uf_ano_mes pagamento "877.6M linhas"
    }
    br_cgu_orcamento_publico {
        orgao_ug_funcprog_ano orcamento "341.3k linhas"
    }
    br_cgu_pe_de_meia {
        cpf beneficiario "3.3M linhas"
        mun_uf_mes pagamento "86.1M linhas"
        mun_uf_cpf_mes pe_de_meia "vazia"
        cpf responsavel "8.5M linhas"
    }
    br_cgu_pessoal_executivo_federal {
        cnpj_cpf_orgao_ug_ano_mes terceirizados "1.3M linhas"
    }
    br_cgu_receitas_publicas {
        orgao_ug_ano receitas "1.9M linhas"
    }
    br_cgu_sancoes {
        cnpj acordos_leniencia "292 linhas"
        sem_chave acordos_leniencia_efeitos "176 linhas"
        uf_cnpj_cpf ceis "38.3k linhas"
        cnpj cepim "3.5k linhas"
        uf_cnpj_cpf cnep "3.2k linhas"
        sem_chave dicionario "4 linhas"
    }
    br_cgu_seguro_defeso {
        cpf favorecido "4M linhas"
        mun_uf_mes pagamento "43.8M linhas"
        mun_uf_cpf_mes seguro_defeso "vazia"
    }
    br_cgu_servidores_executivo_federal {
        cpf_ano_mes afastamentos "8.2M linhas"
        cpf_ano_mes cadastro_aposentados "34.7M linhas"
        cpf_ano_mes cadastro_pensionistas "42.1M linhas"
        cpf_ano_mes cadastro_reserva_reforma_militares "13.7M linhas"
        uf_cpf_ano_mes cadastro_servidores "186.8M linhas"
        cpf_ano_mes observacoes "26.3M linhas"
        cpf_ano_mes remuneracao "179.7M linhas"
    }
    br_cgu_transferencias {
        mun_uf_orgao_ug_funcprog_ano_mes transferencias "23.1M linhas"
    }
```

**2/4**

```mermaid
erDiagram
    ORGAO ||--o{ br_cgu_viagens : "codigo_orgao_solicitante"
    PESSOA_CPF ||--o{ br_cgu_viagens : "cpf_viajante"
    UF ||..o{ br_cgu_viagens : "origem_uf +1"
    NCM_SH ||..o{ br_comprasgov_catmatcatser : "codigo_ncm +1"
    CNAE ||..o{ br_comprasgov_sicaf : "codigoCnae"
    EMPRESA_CNPJ ||--o{ br_comprasgov_sicaf : "cnpj"
    MUNICIPIO ||..o{ br_comprasgov_sicaf : "nomeMunicipio"
    PESSOA_CPF ||--o{ br_comprasgov_sicaf : "cpf"
    UF ||..o{ br_comprasgov_sicaf : "ufSigla"
    MUNICIPIO ||--o{ br_me_siconfi : "id_municipio"
    UF ||--o{ br_me_siconfi : "sigla_uf +1"
    UF ||--o{ br_mp_pep : "sigla_uf"
    MUNICIPIO ||..o{ br_ok_queridodiario : "territory_id +1"
    UF ||..o{ br_ok_queridodiario : "state_code"
    MUNICIPIO ||..o{ br_ok_queridodiario_texto : "territory_id +1"
    UF ||..o{ br_ok_queridodiario_texto : "state_code"
    MUNICIPIO ||..o{ br_siop_orcamento : "MunicÃ­pio"
    UF ||..o{ br_siop_orcamento : "UF"
    CID10 ||..o{ br_tce_es : "categoria"
    EMPRESA_CNPJ ||..o{ br_tce_es : "EmpresaCNPJ"
    MUNICIPIO ||..o{ br_tce_es : "Municipio"
    MUNICIPIO ||..o{ br_tce_pi : "codIBGE +1"
    UF ||..o{ br_tce_pi : "sigla"
    EMPRESA_CNPJ ||..o{ br_tce_rj : "CPFCNPJ +1"
    MUNICIPIO ||..o{ br_tce_rj : "Ente"
    PESSOA_CPF ||..o{ br_tce_rj : "CPFCNPJ +1"
    MUNICIPIO ||..o{ br_tce_sp : "municipio +1"
    MUNICIPIO ||..o{ br_tesouro_capag : "Nome_Município +1"
    UF ||..o{ br_tesouro_capag : "UF"
    MUNICIPIO ||..o{ br_tesouro_cauc : "Código IBGE"
    UF ||..o{ br_tesouro_cauc : "UF"
    br_cgu_viagens {
        sem_chave pagamento "16.8M linhas"
        sem_chave passagem "5.2M linhas"
        uf trecho "21.2M linhas"
        cpf_orgao viagem "10M linhas"
    }
    br_comprasgov_catmatcatser {
        ncm materiais "249.8k linhas"
        sem_chave servicos "3k linhas"
    }
    br_comprasgov_sicaf {
        mun_uf_cnpj_cpf_cnae fornecedores "962k linhas"
    }
    br_me_estoque_divida_publica {
        ano_mes microdados "166.1k linhas"
    }
    br_me_siape {
        sem_chave servidores_executivo_federal "358.9k linhas"
    }
    br_me_siconfi {
        ano brasil_despesas_funcao "10.4k linhas"
        ano brasil_despesas_orcamentarias "8.9k linhas"
        ano brasil_execucao_restos_pagar "11.3k linhas"
        ano brasil_execucao_restos_pagar_funcao "15.2k linhas"
        ano brasil_receitas_orcamentarias "7.3k linhas"
        ano brasil_variacoes_patrimoniais "6.3k linhas"
        mun_uf_ano municipio_balanco_patrimonial "17.9M linhas"
        mun_uf_ano municipio_despesas_funcao "22.1M linhas"
        mun_uf_ano municipio_despesas_orcamentarias "27.8M linhas"
        mun_uf_ano municipio_execucao_restos_pagar "6.4M linhas"
        mun_uf_ano municipio_execucao_restos_pagar_funcao "8.5M linhas"
        mun_uf_ano municipio_receitas_orcamentarias "20M linhas"
        mun_uf_ano municipio_variacoes_patrimoniais "8.5M linhas"
        uf_ano uf_despesas_funcao "190.4k linhas"
        uf_ano uf_despesas_orcamentarias "145.2k linhas"
        uf_ano uf_execucao_restos_pagar "137.1k linhas"
        uf_ano uf_execucao_restos_pagar_funcao "203.3k linhas"
        uf_ano uf_receitas_orcamentarias "88.1k linhas"
        uf_ano uf_variacoes_patrimoniais "92.7k linhas"
    }
    br_me_siorg {
        sem_chave remuneracao "258 linhas"
    }
    br_mp_pep {
        uf_ano_mes cargos_funcoes "1.8M linhas"
    }
    br_ok_queridodiario {
        mun_uf diarios "329.6k linhas"
    }
    br_ok_queridodiario_texto {
        mun_uf diarios "320.4k linhas"
    }
    br_siop_orcamento {
        sem_chave alteracoes_orcamentarias "10.1k linhas"
        sem_chave dados "5.6k linhas"
        mun_uf localizadores "8.1k linhas"
        sem_chave planos_orcamentarios "13.5k linhas"
    }
    br_tce_es {
        ano_mes aquisicoes_mensais "135 linhas"
        ano julgamento_contas "11.8k linhas"
        cid_ano lista_responsaveis "703 linhas"
        mun_cnpj obras_publicas "250 linhas"
        ano resultados_fiscalizacoes "156 linhas"
    }
    br_tce_pi {
        sem_chave despesas_total "17 linhas"
        sem_chave licitacoes_estado "17 linhas"
        uf orgaos "130 linhas"
        mun prefeituras "224 linhas"
        sem_chave receitas_total "17 linhas"
    }
    br_tce_rj {
        cnpj_cpf_ano contratos_estado "39.2k linhas"
        mun_cnpj_cpf_ano contratos_municipio "137.2k linhas"
        mun_ano_mes convenios_estado "2.9k linhas"
        mun gastos_com_pessoal "2.6k linhas"
        mun_ano_mes licitacoes "42.7k linhas"
        ano penalidades_ressarcimento_estado "1.1k linhas"
    }
    br_tce_sp {
        mun municipios "644 linhas"
    }
    br_tce_to {
        sem_chave pautas "50 linhas"
    }
    br_tcu_dadosabertos {
        ano dados "39.3k linhas"
    }
    br_tesouro_capag {
        uf estados "274 linhas"
        mun_uf municipios "5.6k linhas"
    }
    br_tesouro_cauc {
        sem_chave legenda_itens "78 linhas"
        mun_uf situacao_estados "27 linhas"
        mun_uf situacao_municipios "5.6k linhas"
    }
```

**3/4**

```mermaid
erDiagram
    MUNICIPIO ||--o{ br_tesouro_transferencias : "id_municipio"
    UF ||--o{ br_tesouro_transferencias : "sigla_uf"
    EMPRESA_CNPJ ||--o{ br_transferegov : "cnpj_fundo_programa +7"
    FUNCAO_PROGRAMA ||--o{ br_transferegov : "id_programa"
    ORGAO ||--o{ br_transferegov : "id_orgao_superior_programa +1"
    UNIDADE_GESTORA ||--o{ br_transferegov : "id_unidade_gestora_programa"
    br_tesouro_transferencias {
        uf_ano_mes estados "130.8k linhas"
        mun_uf_ano_mes municipios "25.2M linhas"
    }
    br_transferegov {
        cnpj_orgao_funcprog planos_acao "26k linhas"
        cnpj_orgao_ug_funcprog_ano programas "129 linhas"
        cnpj_ano transferencias "4.2k linhas"
    }
```

**4/4**

```mermaid
erDiagram
    EMPRESA_CNPJ ||..o{ br_transferegov_siconv : "CNPJ_CONSORCIO +5"
    MUNICIPIO ||..o{ br_transferegov_siconv : "MUNICIPIO +11"
    PESSOA_CPF ||--o{ br_transferegov_siconv : "cpf_responsavel_operacao"
    UF ||--o{ br_transferegov_siconv : "sigla_uf_filtro"
    br_transferegov_siconv {
        mun_uf app_parceriasgov_necessidades "4.2k linhas"
        sem_chave app_parceriasgov_necessidades_aprovadas "3.6k linhas"
        cnpj siconv_acomp_obras_contratos_medicoes "27.7k linhas"
        sem_chave siconv_acomp_obras_valores_itens_medicao "25.9k linhas"
        cnpj_cpf siconv_apoiadores_emendas_programas "292k linhas"
        cnpj siconv_consorcios "151.7k linhas"
        sem_chave siconv_contrato "726.6k linhas"
        sem_chave siconv_contrato_cipi "33.1k linhas"
        ano_mes siconv_convenio "285.7k linhas"
        sem_chave siconv_coordenadas_obra "122.9k linhas"
        ano_mes siconv_cronograma_desembolso "2.7M linhas"
        sem_chave siconv_dados_obrasgov_geral "40.5k linhas"
        sem_chave siconv_desbloqueio_cr "520.5k linhas"
        ano_mes siconv_desembolso "378.2k linhas"
        sem_chave siconv_dl "7.5M linhas"
        sem_chave siconv_emenda "297.8k linhas"
        sem_chave siconv_empenho "434.9k linhas"
        sem_chave siconv_empenho_cipi "48.1k linhas"
        sem_chave siconv_empenho_desembolso "382.8k linhas"
        mun siconv_etapa_crono_fisico "3.3M linhas"
        cpf siconv_execucao_fisica_cipi "23.6k linhas"
        sem_chave siconv_historico_projeto_basico "1.1M linhas"
        sem_chave siconv_historico_situacao "9M linhas"
        sem_chave siconv_ingresso_contrapartida "343.6k linhas"
        sem_chave siconv_inst_cont_contratos_lotes_empresas "36.6k linhas"
        sem_chave siconv_inst_cont_metas_submetas_po "45.7k linhas"
        sem_chave siconv_inst_cont_proposta_aio "31.7k linhas"
        sem_chave siconv_itens_dl "9.8M linhas"
        sem_chave siconv_itens_licitacao "3.1M linhas"
        sem_chave siconv_justificativas_proposta "1.2M linhas"
        sem_chave siconv_licitacao "952.7k linhas"
        mun siconv_meta_crono_fisico "1.6M linhas"
        sem_chave siconv_obtv_convenente "3.1M linhas"
        sem_chave siconv_pagamento "7.4M linhas"
        sem_chave siconv_pagamento_tributo "450.5k linhas"
        sem_chave siconv_pergunta_selecao_pac "2.6k linhas"
        mun_uf siconv_plano_aplicacao "4.9M linhas"
        ano siconv_programa "1.3M linhas"
        sem_chave siconv_programa_proponentes "524.4k linhas"
        sem_chave siconv_programa_proposta "1.2M linhas"
        sem_chave siconv_projeto_basico_acffo "63.6k linhas"
        sem_chave siconv_projeto_basico_lae "219.1k linhas"
        sem_chave siconv_projeto_basico_metas "273.3k linhas"
        sem_chave siconv_projeto_basico_proposta "101.3k linhas"
        sem_chave siconv_projeto_basico_submetas "417.8k linhas"
        mun siconv_prop_inst_indicadores_estados "12.3k linhas"
        mun siconv_prop_inst_indicadores_municipios "236.5k linhas"
        mun siconv_proponentes "69.2k linhas"
        mun_ano_mes siconv_proposta "1.2M linhas"
        mun_ano_mes siconv_proposta_cancelada "45.3k linhas"
        sem_chave siconv_proposta_formalizacao_pac "8.9k linhas"
        sem_chave siconv_proposta_selecao_pac "90.6k linhas"
        sem_chave siconv_prorroga_oficio "155.7k linhas"
        sem_chave siconv_resposta_selecao_pac "1.9M linhas"
        sem_chave siconv_resumo_fisico_financeiro "31.6k linhas"
        sem_chave siconv_solicitacao_ajuste_pt "178.6k linhas"
        sem_chave siconv_solicitacao_alteracao "390.9k linhas"
        sem_chave siconv_solicitacao_rendimento_aplicacao "18.1k linhas"
        sem_chave siconv_termo_aditivo "455.2k linhas"
        sem_chave siconv_vrpl_lotes_fornecedores_licitacao "105.3k linhas"
        sem_chave siconv_vrpl_metas_submetas "161.6k linhas"
        sem_chave siconv_vrpl_proposta_licitacao "41.2k linhas"
    }
```

## Política e eleições

9 datasets · 132 tabelas

**1/3**

```mermaid
erDiagram
    EMPRESA_CNPJ ||--o{ br_camara_dados_abertos : "cnpj_cpf_fornecedor"
    MUNICIPIO ||--o{ br_camara_dados_abertos : "id_municipio_nascimento"
    PARTIDO ||--o{ br_camara_dados_abertos : "sigla_partido"
    PESSOA_CPF ||--o{ br_camara_dados_abertos : "cpf"
    UF ||--o{ br_camara_dados_abertos : "sigla_uf +3"
    FUNCAO_PROGRAMA ||--o{ br_cgu_emendas_parlamentares : "id_funcao +3"
    MUNICIPIO ||--o{ br_cgu_emendas_parlamentares : "id_municipio +1"
    UF ||--o{ br_cgu_emendas_parlamentares : "id_uf +2"
    MUNICIPIO ||..o{ br_poder360_pesquisas : "nome_municipio"
    PARTIDO ||--o{ br_poder360_pesquisas : "sigla_partido"
    UF ||--o{ br_poder360_pesquisas : "sigla_uf"
    EMPRESA_CNPJ ||..o{ br_senado_ceaps : "documento +1"
    PESSOA_CPF ||..o{ br_senado_ceaps : "cpf_cnpj_fornecedor"
    PARTIDO ||--o{ br_senado_dados_abertos : "sigla_partido +1"
    UF ||--o{ br_senado_dados_abertos : "sigla_uf"
    br_camara_dados_abertos {
        mun_uf deputado "7.9k linhas"
        mun_uf_cpf_partido deputado_contato "7.6k linhas"
        uf_ano deputado_ocupacao "37.4k linhas"
        sem_chave deputado_profissao "12.6k linhas"
        uf_cnpj_cpf_partido_ano_mes despesa "5.2M linhas"
        sem_chave evento "61.7k linhas"
        sem_chave evento_orgao "62.8k linhas"
        sem_chave evento_presenca_deputado "2.8M linhas"
        sem_chave evento_requerimento "21.6k linhas"
        sem_chave frente "1.4k linhas"
        sem_chave frente_deputado "262.3k linhas"
        sem_chave funcionario "13.5k linhas"
        ano legislatura "57 linhas"
        uf_partido legislatura_mesa "155 linhas"
        ano licitacao "4.7k linhas"
        uf_cnpj_cpf_ano licitacao_contrato "2.7k linhas"
        cnpj_cpf_ano licitacao_item "64.1k linhas"
        ano licitacao_pedido "2.9k linhas"
        cnpj_cpf_ano licitacao_proposta "41.9k linhas"
        uf orgao "2.4k linhas"
        uf_partido orgao_deputado "94.1k linhas"
        uf_partido proposicao_autor "1.9M linhas"
        uf_ano proposicao_microdados "957.8k linhas"
        ano proposicao_tema "333.3k linhas"
        sem_chave sigla_partido "143 linhas"
        sem_chave votacao "189.7k linhas"
        ano votacao_objeto "807.1k linhas"
        sem_chave votacao_orientacao_bancada "101.3k linhas"
        uf_partido votacao_parlamentar "1.9M linhas"
        ano votacao_proposicao "141.2k linhas"
    }
    br_cgu_emendas_parlamentares {
        funcprog convenios "85.9k linhas"
        mun_uf_funcprog_ano emendas "94.9k linhas"
        mun_uf_funcprog_ano microdados "89k linhas"
        mun_uf_ano_mes por_favorecido "836.3k linhas"
    }
    br_poder360_pesquisas {
        mun_uf_partido_ano microdados "162.1k linhas"
    }
    br_senado_ceaps {
        cnpj_cpf_ano_mes despesas "398k linhas"
    }
    br_senado_dados_abertos {
        sem_chave bloco "6 linhas"
        uf comissao "221 linhas"
        uf_partido_ano discurso "100k linhas"
        sem_chave lideranca "306 linhas"
        sem_chave mesa "11 linhas"
        uf_partido partido "108 linhas"
        uf_ano processo "160.5k linhas"
        ano relatoria "3.6k linhas"
        uf_partido senador "1.6k linhas"
        sem_chave senador_cargo "2.5k linhas"
        sem_chave senador_comissao "21.8k linhas"
        partido senador_filiacao "2.3k linhas"
        uf senador_mandato "1.8k linhas"
        ano votacao "3.6k linhas"
        ano votacao_comissao "1.6k linhas"
        partido_ano votacao_comissao_parlamentar "21.3k linhas"
        ano votacao_orientacao_bancada "6.8k linhas"
        uf_partido_ano votacao_parlamentar "284.4k linhas"
    }
```

**2/3**

```mermaid
erDiagram
    CID10 ||..o{ br_senado_dados_abertos_administrativos : "categoria"
    EMPRESA_CNPJ ||..o{ br_senado_dados_abertos_administrativos : "cpf_cnpj +3"
    ORGAO ||--o{ br_senado_dados_abertos_administrativos : "codigo_orgao"
    PARTIDO ||--o{ br_senado_dados_abertos_administrativos : "sigla_partido"
    PESSOA_CPF ||--o{ br_senado_dados_abertos_administrativos : "cpf"
    UF ||--o{ br_senado_dados_abertos_administrativos : "sigla_uf"
    UF ||..o{ br_senado_dadosabertos : "Sigla +1"
    br_senado_dados_abertos_administrativos {
        sem_chave ata_acionamento "2.9k linhas"
        cnpj_cpf contratacao "12.9k linhas"
        sem_chave contratacao_documento_fiscal "14.4k linhas"
        sem_chave contratacao_garantia "2.5k linhas"
        sem_chave contratacao_item "61.2k linhas"
        sem_chave contratacao_orgao_gestor "7.3k linhas"
        sem_chave contratacao_pagamento "10.2k linhas"
        sem_chave contratacao_pagamento_empenho "12.7k linhas"
        sem_chave contrato_aditivo "7.5k linhas"
        cnpj_cpf_ano_mes despesa_ceaps "37.5k linhas"
        sem_chave dicionario "205 linhas"
        sem_chave diretor_coordenador "234 linhas"
        cnpj_cpf empresa "2.9k linhas"
        sem_chave estagiario "462 linhas"
        sem_chave licitacao "2.8k linhas"
        sem_chave licitacao_detalhamento "7.5k linhas"
        cpf menor_aprendiz "80 linhas"
        cid_ano pensionista "2.1k linhas"
        cid_ano_mes previsao_aposentadoria "1.9k linhas"
        cid quadro_pessoal "195 linhas"
        uf_partido senador "681 linhas"
        sem_chave senador_aposentado_pensionista "188 linhas"
        sem_chave senador_auxilio_moradia "85 linhas"
        sem_chave senador_escritorio_apoio "82 linhas"
        sem_chave senador_gabinete "81 linhas"
        cid_ano servidor "23k linhas"
        cid servidor_aposentado "3.6k linhas"
        cid servidor_ativo "6.7k linhas"
        cid servidor_cedido "247 linhas"
        sem_chave servidor_exonerado "4.8k linhas"
        ano_mes servidor_hora_extra "12.1k linhas"
        ano_mes servidor_hora_extra_dia "131.2k linhas"
        ano_mes servidor_remuneracao "253.8k linhas"
        orgao_ano suprido_ato_concessao "340 linhas"
        ano suprido_empenho "689 linhas"
        ano suprido_movimentacao "3.2k linhas"
        ano suprido_movimentacao_subtipo "4.7k linhas"
        ano suprido_transacao "2.7k linhas"
        ano suprido_transacao_objeto "3k linhas"
        cpf terceirizado "3.2k linhas"
    }
    br_senado_dadosabertos {
        uf comissoes "218 linhas"
        sem_chave materias "163.3k linhas"
        sem_chave senadores "81 linhas"
        uf_ano votacoes "3.6k linhas"
    }
```

**3/3**

```mermaid
erDiagram
    CEP ||--o{ br_tse_eleicoes : "cep"
    CNAE ||--o{ br_tse_eleicoes : "cnae_2_doador +6"
    EMPRESA_CNPJ ||--o{ br_tse_eleicoes : "cnpj_empresa +2"
    MUNICIPIO ||--o{ br_tse_eleicoes : "id_municipio +4"
    PARTIDO ||--o{ br_tse_eleicoes : "sigla_partido"
    PESSOA_CPF ||--o{ br_tse_eleicoes : "cpf +2"
    UF ||--o{ br_tse_eleicoes : "sigla_uf +3"
    MUNICIPIO ||--o{ br_tse_filiacao_partidaria : "id_municipio +1"
    PARTIDO ||--o{ br_tse_filiacao_partidaria : "sigla_partido"
    PESSOA_CPF ||--o{ br_tse_filiacao_partidaria : "cpf"
    UF ||--o{ br_tse_filiacao_partidaria : "sigla_uf"
    br_tse_eleicoes {
        uf_ano bens_candidato "5.1M linhas"
        mun_uf_cpf_partido_ano candidatos "3.4M linhas"
        sem_chave carga_2026 "50 linhas"
        mun_uf_cnpj_cpf_cnae_partido_ano despesas_candidato "33.4M linhas"
        mun_uf_cnpj_cpf_cnae_partido_ano despesas_contratadas_orgao_partidario "1.1M linhas"
        uf_ano despesas_pagas_orgao_partidario "893.2k linhas"
        mun_uf_ano detalhes_votacao_municipio "371.3k linhas"
        mun_uf_ano detalhes_votacao_municipio_zona "413.2k linhas"
        mun_uf_ano detalhes_votacao_secao "27M linhas"
        sem_chave dicionario "96 linhas"
        mun_uf_ano local_secao "3.5M linhas"
        mun_uf_ano partidos "1.2M linhas"
        mun_uf_cep_ano perfil_eleitorado_local_votacao "6.5M linhas"
        mun_uf_ano perfil_eleitorado_municipio_zona "41.8M linhas"
        mun_uf_ano perfil_eleitorado_secao "666.4M linhas"
        mun_uf_cnpj_ano pesquisa_eleitoral "55.8k linhas"
        uf_cnpj_cpf_ano pesquisa_eleitoral_contratante "56.5k linhas"
        uf_cnpj_cpf_ano pesquisa_eleitoral_pagante "46.5k linhas"
        mun_uf_cnpj_cpf_cnae_partido_ano receitas_candidato "15.6M linhas"
        uf_cnpj_cpf_cnae_ano receitas_candidato_doador_originario "849.2k linhas"
        mun_uf_cnpj_cpf_cnae_partido_ano receitas_comite "341.7k linhas"
        mun_uf_cnpj_cpf_cnae_partido_ano receitas_orgao_partidario "272.4k linhas"
        uf_cnpj_cpf_cnae_ano receitas_orgao_partidario_doador_originario "267.5k linhas"
        uf_ano rede_social_candidato "852k linhas"
        mun_uf_partido_ano resultados_candidato "3.1M linhas"
        mun_uf_partido_ano resultados_candidato_municipio "37.7M linhas"
        mun_uf_partido_ano resultados_candidato_municipio_zona "46.8M linhas"
        mun_uf_partido_ano resultados_candidato_secao "577.9M linhas"
        mun_uf_partido_ano resultados_partido_municipio "4.1M linhas"
        mun_uf_partido_ano resultados_partido_municipio_zona "4.7M linhas"
        mun_uf_partido_ano resultados_partido_secao "235.8M linhas"
        mun_uf_ano vagas "102.4k linhas"
    }
    br_tse_filiacao_partidaria {
        mun_uf_cpf_partido microdados "17.5M linhas"
        mun_uf_partido microdados_antigos "24.7M linhas"
    }
```

## Justiça, segurança e sanções

24 datasets · 66 tabelas

**1/2**

```mermaid
erDiagram
    EMPRESA_CNPJ ||..o{ br_bcb_penalidades : "CPF_CNPJ"
    PESSOA_CPF ||..o{ br_bcb_penalidades : "CPF_CNPJ"
    UF ||--o{ br_cnj_datajud : "sigla_uf_sede"
    UF ||--o{ br_cnj_estatisticas_poder_judiciario : "sigla_uf"
    MUNICIPIO ||..o{ br_cnj_improbidade_administrativa : "comunicado_tse"
    UF ||--o{ br_cnj_improbidade_administrativa : "sigla_uf"
    MUNICIPIO ||--o{ br_fbsp_absp : "id_municipio"
    UF ||--o{ br_fbsp_absp : "sigla_uf"
    UF ||..o{ br_mj_consumidorgovbr : "UF"
    MUNICIPIO ||--o{ br_mj_sinesp : "id_municipio"
    UF ||--o{ br_mj_sinesp : "sigla_uf"
    CID10 ||..o{ br_mj_sisdepen : "categoria"
    MUNICIPIO ||--o{ br_mj_sisdepen : "id_municipio"
    UF ||--o{ br_mj_sisdepen : "sigla_uf"
    EMPRESA_CNPJ ||..o{ br_mjsp_ckan : "NumeroCNPJ +1"
    MUNICIPIO ||..o{ br_mjsp_ckan : "Município +1"
    UF ||..o{ br_mjsp_ckan : "UF"
    UF ||..o{ br_mjsp_procurados : "estado"
    MUNICIPIO ||..o{ br_mjsp_sinesp : "cód_ibge +1"
    UF ||--o{ br_mjsp_sinesp : "sigla_uf"
    CEP ||--o{ br_mjsp_sisdepen : "cep"
    MUNICIPIO ||..o{ br_mjsp_sisdepen : "municipio +5"
    UF ||..o{ br_mjsp_sisdepen : "uf"
    CID10 ||..o{ br_pgfn_dividaativa : "categoria"
    EMPRESA_CNPJ ||--o{ br_pgfn_dividaativa : "cnpj_basico"
    PESSOA_CPF ||..o{ br_pgfn_dividaativa : "CPF_CNPJ"
    MUNICIPIO ||--o{ br_rj_isp_estatisticas_seguranca : "id_municipio"
    EMPRESA_CNPJ ||..o{ br_tcu_inidoneos : "CPF_CNPJ"
    MUNICIPIO ||..o{ br_tcu_inidoneos : "MUNICIPIO"
    PESSOA_CPF ||..o{ br_tcu_inidoneos : "CPF +1"
    UF ||..o{ br_tcu_inidoneos : "UF"
    br_bcb_penalidades {
        cnpj_cpf penalidades "17.1k linhas"
    }
    br_cnj_datajud {
        sem_chave dicionario "1.3k linhas"
        uf_ano tribunal "1.6k linhas"
        ano tribunal_ano "905k linhas"
    }
    br_cnj_estatisticas_poder_judiciario {
        uf_ano recursos_financeiros "1.6k linhas"
    }
    br_cnj_improbidade_administrativa {
        mun_uf condenacao "53.3k linhas"
    }
    br_fbsp_absp {
        mun_uf_ano municipio "162 linhas"
        uf_ano uf "513 linhas"
        uf_ano violencia_escola "1.9k linhas"
    }
    br_ggb_relatorio_lgbtqi {
        ano brasil "25 linhas"
        ano causa_obito "50 linhas"
        ano grupo_lgbtqia "70 linhas"
        ano local "52 linhas"
        ano raca_cor "51 linhas"
    }
    br_ipea_atlasviolencia {
        sem_chave series "152 linhas"
        ano valores_nacional "2.9k linhas"
    }
    br_mj_consumidorgovbr {
        uf_ano reclamacoes "15.4M linhas"
    }
    br_mj_sinesp {
        sem_chave dicionario "92 linhas"
        mun_uf_ano_mes municipio_mes "8.8M linhas"
        uf_ano_mes uf_mes "291.7k linhas"
    }
    br_mj_sisdepen {
        uf_ano cobertura "513 linhas"
        sem_chave dicionario "20 linhas"
        mun_uf_cid_ano populacao_caracteristica "1.8M linhas"
        mun_uf_ano populacao_prisional "1M linhas"
        uf_ano uf_semestre "513 linhas"
        mun_uf_ano unidade_crosswalk "28.8k linhas"
        mun_uf_ano unidade_prisional "201.8k linhas"
    }
    br_mjsp_ckan {
        mun_uf infopen "1.5k linhas"
        uf_cnpj_ano procon "13.8k linhas"
    }
    br_mjsp_procurados {
        uf procurados "188 linhas"
    }
    br_mjsp_sinesp {
        mun_uf_mes ocorrencias "823 linhas"
        uf_ano_mes ocorrencias_uf "23k linhas"
    }
    br_mjsp_sisdepen {
        mun_uf_cep_ano populacao_carceraria "38.4k linhas"
    }
    br_pgfn_dividaativa {
        cnpj_cpf_cid divida "53.6M linhas"
        cnpj_cpf_cid divida_trimestres "861M linhas"
    }
    br_rj_isp_estatisticas_seguranca {
        ano_mes armas_apreendidas_mensal "32.6k linhas"
        mun_ano_mes armas_fogo_apreendidas_mensal "6.2k linhas"
        mun_ano_mes evolucao_mensal_cisp "38k linhas"
        mun_ano_mes evolucao_mensal_municipio "14.1k linhas"
        ano_mes evolucao_mensal_uf "429 linhas"
        ano_mes evolucao_mensal_upp "8k linhas"
        ano_mes evolucao_policial_morto_servico_mensal "38.4k linhas"
        mun_ano_mes feminicidio_mensal_cisp "17k linhas"
        mun relacao_cisp_aisp_risp "147 linhas"
        mun_ano taxa_evolucao_anual_municipio "644 linhas"
        ano taxa_evolucao_anual_uf "33 linhas"
        mun_ano_mes taxa_evolucao_mensal_municipio "12.1k linhas"
        ano_mes taxa_evolucao_mensal_uf "264 linhas"
        ano taxa_letalidade "383 linhas"
    }
    br_stf_corte_aberta {
        ano decisoes "2.7M linhas"
        sem_chave dicionario "47 linhas"
    }
    br_stj_dadosabertos {
        sem_chave documentos "3.6M linhas"
    }
    br_tcu_inidoneos {
        mun_uf_cnpj_cpf empresas "123 linhas"
        mun_uf_cpf inabilitados_funcao_publica "875 linhas"
        mun_uf_cpf resp_contas_julgadas_irreg_implicacao_eleitoral "9.4k linhas"
        mun_uf_cnpj_cpf resp_contas_julgadas_irregulares "48.4k linhas"
    }
    eu_sanctions {
        sem_chave sanctions "44.3k linhas"
    }
```

**2/2**

```mermaid
erDiagram
    global_icij_offshoreleaks {
        sem_chave addresses "402.2k linhas"
        sem_chave entities "814.3k linhas"
        sem_chave intermediaries "26.8k linhas"
        sem_chave officers "771.3k linhas"
        sem_chave other "3k linhas"
        sem_chave relationships "3.3M linhas"
    }
    global_ofac_sanctions {
        sem_chave sanctions "19.6k linhas"
    }
    global_opensanctions {
        sem_chave entities "1.3M linhas"
    }
    un_sanctions {
        sem_chave sanctions "1k linhas"
    }
```

## Território, ambiente e infraestrutura

33 datasets · 133 tabelas

**1/3**

```mermaid
erDiagram
    MUNICIPIO ||--o{ br_ana_atlas_esgotos : "id_municipio"
    UF ||--o{ br_ana_atlas_esgotos : "sigla_uf"
    EMPRESA_CNPJ ||..o{ br_ana_outorgas : "emp_nu_cpfcnpj"
    MUNICIPIO ||..o{ br_ana_outorgas : "ing_nm_municipio +1"
    PESSOA_CPF ||..o{ br_ana_outorgas : "emp_nu_cpfcnpj"
    MUNICIPIO ||..o{ br_ana_telemetria : "nmMunicipio +4"
    UF ||..o{ br_ana_telemetria : "nmEstado +2"
    EMPRESA_CNPJ ||--o{ br_anatel_banda_larga_fixa : "cnpj"
    MUNICIPIO ||--o{ br_anatel_banda_larga_fixa : "id_municipio"
    UF ||--o{ br_anatel_banda_larga_fixa : "sigla_uf"
    MUNICIPIO ||--o{ br_anatel_indice_brasileiro_conectividade : "id_municipio"
    UF ||--o{ br_anatel_indice_brasileiro_conectividade : "sigla_uf"
    EMPRESA_CNPJ ||--o{ br_anatel_telefonia_movel : "cnpj"
    MUNICIPIO ||--o{ br_anatel_telefonia_movel : "id_municipio"
    UF ||--o{ br_anatel_telefonia_movel : "sigla_uf"
    CID10 ||..o{ br_geobr_mapas : "categoria"
    ESCOLA ||--o{ br_geobr_mapas : "id_escola"
    MUNICIPIO ||--o{ br_geobr_mapas : "id_municipio"
    SETOR_CENSITARIO ||--o{ br_geobr_mapas : "id_setor_censitario"
    UF ||--o{ br_geobr_mapas : "sigla_uf +1"
    br_ana_atlas_esgotos {
        mun_uf municipio "5.6k linhas"
    }
    br_ana_bho {
        sem_chave topologia "462.5k linhas"
    }
    br_ana_outorgas {
        mun_cnpj_cpf captacoes "181.9k linhas"
        mun_cnpj_cpf lancamentos "10.9k linhas"
    }
    br_ana_reservatorios {
        sem_chave sin "1.2M linhas"
    }
    br_ana_telemetria {
        mun_uf estacoes "11.4k linhas"
        mun_uf estacoes_inventario_2023 "37.8k linhas"
        mun_uf inventario "37.8k linhas"
        sem_chave series_chuva_diaria "69.8M linhas"
        sem_chave series_chuva_mensal "2.6M linhas"
        sem_chave series_cota_diaria "47.8M linhas"
        sem_chave series_cota_mensal "1.7M linhas"
        sem_chave series_cota_mensal_completa "1.8M linhas"
        mes series_cotas_mensal "1.7M linhas"
        sem_chave series_vazao_diaria "36.1M linhas"
        sem_chave series_vazao_mensal "1.3M linhas"
        sem_chave series_vazao_mensal_completa "1.4M linhas"
        mes series_vazoes_mensal "1.3M linhas"
    }
    br_anac_dadosabertos {
        sem_chave pontualidade "14k linhas"
        sem_chave rab "35.1k linhas"
        sem_chave voos "765.2k linhas"
    }
    br_anatel_banda_larga_fixa {
        ano_mes densidade_brasil "198 linhas"
        mun_uf_ano_mes densidade_municipio "1.1M linhas"
        uf_ano_mes densidade_uf "5.3k linhas"
        mun_uf_cnpj_ano_mes microdados "67.5M linhas"
    }
    br_anatel_indice_brasileiro_conectividade {
        mun_uf_ano municipio "22.3k linhas"
    }
    br_anatel_telefonia_movel {
        mun_uf_ano_mes densidade_brasil "259 linhas"
        mun_uf_ano_mes densidade_municipio "295.2k linhas"
        mun_uf_ano_mes densidade_uf "6k linhas"
        mun_uf_cnpj_ano_mes microdados "179.2M linhas"
        uf_cnpj_ano_mes modalidade "96.8k linhas"
        uf_cnpj_ano_mes tecnologia "175.1k linhas"
    }
    br_geobr_mapas {
        sem_chave amazonia_legal "1 linhas"
        mun area_minima_comparavel_2010 "3.8k linhas"
        mun_uf area_risco_desastre "8.3k linhas"
        mun_uf arranjo_populacional "953 linhas"
        ano bioma "17 linhas"
        mun_uf concentracao_urbana "642 linhas"
        uf_escola escola "222.9k linhas"
        mun_uf_ano estabelecimentos_saude "360.2k linhas"
        mun_uf limite_vizinhanca "14.8k linhas"
        uf mesorregiao "137 linhas"
        uf microrregiao "558 linhas"
        mun_uf municipio "5.6k linhas"
        sem_chave pais "1 linhas"
        mun pegada_urbana "13.7k linhas"
        sem_chave regiao "5 linhas"
        uf regiao_imediata "510 linhas"
        uf regiao_intermediaria "135 linhas"
        mun_uf regiao_metropolitana_2017 "1.4k linhas"
        uf saude "438 linhas"
        mun_uf_ano sede_municipal "29.8k linhas"
        mun_uf semiarido "1.3k linhas"
        mun_uf_setor setor_censitario_2010 "316.5k linhas"
        mun_uf terra_indigena "615 linhas"
        uf uf "27 linhas"
        cid_ano unidade_conservacao "1.9k linhas"
    }
```

**2/3**

```mermaid
erDiagram
    EMPRESA_CNPJ ||..o{ br_ibama_autos : "cpf_cnpj_infrator"
    MUNICIPIO ||..o{ br_ibama_autos : "municipio +1"
    PESSOA_CPF ||..o{ br_ibama_autos : "cpf_cnpj_infrator"
    UF ||..o{ br_ibama_autos : "uf"
    EMPRESA_CNPJ ||--o{ br_ibama_ctf : "cnpj"
    MUNICIPIO ||..o{ br_ibama_ctf : "municipio"
    UF ||..o{ br_ibama_ctf : "uf +1"
    EMPRESA_CNPJ ||..o{ br_ibama_embargos_novo : "cpf_cnpj_embargado +1"
    MUNICIPIO ||..o{ br_ibama_embargos_novo : "municipio +1"
    PESSOA_CPF ||..o{ br_ibama_embargos_novo : "cpf_cnpj_embargado +1"
    UF ||..o{ br_ibama_embargos_novo : "uf"
    MUNICIPIO ||--o{ br_inmet_bdmep : "id_municipio"
    MUNICIPIO ||..o{ br_inpe_deter : "GEOCODIBGE +1"
    UF ||..o{ br_inpe_deter : "UF"
    MUNICIPIO ||--o{ br_inpe_prodes : "id_municipio"
    MUNICIPIO ||--o{ br_inpe_prodes_acumulado : "id_municipio"
    UF ||--o{ br_inpe_prodes_acumulado : "sigla_uf"
    MUNICIPIO ||--o{ br_inpe_queimadas : "id_municipio"
    UF ||--o{ br_inpe_queimadas : "sigla_uf"
    MUNICIPIO ||--o{ br_inpe_sisam : "id_municipio"
    UF ||--o{ br_inpe_sisam : "sigla_uf"
    MUNICIPIO ||--o{ br_ipea_acesso_oportunidades : "id_municipio"
    MUNICIPIO ||--o{ br_mapbiomas_estatisticas : "id_municipio"
    UF ||--o{ br_mapbiomas_estatisticas : "sigla_uf"
    MUNICIPIO ||--o{ br_mdr_snis : "id_municipio"
    UF ||--o{ br_mdr_snis : "sigla_uf"
    PESSOA_CPF ||--o{ br_mma_bolsa_verde : "cpf_mascarado"
    MUNICIPIO ||..o{ br_mma_cnuc : "municipio_costeiro +2"
    UF ||..o{ br_mma_cnuc : "uf"
    CID10 ||..o{ br_mma_extincao : "categoria"
    MUNICIPIO ||--o{ br_mma_sinpatinhas : "id_municipio"
    MUNICIPIO ||--o{ br_mobilidados_indicadores : "id_municipio"
    UF ||--o{ br_mobilidados_indicadores : "sigla_uf"
    CID10 ||..o{ br_seeg_emissoes : "categoria +1"
    MUNICIPIO ||--o{ br_seeg_emissoes : "id_municipio"
    UF ||--o{ br_seeg_emissoes : "sigla_uf"
    CID10 ||..o{ br_sfb_cnfp : "categoria"
    MUNICIPIO ||..o{ br_sfb_cnfp : "municipio"
    UF ||..o{ br_sfb_cnfp : "uf"
    br_ibama_autos {
        sem_chave aie_enquadramento "531.8k linhas"
        sem_chave aie_enquadramentocomp "35.8k linhas"
        ano anexo "723.6k linhas"
        mun_uf_cnpj_cpf_ano auto_infracao "713.2k linhas"
        sem_chave bioma "296.1k linhas"
        sem_chave coordenada "73k linhas"
        ano enquadramento "691.8k linhas"
        sem_chave especime "38.4k linhas"
    }
    br_ibama_ctf {
        mun_uf_cnpj aida "25.5k linhas"
        mun_uf_cnpj app "1.4M linhas"
    }
    br_ibama_embargos_novo {
        sem_chave coordenadas "128.5k linhas"
        cnpj_cpf decisao "488 linhas"
        sem_chave enquadramento "153.8k linhas"
        sem_chave enquadramento_complementar "14.9k linhas"
        sem_chave itens "48.8k linhas"
        sem_chave termo_de_embargo_anexo "16k linhas"
        mun_uf_cnpj_cpf termo_embargo "117.5k linhas"
        mun_uf termo_embargo_historico "504.6k linhas"
    }
    br_inmet_bdmep {
        mun estacao "633 linhas"
        ano_mes microdados "90.1M linhas"
    }
    br_inpe_deter {
        mun_uf avisos "730k linhas"
        sem_chave avisos_poligono "699.1k linhas"
    }
    br_inpe_prodes {
        mun_ano municipio_bioma "156.9k linhas"
    }
    br_inpe_prodes_acumulado {
        uf desmatamento "7.6M linhas"
        uf desmatamento_poligono "6.8M linhas"
        mun_uf_ano incremento_municipio "42.7k linhas"
    }
    br_inpe_queimadas {
        mun_uf_ano_mes microdados "24.4M linhas"
    }
    br_inpe_sisam {
        mun_uf_ano microdados "158.7M linhas"
    }
    br_ipea_acesso_oportunidades {
        mun estatisticas_2019 "336.4k linhas"
    }
    br_mapbiomas_estatisticas {
        sem_chave classe "36 linhas"
        mun_uf_ano cobertura_municipio_classe "3.2M linhas"
        uf_ano cobertura_uf_classe "19k linhas"
        mun_uf_ano transicao_municipio_de_para_decenal "975.1k linhas"
        uf_ano transicao_uf_de_para_anual "169.1k linhas"
        uf_ano transicao_uf_de_para_decenal "17.4k linhas"
        uf_ano transicao_uf_de_para_quinquenal "38.7k linhas"
    }
    br_mdr_snis {
        mun_uf_ano municipio_agua_esgoto "119.3k linhas"
        mun_uf_ano prestador_agua_esgoto "125.8k linhas"
    }
    br_mma_bolsa_verde {
        cpf_ano pagamentos "658.6k linhas"
    }
    br_mma_cnuc {
        mun_uf_ano unidades_conservacao "44.5k linhas"
    }
    br_mma_extincao {
        cid fauna_ameacada "1.3k linhas"
        cid flora_ameacada "6.4k linhas"
    }
    br_mma_sinpatinhas {
        mun microdados "930.4k linhas"
    }
    br_mobilidados_indicadores {
        mun_uf_ano comprometimento_renda_tarifa_transp_publico "351 linhas"
        uf_ano divisao_modal "320 linhas"
        mun_uf_ano emissao_co2_material_particulado "324 linhas"
        mun_uf_ano proporcao_domicilios_infra_urbana "217 linhas"
        mun_uf_ano proporcao_mortes_negras_acidente_transporte "668.4k linhas"
        mun_uf_ano proporcao_pessoas_prox_infra_cicloviaria "378 linhas"
        mun_uf_ano proporcao_pessoas_proximas_pnt "630 linhas"
        mun_uf_ano taxa_motorizacao "486 linhas"
        mun_uf_ano tempo_deslocamento_casa_trabalho "229 linhas"
        mun_uf_ano transporte_media_alta_capacidade "27 linhas"
    }
    br_seeg_emissoes {
        sem_chave dicionario "1.9k linhas"
        mun_uf_cid_ano municipio "172.7M linhas"
        uf_cid_ano uf "19.1M linhas"
    }
    br_sfb_cnfp {
        mun_uf_cid_ano florestas_publicas "12.9k linhas"
    }
    br_sfb_concessoes {
        ano contratos "22 linhas"
        ano producao "53 linhas"
    }
```

**3/3**

```mermaid
erDiagram
    MUNICIPIO ||--o{ br_sfb_sicar : "id_municipio"
    UF ||--o{ br_sfb_sicar : "sigla_uf"
    PAIS ||..o{ world_wwf_hydrosheds : "country"
    br_sfb_sicar {
        mun_uf app "28.1M linhas"
        mun_uf area_consolidada "6.9M linhas"
        mun_uf area_imovel "8.2M linhas"
        mun_uf area_imovel_historico "10.9M linhas"
        uf area_imovel_retratos "270 linhas"
        mun_uf area_pousio "212.3k linhas"
        sem_chave dicionario "96 linhas"
        mun_uf hidrografia "4.4M linhas"
        mun_uf reserva_legal "6.4M linhas"
        mun_uf servidao_administrativa "2.2M linhas"
        mun_uf uso_restrito "179.7k linhas"
        mun_uf vegetacao_nativa "5.2M linhas"
    }
    global_ibge_tabua_mares {
        sem_chave estacoes "6 linhas"
        sem_chave previsao "1.3M linhas"
    }
    world_wwf_hydrosheds {
        sem_chave basins_atlas "3.8M linhas"
        pais lakes_atlas "2.9M linhas"
        sem_chave rivers_atlas "8.5M linhas"
    }
```

## Demografia e indicadores sociais

32 datasets · 286 tabelas

**1/7**

```mermaid
erDiagram
    MUNICIPIO ||--o{ br_abrinq_oca : "id_municipio"
    MUNICIPIO ||--o{ br_ibge_areas_risco : "id_municipio"
    UF ||--o{ br_ibge_areas_risco : "id_uf"
    MUNICIPIO ||..o{ br_ibge_cempre : "tem_municipio +3"
    MUNICIPIO ||--o{ br_ibge_censo2022_raca : "id_municipio"
    MUNICIPIO ||--o{ br_ibge_censo2022_religiao : "id_municipio"
    br_abrinq_oca {
        mun_ano municipio_primeira_infancia "55.7k linhas"
    }
    br_ce_fortaleza_sefin_iptu {
        ano face_quadra "68.9k linhas"
    }
    br_ibge_areas_risco {
        mun_uf bater "8.3k linhas"
        sem_chave dicionario "310 linhas"
        mun domicilio "6.4k linhas"
        mun morador "6.4k linhas"
    }
    br_ibge_cempre {
        sem_chave sidra "287.6M linhas"
        mun sidra_tabelas "27 linhas"
    }
    br_ibge_censo2022_raca {
        mun_ano fecundidade_idade "1.2M linhas"
        mun_ano instrucao "167.1k linhas"
    }
    br_ibge_censo2022_religiao {
        mun_ano alfabetizacao_idade "557.1k linhas"
        mun_ano condicao_ocupacao_domicilio_cor_raca "557.1k linhas"
        mun_ano cor_raca "334.3k linhas"
        mun_ano estado_conjugal "167.1k linhas"
        mun_ano frequencia_escola_13_17 "222.8k linhas"
        mun_ano indigenas_condicao_ocupacao "557.1k linhas"
        mun_ano indigenas_sexo "167.1k linhas"
        mun_ano instrucao "278.6k linhas"
        mun_ano internet_domicilio "167.1k linhas"
        mun_ano mulheres_fecundidade_completa "1.6M linhas"
        mun_ano mulheres_fecundidade_idade_instrucao "802.2k linhas"
        mun_ano mulheres_filhos_numero_idade "351k linhas"
        mun_ano mulheres_filhos_numero_instrucao "351k linhas"
        ano populacao_religiao "56k linhas"
        mun_ano uniao_conjugal_natureza "278.6k linhas"
    }
```

**2/7**

```mermaid
erDiagram
    CEP ||--o{ br_ibge_censo_2022 : "cep"
    MUNICIPIO ||--o{ br_ibge_censo_2022 : "id_municipio"
    SETOR_CENSITARIO ||--o{ br_ibge_censo_2022 : "id_setor_censitario"
    UF ||--o{ br_ibge_censo_2022 : "sigla_uf +1"
    MUNICIPIO ||..o{ br_ibge_censo_agropecuario : "tem_municipio +2"
    br_ibge_censo_2022 {
        mun_uf agregados_bairro "17.6k linhas"
        mun_uf agregados_bairro_entorno_domicilios "17.6k linhas"
        mun_uf agregados_bairro_entorno_faces "17k linhas"
        mun_uf agregados_bairro_entorno_moradores "17.6k linhas"
        mun agregados_dicionario_variaveis "3.5k linhas"
        mun_uf agregados_distrito "10.7k linhas"
        mun_uf agregados_distrito_entorno_domicilios "10.7k linhas"
        mun_uf agregados_distrito_entorno_faces "9.9k linhas"
        mun_uf agregados_distrito_entorno_moradores "10.7k linhas"
        mun_uf agregados_municipio "5.6k linhas"
        mun_uf agregados_municipio_entorno_domicilios "5.6k linhas"
        mun_uf agregados_municipio_entorno_faces "5.6k linhas"
        mun_uf agregados_municipio_entorno_moradores "5.6k linhas"
        mun_uf agregados_subdistrito "643 linhas"
        mun_uf agregados_subdistrito_entorno_domicilios "643 linhas"
        mun_uf agregados_subdistrito_entorno_faces "623 linhas"
        mun_uf agregados_subdistrito_entorno_moradores "643 linhas"
        mun alfabetizacao_grupo_idade_sexo_raca "779.8k linhas"
        mun_uf_setor_cep cadastro_enderecos "111.1M linhas"
        mun_ano caracteristica_domicilio_grupo_idade_raca_destino_lixo "4.1M linhas"
        mun_ano caracteristica_domicilio_grupo_idade_raca_esgotamento_sanitario "5.3M linhas"
        mun_ano caracteristica_domicilio_grupo_idade_raca_ligacao_abastecimento_agua "9.9M linhas"
        mun_ano caracteristica_domicilio_grupo_idade_raca_tipo_domicilio "3.5M linhas"
        sem_chave dicionario "30 linhas"
        mun domicilio_recenseado "66.8k linhas"
        mun_uf favela_entorno_cobertura "12.3k linhas"
        mun_uf_setor favela_setor "33.3k linhas"
        mun_ano indice_envelhecimento_raca "55.7k linhas"
        mun_uf municipio "5.6k linhas"
        mun_ano populacao_grupo_idade_sexo_raca "2.3M linhas"
        uf populacao_grupo_idade_uf "378 linhas"
        mun populacao_idade_sexo "2.5M linhas"
        mun_uf_setor setor_censitario "468.1k linhas"
        mun setor_censitario_dicionario_variaveis "1.5k linhas"
        mun_uf_setor setor_censitario_domicilios_indigenas "458.8k linhas"
        mun_uf_setor setor_censitario_domicilios_quilombolas "458.8k linhas"
        mun_uf_setor setor_censitario_entorno_domicilios "341k linhas"
        mun_uf_setor setor_censitario_entorno_faces "344.8k linhas"
        mun_uf_setor setor_censitario_entorno_moradores "341k linhas"
        mun_uf_setor setor_censitario_pessoas_indigenas "458.8k linhas"
        mun_uf_setor setor_censitario_pessoas_quilombolas "458.8k linhas"
        mun_uf_setor setor_censitario_registro_nascimento "450.4k linhas"
        mun_uf_setor setor_censitario_renda_responsavel "458.8k linhas"
        sem_chave sidra_recortes "27.4M linhas"
        mun_ano sidra_recortes_tabelas "314 linhas"
        uf terra_indigena "602 linhas"
        uf territorio_quilombola "492 linhas"
    }
    br_ibge_censo_agropecuario {
        sem_chave sidra "211.5M linhas"
        sem_chave sidra_municipio "590.5k linhas"
        sem_chave sidra_municipio_produto "11.3M linhas"
        mun sidra_tabelas "736 linhas"
    }
```

**3/7**

```mermaid
erDiagram
    MUNICIPIO ||--o{ br_ibge_censo_demografico : "id_municipio"
    PESSOA_CPF ||..o{ br_ibge_censo_demografico : "numero_familia"
    SETOR_CENSITARIO ||--o{ br_ibge_censo_demografico : "id_setor_censitario"
    UF ||--o{ br_ibge_censo_demografico : "sigla_uf +1"
    MUNICIPIO ||..o{ br_ibge_cnefe : "COD_MUNICIPIO"
    br_ibge_censo_demografico {
        sem_chave dicionario "3.8k linhas"
        mun_uf_cpf microdados_domicilio_1970 "4.7M linhas"
        mun_uf microdados_domicilio_1980 "6.5M linhas"
        mun_uf microdados_domicilio_1991 "4M linhas"
        mun_uf microdados_domicilio_2000 "5.3M linhas"
        mun_uf microdados_domicilio_2010 "6.2M linhas"
        uf microdados_domicilio_2022 "7.7M linhas"
        uf microdados_familia_2022 "6.6M linhas"
        mun microdados_layout_2022 "261 linhas"
        uf microdados_mortalidade_2022 "431k linhas"
        mun_uf_cpf microdados_pessoa_1970 "24.8M linhas"
        mun_uf microdados_pessoa_1980 "29.4M linhas"
        mun_uf microdados_pessoa_1991 "17M linhas"
        mun_uf microdados_pessoa_2000 "20.3M linhas"
        mun_uf microdados_pessoa_2010 "20.6M linhas"
        uf microdados_pessoa_2022 "21.5M linhas"
        uf_setor setor_censitario_alfabetizacao_homens_mulheres_2010 "310.1k linhas"
        uf_setor setor_censitario_alfabetizacao_total_2010 "310.1k linhas"
        uf_setor setor_censitario_basico_2010 "310.1k linhas"
        uf_setor setor_censitario_domicilio_caracteristicas_gerais_2010 "310.1k linhas"
        uf_setor setor_censitario_domicilio_moradores_2010 "310.1k linhas"
        uf_setor setor_censitario_domicilio_renda_2010 "310.1k linhas"
        uf_setor setor_censitario_entorno_2010 "310.1k linhas"
        uf_setor setor_censitario_idade_homens_2010 "310.1k linhas"
        uf_setor setor_censitario_idade_mulheres_2010 "310.1k linhas"
        uf_setor setor_censitario_idade_total_2010 "310.1k linhas"
        uf_setor setor_censitario_pessoa_renda_2010 "310.1k linhas"
        uf_setor setor_censitario_raca_alfabetizacao_idade_genero_2010 "310.1k linhas"
        uf_setor setor_censitario_raca_idade_0_4_genero_2010 "310.1k linhas"
        uf_setor setor_censitario_raca_idade_genero_2010 "310.1k linhas"
        uf_setor setor_censitario_registro_civil_2010 "310.1k linhas"
        uf_setor setor_censitario_relacao_parentesco_conjuges_2010 "310.1k linhas"
        uf_setor setor_censitario_relacao_parentesco_filhos_2010 "310.1k linhas"
        uf_setor setor_censitario_relacao_parentesco_filhos_enteados_2010 "310.1k linhas"
        uf_setor setor_censitario_relacao_parentesco_outros_2010 "310.1k linhas"
        uf_setor setor_censitario_responsavel_domicilios_homens_total_2010 "310.1k linhas"
        uf_setor setor_censitario_responsavel_domicilios_mulheres_2010 "310.1k linhas"
        uf_setor setor_censitario_responsavel_renda_2010 "310.1k linhas"
    }
    br_ibge_cnefe {
        mun enderecos "111.1M linhas"
    }
```

**4/7**

```mermaid
erDiagram
    UF ||--o{ br_ibge_estadic : "sigla_uf +1"
    MUNICIPIO ||..o{ br_ibge_lspa : "tem_municipio +2"
    br_ibge_estadic {
        uf_ano base_agropecuaria_2020 "27 linhas"
        uf_ano base_agropecuaria_2024 "27 linhas"
        uf_ano base_assistencia_social_2023 "27 linhas"
        uf_ano base_cultura_2021 "27 linhas"
        uf_ano base_direitos_humanos_2023 "27 linhas"
        uf_ano base_educacao_2021 "27 linhas"
        uf_ano base_esporte_2021 "27 linhas"
        uf_ano base_governanca_2024 "27 linhas"
        uf_ano base_habitacao_2020 "27 linhas"
        uf_ano base_habitacao_2024 "27 linhas"
        uf_ano base_igualdade_racial_2024 "27 linhas"
        uf_ano base_informatica_comunicacao_2024 "27 linhas"
        uf_ano base_meio_ambiente_2020 "27 linhas"
        uf_ano base_meio_ambiente_2025 "27 linhas"
        uf_ano base_ods_2025 "27 linhas"
        uf_ano base_politica_mulheres_2023 "27 linhas"
        uf_ano base_primeira_infancia_2023 "27 linhas"
        uf_ano base_recursos_humanos_2020 "27 linhas"
        uf_ano base_recursos_humanos_2021 "27 linhas"
        uf_ano base_recursos_humanos_2023 "27 linhas"
        uf_ano base_recursos_humanos_2024 "27 linhas"
        uf_ano base_recursos_humanos_2025 "27 linhas"
        uf_ano base_saude_2021 "27 linhas"
        uf_ano base_seguranca_alimentar_2023 "27 linhas"
        uf_ano base_seguranca_alimentar_acoes_2024 "27 linhas"
        uf_ano base_seguranca_alimentar_equipamentos_2024 "27 linhas"
        uf_ano base_seguranca_alimentar_legislacao_gestao_participacao_2024 "27 linhas"
        uf_ano base_seguranca_alimentar_orgao_gestor_2024 "27 linhas"
        uf_ano base_seguranca_publica_2023 "27 linhas"
        uf_ano base_trabalho_inclusao_produtiva_2023 "27 linhas"
        uf_ano base_transporte_2020 "27 linhas"
        uf_ano base_transporte_2024 "27 linhas"
        uf_ano base_variaveis_externas "162 linhas"
        uf_ano comunicacao_informatica "54 linhas"
        sem_chave dicionario "182 linhas"
        ano dicionario_base "3.6k linhas"
        uf_ano educacao "54 linhas"
        uf_ano governanca "27 linhas"
        uf_ano indicadores_perfil_gestor "405 linhas"
        uf_ano indicadores_quantidade_vinculo "2.1k linhas"
        uf_ano politica_mulher "27 linhas"
        uf_ano recursos_humanos "189 linhas"
    }
    br_ibge_lspa {
        sem_chave sidra "80.8k linhas"
        mun sidra_tabelas "5 linhas"
    }
```

**5/7**

```mermaid
erDiagram
    MUNICIPIO ||--o{ br_ibge_munic : "id_municipio"
    UF ||--o{ br_ibge_munic : "sigla_uf"
    MUNICIPIO ||--o{ br_ibge_nomes_brasil : "id_municipio"
    MUNICIPIO ||..o{ br_ibge_pac : "tem_municipio +2"
    br_ibge_munic {
        mun_uf_ano atual_prefeito "33.4k linhas"
        mun_uf_ano base_agropecuaria_2020 "5.6k linhas"
        mun_uf_ano base_agropecuaria_2024 "5.6k linhas"
        mun_uf_ano base_articulacao_interinstitucional_2025 "5.6k linhas"
        mun_uf_ano base_assistencia_social_2023 "5.6k linhas"
        mun_uf_ano base_atual_prefeito_2021 "5.6k linhas"
        mun_uf_ano base_atual_prefeito_2025 "5.6k linhas"
        mun_uf_ano base_covid_2020 "5.6k linhas"
        mun_uf_ano base_covid_2021 "5.6k linhas"
        mun_uf_ano base_cultura_2021 "5.6k linhas"
        mun_uf_ano base_direitos_humanos_2023 "5.6k linhas"
        mun_uf_ano base_educacao_2021 "5.6k linhas"
        mun_uf_ano_mes base_esporte_2021 "5.6k linhas"
        mun_uf_ano base_evento_climatico_rs_2024 "497 linhas"
        mun_uf_ano base_gestao_de_riscos_2020 "5.6k linhas"
        mun_uf_ano base_gestao_de_riscos_2025 "5.6k linhas"
        mun_uf_ano base_gestao_migratoria_2024 "5.6k linhas"
        mun_uf_ano base_governanca_2024 "5.6k linhas"
        mun_uf_ano base_habitacao_2020 "5.6k linhas"
        mun_uf_ano base_habitacao_2024 "5.6k linhas"
        mun_uf_ano base_igualdade_racial_2024 "5.6k linhas"
        mun_uf_ano base_informatica_comunicacao_2024 "5.6k linhas"
        mun_uf_ano base_legislacao_instrumentos_planejamento_2021 "5.6k linhas"
        mun_uf_ano base_legislacao_instrumentos_planejamento_2025 "5.6k linhas"
        mun_uf_ano base_meio_ambiente_2020 "5.6k linhas"
        mun_uf_ano base_meio_ambiente_2025 "5.6k linhas"
        mun_uf_ano base_ods_2025 "5.6k linhas"
        mun_uf_ano base_politica_mulheres_2023 "5.6k linhas"
        mun_uf_ano base_primeira_infancia_2023 "5.6k linhas"
        mun_uf_ano base_recursos_humanos_2020 "5.6k linhas"
        mun_uf_ano base_recursos_humanos_2021 "5.6k linhas"
        mun_uf_ano base_recursos_humanos_2023 "5.6k linhas"
        mun_uf_ano base_recursos_humanos_2024 "5.6k linhas"
        mun_uf_ano base_recursos_humanos_2025 "5.6k linhas"
        mun_uf_ano base_recursos_para_gestao_2025 "5.6k linhas"
        mun_uf_ano base_saneamento_dados_gerais_2023 "5.6k linhas"
        mun_uf_ano base_saneamento_drenagem_2023 "5.6k linhas"
        mun_uf_ano base_saneamento_residuos_solidos_2023 "5.6k linhas"
        mun_uf_ano base_saude_2021 "5.6k linhas"
        mun_uf_ano base_seguranca_alimentar_2023 "5.6k linhas"
        mun_uf_ano base_seguranca_alimentar_acoes_2024 "5.6k linhas"
        mun_uf_ano base_seguranca_alimentar_equipamentos_2024 "5.6k linhas"
        mun_uf_ano base_seguranca_alimentar_legislacao_gestao_participacao_2024 "5.6k linhas"
        mun_uf_ano base_seguranca_alimentar_orgao_gestor_2024 "5.6k linhas"
        mun_uf_ano base_seguranca_publica_2023 "5.6k linhas"
        mun_uf_ano base_trabalho_inclusao_produtiva_2023 "5.6k linhas"
        mun_uf_ano base_transporte_2020 "5.6k linhas"
        mun_uf_ano base_transporte_2024 "5.6k linhas"
        mun_uf_ano base_variaveis_externas "39k linhas"
        ano dicionario_base "5.6k linhas"
        mun_uf_ano habitacao "66.8k linhas"
        mun_uf_ano indicadores_perfil_gestor "83.5k linhas"
        mun_uf_ano indicadores_quantidade_vinculo "490.2k linhas"
        mun_uf_ano meio_ambiente "44.5k linhas"
        mun_uf_ano recursos_gestao "39k linhas"
        mun_uf_ano recursos_humanos "94.6k linhas"
    }
    br_ibge_nomes_brasil {
        mun quantidade_municipio_nome_2010 "2M linhas"
    }
    br_ibge_pac {
        sem_chave sidra "503.9k linhas"
        mun sidra_tabelas "94 linhas"
    }
```

**6/7**

```mermaid
erDiagram
    MUNICIPIO ||..o{ br_ibge_paic : "tem_municipio +2"
    MUNICIPIO ||..o{ br_ibge_pas : "tem_municipio +2"
    MUNICIPIO ||..o{ br_ibge_pense : "TIPO_MUNIC +2"
    UF ||..o{ br_ibge_pense : "UF"
    MUNICIPIO ||..o{ br_ibge_pia : "tem_municipio +2"
    PESSOA_CPF ||..o{ br_ibge_pnad : "numero_familia"
    UF ||--o{ br_ibge_pnad : "sigla_uf +1"
    UF ||--o{ br_ibge_pnad_covid : "sigla_uf +1"
    MUNICIPIO ||--o{ br_ibge_pnadc : "id_municipio"
    UF ||--o{ br_ibge_pnadc : "sigla_uf +1"
    UF ||--o{ br_ibge_pof : "sigla_uf"
    MUNICIPIO ||--o{ br_ibge_populacao : "id_municipio"
    UF ||--o{ br_ibge_populacao : "sigla_uf"
    UF ||--o{ br_ibge_projecao_populacao : "sigla_uf"
    MUNICIPIO ||..o{ br_ibge_registro_civil : "tem_municipio +3"
    br_ibge_paic {
        sem_chave sidra "370.9k linhas"
        mun sidra_tabelas "59 linhas"
    }
    br_ibge_pas {
        sem_chave sidra "811.9k linhas"
        mun sidra_tabelas "307 linhas"
    }
    br_ibge_pense {
        sem_chave dicionario "3.4k linhas"
        mun microdados_2009 "63.4k linhas"
        sem_chave microdados_2012 "109.1k linhas"
        mun_ano microdados_2015_amostra1 "102.1k linhas"
        ano microdados_2015_amostra2 "16.6k linhas"
        mun_uf_ano microdados_2019 "165.8k linhas"
        uf_ano microdados_2024 "153.9k linhas"
    }
    br_ibge_pia {
        sem_chave sidra "6.8M linhas"
        mun sidra_tabelas "67 linhas"
    }
    br_ibge_pnad {
        sem_chave dicionario "142 linhas"
        uf_ano microdados_compatibilizados_domicilio "1.9M linhas"
        uf_cpf_ano_mes microdados_compatibilizados_pessoa "7.7M linhas"
    }
    br_ibge_pnad_covid {
        sem_chave dicionario "554 linhas"
        uf_ano_mes microdados "2.7M linhas"
    }
    br_ibge_pnadc {
        ano ano_brasil_grupo_idade "408 linhas"
        ano ano_brasil_raca_cor "96 linhas"
        mun_ano ano_municipio_grupo_idade "11k linhas"
        mun_ano ano_municipio_raca_cor "2.6k linhas"
        ano ano_regiao_grupo_idade "2k linhas"
        ano ano_regiao_metropolitana_grupo_idade "8.2k linhas"
        ano ano_regiao_metropolitana_raca_cor "1.9k linhas"
        ano ano_regiao_raca_cor "480 linhas"
        uf_ano ano_uf_grupo_idade "11k linhas"
        uf_ano ano_uf_raca_cor "2.6k linhas"
        sem_chave dicionario "1.8k linhas"
        uf_ano educacao "4.2M linhas"
        uf_ano microdados "30.5M linhas"
        uf_ano rendimentos_outras_fontes "5.9M linhas"
    }
    br_ibge_pof {
        uf aluguel_estimado_2017 "48.9k linhas"
        sem_chave cadastro_de_produtos_2017 "13.5k linhas"
        uf caderneta_coletiva_2017 "790k linhas"
        uf caracteristicas_dieta_2017 "46.2k linhas"
        uf condicoes_vida_2017 "58k linhas"
        uf consumo_alimentar_2017 "1.2M linhas"
        uf despesa_coletiva_2017 "478.6k linhas"
        uf despesa_individual_2017 "1.8M linhas"
        sem_chave dicionario "5.5k linhas"
        uf domicilio_2017 "57.9k linhas"
        uf inventario_2017 "870.4k linhas"
        uf_ano_mes morador_2017 "178.4k linhas"
        uf morador_quali_vida_2017 "178.4k linhas"
        uf outros_rendimentos_2017 "206.1k linhas"
        uf rendimento_trabalho_2017 "97.1k linhas"
        uf restricao_saude_2017 "40.9k linhas"
        uf servico_nao_monetario_pof2_2017 "14.7k linhas"
        uf servico_nao_monetario_pof4_2017 "122.7k linhas"
    }
    br_ibge_populacao {
        ano brasil "36 linhas"
        mun_uf_ano municipio "196.7k linhas"
        uf_ano uf "973 linhas"
    }
    br_ibge_projecao_populacao {
        uf_ano indicadores "2.3k linhas"
        uf_ano populacao_idade "639.6k linhas"
        uf_ano tabua_mortalidade "140.6k linhas"
    }
    br_ibge_registro_civil {
        sem_chave sidra "215.5M linhas"
        sem_chave sidra_municipio "347.1k linhas"
        mun sidra_tabelas "127 linhas"
    }
    br_ibge_tabuas_mortalidade {
        ano tabua_completa "6.7k linhas"
    }
```

**7/7**

```mermaid
erDiagram
    MUNICIPIO ||--o{ br_ipea_avs : "id_municipio"
    UF ||--o{ br_ipea_avs : "sigla_uf"
    CEP ||--o{ br_mg_belohorizonte_smfa_iptu : "cep"
    EMPRESA_CNPJ ||--o{ br_sp_alesp : "cnpj"
    PARTIDO ||..o{ br_sp_alesp : "partido"
    MUNICIPIO ||--o{ br_sp_gov_ssp : "id_municipio"
    CEP ||--o{ br_sp_saopaulo_geosampa_iptu : "cep"
    br_ipea_avs {
        mun_uf_ano municipio "319.7k linhas"
    }
    br_mg_belohorizonte_smfa_iptu {
        sem_chave dicionario "14 linhas"
        cep_ano_mes iptu "45.5M linhas"
    }
    br_sp_alesp {
        partido deputado "94 linhas"
        cnpj_ano_mes despesas_gabinete "621.9k linhas"
        sem_chave funcionarios_lotacoes "64.5k linhas"
    }
    br_sp_gov_ssp {
        mun_ano_mes spdados_criminais "5.6M linhas"
    }
    br_sp_saopaulo_geosampa_iptu {
        cep_ano_mes iptu "93.4M linhas"
    }
```

## Internacional, cultura e esporte

10 datasets · 26 tabelas

```mermaid
erDiagram
    PAIS ||..o{ world_oecd_public_finance : "country"
    MUNICIPIO ||..o{ world_olympedia_olympics : "city"
    PAIS ||..o{ world_olympedia_olympics : "country"
    CEP ||--o{ world_wb_mides : "cep"
    EMPRESA_CNPJ ||..o{ world_wb_mides : "documento"
    MUNICIPIO ||--o{ world_wb_mides : "id_municipio"
    ORGAO ||..o{ world_wb_mides : "nome_orgao"
    UF ||--o{ world_wb_mides : "sigla_uf"
    UNIDADE_GESTORA ||--o{ world_wb_mides : "id_unidade_gestora"
    mundo_transfermarkt_competicoes {
        ano brasileirao_serie_a "8.5k linhas"
        ano copa_brasil "598 linhas"
    }
    mundo_transfermarkt_competicoes_internacionais {
        sem_chave champions_league "2.6k linhas"
    }
    us_harvard_ned {
        sem_chave parliamentary_elections "4.9k linhas"
        sem_chave presidential_elections "1.4k linhas"
    }
    world_ampas_oscar {
        sem_chave winner_demographics "415 linhas"
    }
    world_imdb_movies {
        sem_chave top_movies_per_year "33.6k linhas"
    }
    world_noaa_etopo {
        sem_chave etopo2022_60s_america_sul "10.4M linhas"
    }
    world_oecd_public_finance {
        pais country "2.6k linhas"
    }
    world_olympedia_olympics {
        pais athlete_bio "155.9k linhas"
        sem_chave athlete_event_result "316.8k linhas"
        sem_chave country "235 linhas"
        mun game "64 linhas"
        pais game_medal_tally "1.8k linhas"
        sem_chave result "7.4k linhas"
    }
    world_sofascore_competicoes_futebol {
        ano brasileirao_serie_a "6.8k linhas"
        ano uefa_champions_league "4.5k linhas"
    }
    world_wb_mides {
        sem_chave dicionario "961 linhas"
        mun_uf_ug_ano_mes empenho "347.8M linhas"
        mun_uf_ug_ano_mes licitacao "2.8M linhas"
        mun_uf_cnpj_ug_ano licitacao_item "57.1M linhas"
        mun_uf_cep_cnpj_ug_ano licitacao_participante "5.8M linhas"
        mun_uf_ug_ano_mes liquidacao "422.7M linhas"
        mun_uf_orgao_ug_ano orgao_unidade_gestora "341.6k linhas"
        mun_uf_ug_ano_mes pagamento "426.4M linhas"
        mun_uf_ano relacionamentos "20.6M linhas"
    }
```

## Outros

44 datasets · 609 tabelas

**1/8**

```mermaid
erDiagram
    EMPRESA_CNPJ ||..o{ br_aneel_dadosabertos : "NumCNPJ +2"
    MUNICIPIO ||..o{ br_aneel_dadosabertos : "CodUFibge +2"
    PESSOA_CPF ||..o{ br_aneel_dadosabertos : "NumCPFCNPJ"
    EMPRESA_CNPJ ||--o{ br_aneel_sigel : "cnpj"
    MUNICIPIO ||..o{ br_aneel_sigel : "munic +4"
    UF ||..o{ br_aneel_sigel : "uf"
    EMPRESA_CNPJ ||..o{ br_anm : "cpf_cnpj +1"
    MUNICIPIO ||..o{ br_anm : "municipio +2"
    PESSOA_CPF ||..o{ br_anm : "cpf_cnpj +1"
    UF ||..o{ br_anm : "UF +1"
    EMPRESA_CNPJ ||..o{ br_anm_barragens : "nr_cpf_cnpj"
    MUNICIPIO ||..o{ br_anm_barragens : "nm_municipio"
    PESSOA_CPF ||..o{ br_anm_barragens : "nr_cpf_cnpj"
    UF ||..o{ br_anm_barragens : "uf +1"
    CEP ||--o{ br_antt_dadosabertos : "cep"
    EMPRESA_CNPJ ||..o{ br_antt_dadosabertos : "cpfcnpjtransportador"
    MUNICIPIO ||..o{ br_antt_dadosabertos : "municipio +2"
    NCM_SH ||..o{ br_antt_dadosabertos : "ncm_carga"
    PESSOA_CPF ||..o{ br_antt_dadosabertos : "cpfcnpjtransportador"
    UF ||..o{ br_antt_dadosabertos : "uf"
    br_aneel_dadosabertos {
        mun_cnpj_cpf empreendimento_geracao_distribuida "4.7M linhas"
        cnpj_ano indicadores_continuidade "16.4M linhas"
        cnpj_ano indicadores_continuidade_atributos "776.2k linhas"
        cnpj_ano indicadores_continuidade_compensacao "18.9M linhas"
        sem_chave indicadores_continuidade_dominio "484 linhas"
        cnpj_ano indicadores_continuidade_limite "263.4k linhas"
        sem_chave siga_empreendimentos_geracao "25k linhas"
        cnpj tarifas_homologadas "303.9k linhas"
    }
    br_aneel_sigel {
        mun_cnpj ahe_aproveitamentos "3.5k linhas"
        uf eol_aerogeradores "17k linhas"
        sem_chave eol_linhas_transmissao "443 linhas"
        sem_chave eol_poligonos_parque "1.7k linhas"
        sem_chave ons_linhas_transmissao "1.8k linhas"
        sem_chave ons_sistemas_isolados "120 linhas"
        sem_chave ons_subestacoes "627 linhas"
        mun_cnpj usinas_cgh "1.2k linhas"
        mun usinas_eol "2.7k linhas"
        mun_cnpj usinas_pch "1.8k linhas"
        mun_uf_cnpj usinas_ufv "7.1k linhas"
        mun_uf_cnpj usinas_ufv_todas "23.6k linhas"
        mun_cnpj usinas_uhe "469 linhas"
        mun_uf_cnpj usinas_undieletrica "1 linhas"
        mun_uf_cnpj usinas_ute "1.3k linhas"
        mun_uf_cnpj usinas_ute_todas "3.7k linhas"
        mun_uf_cnpj usinas_utn "2 linhas"
    }
    br_anm {
        mun_uf_cnpj_cpf_ano_mes cfem_cfem_arrecadacao "2.4M linhas"
        mun_uf_cnpj_cpf_ano_mes cfem_cfem_arrecadacao_2002_2006 "198.9k linhas"
        mun_uf_cnpj_cpf_ano_mes cfem_cfem_arrecadacao_2007_2011 "364.8k linhas"
        mun_uf_cnpj_cpf_ano_mes cfem_cfem_arrecadacao_2012_2016 "500.4k linhas"
        mun_uf_cnpj_cpf_ano_mes cfem_cfem_arrecadacao_2017_2021 "625.5k linhas"
        mun_uf_cnpj_cpf_ano_mes cfem_cfem_arrecadacao_2022_2026 "744.2k linhas"
        mun_uf_cnpj_cpf_ano_mes cfem_cfem_autuacao "21k linhas"
        ano_mes cfem_cfem_distribuicao "2.2M linhas"
        mun_cnpj_cpf scm_alvara_de_pesquisa "112.1k linhas"
        mun_cnpj_cpf scm_cessoes_de_direitos "55.3k linhas"
        sem_chave scm_guia_de_utilizacao_autorizada "12.3k linhas"
        mun_cnpj_cpf scm_licenciamento "21.6k linhas"
        mun_cnpj_cpf scm_plg "3.2k linhas"
        mun_cnpj_cpf scm_portaria_de_lavra "15.5k linhas"
        mun_cnpj_cpf scm_registro_de_extracao_publicado "4k linhas"
        mun_cnpj_cpf scm_relatorio_de_pesquisa_aprovado "15.9k linhas"
        mun_cnpj_cpf scm_requerimento_de_lavra "21.4k linhas"
        mun_cnpj_cpf scm_requerimento_de_licenciamento "9.1k linhas"
        mun_cnpj_cpf scm_requerimento_de_pesquisa "18.9k linhas"
        mun_cnpj_cpf scm_requerimento_de_plg "19.3k linhas"
        mun_cnpj_cpf scm_requerimento_de_registro_de_extracao_protocolizado "2.4k linhas"
        uf_ano sigmine_processos_minerarios "942k linhas"
    }
    br_anm_barragens {
        mun_cnpj_cpf barragens "908 linhas"
        mun_uf empreendimentos_barragem "904 linhas"
        mun_uf empreendimentos_estrutura_apoio "19.5k linhas"
        mun_uf empreendimentos_mina "18.4k linhas"
        mun_uf empreendimentos_pilha "3.7k linhas"
        mun_uf empreendimentos_usina "3.5k linhas"
        uf jurisdicao_minera "27 linhas"
        sem_chave manchas_inundacao "1.5k linhas"
    }
    br_antt_dadosabertos {
        sem_chave acidentes_rodovias "1M linhas"
        mun_ncm_ano_mes ciot "16.6M linhas"
        mun_uf_cep_cnpj_cpf rntrc "1.2M linhas"
        ano rntrc_veiculos "97.6k linhas"
    }
    br_b3_cotacoes {
        ano cotacoes "24.8M linhas"
    }
```

**2/8**

```mermaid
erDiagram
    EMPRESA_CNPJ ||..o{ br_ccee_dadosabertos : "CNPJ +12"
    MUNICIPIO ||..o{ br_ccee_dadosabertos : "MUNICIPIO"
    UF ||..o{ br_ccee_dadosabertos : "UF +2"
    br_ccee_dadosabertos {
        mes acl_eol "37 linhas"
        mes agente_qtd_contabilizacao "238 linhas"
        mes alivio_penalidade_distrib_mensal "40 linhas"
        mes biomassa_acl "35 linhas"
        mes biomassa_fonte_geracao "468 linhas"
        mes biomassa_geracao_acr_acl_modalidade "170 linhas"
        mes biomassa_gf_definida "37 linhas"
        mes biomassa_leilao "374 linhas"
        mes biomassa_proinfa "37 linhas"
        uf_mes biomassa_submercado_uf "780 linhas"
        cnpj_ano_mes ccc_contrato_energia "195 linhas"
        sem_chave ccc_ctg_beneficiario "572 linhas"
        sem_chave ccc_ctg_beneficiario_v1 "1.7k linhas"
        mun_uf_cnpj ccc_ctg_sigfi "11.8k linhas"
        mun_uf_cnpj ccc_ctg_sigfi_v1 "11.8k linhas"
        mun_uf ccc_ctg_usina "10.3k linhas"
        sem_chave ccc_ctg_usina_ccesi "6k linhas"
        cnpj_mes ccc_demonstrativo_entrada "270 linhas"
        cnpj_mes ccc_demonstrativo_saida "2.8k linhas"
        uf_cnpj ccc_sr_ob_and "850 linhas"
        uf_cnpj ccc_sr_op_com "593 linhas"
        uf_cnpj ccc_sr_rea "46 linhas"
        mes ccear_balanco_energetico_mensal "40 linhas"
        mes ccear_resultado_mensal "37 linhas"
        mes ccen_balanco_energetico_mensal "41 linhas"
        mes ccen_custo_caft "39 linhas"
        mes ccen_resultado_mensal "39 linhas"
        mes ccen_valor_liquidar "39 linhas"
        mes ccgf_balanco_energetico_mensal "37 linhas"
        mes ccgf_cont_sazonalizado "444 linhas"
        mes ccgf_resultado_mensal "37 linhas"
        cnpj_mes cde_demonstrativo_entrada "12k linhas"
        cnpj_mes cde_demonstrativo_saida "18.3k linhas"
        mes consumo_classe_agente "246 linhas"
        cnpj_mes consumo_horario_perfil_agente "976.7M linhas"
        mes consumo_horario_submercado "119.9k linhas"
        mes consumo_mensal_ambiente_comercializacao "41 linhas"
        cnpj_mes consumo_mensal_perfil_agente "699.8k linhas"
        mes consumo_ramo_atividade "450 linhas"
        mes contabilizacao_fator_ajuste_financeiro "31 linhas"
        cnpj_mes contabilizacao_montante_perfil_agente "1.4M linhas"
        mes contrato_montante_classe "2.4k linhas"
        cnpj_mes contrato_montante_compra_venda_perfil_agente "803.4k linhas"
        mes contrato_montante_mensal_cbr "352 linhas"
        mes contrato_montante_mensal_classe_vendedor "5.6k linhas"
        mes contrato_montante_mensal_leilao "2.9k linhas"
        mes contrato_montante_mensal_tipo "410 linhas"
        cnpj_mes contrato_montante_mod_proinfa_agente "680.1k linhas"
        mes contrato_montante_periodo "410 linhas"
        mes contrato_montante_submercado_entrega_ccearq "1.8k linhas"
        mes contrato_montante_submercado_horario "119.9k linhas"
        sem_chave credito_debito_ccrbt "6.2k linhas"
        cnpj_mes custo_variavel_unitario_conjuntural "1.5k linhas"
        cnpj_mes custo_variavel_unitario_conjuntural_revisado "1.3k linhas"
        ano_mes custo_variavel_unitario_estrutural "11.2k linhas"
        mes custo_variavel_unitario_merchant "359 linhas"
        cnpj desligamento_compulsorio "188 linhas"
        uf_cnpj desligamento_descumprimento "12.7k linhas"
        cnpj desligamento_voluntario "2.3k linhas"
        mes disponibilidade_leilao_gf_geracao "27.9k linhas"
        mes disponibilidade_leilao_receita "24.9k linhas"
        mes encargo_ess_ancilar "39 linhas"
        mes encargo_horario_submercado "116.9k linhas"
        mes encargo_importacao_geracao "40 linhas"
        mes encargo_pgto_mensal "37 linhas"
        mes encargo_recebido_perfil_agente_usina "24k linhas"
        mes energia_distrib_horario_submercado "350.8k linhas"
        mes energia_incentivada_classe "101 linhas"
        mes energia_incentivada_gf_fonte "290 linhas"
        mes energia_incentivada_mensal "23 linhas"
        mes energia_reserva_consumo_referencia "35 linhas"
        mes energia_reserva_liquidacao "32 linhas"
        mes energia_reserva_mensal_leilao "675 linhas"
        mes eolica_geracao_acr_acl "136 linhas"
        mes eolica_gf_definida "37 linhas"
        mes exposicao_financeira_mensal "41 linhas"
        ano fator_ajuste_gf "4 linhas"
        cnpj_mes fator_alavancagem "883.7k linhas"
        mes fotovoltaica_acl "35 linhas"
        mes fotovoltaica_geracao_acr_acl "70 linhas"
        mes fotovoltaica_gf_definida "35 linhas"
        mes fotovoltaica_leilao_acr "201 linhas"
        mes garantia_fisica_fonte "477 linhas"
        mes garantia_fisica_lastro "40 linhas"
        mes garantia_fisica_sazo_lastro "420 linhas"
        mes garantia_fisica_sazo_mre_submercado "144 linhas"
        mes garantia_fisica_sazo_submercado "1.3k linhas"
        mes geracao_consolidada "41 linhas"
        mes geracao_fonte_despacho "1.6k linhas"
        mes geracao_fonte_primaria "438 linhas"
        uf_mes geracao_fonte_sub_estado_mensal "2.7k linhas"
        mes geracao_horaria "27k linhas"
        mes geracao_horaria_fonte_submercado "1.4M linhas"
        mes geracao_horaria_submercado "102.2k linhas"
        mes geracao_horaria_usina "81.4M linhas"
        mes geracao_submercado "164 linhas"
        mes geracao_uhe "45.4k linhas"
        mes geracao_uhe_v2 "151.4k linhas"
        sem_chave inadimplencia_ccrbt "68 linhas"
        mes itaipu_balanco_energetico_mensal "37 linhas"
        mes itaipu_resultado_mensal "39 linhas"
        mes leilao_acr_eol "702 linhas"
        mes leilao_acr_pch "729 linhas"
        uf_cnpj_mes lista_agente_associado "229.9k linhas"
        cnpj lista_perfil "100.7k linhas"
        cnpj lista_perfil_v1 "119.1k linhas"
        cnpj lista_permissionaria_nao_agente "152 linhas"
        mes mcsd_cedente_cessionario "621 linhas"
        mes mcsd_energia_existente_apuracao_liquidacao_p1_p2 "30.1k linhas"
        mes mcsd_energia_existente_apuracao_liquidacao_p3 "796 linhas"
        mes mcsd_energia_nova_apuracao_liquidacao "194.4k linhas"
        cnpj_mes mcsd_energia_nova_preco "426.2k linhas"
        mes mcsd_montante_compensado_devolvido "273 linhas"
        mes mcsd_montante_recebido_leilao "236 linhas"
        mes mcsd_montante_reduzido "866 linhas"
        mes mcsd_resultado_mensal "39 linhas"
        mes mix_residual "12 linhas"
        mes montante_mensal_mcp_agente "635.2k linhas"
        mes mre_gf_modulada_usina "24.4k linhas"
        mes mre_horario "30k linhas"
        mes mre_mensal "41 linhas"
        ano_mes mve_aporte_garantia_financeira "36 linhas"
        cnpj mve_contrapartes "10.4k linhas"
        cnpj_mes mve_liquidar_agente_comprador "5.4k linhas"
        cnpj_mes mve_liquidar_agente_vendedor "1.2k linhas"
        sem_chave mve_resultado_compra_venda "1.4k linhas"
        sem_chave mve_resultado_geral "2.8k linhas"
        mes mve_resultado_par_contratual "19.3k linhas"
        sem_chave mve_resumo_produto "4.5k linhas"
        cnpj_mes nao_aporte_garantia_financeira "9.9k linhas"
        cnpj operacao_balanceada_publica "113 linhas"
        cnpj_mes parcela_carga_consumo "1.3M linhas"
        sem_chave parcela_consumo_ramo_atividade "246.8k linhas"
        mes parcela_usina_montante_mensal "102.5k linhas"
        mes pch_acl "36 linhas"
        mes pch_cgh_gf_definida "37 linhas"
        mes pch_proinfa "37 linhas"
        mes penalidade_classe_mensal "366 linhas"
        mes penalidade_consumo_horario "114k linhas"
        mes penalidade_preco_mensal "39 linhas"
        mes perda_rb_horario "30k linhas"
        mes perda_rb_mes "41 linhas"
        sem_chave pld_final_historico "264 linhas"
        mes pld_final_medio "20 linhas"
        mes pld_horario "219.4k linhas"
        mes pld_horario_submercado "119.9k linhas"
        mes pld_media_diaria "8.6k linhas"
        mes pld_media_mensal "1.2k linhas"
        mes pld_media_semanal "5.3k linhas"
        mes pld_sombra "84.2k linhas"
        ano pldx_valor_anual "10 linhas"
        sem_chave premio_risco_hidrologico "7.8k linhas"
        mes proinfa_eol "39 linhas"
        mes proinfa_usina "4.1k linhas"
        mes qtd_hora_mes "36 linhas"
        cnpj_mes rd_atend_prod_contab_horario "4.8k linhas"
        cnpj_mes rd_atend_prod_contab_mensal "68 linhas"
        cnpj_mes rd_atend_prod_previo_horario "4.9k linhas"
        cnpj_mes rd_atend_prod_previo_mensal "66 linhas"
        cnpj_mes rd_disp_despacho_horario_sandbox "30k linhas"
        mes rd_disp_encargo_horario_sandbox "143.9k linhas"
        cnpj_mes rd_disp_encargo_perfil_mensal_sandbox "269 linhas"
        mes rd_disp_encargo_total_mensal_sandbox "49 linhas"
        cnpj_mes rd_disp_receita_penalidade_mensal_sandbox "272 linhas"
        mes rd_encargos_contab_horario "84.6k linhas"
        mes rd_encargos_contab_mensal "116 linhas"
        mes rd_encargos_previa_horario "84.6k linhas"
        mes rd_encargos_previa_mensal "116 linhas"
        cnpj_mes receita_venda_distribuidor_cota_nuclear "3k linhas"
        mes recursos_financeiros_conta_setorial "3.7k linhas"
        cnpj_mes repasse_risco_hidrologico "1.1M linhas"
        mes reserva_cessao_bio "33 linhas"
        mes reserva_encargo "38 linhas"
        mes reserva_inadimplencia "37 linhas"
        ano reserva_penalidade "3 linhas"
        mes reserva_receita_bio_pch_leilao "72 linhas"
        mes reserva_receita_eol_leilao "114 linhas"
        mes reserva_receita_leilao_pch_cgh "39 linhas"
        mes reserva_receita_leilao_sol "148 linhas"
        mes reserva_saldo_coner "36 linhas"
        cnpj_mes rgr_demonstrativo_entrada "3.7k linhas"
        cnpj_mes rgr_demonstrativo_saida "216 linhas"
        mes rrh_agente "25.1k linhas"
        mes rrh_geracao_horaria "27k linhas"
        mes rrh_geracao_submercado_horaria "99.4k linhas"
        mes rrh_repasse "36 linhas"
        mes rrv_mensal "39 linhas"
        mes saldo_geracao_renovavel "3.8k linhas"
        mes sazonalizacao_ccgf "36 linhas"
        mes sazonalizacao_contrato_ccearq "144 linhas"
        mes sazonalizacao_mre_gf_fator_ajuste "36 linhas"
        mes sazonalizacao_mre_gf_motorizacao_submercado "144 linhas"
        mes sumario_be_horario_submercado "119.9k linhas"
        mes sumario_distrib_mensal "39 linhas"
        mes sumario_mensal_ajuste "39 linhas"
        mes sumario_mensal_compra_venda_submercado "164 linhas"
        mes sumario_mensal_liquidacao "38 linhas"
        mes sumario_mensal_resultado "39 linhas"
        sem_chave termo_repactuacao_prh "78.3k linhas"
        cnpj url_fator_alavancagem "1.8k linhas"
        mes usina_cotista_ceg_distribuidor "204.8k linhas"
        mes usina_cotista_liquidacao_parcela "2.1k linhas"
        mes usina_cotista_nuclear "24 linhas"
        mes varejista_consumidor "90.5k linhas"
        mes varejista_subclasse "166 linhas"
    }
```

**3/8**

```mermaid
erDiagram
    CID10 ||..o{ br_epe_webmap : "categoria"
    EMPRESA_CNPJ ||--o{ br_epe_webmap : "cnpj"
    MUNICIPIO ||..o{ br_epe_webmap : "munic +4"
    UF ||--o{ br_epe_webmap : "sigla_uf"
    MUNICIPIO ||--o{ br_fnde_fundeb : "id_municipio +1"
    UF ||--o{ br_fnde_fundeb : "sigla_uf +1"
    MUNICIPIO ||--o{ br_fnde_pnae : "id_municipio"
    UF ||--o{ br_fnde_pnae : "sigla_uf"
    EMPRESA_CNPJ ||--o{ br_fnde_pnate : "cnpj"
    MUNICIPIO ||--o{ br_fnde_pnate : "id_municipio"
    UF ||--o{ br_fnde_pnate : "sigla_uf"
    MUNICIPIO ||..o{ br_funai_terras_indigenas : "municipio_nome"
    PAIS ||..o{ br_gbif_aves_marinhas : "pais"
    br_epe_webmap {
        mun_uf bases_combustiveis "280 linhas"
        mun_uf bases_glp "176 linhas"
        sem_chave cgh_existente "327 linhas"
        ano cgh_planejada "4 linhas"
        uf_cid dutos_escoamento "445 linhas"
        sem_chave eol_existente "1.1k linhas"
        ano eol_planejada "45 linhas"
        uf eolica_aerogeradores "4.5k linhas"
        sem_chave eolica_offshore_arranjo_eletrico "2.3k linhas"
        uf eolica_offshore_potencial "52 linhas"
        uf eolica_offshore_projetos "68 linhas"
        mun_uf estacoes_compressao "56 linhas"
        mun ferrovias_combustiveis_liquidos "623 linhas"
        uf gasodutos_distribuicao "19 linhas"
        mun_cid gasodutos_transporte "129 linhas"
        sem_chave h2_projetos "31 linhas"
        mun_uf instalacoes_processamento "21 linhas"
        sem_chave irradiacao_difusa "72.2k linhas"
        sem_chave irradiacao_direta_normal "72.2k linhas"
        sem_chave irradiacao_global_horizontal "72.2k linhas"
        sem_chave irradiacao_plano_inclinado "72.2k linhas"
        ano linhas_transmissao_existente "2.2k linhas"
        ano linhas_transmissao_planejada "433 linhas"
        sem_chave pch_existente "501 linhas"
        ano pch_planejada "35 linhas"
        mun pio_dutos "5 linhas"
        mun_uf pio_terminais "10 linhas"
        uf_cid pipe_alternativas_gasodutos_escoamento "10 linhas"
        mun_uf pipe_alternativas_polos_processamento "6 linhas"
        mun_uf_cnpj plantas_biodiesel "88 linhas"
        mun_uf_cnpj plantas_biometano "70 linhas"
        uf plantas_etanol "431 linhas"
        mun_uf polos_processamento_gas_natural "40 linhas"
        mun_uf pontos_entrega_gas_natural "165 linhas"
        sem_chave projetos_onshore "2k linhas"
        mun_uf sistemas_isolados "160 linhas"
        ano subestacoes_existente "927 linhas"
        ano subestacoes_planejada "179 linhas"
        uf subsistema_sistema_interligado_nacional "27 linhas"
        mun_uf terminais_gnl "12 linhas"
        mun_uf terminais_petroleo_e_derivados "117 linhas"
        sem_chave torres_anemometricas_ama "657 linhas"
        sem_chave ufv_existente "469 linhas"
        ano ufv_planejada "90 linhas"
        sem_chave uhe_existente "198 linhas"
        ano uhe_planejada "2 linhas"
        uf uhes_planejadas "201 linhas"
        sem_chave ute_biomassa_existente "327 linhas"
        ano ute_biomassa_planejada "16 linhas"
        sem_chave ute_fossil_existente "102 linhas"
        ano ute_fossil_planejada "9 linhas"
        sem_chave ute_nuclear_existente "2 linhas"
        ano ute_nuclear_planejada "1 linhas"
    }
    br_fnde_fundeb {
        uf_ano indicador_estadual "67.4k linhas"
        mun_uf_ano indicador_municipal "15M linhas"
    }
    br_fnde_pnae {
        mun_uf_ano alunos_atendidos "703.3k linhas"
    }
    br_fnde_pnate {
        mun_uf_cnpj alunos_atendidos "5.5k linhas"
    }
    br_funai_terras_indigenas {
        mun poligonos "665 linhas"
        mun pontos "163 linhas"
    }
    br_gbif_aves_marinhas {
        pais_ano_mes ocorrencias "17.8k linhas"
    }
```

**4/8**

```mermaid
erDiagram
    EMPRESA_CNPJ ||..o{ br_icmbio_embargos : "cpf_cnpj"
    MUNICIPIO ||..o{ br_icmbio_embargos : "municipio"
    PESSOA_CPF ||..o{ br_icmbio_embargos : "cpf_cnpj"
    UF ||..o{ br_icmbio_embargos : "uf"
    MUNICIPIO ||..o{ br_incra_acervo : "municipio +2"
    UF ||--o{ br_incra_acervo : "sigla_uf_arquivo"
    CBO ||--o{ br_inss_cat : "cbo_descricao"
    CNAE ||--o{ br_inss_cat : "cnae +1"
    EMPRESA_CNPJ ||--o{ br_inss_cat : "cnpj_cei_empregador"
    MUNICIPIO ||--o{ br_inss_cat : "id_municipio_6_segurado +1"
    CEP ||--o{ br_mcid_mcmv : "cep"
    EMPRESA_CNPJ ||--o{ br_mcid_mcmv : "cnpj_construtora_entidade"
    MUNICIPIO ||--o{ br_mcid_mcmv : "id_municipio"
    UF ||--o{ br_mcid_mcmv : "sigla_uf"
    MUNICIPIO ||--o{ br_mds_cadunico : "id_municipio"
    EMPRESA_CNPJ ||..o{ br_mf_divida_ativa : "cpf_cnpj"
    PESSOA_CPF ||..o{ br_mf_divida_ativa : "cpf_cnpj"
    UF ||--o{ br_mf_divida_ativa : "sigla_uf"
    CID10 ||..o{ br_mgi_compras_publicas : "categoria"
    EMPRESA_CNPJ ||--o{ br_mgi_compras_publicas : "cnpj +7"
    MUNICIPIO ||--o{ br_mgi_compras_publicas : "id_municipio"
    NCM_SH ||..o{ br_mgi_compras_publicas : "codigo_ncm +1"
    ORGAO ||--o{ br_mgi_compras_publicas : "codigo_orgao +2"
    PESSOA_CPF ||--o{ br_mgi_compras_publicas : "cpf +4"
    UF ||--o{ br_mgi_compras_publicas : "sigla_uf"
    EMPRESA_CNPJ ||--o{ br_mgi_pncp : "cnpj +2"
    br_icmbio_embargos {
        mun_uf_cnpj_cpf_ano termo_embargo "14.8k linhas"
    }
    br_incra_acervo {
        mun_uf assentamentos "8.2k linhas"
        sem_chave assentamentos_poligono "8.2k linhas"
        mun_uf sigef_parcelas "1.8M linhas"
        uf sigef_poligono "1.9M linhas"
        mun_uf snci_parcelas "52.8k linhas"
        uf snci_poligono "52.8k linhas"
    }
    br_inea_boletim {
        sem_chave atos_pdf "7.1k linhas"
        ano boletins "1.1k linhas"
        sem_chave empresas "6.9k linhas"
        sem_chave processos "7.2k linhas"
        sem_chave tipos_documento "2.6k linhas"
    }
    br_inss_cat {
        mun_cnpj_cnae_cbo_mes comunicacao "7.8M linhas"
    }
    br_mcid_mcmv {
        mun_uf_cep_cnpj empreendimentos_subsidiados "26.1k linhas"
        mun_uf_ano_mes financiamento_fgts "795.7k linhas"
    }
    br_mds_cadunico {
        sem_chave indicadores_catalogo "139 linhas"
        mun indicadores_municipio "350.1M linhas"
    }
    br_mf_divida_ativa {
        uf_cnpj_cpf_ano fgts "11.5M linhas"
        uf_cnpj_cpf_ano previdenciario "135M linhas"
    }
    br_mgi_compras_publicas {
        orgao_ano ata_registro_preco "402.7k linhas"
        ano ata_registro_preco_item "2.3M linhas"
        ncm catalogo_material "345.3k linhas"
        sem_chave catalogo_servico "3k linhas"
        orgao_ano compra_sem_licitacao "5.2M linhas"
        cnpj_cpf_orgao_ano compra_sem_licitacao_item "4.8M linhas"
        mun_cnpj_orgao_ano contratacao "1M linhas"
        cnpj_ncm_ano contratacao_item "9.2M linhas"
        cnpj_ano contratacao_item_resultado "6.6M linhas"
        cnpj_cpf_cid contrato "712.1k linhas"
        sem_chave contrato_item "2.1M linhas"
        sem_chave dicionario "82 linhas"
        mun_uf_cnpj_cpf fornecedor "962k linhas"
        mun_ano licitacao "940.7k linhas"
        cnpj_cpf_ano licitacao_item "4.7M linhas"
        ano licitacao_item_pregao "24.8M linhas"
        orgao_ano licitacao_pregao "1.1M linhas"
        cnpj_orgao orgao "12.1k linhas"
        ano pregao_item_evento "16.3M linhas"
        cnpj_cpf_ano pregao_item_oferta "18.7M linhas"
        mun_uf_cnpj_orgao unidade_administrativa "45.7k linhas"
    }
    br_mgi_pncp {
        cnpj_ano ata_registro_preco "1.3M linhas"
        ano contratacao "4.3M linhas"
        sem_chave dicionario "224 linhas"
        cnpj_ano instrumento_cobranca "318k linhas"
    }
```

**5/8**

```mermaid
erDiagram
    CEP ||--o{ br_minc_salic : "cep"
    EMPRESA_CNPJ ||--o{ br_minc_salic : "cnpjcpf"
    MUNICIPIO ||..o{ br_minc_salic : "municipio"
    PESSOA_CPF ||..o{ br_minc_salic : "cgccpf +6"
    UF ||..o{ br_minc_salic : "uf +1"
    MUNICIPIO ||--o{ br_mps_beneficios : "id_municipio"
    UF ||--o{ br_mps_beneficios : "sigla_uf"
    CNAE ||--o{ br_mte_listasuja : "cnae +1"
    EMPRESA_CNPJ ||--o{ br_mte_listasuja : "cnpj +1"
    MUNICIPIO ||--o{ br_mte_listasuja : "id_municipio +1"
    PESSOA_CPF ||--o{ br_mte_listasuja : "cpf"
    UF ||--o{ br_mte_listasuja : "sigla_uf"
    UF ||--o{ br_ons_avaliacao_operacao : "sigla_uf"
    br_minc_salic {
        sem_chave areas "7 linhas"
        cpf captacoes "194.6k linhas"
        uf_cpf captacoes_detalhe "vazia"
        sem_chave cidades "5.6k linhas"
        uf_cep_cnpj_cpf entidades "217.6k linhas"
        uf_cep_cnpj_cpf entidades_2014 "102.4k linhas"
        uf estados "28 linhas"
        mun_uf_cpf incentivadores "114k linhas"
        sem_chave incentivos "173.8k linhas"
        uf_cnpj_cpf incentivos_detalhe "vazia"
        cpf pagamentos "2.8M linhas"
        uf_cpf pagamentos_detalhe "vazia"
        uf projetos "214k linhas"
        uf projetos_2014 "127k linhas"
        mun_uf_cpf_ano projetos_api "63.4k linhas"
        sem_chave projetos_texto "63.4k linhas"
        sem_chave recibos "245.6k linhas"
        sem_chave segmentos "106 linhas"
    }
    br_mps_beneficios {
        mun_uf_ano_mes beneficio_concedido_municipio_mes "26.5M linhas"
        mun_uf_ano_mes beneficio_mantido_municipio_mes "54.7M linhas"
        sem_chave dicionario_especie "67 linhas"
    }
    br_mte_listasuja {
        uf_cnpj_cpf_ano ceac "14 linhas"
        uf_cnpj_cpf_ano ceac_historico "63 linhas"
        uf_cnpj_cpf_cnae_ano empregadores "507 linhas"
        uf_cnpj_cpf_cnae_ano empregadores_historico "1.6k linhas"
        mun_uf_cnpj_cpf_cnae_ano empregadores_municipio "660 linhas"
    }
    br_ons_avaliacao_operacao {
        ano_mes energia_armazenada_reservatorio "633.3k linhas"
        ano_mes energia_natural_afluente "1.3M linhas"
        ano_mes geracao_termica_motivo_despacho "10.4M linhas"
        uf_ano_mes geracao_usina "71.1M linhas"
        sem_chave reservatorio "159 linhas"
        uf_ano_mes restricao_operacao_usinas_eolicas "6.3M linhas"
    }
```

**6/8**

```mermaid
erDiagram
    br_ons_dados_abertos {
        sem_chave acesso_consumidor "366 linhas"
        sem_chave acesso_distribuidor "1.2k linhas"
        sem_chave acesso_gerador "4.6k linhas"
        sem_chave acesso_provisorio "417 linhas"
        sem_chave balanco_dessem_detalhe "102.2k linhas"
        sem_chave balanco_dessem_geral "104.4k linhas"
        sem_chave balanco_energia_subsistema_ho "1.2M linhas"
        sem_chave capacidade_geracao "5.8k linhas"
        sem_chave capacidade_transformacao "2k linhas"
        sem_chave carga_energia_di "39.3k linhas"
        sem_chave carga_energia_me "1.3k linhas"
        sem_chave cargaglobal_roraima "40.2k linhas"
        sem_chave classificacao_evt "17.5k linhas"
        sem_chave cmo_se "4.6k linhas"
        sem_chave cmo_tm "475.6k linhas"
        sem_chave curva_carga_ho "942.7k linhas"
        ano_mes cvu_usitermica_se "107.5k linhas"
        sem_chave dados_hidrologicos_di "4.2M linhas"
        sem_chave dados_hidrologicos_ho "21.2M linhas"
        sem_chave demanda_maxima_di "4.2k linhas"
        sem_chave deprec_fluv "415.3k linhas"
        sem_chave deprec_hidro "1.6M linhas"
        sem_chave disponibilidade_usina_ho "24.7M linhas"
        sem_chave ear_bacia_di "222.5k linhas"
        sem_chave ear_ree_di "45.5k linhas"
        sem_chave ear_reservatorio_di "710.3k linhas"
        sem_chave ear_subsistema_di "39.3k linhas"
        sem_chave ena_bacia_di "222.5k linhas"
        sem_chave ena_ree_di "45.5k linhas"
        sem_chave ena_reservatorio_di "1.5M linhas"
        sem_chave ena_subsistema_di "39.3k linhas"
        sem_chave energia_vertida_turbinavel_ho "16.5M linhas"
        sem_chave equipamento_controle_reativo "1.7k linhas"
        sem_chave fator_capacidade_2_di "15.4M linhas"
        ano fsarh "10.9k linhas"
        ano fsarh_tabela "2.3k linhas"
        sem_chave geracao_exportacao_internacional_ho "36.3k linhas"
        sem_chave geracao_itaipu "235.5k linhas"
        sem_chave geracao_termica_despacho_2_ho "16M linhas"
        sem_chave geracao_usina_2_ho "87.8M linhas"
        sem_chave grandezas_fluviometricas_di "1.5M linhas"
        sem_chave hist_despacho_energia "158.1M linhas"
        sem_chave importacaoenergia_comercial_2_ho "2.5M linhas"
        sem_chave ind_confiarb_atls "1.8k linhas"
        sem_chave ind_confiarb_ccal "29k linhas"
        sem_chave ind_confiarb_ccat "23.3k linhas"
        sem_chave ind_confiarb_ciper "9.5k linhas"
        sem_chave ind_confiarb_dreq_freq "9.5k linhas"
        sem_chave ind_confiarb_energianaosuprida "9.5k linhas"
        sem_chave ind_confiarb_robustez "37.9k linhas"
        sem_chave ind_confiarb_severidade "9.4k linhas"
        sem_chave ind_disponibilidade_fgeracao_uge_an "16.1k linhas"
        sem_chave ind_disponibilidade_fgeracao_uge_me "187.5k linhas"
        sem_chave ind_disponibilidade_ft_conversor_me "236 linhas"
        sem_chave ind_disponibilidade_ft_reativo_me "7.4k linhas"
        sem_chave ind_disponibilidade_ft_trlt_me "3k linhas"
        sem_chave ind_disponibilidade_geracao_sin "190 linhas"
        sem_chave ind_providencia_ecpa_pcpa "50.2k linhas"
        sem_chave ind_qualid_dfd_evento "70 linhas"
        sem_chave ind_qualid_dfd_meano "2.1k linhas"
        sem_chave ind_qualid_dfp_regime "4.2k linhas"
        sem_chave intercambio_internacional_ho "659.5k linhas"
        sem_chave intercambio_modalidade_ho "1.3M linhas"
        sem_chave intercambio_nacional_ho "915.4k linhas"
        sem_chave interrupcao_carga "8.4k linhas"
        sem_chave linha_transmissao "2.3k linhas"
        sem_chave modalidade_usina "6.1k linhas"
        sem_chave oferta_respostademanda "1.2k linhas"
        sem_chave ofertapreco_importacao_se "4.5k linhas"
        sem_chave pequenoreforcotr "929 linhas"
        sem_chave precipitacao_estacao_di "832.2k linhas"
        ano_mes previsaocargaglobalpmo "360 linhas"
        ano_mes previsaocargasemanal "446 linhas"
        sem_chave programacao_diaria "149.6M linhas"
        sem_chave programacao_fluxo_controlado "1.5M linhas"
        sem_chave programacao_x_previsao "20.5M linhas"
        sem_chave res_cotaareavolume "9.2M linhas"
        sem_chave res_volumeespera "182.3k linhas"
        sem_chave reservatorio "162 linhas"
        sem_chave restricao_coff_eolica_detail_tm "82.9M linhas"
        sem_chave restricao_coff_eolica_intrasemihora "5M linhas"
        sem_chave restricao_coff_eolica_tm "13.5M linhas"
        sem_chave restricao_coff_fotovoltaica_detail_tm "21.3M linhas"
        sem_chave restricao_coff_fotovoltaica_intrasemihora "1.4M linhas"
        sem_chave restricao_coff_fotovoltaica_tm "3.2M linhas"
        sem_chave subestacao "1.7k linhas"
        sem_chave taxa_teif_teip "29.9k linhas"
        sem_chave taxa_teif_teip_oper "29.9k linhas"
        sem_chave taxa_teif_teip_parametro "682.7k linhas"
        sem_chave uge_opera_csi "300.1k linhas"
        sem_chave usi_servicoancilar_sandbox "4.5k linhas"
        sem_chave usina_conjunto "2.5k linhas"
        sem_chave usina_pqu "1.3k linhas"
    }
```

**7/8**

```mermaid
erDiagram
    MUNICIPIO ||--o{ br_presidencia_comunicabr : "id_municipio"
    UF ||--o{ br_presidencia_comunicabr : "sigla_uf"
    MUNICIPIO ||--o{ br_prf_acidentes : "id_municipio"
    UF ||--o{ br_prf_acidentes : "sigla_uf"
    MUNICIPIO ||--o{ br_prf_infracoes : "id_municipio"
    UF ||--o{ br_prf_infracoes : "sigla_uf +1"
    CEP ||--o{ br_rodado_eleicoes : "cep"
    MUNICIPIO ||--o{ br_rodado_eleicoes : "id_municipio +2"
    SETOR_CENSITARIO ||--o{ br_rodado_eleicoes : "id_setor_censitario"
    UF ||--o{ br_rodado_eleicoes : "sigla_uf"
    MUNICIPIO ||--o{ br_rodado_indicadores_municipais : "id_municipio"
    UF ||--o{ br_rodado_indicadores_municipais : "sigla_uf"
    MUNICIPIO ||--o{ br_sedec_desastres : "id_municipio"
    UF ||--o{ br_sedec_desastres : "sigla_uf"
    EMPRESA_CNPJ ||..o{ br_sema_mt_embargos : "CPFCNPJ +2"
    MUNICIPIO ||..o{ br_sema_mt_embargos : "MUNICIPIO_DO_DANO"
    PESSOA_CPF ||..o{ br_sema_mt_embargos : "CPFCNPJ +2"
    MUNICIPIO ||..o{ br_semas_pa_ldi : "municipio"
    CEP ||--o{ br_senatran_estatisticas : "cep"
    MUNICIPIO ||--o{ br_senatran_estatisticas : "id_municipio"
    UF ||--o{ br_senatran_estatisticas : "sigla_uf"
    MUNICIPIO ||--o{ br_senatran_frota : "id_municipio"
    UF ||--o{ br_senatran_frota : "sigla_uf"
    MUNICIPIO ||--o{ br_sgb_setorizacao_risco : "id_municipio"
    UF ||--o{ br_sgb_setorizacao_risco : "sigla_uf"
    MUNICIPIO ||--o{ br_stn_capag : "id_municipio"
    CEP ||--o{ br_susep_dados_abertos : "cep"
    EMPRESA_CNPJ ||--o{ br_susep_dados_abertos : "cnpj"
    br_ons_estimativa_custos {
        ano_mes balanco_energia_subsistemas "1.1M linhas"
        ano_mes balanco_energia_subsistemas_dessem "38.2k linhas"
        ano_mes custo_marginal_operacao_semanal "4k linhas"
        ano_mes custo_marginal_operacao_semi_horario "285.9k linhas"
        ano_mes custo_variavel_unitario_usinas_termicas "21.4k linhas"
    }
    br_pncp {
        ano contratos "4.5M linhas"
    }
    br_presidencia_comunicabr {
        ano brasil "1.2k linhas"
        mun_uf_ano municipio "3.1M linhas"
        uf_ano uf "29.1k linhas"
    }
    br_prf_acidentes {
        mun_uf_ano ocorrencia "2.2M linhas"
        mun_uf_ano pessoa "5.2M linhas"
        mun_uf_ano pessoa_causa_tipo "4.5M linhas"
    }
    br_prf_infracoes {
        mun_uf_ano infracoes "63.2M linhas"
    }
    br_rodado_eleicoes {
        mun local_2026_coord_cnefe "235 linhas"
        mun_uf mudanca_local_2turno_2026 "383 linhas"
        mun_uf_setor_cep_ano secao_setor "1M linhas"
        mun_uf secoes_local_mudou_2026_2t "983 linhas"
        mun_setor_ano setor_local "1.2M linhas"
    }
    br_rodado_indicadores_municipais {
        mun_uf_ano_mes municipio "12.4M linhas"
    }
    br_sedec_desastres {
        mun_uf_ano reconhecimentos_realizados "47.7k linhas"
        mun_uf reconhecimentos_vigentes "20.4k linhas"
    }
    br_sema_mt_embargos {
        mun_cnpj_cpf_ano areas_desembargadas "6.9k linhas"
        cnpj_cpf_ano areas_embargadas "20.2k linhas"
    }
    br_semas_pa_ldi {
        mun_ano areas_embargadas "5.4k linhas"
    }
    br_senatran_estatisticas {
        mun_uf_ano_mes municipio_ano_fabricacao_modelo "62.6M linhas"
        mun_uf_cep_ano_mes municipio_cep "5.3M linhas"
        mun_uf_ano_mes municipio_cor "11.6M linhas"
        mun_uf_ano_mes municipio_potencia "129M linhas"
        mun_uf_ano_mes municipio_restricao "5.3M linhas"
        mun_uf_ano_mes municipio_tipo_especie_eixos "30.7M linhas"
        uf_ano_mes uf_tipo "161k linhas"
    }
    br_senatran_frota {
        mun_uf_ano_mes municipio_tipo "20.3M linhas"
    }
    br_sgb_setorizacao_risco {
        mun_uf_ano setores "18.9k linhas"
    }
    br_stn_capag {
        mun_ano municipios_base_calculo "3M linhas"
    }
    br_susep_dados_abertos {
        cnpj_mes administradores "3.2k linhas"
        cnpj_mes contabeis_ativo "776.2k linhas"
        cnpj_mes contabeis_dfcd "290.4k linhas"
        cnpj_mes contabeis_dfci "387.2k linhas"
        cnpj_mes contabeis_dmpl "733.7k linhas"
        cnpj_mes contabeis_dmps "32.9k linhas"
        cnpj_mes contabeis_dre "741.7k linhas"
        cnpj_mes contabeis_drer "37.9k linhas"
        cnpj_mes contabeis_passivo "570.7k linhas"
        cnpj_mes despesas_beneficios "6.8k linhas"
        cnpj_mes despesas_resgates "4.5k linhas"
        cnpj_mes despesas_resseguros "1.9k linhas"
        cnpj_mes despesas_seguros "626.9k linhas"
        cep empresas_cadastro "371 linhas"
        sem_chave empresas_mercado "9 linhas"
        cnpj produtos "32.6k linhas"
        cnpj_mes provisoes_previdencia "123.7k linhas"
        cnpj_mes provisoes_resseguros "18.5k linhas"
        cnpj_mes provisoes_seguros "6.9M linhas"
        cnpj_mes receitas_previdencia "8.2k linhas"
        cnpj_mes receitas_resseguros "1.9k linhas"
        cnpj_mes receitas_seguros "628.5k linhas"
    }
```

**8/8**

```mermaid
erDiagram
    MUNICIPIO ||--o{ br_ufmg_censo_demografico_1872 : "id_municipio_1872"
    MUNICIPIO ||..o{ politicos : "municipio_nascimento"
    PARTIDO ||..o{ politicos : "partido"
    PESSOA_CPF ||--o{ politicos : "cpf"
    UF ||..o{ politicos : "uf"
    br_ufmg_censo_demografico_1872 {
        sem_chave dicionario "1.8k linhas"
        mun_ano domicilio_corrigido_municipio "636 linhas"
        mun_ano domicilio_corrigido_paroquia "1.4k linhas"
        ano domicilio_corrigido_provincia "21 linhas"
        mun_ano domicilio_original_municipio "636 linhas"
        mun_ano domicilio_original_paroquia "1.4k linhas"
        ano domicilio_original_provincia "21 linhas"
        mun_ano estrangeiro_nacionalidade_corrigido_municipio "19.1k linhas"
        mun_ano estrangeiro_nacionalidade_corrigido_paroquia "43.2k linhas"
        ano estrangeiro_nacionalidade_corrigido_provincia "630 linhas"
        mun_ano estrangeiro_nacionalidade_original_municipio "19.7k linhas"
        mun_ano estrangeiro_nacionalidade_original_paroquia "44.6k linhas"
        ano estrangeiro_nacionalidade_original_provincia "651 linhas"
        mun_ano homem_origem_brasileira_corrigido_municipio "15.3k linhas"
        mun_ano homem_origem_brasileira_corrigido_paroquia "34.6k linhas"
        ano homem_origem_brasileira_corrigido_provincia "504 linhas"
        mun_ano homem_origem_brasileira_original_municipio "16.5k linhas"
        mun_ano homem_origem_brasileira_original_paroquia "37.4k linhas"
        ano homem_origem_brasileira_original_provincia "546 linhas"
        mun_ano mulher_origem_brasileira_corrigido_municipio "15.3k linhas"
        mun_ano mulher_origem_brasileira_corrigido_paroquia "34.6k linhas"
        ano mulher_origem_brasileira_corrigido_provincia "504 linhas"
        mun_ano mulher_origem_brasileira_original_municipio "16.5k linhas"
        mun_ano mulher_origem_brasileira_original_paroquia "37.4k linhas"
        ano mulher_origem_brasileira_original_provincia "546 linhas"
        mun_ano municipio "642 linhas"
        mun_ano paroquia "1.5k linhas"
        mun_ano populacao_ausente_idade_corrigido_municipio "19.7k linhas"
        mun_ano populacao_ausente_idade_corrigido_paroquia "44.6k linhas"
        ano populacao_ausente_idade_corrigido_provincia "651 linhas"
        mun_ano populacao_ausente_idade_original_municipio "21.6k linhas"
        mun_ano populacao_ausente_idade_original_paroquia "49k linhas"
        ano populacao_ausente_idade_original_provincia "714 linhas"
        mun_ano populacao_geral_corrigido_municipio "15.3k linhas"
        mun_ano populacao_geral_corrigido_paroquia "34.6k linhas"
        ano populacao_geral_corrigido_provincia "504 linhas"
        mun_ano populacao_geral_original_municipio "15.3k linhas"
        mun_ano populacao_geral_original_paroquia "34.6k linhas"
        ano populacao_geral_original_provincia "504 linhas"
        mun_ano populacao_presente_idade_corrigido_municipio "19.7k linhas"
        mun_ano populacao_presente_idade_corrigido_paroquia "44.6k linhas"
        ano populacao_presente_idade_corrigido_provincia "651 linhas"
        mun_ano populacao_presente_idade_original_municipio "21.6k linhas"
        mun_ano populacao_presente_idade_original_paroquia "49k linhas"
        ano populacao_presente_idade_original_provincia "714 linhas"
        mun_ano populacao_total_idade_corrigido_municipio "19.7k linhas"
        mun_ano populacao_total_idade_corrigido_paroquia "44.6k linhas"
        ano populacao_total_idade_corrigido_provincia "651 linhas"
        mun_ano profissao_corrigido_municipio "24.8k linhas"
        mun_ano profissao_corrigido_paroquia "56.2k linhas"
        ano profissao_corrigido_provincia "819 linhas"
        mun_ano profissao_original_municipio "26.1k linhas"
        mun_ano profissao_original_paroquia "59k linhas"
        ano profissao_original_provincia "861 linhas"
        ano provincia "21 linhas"
        mun_ano resumo_geral_corrigido_municipio "90.9k linhas"
        mun_ano resumo_geral_corrigido_paroquia "205.9k linhas"
        ano resumo_geral_corrigido_provincia "3k linhas"
    }
    politicos {
        mun_uf_cpf_partido contato "7.7k linhas"
    }
```

---

## Sem ligação documentada

### Datasets (47)

Nenhuma coluna reconhecida como chave de nenhum hub. Alguns são séries nacionais sem recorte geográfico ou de entidade (índices de preço, cotações, agregados nacionais); o resto são fontes raspadas cujo identificador ainda não foi mapeado — esses são os candidatos às próximas pontes no `join_keys.md`.

- `br_ana_bho` — `topologia`
- `br_ana_reservatorios` — `sin`
- `br_anac_dadosabertos` — `pontualidade`, `rab`, `voos`
- `br_b3_cotacoes` — `cotacoes`
- `br_bcb_desenrola` — `dados`
- `br_bcb_ptax` — `cotacao_dolar_dia`, `cotacao_moeda_dia`, `moedas`
- `br_bcb_sgs` — `series`
- `br_bd_diretorios_data_tempo` — `ano`, `bimestre`, `data`, `dia`, `hora`, `mes`, `minuto`, `segundo`, `semestre`, `tempo`, `trimestre`
- `br_caixa_sorteios` — `megasena`
- `br_ce_fortaleza_sefin_iptu` — `face_quadra`
- `br_fgv_igp` — `igp_10_mes`, `igp_di_ano`, `igp_di_mes`, `igp_m_ano`, `igp_m_mes`, `igp_og_ano`, `igp_og_mes`
- `br_fipe_veiculos` — `precos`
- `br_ggb_relatorio_lgbtqi` — `brasil`, `causa_obito`, `grupo_lgbtqia`, `local`, `raca_cor`
- `br_ibge_ipp` — `mes_categoria_economica`, `mes_grupo_industrial`, `mes_industria_atividade`, `mes_industria_extrativa`, `mes_industria_geral`, `mes_industria_transformacao`
- `br_ibge_tabuas_mortalidade` — `tabua_completa`
- `br_inea_boletim` — `atos_pdf`, `boletins`, `empresas`, `processos`, `tipos_documento`
- `br_ipea_atlasviolencia` — `series`, `valores_nacional`
- `br_me_estoque_divida_publica` — `microdados`
- `br_me_exportadoras_importadoras` — `dicionario`
- `br_me_siape` — `servidores_executivo_federal`
- `br_me_sic` — `dicionario`, `transferencia`
- `br_me_siorg` — `remuneracao`
- `br_mec_prouni` — `dicionario`
- `br_ms_sipni_dicionarios` — `cobertura_indicadores`, `doses_tipo`, `faixa_etaria`, `vacinas`
- `br_ons_dados_abertos` — `acesso_consumidor`, `acesso_distribuidor`, `acesso_gerador`, `acesso_provisorio`, `balanco_dessem_detalhe`, `balanco_dessem_geral`, `balanco_energia_subsistema_ho`, `capacidade_geracao`, `capacidade_transformacao`, `carga_energia_di`, `carga_energia_me`, `cargaglobal_roraima`, `classificacao_evt`, `cmo_se`, `cmo_tm`, `curva_carga_ho`, `cvu_usitermica_se`, `dados_hidrologicos_di`, `dados_hidrologicos_ho`, `demanda_maxima_di`, `deprec_fluv`, `deprec_hidro`, `disponibilidade_usina_ho`, `ear_bacia_di`, `ear_ree_di`, `ear_reservatorio_di`, `ear_subsistema_di`, `ena_bacia_di`, `ena_ree_di`, `ena_reservatorio_di`, `ena_subsistema_di`, `energia_vertida_turbinavel_ho`, `equipamento_controle_reativo`, `fator_capacidade_2_di`, `fsarh`, `fsarh_tabela`, `geracao_exportacao_internacional_ho`, `geracao_itaipu`, `geracao_termica_despacho_2_ho`, `geracao_usina_2_ho`, `grandezas_fluviometricas_di`, `hist_despacho_energia`, `importacaoenergia_comercial_2_ho`, `ind_confiarb_atls`, `ind_confiarb_ccal`, `ind_confiarb_ccat`, `ind_confiarb_ciper`, `ind_confiarb_dreq_freq`, `ind_confiarb_energianaosuprida`, `ind_confiarb_robustez`, `ind_confiarb_severidade`, `ind_disponibilidade_fgeracao_uge_an`, `ind_disponibilidade_fgeracao_uge_me`, `ind_disponibilidade_ft_conversor_me`, `ind_disponibilidade_ft_reativo_me`, `ind_disponibilidade_ft_trlt_me`, `ind_disponibilidade_geracao_sin`, `ind_providencia_ecpa_pcpa`, `ind_qualid_dfd_evento`, `ind_qualid_dfd_meano`, `ind_qualid_dfp_regime`, `intercambio_internacional_ho`, `intercambio_modalidade_ho`, `intercambio_nacional_ho`, `interrupcao_carga`, `linha_transmissao`, `modalidade_usina`, `oferta_respostademanda`, `ofertapreco_importacao_se`, `pequenoreforcotr`, `precipitacao_estacao_di`, `previsaocargaglobalpmo`, `previsaocargasemanal`, `programacao_diaria`, `programacao_fluxo_controlado`, `programacao_x_previsao`, `res_cotaareavolume`, `res_volumeespera`, `reservatorio`, `restricao_coff_eolica_detail_tm`, `restricao_coff_eolica_intrasemihora`, `restricao_coff_eolica_tm`, `restricao_coff_fotovoltaica_detail_tm`, `restricao_coff_fotovoltaica_intrasemihora`, `restricao_coff_fotovoltaica_tm`, `subestacao`, `taxa_teif_teip`, `taxa_teif_teip_oper`, `taxa_teif_teip_parametro`, `uge_opera_csi`, `usi_servicoancilar_sandbox`, `usina_conjunto`, `usina_pqu`
- `br_ons_estimativa_custos` — `balanco_energia_subsistemas`, `balanco_energia_subsistemas_dessem`, `custo_marginal_operacao_semanal`, `custo_marginal_operacao_semi_horario`, `custo_variavel_unitario_usinas_termicas`
- `br_pncp` — `contratos`
- `br_sfb_concessoes` — `contratos`, `producao`
- `br_stf_corte_aberta` — `decisoes`, `dicionario`
- `br_stj_dadosabertos` — `documentos`
- `br_tce_to` — `pautas`
- `br_tcu_dadosabertos` — `dados`
- `eu_sanctions` — `sanctions`
- `global_ibge_tabua_mares` — `estacoes`, `previsao`
- `global_icij_offshoreleaks` — `addresses`, `entities`, `intermediaries`, `officers`, `other`, `relationships`
- `global_ofac_sanctions` — `sanctions`
- `global_opensanctions` — `entities`
- `mundo_transfermarkt_competicoes` — `brasileirao_serie_a`, `copa_brasil`
- `mundo_transfermarkt_competicoes_internacionais` — `champions_league`
- `un_sanctions` — `sanctions`
- `us_harvard_ned` — `parliamentary_elections`, `presidential_elections`
- `world_ampas_oscar` — `winner_demographics`
- `world_iea_pirls` — `dictionary`, `home_context`, `school_context`, `student_achievement`, `student_context`, `student_teacher_link`, `teacher_context`, `within_country_scoring_reliability`
- `world_iea_timss` — `dictionary`, `home_context_grade_4`, `school_context_grade_4`, `school_context_grade_8`, `student_achievement_grade_4`, `student_achievement_grade_8`, `student_context_grade_4`, `student_context_grade_8`, `teacher_context_grade_4`, `teacher_mathematics_grade_8`, `teacher_science_grade_8`
- `world_imdb_movies` — `top_movies_per_year`
- `world_noaa_etopo` — `etopo2022_60s_america_sul`
- `world_sofascore_competicoes_futebol` — `brasileirao_serie_a`, `uefa_champions_league`

### Tabelas (665)

Tabelas que não carregam chave alguma, inclusive dentro de datasets que se conectam pelas outras tabelas (dicionários, agregados nacionais, metadados):

`br_ana_bho.topologia`, `br_ana_reservatorios.sin`, `br_ana_telemetria.series_chuva_diaria`, `br_ana_telemetria.series_chuva_mensal`, `br_ana_telemetria.series_cota_diaria`, `br_ana_telemetria.series_cota_mensal`, `br_ana_telemetria.series_cota_mensal_completa`, `br_ana_telemetria.series_vazao_diaria`, `br_ana_telemetria.series_vazao_mensal`, `br_ana_telemetria.series_vazao_mensal_completa`, `br_anac_dadosabertos.pontualidade`, `br_anac_dadosabertos.rab`, `br_anac_dadosabertos.voos`, `br_aneel_dadosabertos.indicadores_continuidade_dominio`, `br_aneel_dadosabertos.siga_empreendimentos_geracao`, `br_aneel_sigel.eol_linhas_transmissao`, `br_aneel_sigel.eol_poligonos_parque`, `br_aneel_sigel.ons_linhas_transmissao`, `br_aneel_sigel.ons_sistemas_isolados`, `br_aneel_sigel.ons_subestacoes`, `br_anm.scm_guia_de_utilizacao_autorizada`, `br_anm_barragens.manchas_inundacao`, `br_anp_dados_abertos.incidentes_classificacao`, `br_anp_dados_abertos.incidentes_feridos`, `br_anp_dados_abertos.incidentes_substancias`, `br_anp_dados_abertos.incidentes_tipo`, `br_anp_geo.basemap_batimetria_sirgas2000`, `br_anp_geo.bd_anp_bacias_sedimentares2`, `br_anp_geo.bd_anp_bacias_sedimentares_sirgas`, `br_anp_geo.bd_anp_blcs_arr_opp4`, `br_anp_geo.bd_anp_blcs_arrm_cessao_onerosa1`, `br_anp_geo.bd_anp_blcs_arrm_cessao_onerosa2`, `br_anp_geo.bd_anp_blcs_arrm_opc1`, `br_anp_geo.bd_anp_blcs_arrm_opc2`, `br_anp_geo.bd_anp_blcs_arrm_opc3`, `br_anp_geo.bd_anp_blcs_arrm_opc4`, `br_anp_geo.bd_anp_blcs_arrm_opc5`, `br_anp_geo.bd_anp_blcs_arrm_opp1`, `br_anp_geo.bd_anp_blcs_arrm_opp2`, `br_anp_geo.bd_anp_blcs_arrm_r10_sirgas`, `br_anp_geo.bd_anp_blcs_arrm_r11_sirgas`, `br_anp_geo.bd_anp_blcs_arrm_r12_sirgas`, `br_anp_geo.bd_anp_blcs_arrm_r13_sirgas`, `br_anp_geo.bd_anp_blcs_arrm_r14_sirgas`, `br_anp_geo.bd_anp_blcs_arrm_r15_sirgas`, `br_anp_geo.bd_anp_blcs_arrm_r16_sirgas`, `br_anp_geo.bd_anp_blcs_arrm_r17_sirgas`, `br_anp_geo.bd_anp_blcs_arrm_r5_sirgas`, `br_anp_geo.bd_anp_blcs_arrm_r6_sirgas`, `br_anp_geo.bd_anp_blcs_arrm_r7_sirgas`, `br_anp_geo.bd_anp_blcs_arrm_r9_sirgas`, `br_anp_geo.bd_anp_blcs_ofer_cessao_onerosa_lveco1`, `br_anp_geo.bd_anp_blcs_ofer_cessao_onerosa_lveco2`, `br_anp_geo.bd_anp_blcs_ofer_opc1`, `br_anp_geo.bd_anp_blcs_ofer_opc2`, `br_anp_geo.bd_anp_blcs_ofer_opc3`, `br_anp_geo.bd_anp_blcs_ofer_opc4`, `br_anp_geo.bd_anp_blcs_ofer_opc5`, `br_anp_geo.bd_anp_blcs_ofer_r0`, `br_anp_geo.bd_anp_blcs_ofer_r1`, `br_anp_geo.bd_anp_blcs_ofer_r2`, `br_anp_geo.bd_anp_blcs_ofer_r3`, `br_anp_geo.bd_anp_blcs_ofer_r4`, `br_anp_geo.bd_anp_blcs_ofer_r5_sirgas`, `br_anp_geo.bd_anp_blcs_ofer_r6_sirgas`, `br_anp_geo.bd_anp_bloc_ofer_r10_sirgas`, `br_anp_geo.bd_anp_bloc_ofer_r11_sirgas`, `br_anp_geo.bd_anp_bloc_ofer_r12_sirgas`, `br_anp_geo.bd_anp_bloc_ofer_r13_sirgas`, `br_anp_geo.bd_anp_bloc_ofer_r14_sirgas`, `br_anp_geo.bd_anp_bloc_ofer_r15_sirgas`, `br_anp_geo.bd_anp_bloc_ofer_r16_sirgas`, `br_anp_geo.bd_anp_bloc_ofer_r17_sirgas`, `br_anp_geo.bd_anp_bloc_ofer_r7_sirgas`, `br_anp_geo.bd_anp_bloc_ofer_r9_sirgas`, `br_anp_geo.bd_anp_blocos_arrematados_partilha_1`, `br_anp_geo.bd_anp_blocos_arrematados_partilha_2`, `br_anp_geo.bd_anp_blocos_arrematados_partilha_3`, `br_anp_geo.bd_anp_blocos_arrematados_partilha_4`, `br_anp_geo.bd_anp_blocos_arrematados_partilha_5`, `br_anp_geo.bd_anp_blocos_arrematados_partilha_6`, `br_anp_geo.bd_anp_blocos_arrematados_r0`, `br_anp_geo.bd_anp_blocos_arrematados_r1`, `br_anp_geo.bd_anp_blocos_arrematados_r2`, `br_anp_geo.bd_anp_blocos_arrematados_r3`, `br_anp_geo.bd_anp_blocos_arrematados_r4`, `br_anp_geo.bd_anp_blocos_exploratorios_sirgas`, `br_anp_geo.bd_anp_campos_producao_sirgas`, `br_anp_geo.bd_anp_dados_tecnicos_nao_sismicos`, `br_anp_geo.bd_anp_dados_tecnicos_sismica_2d`, `br_anp_geo.bd_anp_dados_tecnicos_sismica_3d`, `br_anp_geo.bd_anp_gasodutos_transporte`, `br_anp_geo.bd_anp_poligono_presal_plsirgas`, `br_anp_geo.bd_anp_setores_maritimos`, `br_anp_geo.bd_anp_setores_terra`, `br_anp_geo.geoanp_10_rodada_de_licitacoes_de_blocos`, `br_anp_geo.geoanp_10_rodada_de_licitacoes_de_blocos_b`, `br_anp_geo.geoanp_11_rodada_de_licitacoes_de_blocos`, `br_anp_geo.geoanp_12_rodada_de_licitacoes_de_blocos`, `br_anp_geo.geoanp_13_rodada_de_licitacoes_de_blocos`, `br_anp_geo.geoanp_14a_rodada_de_licitacoes_de_blocos`, `br_anp_geo.geoanp_15a_rodada_de_licitacoes_de_blocos`, `br_anp_geo.geoanp_16a_rodada_de_licitacoes_de_blocos`, `br_anp_geo.geoanp_17a_rodada_de_licitacoes_de_blocos`, `br_anp_geo.geoanp_1_rodada_de_licitacoes_de_blocos_ofer`, `br_anp_geo.geoanp_1a_rodada_de_licitacoes_de_blocos`, `br_anp_geo.geoanp_1deg_rodada_excedentes_da_cessao_onerosa`, `br_anp_geo.geoanp_2a_rodada_de_licitacoes_de_blocos`, `br_anp_geo.geoanp_2a_rodada_de_licitacoes_de_blocos_ofer`, `br_anp_geo.geoanp_2deg_rodada_excedentes_da_cessao_onerosa`, `br_anp_geo.geoanp_3a_rodada_de_licitacoes_de_blocos`, `br_anp_geo.geoanp_4a_rodada_de_licitacoes_de_blocos`, `br_anp_geo.geoanp_5_rodada_de_licitacoes_de_blocos`, `br_anp_geo.geoanp_5a_rodada_de_licitacoes_de_blocos`, `br_anp_geo.geoanp_5a_rodada_de_licitacoes_de_blocos_teste`, `br_anp_geo.geoanp_6_rodada_de_licitacoes_de_blocos`, `br_anp_geo.geoanp_7_rodada_de_licitacoes_de_blocos`, `br_anp_geo.geoanp_9a_rodada_de_licitacoes_de_blocos`, `br_anp_geo.geoanp_blocos_arrematados_opc_4deg_ciclo`, `br_anp_geo.geoanp_blocos_arrematados_opc_5deg_ciclo`, `br_anp_geo.geoanp_blocos_arrematados_opc_6deg_ciclo`, `br_anp_geo.geoanp_blocos_arrematados_opp_2deg_ciclo`, `br_anp_geo.geoanp_blocos_arrematados_opp_3deg_ciclo`, `br_anp_geo.geoanp_blocos_arrematados_opp_4deg_ciclo`, `br_anp_geo.geoanp_blocos_em_audiencia_publica_oferta_permanente_de_partilha`, `br_anp_geo.geoanp_blocos_em_estudo_oferta_permanente`, `br_anp_geo.geoanp_blocos_exploratorios_devolvidos`, `br_anp_geo.geoanp_blocos_judicializados`, `br_anp_geo.geoanp_blocos_ofertados_lveco1`, `br_anp_geo.geoanp_blocos_ofertados_lveco2`, `br_anp_geo.geoanp_blocos_ofertados_opc_1deg_ciclo`, `br_anp_geo.geoanp_blocos_ofertados_opc_2deg_ciclo`, `br_anp_geo.geoanp_blocos_ofertados_opc_3deg_ciclo`, `br_anp_geo.geoanp_blocos_ofertados_opc_4deg_ciclo`, `br_anp_geo.geoanp_blocos_ofertados_opp1_ciclo`, `br_anp_geo.geoanp_blocos_ofertados_opp_2deg_ciclo`, `br_anp_geo.geoanp_blocos_ofertados_r10`, `br_anp_geo.geoanp_blocos_ofertados_r11`, `br_anp_geo.geoanp_blocos_ofertados_r12`, `br_anp_geo.geoanp_blocos_ofertados_r13`, `br_anp_geo.geoanp_blocos_ofertados_r14`, `br_anp_geo.geoanp_blocos_ofertados_r15`, `br_anp_geo.geoanp_blocos_ofertados_r16`, `br_anp_geo.geoanp_blocos_ofertados_r17`, `br_anp_geo.geoanp_blocos_ofertados_r3`, `br_anp_geo.geoanp_blocos_ofertados_r4`, `br_anp_geo.geoanp_blocos_ofertados_r5`, `br_anp_geo.geoanp_blocos_ofertados_r6`, `br_anp_geo.geoanp_blocos_ofertados_r7`, `br_anp_geo.geoanp_blocos_ofertados_r9`, `br_anp_geo.geoanp_campos_de_producao_devolvidos`, `br_anp_geo.geoanp_gasodutos_de_escoamento`, `br_anp_geo.geoanp_gasodutos_de_transporte`, `br_anp_geo.geoanp_nao_sismico`, `br_anp_geo.geoanp_oferta_permanente_de_concessao_1deg_ciclo`, `br_anp_geo.geoanp_oferta_permanente_de_concessao_2deg_ciclo`, `br_anp_geo.geoanp_oferta_permanente_de_concessao_3deg_ciclo`, `br_anp_geo.geoanp_oferta_permanente_de_partilha_de_producao_1deg_ciclo`, `br_anp_geo.geoanp_oleodutos_de_transferencia`, `br_anp_geo.geoanp_oleodutos_de_transporte`, `br_anp_geo.geoanp_opc_areas_am_em_estudo`, `br_anp_geo.geoanp_opc_areas_am_ofertadas_6o_ciclo`, `br_anp_geo.geoanp_opc_areas_com_acumulacoes_marginais_disponiveis_no_edital`, `br_anp_geo.geoanp_opc_blocos_em_oferta`, `br_anp_geo.geoanp_opc_blocos_ofertados_5deg_ciclo`, `br_anp_geo.geoanp_opc_blocos_ofertados_6o_ciclo`, `br_anp_geo.geoanp_opc_setores_em_estudo`, `br_anp_geo.geoanp_opc_setores_em_oferta`, `br_anp_geo.geoanp_opc_setores_ofertados_5deg_ciclo`, `br_anp_geo.geoanp_opc_setores_ofertados_6o_ciclo`, `br_anp_geo.geoanp_opp_blocos_em_estudo`, `br_anp_geo.geoanp_opp_blocos_ofertados_3o_ciclo`, `br_anp_geo.geoanp_opp_blocos_ofertados_4o_ciclo`, `br_anp_geo.geoanp_pad`, `br_anp_geo.geoanp_rodada_zero_de_licitacoes_de_blocos`, `br_anp_geo.geoanp_rodada_zero_de_licitacoes_de_blocos_ofert`, `br_anp_geo.geoanp_seismic2d_all`, `br_anp_geo.geoanp_setores_maritimos`, `br_anp_geo.geoanp_setores_terrestres`, `br_anp_geo.geoanp_sismica_3d`, `br_anp_geo.geoanp_sismica_3d_old`, `br_anp_geo.geoanp_unidade_de_producao`, `br_anp_geo.geoanp_well_all`, `br_anp_geo.geoanp_well_shp_geoanp`, `br_anp_geo.sisroc_bacias_gishub_db`, `br_anp_geo.sisroc_basin_shp_geoanp`, `br_anp_geo.sisroc_basin_view`, `br_anp_geo.sisroc_basin_view_geoanp_old`, `br_anp_geo.sisroc_block_shp_geoanp`, `br_anp_geo.sisroc_bloco_view`, `br_anp_geo.sisroc_bloco_view_geoanp`, `br_anp_geo.sisroc_campo_view`, `br_anp_geo.sisroc_campo_view_geoanp`, `br_anp_geo.sisroc_campo_view_geoanp_old`, `br_anp_geo.sisroc_estado_view`, `br_anp_geo.sisroc_estado_view_geoanp`, `br_anp_geo.sisroc_field_shp_geoanp`, `br_anp_geo.sisroc_presal_shp_geoanp`, `br_anp_geo.sisroc_survey_shape`, `br_anp_geo.sisroc_survey_shape_geoanp`, `br_anp_geo.sisroc_well_view`, `br_anp_geo.sisroc_well_view_geoanp_old`, `br_ans_operadoras.caracteristicas_produtos`, `br_ans_operadoras.demonstracoes_contabeis`, `br_ans_operadoras.historico_planos`, `br_ans_operadoras.igr`, `br_ans_operadoras.igr_reclamacoes_operadora`, `br_ans_operadoras.ressarcimento_sus_atendimentos`, `br_ans_operadoras.ressarcimento_sus_cobranca_arrecadacao`, `br_ans_operadoras.ressarcimento_sus_hc`, `br_ans_operadoras.ressarcimento_sus_indice_pagamento`, `br_ans_operadoras.sip_mapa_assistencial`, `br_ans_operadoras.tiss_planos`, `br_antt_dadosabertos.acidentes_rodovias`, `br_anvisa_consultas.agrotoxicos`, `br_anvisa_consultas.registros`, `br_bcb_desenrola.dados`, `br_bcb_estban.dicionario`, `br_bcb_ifdata.dicionario`, `br_bcb_ptax.cotacao_dolar_dia`, `br_bcb_ptax.cotacao_moeda_dia`, `br_bcb_ptax.moedas`, `br_bcb_sgs.series`, `br_bcb_sicor.dicionario`, `br_bcb_sicor.empreendimento`, `br_bcb_sicor.fonte_recurso`, `br_bd_diretorios_brasil.area_conhecimento`, `br_bd_diretorios_brasil.curso_superior`, `br_bd_diretorios_brasil.etnia_indigena`, `br_bd_diretorios_brasil.natureza_juridica`, `br_bd_diretorios_brasil.subatividade_ibge`, `br_bd_diretorios_data_tempo.bimestre`, `br_bd_diretorios_data_tempo.dia`, `br_bd_diretorios_data_tempo.hora`, `br_bd_diretorios_data_tempo.minuto`, `br_bd_diretorios_data_tempo.segundo`, `br_bd_diretorios_data_tempo.semestre`, `br_bd_diretorios_data_tempo.tempo`, `br_bd_diretorios_data_tempo.trimestre`, `br_bd_diretorios_mundo.pais`, `br_bd_diretorios_us.cbsa_2023`, `br_bd_diretorios_us.census_tract_2020`, `br_bd_diretorios_us.congress_member`, `br_bd_diretorios_us.congressional_district_119`, `br_bd_diretorios_us.county`, `br_bd_diretorios_us.naics_2022`, `br_bd_diretorios_us.place`, `br_bd_diretorios_us.puma_2020`, `br_bd_diretorios_us.school`, `br_bd_diretorios_us.school_district`, `br_bd_metadados.bigquery_tables`, `br_bd_metadados.external_links`, `br_bd_metadados.information_requests`, `br_bd_metadados.organizations`, `br_bd_metadados.resources`, `br_bd_metadados.tables`, `br_brasilapi.bancos`, `br_brasilapi.feriados`, `br_brasilapi.taxas_referencia`, `br_caixa_sorteios.megasena`, `br_camara_dados_abertos.deputado_profissao`, `br_camara_dados_abertos.evento`, `br_camara_dados_abertos.evento_orgao`, `br_camara_dados_abertos.evento_presenca_deputado`, `br_camara_dados_abertos.evento_requerimento`, `br_camara_dados_abertos.frente`, `br_camara_dados_abertos.frente_deputado`, `br_camara_dados_abertos.funcionario`, `br_camara_dados_abertos.sigla_partido`, `br_camara_dados_abertos.votacao`, `br_camara_dados_abertos.votacao_orientacao_bancada`, `br_ccee_dadosabertos.ccc_ctg_beneficiario`, `br_ccee_dadosabertos.ccc_ctg_beneficiario_v1`, `br_ccee_dadosabertos.ccc_ctg_usina_ccesi`, `br_ccee_dadosabertos.credito_debito_ccrbt`, `br_ccee_dadosabertos.inadimplencia_ccrbt`, `br_ccee_dadosabertos.mve_resultado_compra_venda`, `br_ccee_dadosabertos.mve_resultado_geral`, `br_ccee_dadosabertos.mve_resumo_produto`, `br_ccee_dadosabertos.parcela_consumo_ramo_atividade`, `br_ccee_dadosabertos.pld_final_historico`, `br_ccee_dadosabertos.premio_risco_hidrologico`, `br_ccee_dadosabertos.termo_repactuacao_prh`, `br_cgu_cartao_pagamento.dicionario`, `br_cgu_dados_abertos.conjunto`, `br_cgu_dados_abertos.recurso`, `br_cgu_fef.sorteio`, `br_cgu_garantia_safra.favorecido`, `br_cgu_sancoes.acordos_leniencia_efeitos`, `br_cgu_sancoes.dicionario`, `br_cgu_viagens.pagamento`, `br_cgu_viagens.passagem`, `br_cnj_datajud.dicionario`, `br_cnpq_bolsas.dicionario`, `br_comprasgov_catmatcatser.servicos`, `br_cvm_administradores_carteira.pessoa_fisica`, `br_cvm_cia_aberta.recompra_acoes_quantidades`, `br_cvm_fundos.registro_subclasse`, `br_datasus_cid10.capitulos`, `br_datasus_cid10.cid_o_grupos`, `br_datasus_cid10.grupos`, `br_datasus_cid10.subcategorias`, `br_epe_webmap.cgh_existente`, `br_epe_webmap.eol_existente`, `br_epe_webmap.eolica_offshore_arranjo_eletrico`, `br_epe_webmap.h2_projetos`, `br_epe_webmap.irradiacao_difusa`, `br_epe_webmap.irradiacao_direta_normal`, `br_epe_webmap.irradiacao_global_horizontal`, `br_epe_webmap.irradiacao_plano_inclinado`, `br_epe_webmap.pch_existente`, `br_epe_webmap.projetos_onshore`, `br_epe_webmap.torres_anemometricas_ama`, `br_epe_webmap.ufv_existente`, `br_epe_webmap.uhe_existente`, `br_epe_webmap.ute_biomassa_existente`, `br_epe_webmap.ute_fossil_existente`, `br_epe_webmap.ute_nuclear_existente`, `br_fipe_veiculos.precos`, `br_geobr_mapas.amazonia_legal`, `br_geobr_mapas.pais`, `br_geobr_mapas.regiao`, `br_ibama_autos.aie_enquadramento`, `br_ibama_autos.aie_enquadramentocomp`, `br_ibama_autos.bioma`, `br_ibama_autos.coordenada`, `br_ibama_autos.especime`, `br_ibama_embargos_novo.coordenadas`, `br_ibama_embargos_novo.enquadramento`, `br_ibama_embargos_novo.enquadramento_complementar`, `br_ibama_embargos_novo.itens`, `br_ibama_embargos_novo.termo_de_embargo_anexo`, `br_ibge_areas_risco.dicionario`, `br_ibge_cempre.sidra`, `br_ibge_censo_2022.dicionario`, `br_ibge_censo_2022.sidra_recortes`, `br_ibge_censo_agropecuario.sidra`, `br_ibge_censo_agropecuario.sidra_municipio`, `br_ibge_censo_agropecuario.sidra_municipio_produto`, `br_ibge_censo_demografico.dicionario`, `br_ibge_estadic.dicionario`, `br_ibge_lspa.sidra`, `br_ibge_pac.sidra`, `br_ibge_paic.sidra`, `br_ibge_pas.sidra`, `br_ibge_pense.dicionario`, `br_ibge_pense.microdados_2012`, `br_ibge_pia.sidra`, `br_ibge_pnad.dicionario`, `br_ibge_pnad_covid.dicionario`, `br_ibge_pnadc.dicionario`, `br_ibge_pof.cadastro_de_produtos_2017`, `br_ibge_pof.dicionario`, `br_ibge_registro_civil.sidra`, `br_ibge_registro_civil.sidra_municipio`, `br_incra_acervo.assentamentos_poligono`, `br_inea_boletim.atos_pdf`, `br_inea_boletim.empresas`, `br_inea_boletim.processos`, `br_inea_boletim.tipos_documento`, `br_inep_ana.dicionario`, `br_inep_avaliacao_alfabetizacao.dicionario`, `br_inep_censo_educacao_superior.dicionario`, `br_inep_censo_escolar.dicionario`, `br_inep_enem.dicionario`, `br_inep_enem.questionario_socioeconomico_1998`, `br_inep_enem.questionario_socioeconomico_1999`, `br_inep_enem.questionario_socioeconomico_2000`, `br_inep_enem.questionario_socioeconomico_2001`, `br_inep_enem.questionario_socioeconomico_2002`, `br_inep_enem.questionario_socioeconomico_2003`, `br_inep_enem.questionario_socioeconomico_2004`, `br_inep_enem.questionario_socioeconomico_2005`, `br_inep_enem.questionario_socioeconomico_2006`, `br_inep_enem.questionario_socioeconomico_2007`, `br_inep_enem.questionario_socioeconomico_2008`, `br_inep_enem.questionario_socioeconomico_2009`, `br_inep_enem.questionario_socioeconomico_2010`, `br_inep_enem.questionario_socioeconomico_2011`, `br_inep_enem.questionario_socioeconomico_2012`, `br_inep_enem.questionario_socioeconomico_2013`, `br_inep_enem.questionario_socioeconomico_2014`, `br_inep_enem.questionario_socioeconomico_2015`, `br_inep_enem.questionario_socioeconomico_2016`, `br_inep_enem.questionario_socioeconomico_2017`, `br_inep_enem.questionario_socioeconomico_2018`, `br_inep_enem.questionario_socioeconomico_2019`, `br_inep_enem.questionario_socioeconomico_2020`, `br_inep_enem.questionario_socioeconomico_2021`, `br_inep_enem.questionario_socioeconomico_2022`, `br_inep_enem.questionario_socioeconomico_2023`, `br_inep_enem.questionario_socioeconomico_2024`, `br_inep_enem.questionario_socioeconomico_2025`, `br_inep_formacao_docente.dicionario`, `br_inep_indicador_nivel_socioeconomico.dicionario`, `br_inep_saeb.dicionario`, `br_inep_sinopse_estatistica_educacao_basica.dicionario`, `br_inpe_deter.avisos_poligono`, `br_ipea_atlasviolencia.series`, `br_mapa_psr.dicionario`, `br_mapa_zarc.dicionario`, `br_mapbiomas_estatisticas.classe`, `br_mds_cadunico.indicadores_catalogo`, `br_me_caged.dicionario`, `br_me_cno.dicionario`, `br_me_cno.microdados_vinculo`, `br_me_cnpj.dicionario`, `br_me_comex_stat.dicionario`, `br_me_exportadoras_importadoras.dicionario`, `br_me_rais.dicionario`, `br_me_siape.servidores_executivo_federal`, `br_me_sic.dicionario`, `br_me_siorg.remuneracao`, `br_mec_prouni.dicionario`, `br_mg_belohorizonte_smfa_iptu.dicionario`, `br_mgi_compras_publicas.catalogo_servico`, `br_mgi_compras_publicas.contrato_item`, `br_mgi_compras_publicas.dicionario`, `br_mgi_pncp.dicionario`, `br_minc_salic.areas`, `br_minc_salic.cidades`, `br_minc_salic.incentivos`, `br_minc_salic.projetos_texto`, `br_minc_salic.recibos`, `br_minc_salic.segmentos`, `br_mj_sinesp.dicionario`, `br_mj_sisdepen.dicionario`, `br_mps_beneficios.dicionario_especie`, `br_ms_cnes.dicionario`, `br_ms_pns.dicionario`, `br_ms_sia.dicionario`, `br_ms_sih.dicionario`, `br_ms_sim.dicionario`, `br_ms_sinan.dicionario`, `br_ms_sinasc.dicionario`, `br_ms_sipni_dicionarios.cobertura_indicadores`, `br_ms_sipni_dicionarios.doses_tipo`, `br_ms_sipni_dicionarios.faixa_etaria`, `br_ms_sipni_dicionarios.vacinas`, `br_ms_sisvan.dicionario`, `br_ms_vacinacao_covid19.dicionario`, `br_ons_avaliacao_operacao.reservatorio`, `br_ons_dados_abertos.acesso_consumidor`, `br_ons_dados_abertos.acesso_distribuidor`, `br_ons_dados_abertos.acesso_gerador`, `br_ons_dados_abertos.acesso_provisorio`, `br_ons_dados_abertos.balanco_dessem_detalhe`, `br_ons_dados_abertos.balanco_dessem_geral`, `br_ons_dados_abertos.balanco_energia_subsistema_ho`, `br_ons_dados_abertos.capacidade_geracao`, `br_ons_dados_abertos.capacidade_transformacao`, `br_ons_dados_abertos.carga_energia_di`, `br_ons_dados_abertos.carga_energia_me`, `br_ons_dados_abertos.cargaglobal_roraima`, `br_ons_dados_abertos.classificacao_evt`, `br_ons_dados_abertos.cmo_se`, `br_ons_dados_abertos.cmo_tm`, `br_ons_dados_abertos.curva_carga_ho`, `br_ons_dados_abertos.dados_hidrologicos_di`, `br_ons_dados_abertos.dados_hidrologicos_ho`, `br_ons_dados_abertos.demanda_maxima_di`, `br_ons_dados_abertos.deprec_fluv`, `br_ons_dados_abertos.deprec_hidro`, `br_ons_dados_abertos.disponibilidade_usina_ho`, `br_ons_dados_abertos.ear_bacia_di`, `br_ons_dados_abertos.ear_ree_di`, `br_ons_dados_abertos.ear_reservatorio_di`, `br_ons_dados_abertos.ear_subsistema_di`, `br_ons_dados_abertos.ena_bacia_di`, `br_ons_dados_abertos.ena_ree_di`, `br_ons_dados_abertos.ena_reservatorio_di`, `br_ons_dados_abertos.ena_subsistema_di`, `br_ons_dados_abertos.energia_vertida_turbinavel_ho`, `br_ons_dados_abertos.equipamento_controle_reativo`, `br_ons_dados_abertos.fator_capacidade_2_di`, `br_ons_dados_abertos.geracao_exportacao_internacional_ho`, `br_ons_dados_abertos.geracao_itaipu`, `br_ons_dados_abertos.geracao_termica_despacho_2_ho`, `br_ons_dados_abertos.geracao_usina_2_ho`, `br_ons_dados_abertos.grandezas_fluviometricas_di`, `br_ons_dados_abertos.hist_despacho_energia`, `br_ons_dados_abertos.importacaoenergia_comercial_2_ho`, `br_ons_dados_abertos.ind_confiarb_atls`, `br_ons_dados_abertos.ind_confiarb_ccal`, `br_ons_dados_abertos.ind_confiarb_ccat`, `br_ons_dados_abertos.ind_confiarb_ciper`, `br_ons_dados_abertos.ind_confiarb_dreq_freq`, `br_ons_dados_abertos.ind_confiarb_energianaosuprida`, `br_ons_dados_abertos.ind_confiarb_robustez`, `br_ons_dados_abertos.ind_confiarb_severidade`, `br_ons_dados_abertos.ind_disponibilidade_fgeracao_uge_an`, `br_ons_dados_abertos.ind_disponibilidade_fgeracao_uge_me`, `br_ons_dados_abertos.ind_disponibilidade_ft_conversor_me`, `br_ons_dados_abertos.ind_disponibilidade_ft_reativo_me`, `br_ons_dados_abertos.ind_disponibilidade_ft_trlt_me`, `br_ons_dados_abertos.ind_disponibilidade_geracao_sin`, `br_ons_dados_abertos.ind_providencia_ecpa_pcpa`, `br_ons_dados_abertos.ind_qualid_dfd_evento`, `br_ons_dados_abertos.ind_qualid_dfd_meano`, `br_ons_dados_abertos.ind_qualid_dfp_regime`, `br_ons_dados_abertos.intercambio_internacional_ho`, `br_ons_dados_abertos.intercambio_modalidade_ho`, `br_ons_dados_abertos.intercambio_nacional_ho`, `br_ons_dados_abertos.interrupcao_carga`, `br_ons_dados_abertos.linha_transmissao`, `br_ons_dados_abertos.modalidade_usina`, `br_ons_dados_abertos.oferta_respostademanda`, `br_ons_dados_abertos.ofertapreco_importacao_se`, `br_ons_dados_abertos.pequenoreforcotr`, `br_ons_dados_abertos.precipitacao_estacao_di`, `br_ons_dados_abertos.programacao_diaria`, `br_ons_dados_abertos.programacao_fluxo_controlado`, `br_ons_dados_abertos.programacao_x_previsao`, `br_ons_dados_abertos.res_cotaareavolume`, `br_ons_dados_abertos.res_volumeespera`, `br_ons_dados_abertos.reservatorio`, `br_ons_dados_abertos.restricao_coff_eolica_detail_tm`, `br_ons_dados_abertos.restricao_coff_eolica_intrasemihora`, `br_ons_dados_abertos.restricao_coff_eolica_tm`, `br_ons_dados_abertos.restricao_coff_fotovoltaica_detail_tm`, `br_ons_dados_abertos.restricao_coff_fotovoltaica_intrasemihora`, `br_ons_dados_abertos.restricao_coff_fotovoltaica_tm`, `br_ons_dados_abertos.subestacao`, `br_ons_dados_abertos.taxa_teif_teip`, `br_ons_dados_abertos.taxa_teif_teip_oper`, `br_ons_dados_abertos.taxa_teif_teip_parametro`, `br_ons_dados_abertos.uge_opera_csi`, `br_ons_dados_abertos.usi_servicoancilar_sandbox`, `br_ons_dados_abertos.usina_conjunto`, `br_ons_dados_abertos.usina_pqu`, `br_rf_cafir.dicionario`, `br_rf_cno.dicionario`, `br_rf_cno.vinculos`, `br_rf_cno.vinculos_historico`, `br_saude_farmaciapopular.pessoas_atendidas_catalogo`, `br_seeg_emissoes.dicionario`, `br_senado_dados_abertos.bloco`, `br_senado_dados_abertos.lideranca`, `br_senado_dados_abertos.mesa`, `br_senado_dados_abertos.senador_cargo`, `br_senado_dados_abertos.senador_comissao`, `br_senado_dados_abertos_administrativos.ata_acionamento`, `br_senado_dados_abertos_administrativos.contratacao_documento_fiscal`, `br_senado_dados_abertos_administrativos.contratacao_garantia`, `br_senado_dados_abertos_administrativos.contratacao_item`, `br_senado_dados_abertos_administrativos.contratacao_orgao_gestor`, `br_senado_dados_abertos_administrativos.contratacao_pagamento`, `br_senado_dados_abertos_administrativos.contratacao_pagamento_empenho`, `br_senado_dados_abertos_administrativos.contrato_aditivo`, `br_senado_dados_abertos_administrativos.dicionario`, `br_senado_dados_abertos_administrativos.diretor_coordenador`, `br_senado_dados_abertos_administrativos.estagiario`, `br_senado_dados_abertos_administrativos.licitacao`, `br_senado_dados_abertos_administrativos.licitacao_detalhamento`, `br_senado_dados_abertos_administrativos.senador_aposentado_pensionista`, `br_senado_dados_abertos_administrativos.senador_auxilio_moradia`, `br_senado_dados_abertos_administrativos.senador_escritorio_apoio`, `br_senado_dados_abertos_administrativos.senador_gabinete`, `br_senado_dados_abertos_administrativos.servidor_exonerado`, `br_senado_dadosabertos.materias`, `br_senado_dadosabertos.senadores`, `br_sfb_sicar.dicionario`, `br_siop_orcamento.alteracoes_orcamentarias`, `br_siop_orcamento.dados`, `br_siop_orcamento.planos_orcamentarios`, `br_sp_alesp.funcionarios_lotacoes`, `br_stf_corte_aberta.dicionario`, `br_stj_dadosabertos.documentos`, `br_susep_dados_abertos.empresas_mercado`, `br_tce_pi.despesas_total`, `br_tce_pi.licitacoes_estado`, `br_tce_pi.receitas_total`, `br_tce_to.pautas`, `br_tesouro_cauc.legenda_itens`, `br_transferegov_siconv.app_parceriasgov_necessidades_aprovadas`, `br_transferegov_siconv.siconv_acomp_obras_valores_itens_medicao`, `br_transferegov_siconv.siconv_contrato`, `br_transferegov_siconv.siconv_contrato_cipi`, `br_transferegov_siconv.siconv_coordenadas_obra`, `br_transferegov_siconv.siconv_dados_obrasgov_geral`, `br_transferegov_siconv.siconv_desbloqueio_cr`, `br_transferegov_siconv.siconv_dl`, `br_transferegov_siconv.siconv_emenda`, `br_transferegov_siconv.siconv_empenho`, `br_transferegov_siconv.siconv_empenho_cipi`, `br_transferegov_siconv.siconv_empenho_desembolso`, `br_transferegov_siconv.siconv_historico_projeto_basico`, `br_transferegov_siconv.siconv_historico_situacao`, `br_transferegov_siconv.siconv_ingresso_contrapartida`, `br_transferegov_siconv.siconv_inst_cont_contratos_lotes_empresas`, `br_transferegov_siconv.siconv_inst_cont_metas_submetas_po`, `br_transferegov_siconv.siconv_inst_cont_proposta_aio`, `br_transferegov_siconv.siconv_itens_dl`, `br_transferegov_siconv.siconv_itens_licitacao`, `br_transferegov_siconv.siconv_justificativas_proposta`, `br_transferegov_siconv.siconv_licitacao`, `br_transferegov_siconv.siconv_obtv_convenente`, `br_transferegov_siconv.siconv_pagamento`, `br_transferegov_siconv.siconv_pagamento_tributo`, `br_transferegov_siconv.siconv_pergunta_selecao_pac`, `br_transferegov_siconv.siconv_programa_proponentes`, `br_transferegov_siconv.siconv_programa_proposta`, `br_transferegov_siconv.siconv_projeto_basico_acffo`, `br_transferegov_siconv.siconv_projeto_basico_lae`, `br_transferegov_siconv.siconv_projeto_basico_metas`, `br_transferegov_siconv.siconv_projeto_basico_proposta`, `br_transferegov_siconv.siconv_projeto_basico_submetas`, `br_transferegov_siconv.siconv_proposta_formalizacao_pac`, `br_transferegov_siconv.siconv_proposta_selecao_pac`, `br_transferegov_siconv.siconv_prorroga_oficio`, `br_transferegov_siconv.siconv_resposta_selecao_pac`, `br_transferegov_siconv.siconv_resumo_fisico_financeiro`, `br_transferegov_siconv.siconv_solicitacao_ajuste_pt`, `br_transferegov_siconv.siconv_solicitacao_alteracao`, `br_transferegov_siconv.siconv_solicitacao_rendimento_aplicacao`, `br_transferegov_siconv.siconv_termo_aditivo`, `br_transferegov_siconv.siconv_vrpl_lotes_fornecedores_licitacao`, `br_transferegov_siconv.siconv_vrpl_metas_submetas`, `br_transferegov_siconv.siconv_vrpl_proposta_licitacao`, `br_tse_eleicoes.carga_2026`, `br_tse_eleicoes.dicionario`, `br_ufmg_censo_demografico_1872.dicionario`, `eu_sanctions.sanctions`, `global_ibge_tabua_mares.estacoes`, `global_ibge_tabua_mares.previsao`, `global_icij_offshoreleaks.addresses`, `global_icij_offshoreleaks.entities`, `global_icij_offshoreleaks.intermediaries`, `global_icij_offshoreleaks.officers`, `global_icij_offshoreleaks.other`, `global_icij_offshoreleaks.relationships`, `global_ofac_sanctions.sanctions`, `global_opensanctions.entities`, `mundo_transfermarkt_competicoes_internacionais.champions_league`, `un_sanctions.sanctions`, `us_harvard_ned.parliamentary_elections`, `us_harvard_ned.presidential_elections`, `world_ampas_oscar.winner_demographics`, `world_iea_pirls.dictionary`, `world_iea_pirls.home_context`, `world_iea_pirls.school_context`, `world_iea_pirls.student_achievement`, `world_iea_pirls.student_context`, `world_iea_pirls.student_teacher_link`, `world_iea_pirls.teacher_context`, `world_iea_pirls.within_country_scoring_reliability`, `world_iea_timss.dictionary`, `world_iea_timss.home_context_grade_4`, `world_iea_timss.school_context_grade_4`, `world_iea_timss.school_context_grade_8`, `world_iea_timss.student_achievement_grade_4`, `world_iea_timss.student_achievement_grade_8`, `world_iea_timss.student_context_grade_4`, `world_iea_timss.student_context_grade_8`, `world_iea_timss.teacher_context_grade_4`, `world_iea_timss.teacher_mathematics_grade_8`, `world_iea_timss.teacher_science_grade_8`, `world_imdb_movies.top_movies_per_year`, `world_noaa_etopo.etopo2022_60s_america_sul`, `world_olympedia_olympics.athlete_event_result`, `world_olympedia_olympics.country`, `world_olympedia_olympics.result`, `world_wb_mides.dicionario`, `world_wwf_hydrosheds.basins_atlas`, `world_wwf_hydrosheds.rivers_atlas`
