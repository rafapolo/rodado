# docs/mapa/catalog.md — catálogo de datasets

**Gerado por `scripts/gera_catalog_md.py`, a partir de `_rodado_metadata/catalog.parquet` — não editar à mão.** Descrições vêm de `docs/context/dataset_descriptions.yaml`; a coluna Dado até vem de `docs/context/dataset_freshness.yaml` (curado, só ~6 datasets por enquanto — vazio não significa "sem gap", significa "não conferido ainda"). Editar os YAML e regenerar (`build_metadata_catalog.py` → `gera_catalog_md.py`), nunca este arquivo.

**356 datasets, 2.407 tabelas, 37.109.194.943 linhas.** 16 com data de frescor conferida (de 356).

| Dataset | Descrição | Tabelas | Linhas | Dado até | Fonte |
|---|---|---:|---:|---|---|
| `_local_rais_cnpj` | RAIS de estabelecimentos cruzada com CNPJ, 2010-2021 | 1 | 40.626.223 | — | RAIS estabelecimentos por CNPJ 2010–2021 (import local) |
| `br_abrinq_oca` | Observatório da Criança e do Adolescente (Fundação Abrinq) — indicadores de primeira infância por município | 1 | 89.121 | — | Fundação Abrinq — Observatório da Criança e do Adolescente: taxa bruta e líquida de matrícula em pré-escola por município, 2010–2025 da fonte original (BD parava em 2019) |
| `br_ana_atlas_esgotos` | Atlas Esgotos da ANA — diagnóstico de coleta e tratamento de esgoto por município | 1 | 5.570 | — | Base dos Dados |
| `br_ana_bho` | Base Hidrográfica Ottocodificada da ANA — topologia de trechos de rio | 1 | 462.539 | — | ANA Base Hidrográfica Ottocodificada (topologia) |
| `br_ana_outorgas` | Outorgas de uso da água (captação e lançamento) da ANA | 2 | 192.772 | — | ANA outorgas de uso da água |
| `br_ana_reservatorios` | ANA — boletim diário dos 162 reservatórios do Sistema Interligado Nacional (cota, vazões, % do volume útil), 2000 a jan/2022 | 1 | 1.157.621 | — | Base dos Dados |
| `br_ana_telemetria` | Telemetria da ANA — séries de vazão, cota e chuva de estações de monitoramento de rios | 13 | 165.719.332 | — | ANA telemetria (rios/chuva) |
| `br_anac_dadosabertos` | ANAC — registro de aeronaves, voos e pontualidade | 3 | 814.362 | 2026-10-02 | ANAC |
| `br_anatel_banda_larga_fixa` | Densidade de acessos de banda larga fixa por município/UF (Anatel) | 4 | 68.642.882 | — | Base dos Dados |
| `br_anatel_indice_brasileiro_conectividade` | Índice Brasileiro de Conectividade por município (Anatel) | 1 | 22.280 | — | Base dos Dados |
| `br_anatel_telefonia_movel` | Anatel — telefonia móvel (SMP): acessos por município, empresa, tecnologia e modalidade, mês a mês desde 2019 (177 mi linhas), séries por DDD 2005–2018 e densidade por 100 habitantes | 6 | 179.805.272 | — | Anatel — telefonia móvel (SMP): microdados de acessos, densidades, modalidade e tecnologia |
| `br_aneel_dadosabertos` | ANEEL — geração distribuída, usinas (SIGA), tarifas homologadas e indicadores de continuidade DEC/FEC | 8 | 41.366.614 | — | ANEEL — usinas SIGA, tarifas homologadas, DEC/FEC |
| `br_aneel_sigel` | ANEEL/SIGEL — usinas de geração com ponto, CEG, potência e fase; aerogeradores, parques eólicos, aproveitamentos hidrelétricos; linhas e subestações do ONS | 17 | 67.097 | — | ANEEL — SIGEL: usinas por fonte (ponto, CEG, potência, fase), aerogeradores e parques eólicos, aproveitamentos hidrelétricos, linhas/subestações do ONS (KML) |
| `br_anm` | ANM/SIGMINE — processos minerários, CFEM (royalties de mineração) e licenciamento | 22 | 8.380.445 | — | ANM / SIGMINE — títulos minerários e CFEM |
| `br_anm_barragens` | ANM — barragens de mineração (risco, dano potencial, nível de emergência), manchas de inundação e polígonos de empreendimentos minerários | 8 | 48.447 | — | ANM — barragens de mineração (SIGBM público), manchas de inundação, empreendimentos minerários, jurisdição |
| `br_anp_combustiveis` | ANP — preços de combustíveis por posto/revenda | 1 | 2.225.643 | — | ANP combustíveis (preços revenda/distribuição) |
| `br_anp_dados_abertos` | ANP — vendas de combustíveis (1947–2026), royalties e participação especial, incidentes, importação/exportação, refino, biocombustíveis, terminais, gasodutos, tancagem, revendas, multas e fiscalização | 47 | 13.922.574 | — | ANP — distribuição da participação especial por pagamento e beneficiário (União, estados, municípios), 2025 em diante |
| `br_anp_geo` | ANP — geoserviços de exploração e produção: plataformas offshore, poços, campos, blocos de todas as rodadas, dutos, sísmica, refinarias, terminais, usinas, postos e batimetria | 209 | 420.110 | — | ANP — geoserviços (exploração e produção, abastecimento, infraestrutura): unidades de produção offshore, poços, campos, blocos de todas as rodadas, dutos, sísmica, refinarias, terminais GNL, usinas, postos, batimetria |
| `br_anp_precos_combustiveis` | ANP — preços de combustíveis pesquisados (via Base dos Dados) | 1 | 16.887.683 | — | Base dos Dados |
| `br_anp_producao` | ANP — produção de petróleo e gás por poço (mensal, 2005–2023) e por estado (1997–2026) | 8 | 2.309.989 | — | ANP — produção de petróleo e gás por poço (mensal) e por estado |
| `br_ans_beneficiario` | ANS — beneficiários de planos de saúde suplementar | 1 | 2.480.627.453 | 2026-10-20 | Base dos Dados |
| `br_ans_operadoras` | ANS — operadoras de planos de saúde (cadastro, reclamações, penalidades, ressarcimento ao SUS, demonstrações contábeis) | 18 | 111.787.847 | — | CVM cia aberta e ANS operadoras, recoleta de 2026-11-11 |
| `br_antt_dadosabertos` | ANTT — RNTRC (transportadores e veículos de carga), CIOT e acidentes nas rodovias federais concedidas | 4 | 19.646.318 | — | ANTT — RNTRC, veículos, CIOT, acidentes em rodovias concedidas |
| `br_anvisa_cmed` | CMED/ANVISA — preços regulados de medicamentos | 1 | 53.388 | — | CMED (preços de medicamentos, ANVISA) |
| `br_anvisa_consultas` | ANVISA — registros de agrotóxicos, alimentos e produtos regulados | 3 | 101.421 | — | ANVISA (consulta completa) |
| `br_anvisa_medicamentos_industrializados` | ANVISA — medicamentos industrializados registrados | 1 | 615.769.727 | — | ANVISA SNGPC — venda de medicamentos industrializados controlados, mês inteiro (a BD tinha amostra de 10 M linhas) |
| `br_b3_cotacoes` | B3 — cotações históricas diárias do mercado à vista (COTAHIST), por papel e pregão | 1 | 24.760.472 | — | B3 — cotações históricas diárias (COTAHIST) |
| `br_ba_feiradesantana_camara_leis` | Câmara Municipal de Feira de Santana — leis municipais | 1 | 6.033 | — | Base dos Dados |
| `br_bcb_agencia` | BCB — agências bancárias, retrato mensal 2007–2024 (endereço, município, instituição) e o retrato atual do Olinda | 2 | 4.140.509 | — | BCB — agências bancárias (série mensal 2007–2024 e retrato do Olinda) |
| `br_bcb_desenrola` | BCB — programa Desenrola Brasil (renegociação de dívidas de pessoa física) | 1 | 14.122 | — | BCB Desenrola Brasil |
| `br_bcb_estban` | BCB ESTBAN — estatísticas bancárias por agência/município | 3 | 779.013.036 | — | Base dos Dados |
| `br_bcb_ifdata` | BCB IF.data — indicadores financeiros de instituições financeiras | 5 | 55.700.812 | — | BCB — IF.data (valores e cadastro por instituição) |
| `br_bcb_penalidades` | BCB — penalidades aplicadas a instituições financeiras | 1 | 17.220 | — | BCB Penalties |
| `br_bcb_pix_municipio` | BCB — volume de transações Pix por município, separado por perfil pagador/recebedor PF/PJ | 1 | 401.019 | — | BCB — Estatísticas do Pix por município |
| `br_bcb_ptax` | BCB PTAX — cotação de fechamento do dólar e das demais moedas, diária, via Olinda | 3 | 806.732 | — | BCB — PTAX (cotações diárias) |
| `br_bcb_scrdata` | BCB SCR.data — carteira de crédito do Sistema de Informações de Crédito | 1 | 43.690.931 | — | BCB SCR.data |
| `br_bcb_sgs` | BCB SGS — séries temporais macroeconômicas (câmbio, Selic, inflação etc.) | 1 | 35.888 | 2026-11-27 | BACEN/BCB SGS séries |
| `br_bcb_sicor` | BCB SICOR — operações de crédito rural | 20 | 821.240.405 | — | Base dos Dados |
| `br_bd_diretorios_brasil` | Base dos Dados — diretórios de referência (CEP, CNAE, CID, município etc.) | 23 | 2.033.171 | — | Base dos Dados |
| `br_bd_diretorios_data_tempo` | Base dos Dados — diretório de calendário/tempo | 11 | 1.922.812 | — | Base dos Dados |
| `br_bd_diretorios_mundo` | Base dos Dados — diretórios internacionais (país, NCM, sistema harmonizado) | 4 | 20.648 | — | Base dos Dados |
| `br_bd_diretorios_us` | Base dos Dados — diretórios de referência dos EUA | 11 | 267.724 | — | Base dos Dados |
| `br_bd_execucao_estadual` | Execução orçamentária e compras dos governos estaduais (Base dos Dados) — despesa, empenho, liquidação, pagamento, contratos, licitações e notas fiscais | 19 | 196.476.239 | 2026-09-14 | Base dos Dados |
| `br_bd_metadados` | Base dos Dados — metadados do próprio catálogo original (tabelas, organizações) | 7 | 123.379 | — | Base dos Dados |
| `br_bd_vizinhanca` | Base dos Dados — vizinhança geográfica de municípios e UFs | 2 | 523.926 | — | Base dos Dados |
| `br_bndes_desembolsos` | BNDES — desembolsos mensais por setor, porte, UF e produto | 1 | 3.762.192 | — | Base dos Dados |
| `br_bndes_operacoes_contratadas` | BNDES — operações de crédito contratadas | 6 | 2.432.028 | — | Base dos Dados |
| `br_brasilapi` | BrasilAPI — bancos, DDDs, feriados nacionais, taxas de referência | 4 | 6.149 | — | BrasilAPI |
| `br_brasilio_holdings` | Brasil.IO — estrutura societária de holdings empresariais | 1 | 515.191 | — | Brasil.IO holdings |
| `br_caixa_sinapi` | SINAPI/Caixa — custos e insumos de construção civil | 1 | 2.267.886 | — | SINAPI (custos/insumos de construção civil) |
| `br_caixa_sorteios` | Caixa Econômica — resultados da Mega-Sena | 1 | 18.564 | — | SIDRA/IBGE (IPCA, IPCA-15, INPC, IPP, população, PAM, PEVS) e Loterias Caixa (Mega-Sena) |
| `br_camara_dados_abertos` | Câmara dos Deputados — deputados, votações, despesas, licitações internas | 30 | 15.059.766 | — | Base dos Dados |
| `br_capes_bolsas` | CAPES — bolsas de mobilidade acadêmica internacional | 2 | 178.246 | — | CAPES — bolsistas dos programas da DRI, 2020–2024 (tabela nova, só no staging) |
| `br_ccee_dadosabertos` | CCEE — dados abertos do mercado de energia: PLD (horário desde 2021), geração e consumo por usina, perfil e submercado, contratos, leilões, garantia física, CVU, CCC dos sistemas isolados e encargos (205 tabelas) | 205 | 1.071.442.941 | — | CCEE — dados abertos, todos os pacotes do CKAN |
| `br_ce_fortaleza_sefin_iptu` | Prefeitura de Fortaleza — cadastro de IPTU por face de quadra | 1 | 68.932 | — | Base dos Dados |
| `br_cgu_beneficios_cidadao` | CGU — benefícios sociais federais (Bolsa Família, Auxílio Emergencial, BPC etc.) | 6 | 3.411.074.270 | — | Base dos Dados |
| `br_cgu_cartao_pagamento` | CGU — gastos com cartão de pagamento do governo federal | 4 | 3.342.432 | — | Base dos Dados |
| `br_cgu_dados_abertos` | CGU — metadados do catálogo dados.gov.br (conjuntos, recursos, organizações), foto de fev/2024 | 3 | 89.771 | — | Base dos Dados |
| `br_cgu_despesas_publicas` | CGU/Portal da Transparência — execução da despesa federal (empenhado, liquidado, pago, restos a pagar) e recebimentos por favorecido, mês a mês desde 2014 | 2 | 131.107.783 | — | CGU — despesas do Governo Federal (execução e recebimentos por favorecido) |
| `br_cgu_ebt` | CGU — Escala Brasil Transparente 360°, nota de transparência de 665 municípios avaliados e das 27 UFs, 2020 e 2021 | 2 | 1.384 | — | Base dos Dados |
| `br_cgu_emendas_parlamentares` | CGU — emendas parlamentares ao orçamento federal | 4 | 1.106.104 | — | Portal da Transparência — Emendas parlamentares por favorecido e convênios |
| `br_cgu_fef` | CGU — Fundo de Erradicação da Pobreza e sorteios de fiscalização | 3 | 84.945 | — | Base dos Dados |
| `br_cgu_garantia_safra` | Garantia-Safra — pagamentos aos agricultores familiares do semiárido | 3 | 36.210.983 | — | Portal - Garantia-Safra |
| `br_cgu_gas_do_povo` | Gás do Povo — pagamentos do benefício de gás de cozinha | 1 | 24.494.950 | — | Gás do Povo (CGU) |
| `br_cgu_licitacao_contrato` | CGU — licitações e contratos do governo federal | 8 | 100.264.050 | — | Base dos Dados |
| `br_cgu_novo_bolsa_familia` | Novo Bolsa Família — pagamentos mensais por beneficiário | 3 | 908.086.537 | — | Novo Bolsa Família (CGU) |
| `br_cgu_orcamento_publico` | CGU — orçamento federal por órgão, programa, ação e elemento: inicial, atualizado, empenhado e realizado, 2014–2024 | 1 | 341.269 | — | Base dos Dados |
| `br_cgu_pe_de_meia` | Pé-de-Meia — pagamentos do programa de incentivo à permanência escolar | 4 | 97.981.384 | — | Portal - Pe-de-Meia |
| `br_cgu_pessoal_executivo_federal` | CGU — terceirizados do Poder Executivo federal | 1 | 1.293.210 | — | CGU — terceirizados do Executivo federal, cargas 2024-01 a 2026-05 |
| `br_cgu_receitas_publicas` | CGU — receitas federais previstas, lançadas e realizadas por órgão e natureza, 2013–2024 | 1 | 1.866.054 | — | Base dos Dados |
| `br_cgu_sancoes` | CGU — sanções administrativas (CEIS, CNEP, CEPIM, acordos de leniência) | 6 | 45.506 | — | Base dos Dados |
| `br_cgu_seguro_defeso` | Seguro-Defeso — pagamentos aos pescadores artesanais durante o defeso | 3 | 47.779.027 | — | Portal - Seguro-Defeso |
| `br_cgu_servidores_executivo_federal` | CGU — cadastro e remuneração de servidores do Poder Executivo federal | 7 | 491.606.393 | — | Base dos Dados |
| `br_cgu_transferencias` | Portal da Transparência (CGU) — todos os repasses da União a estados, municípios e fundos, por ação e município, 2014–2026 | 1 | 23.086.484 | — | Portal da Transparência — Transferências (todos os repasses da União a estados, municípios e fundos) |
| `br_cgu_viagens` | CGU — viagens a serviço de servidores federais | 4 | 53.192.569 | — | Portal - Viagens |
| `br_clp_ranking_competitividade` | CLP — ranking de competitividade dos estados | 2 | 10.619 | — | CLP — Ranking de Competitividade dos Estados, 2023 a 2026 |
| `br_cnj_datajud` | CNJ — Justiça em Números, indicadores por tribunal e ano (2009–2025) | 3 | 907.860 | — | Base dos Dados — Justiça em Números por tribunal e ano (CNJ), 2009-2025 |
| `br_cnj_estatisticas_poder_judiciario` | CNJ — recursos financeiros do Poder Judiciário | 1 | 1.581 | — | CNJ — Justiça em Números, recursos financeiros e pessoal por tribunal, 2009-2025 (tabela refeita da fonte) |
| `br_cnj_improbidade_administrativa` | CNJ — condenações por improbidade administrativa | 1 | 53.342 | — | Base dos Dados |
| `br_cnpq_bolsas` | CNPq — bolsas de pesquisa concedidas | 2 | 2.839.807 | — | Base dos Dados |
| `br_comprasgov_catmatcatser` | ComprasGov — catálogo de materiais e serviços padronizados (CATMAT/CATSER) | 2 | 252.825 | — | CATMAT/CATSER (catálogo de materiais/serviços) |
| `br_comprasgov_sicaf` | SICAF — cadastro de fornecedores habilitados a contratar com o governo | 1 | 962.016 | — | SICAF fornecedores |
| `br_conab_mercado` | Conab — preços agropecuários (produtor, atacado, varejo), comercialização e preço nas Ceasas (Prohort) e custo de produção por hectare | 9 | 3.751.036 | 2026-11-27 | Conab — preços agropecuários, Prohort/Ceasas e custo de produção (portal de informações), 2018-2026 |
| `br_cvm_administradores_carteira` | CVM — administradores de carteira de valores mobiliários | 3 | 16.476 | — | Base dos Dados |
| `br_cvm_cia_aberta` | CVM — companhias abertas (cadastro, demonstrações financeiras, formulário de referência, administradores e remuneração) | 118 | 72.044.607 | — | CVM cia aberta e ANS operadoras, recoleta de 2026-11-11 |
| `br_cvm_fundos` | CVM — cadastro de fundos de investimento | 39 | 440.462.913 | 2026-11-26 | CVM Fundos |
| `br_cvm_oferta_publica_distribuicao` | CVM — ofertas públicas de distribuição de valores mobiliários | 1 | 64.261 | — | Base dos Dados |
| `br_datahackers_state_data` | Data Hackers — pesquisa State of Data sobre o mercado de dados no Brasil | 1 | 4.271 | — | Base dos Dados |
| `br_datasus_cid10` | DATASUS — tabela de códigos CID-10 e CID-O | 6 | 15.672 | — | CID-10 (tabela de códigos, DATASUS) |
| `br_epe_webmap` | EPE — infraestrutura energética: usinas existentes e planejadas, linhas de transmissão e subestações, gás natural, combustíveis líquidos, biocombustíveis, eólica offshore, hidrogênio e irradiação solar | 53 | 308.545 | — | EPE — Webmap EPE: usinas existentes e planejadas por fonte (com CEG), linhas de transmissão e subestações existentes e planejadas, gás natural, combustíveis líquidos, biocombustíveis, eólica offshore, hidrogênio, UHEs planejadas (reservatórios), irradiação solar |
| `br_fbsp_absp` | Fórum Brasileiro de Segurança Pública — violência nas escolas | 3 | 2.592 | — | Base dos Dados |
| `br_fgv_igp` | FGV — índices de preços (IGP-M, IGP-DI e variantes) | 7 | 2.665 | — | Base dos Dados |
| `br_fipe_veiculos` | FIPE — tabela de preços de referência de veículos | 1 | 11.463 | — | FIPE veículos |
| `br_firjan_ifgf` | FIRJAN — Índice de Gestão Fiscal municipal | 1 | 55.680 | — | Base dos Dados |
| `br_fnde_fundeb` | FNDE/SIOPE — indicadores legais e educacionais de estados e municípios (aplicação em MDE, Fundeb, pessoal), anual até 2016 e bimestral desde 2017 | 2 | 15.063.256 | — | FNDE/SIOPE — indicadores de financiamento da educação (estadual e municipal) |
| `br_fnde_pnae` | FNDE — PNAE, alunos atendidos pela alimentação escolar por município, esfera e etapa, 1999–2022 | 1 | 703.271 | — | FNDE — PNAE e PNATE (alunos atendidos) |
| `br_fnde_pnate` | FNDE — PNATE, alunos atendidos pelo transporte escolar por município e esfera | 1 | 5.531 | — | FNDE — PNAE e PNATE (alunos atendidos) |
| `br_funai_terras_indigenas` | Funai — terras indígenas (polígonos e pontos), com a data e o ato de cada fase da demarcação | 2 | 828 | — | Funai — terras indígenas com data e ato de cada fase |
| `br_gbif_aves_marinhas` | GBIF — ocorrências de 10 aves marinhas migratórias (pinguim-de-magalhães, pardelas, albatrozes, petréis, trinta-réis) no mar e na costa do Sudeste e Sul; avistamento, encalhe ou coleção, licença por registro | 1 | 17.772 | — | GBIF — aves marinhas migratórias (10 espécies: pinguim-de-magalhães, pardelas, albatrozes, petréis, trinta-réis-boreal) no mar e na costa do Sudeste e Sul |
| `br_geobr_mapas` | geobr — malhas geográficas oficiais do IBGE (municípios, UFs, biomas, terras indígenas etc.) | 25 | 984.345 | — | Base dos Dados |
| `br_ggb_relatorio_lgbtqi` | Grupo Gay da Bahia — relatório de mortes de pessoas LGBTQI+ | 5 | 248 | — | GGB — mortes violentas de LGBT+ no Brasil, 2020-2025 (sem 2022) |
| `br_ibama_autos` | IBAMA — autos de infração ambiental | 8 | 3.121.997 | — | IBAMA — autos de infração |
| `br_ibama_ctf` | IBAMA — Cadastro Técnico Federal de atividades potencialmente poluidoras | 2 | 1.473.755 | — | IBAMA — CTF/APP (atividades potencialmente poluidoras) |
| `br_ibama_embargos_novo` | IBAMA — termos de embargo ambiental | 8 | 984.541 | — | IBAMA — termos de embargo (re-raspagem) |
| `br_ibge_amc` | IBGE — correspondência de áreas mínimas comparáveis entre municípios ao longo do tempo | 1 | 434.070 | — | Base dos Dados |
| `br_ibge_areas_risco` | IBGE + Cemaden — população em áreas de risco de desastre (2018, base Censo 2010): domicílios e moradores por área | 4 | 21.499 | — | IBGE + Cemaden — População em áreas de risco no Brasil (2018, base Censo 2010) |
| `br_ibge_cbo_2002` | IBGE — Classificação Brasileira de Ocupações 2002 | 2 | 177.556 | — | Base dos Dados |
| `br_ibge_cempre` | IBGE CEMPRE — empresas, unidades locais, pessoal ocupado e salários por município × atividade (CNAE), 1996–2024 | 2 | 287.555.321 | — | IBGE — CEMPRE, Cadastro Central de Empresas 1996–2024, SIDRA |
| `br_ibge_censo2022_raca` | IBGE Censo 2022 — cor/raça cruzada com instrução e fecundidade, por município | 2 | 1.415.034 | — | Censo 2022 — Cor ou raça × instrução/fecundidade |
| `br_ibge_censo2022_religiao` | IBGE Censo 2022 — religião e recortes demográficos associados | 15 | 6.451.488 | — | Censo 2022 — Religião (pacote completo) |
| `br_ibge_censo_2022` | IBGE — Censo Demográfico 2022, agregados por setor censitário e município | 47 | 171.441.122 | — | Base dos Dados |
| `br_ibge_censo_agropecuario` | IBGE SIDRA — Censo Agropecuário 2017 em formato longo, todas as tabelas, por município | 4 | 223.371.769 | — | IBGE SIDRA — Censo Agropecuário 2017, produto por município (horticultura com cogumelo, flores, apicultura, lavouras, agroindústria, extração, silvicultura, aquicultura) |
| `br_ibge_censo_demografico` | IBGE — microdados dos Censos Demográficos 1970 a 2010 | 38 | 181.895.148 | — | Base dos Dados |
| `br_ibge_cnefe` | IBGE — Cadastro Nacional de Endereços para Fins Estatísticos, Censo 2022 (endereço a endereço) | 1 | 111.102.875 | — | CNEFE Censo 2022 (microdado completo) |
| `br_ibge_estadic` | IBGE — Pesquisa de Informações Básicas Estaduais (ESTADIC) | 42 | 7.670 | — | IBGE — MUNIC e ESTADIC, bases completas 2020–2024 |
| `br_ibge_inpc` | IBGE — Índice Nacional de Preços ao Consumidor | 4 | 722.924 | — | Base dos Dados |
| `br_ibge_ipca` | IBGE — Índice de Preços ao Consumidor Amplo | 4 | 740.446 | — | Base dos Dados |
| `br_ibge_ipca15` | IBGE — IPCA-15, prévia mensal do IPCA | 4 | 440.167 | — | Base dos Dados |
| `br_ibge_ipp` | IBGE — Índice de Preços ao Produtor | 6 | 8.142 | — | SIDRA/IBGE (IPCA, IPCA-15, INPC, IPP, população, PAM, PEVS) e Loterias Caixa (Mega-Sena) |
| `br_ibge_lspa` | IBGE SIDRA — Levantamento Sistemático da Produção Agrícola (LSPA) em formato longo | 2 | 80.757 | — | IBGE SIDRA — LSPA, PIA, PAC, PAIC, PAS e Censo Agropecuário 2017, em formato longo |
| `br_ibge_munic` | IBGE — Pesquisa de Informações Básicas Municipais (MUNIC) | 56 | 1.153.374 | — | IBGE — MUNIC e ESTADIC, bases completas 2020–2024 |
| `br_ibge_nomes_brasil` | IBGE — frequência de nomes por município, Censo 2010 (nomes raros suprimidos: soma 145 mi de 191 mi) | 1 | 1.959.116 | — | Base dos Dados |
| `br_ibge_pac` | IBGE SIDRA — Pesquisa Anual de Comércio (PAC) em formato longo | 2 | 504.016 | — | IBGE SIDRA — LSPA, PIA, PAC, PAIC, PAS e Censo Agropecuário 2017, em formato longo |
| `br_ibge_paic` | IBGE SIDRA — Pesquisa Anual da Indústria da Construção (PAIC) em formato longo | 2 | 370.915 | — | IBGE SIDRA — LSPA, PIA, PAC, PAIC, PAS e Censo Agropecuário 2017, em formato longo |
| `br_ibge_pam` | IBGE — Produção Agrícola Municipal, lavouras permanentes e temporárias | 2 | 20.569.225 | — | Base dos Dados |
| `br_ibge_pas` | IBGE SIDRA — Pesquisa Anual de Serviços (PAS) em formato longo | 2 | 812.172 | — | IBGE SIDRA — LSPA, PIA, PAC, PAIC, PAS e Censo Agropecuário 2017, em formato longo |
| `br_ibge_pense` | IBGE PeNSE — microdados da Pesquisa Nacional de Saúde do Escolar (violência, drogas, alimentação, saúde mental), 2009, 2012, 2015, 2019 e 2024 | 7 | 614.226 | — | IBGE — PeNSE, Pesquisa Nacional de Saúde do Escolar, microdados 2009–2024 |
| `br_ibge_pevs` | IBGE — Produção da Extração Vegetal e da Silvicultura | 2 | 576.634 | — | Base dos Dados |
| `br_ibge_pia` | IBGE SIDRA — Pesquisa Industrial Anual (PIA) em formato longo | 2 | 6.808.795 | — | IBGE SIDRA — LSPA, PIA, PAC, PAIC, PAS e Censo Agropecuário 2017, em formato longo |
| `br_ibge_pib` | IBGE — PIB municipal e estadual | 8 | 225.905 | — | IBGE — Contas Nacionais Trimestrais (PIB e valor adicionado por setor), série completa |
| `br_ibge_pnad` | IBGE — PNAD, microdados compatibilizados históricos | 3 | 9.587.801 | — | Base dos Dados |
| `br_ibge_pnad_covid` | IBGE — PNAD-COVID19, microdados mensais de mai a nov/2020 (2,65 mi pessoas, pesar por v1032) e o dicionário | 2 | 2.651.013 | — | IBGE — PNAD COVID19, microdados mensais mai–nov/2020 |
| `br_ibge_pnadc` | IBGE — PNAD Contínua, mercado de trabalho e rendimento | 14 | 40.547.450 | — | Base dos Dados |
| `br_ibge_pof` | IBGE — Pesquisa de Orçamentos Familiares | 18 | 6.218.668 | — | IBGE — POF 2017-2018, registros que faltavam |
| `br_ibge_populacao` | IBGE — estimativas populacionais por município, UF e Brasil | 3 | 197.679 | — | Base dos Dados |
| `br_ibge_ppm` | IBGE — Pesquisa Pecuária Municipal (rebanhos, aquicultura, produção animal) | 4 | 3.111.747 | — | Base dos Dados |
| `br_ibge_projecao_populacao` | IBGE — Projeção da População (revisão 2024) por UF, sexo e idade simples, indicadores demográficos e tábuas de mortalidade, 2000–2070 | 3 | 782.562 | — | IBGE — Projeção da População (revisão 2024) e Tábuas Completas de Mortalidade 1998–2024 |
| `br_ibge_registro_civil` | IBGE — Estatísticas do Registro Civil: casamentos, divórcios, separações, nascimentos e óbitos registrados em cartório, 1984–2024 | 3 | 215.868.766 | — | IBGE — Estatísticas do Registro Civil (nascimentos, óbitos, casamentos, divórcios, separações), SIDRA 1984–2024 |
| `br_ibge_tabuas_mortalidade` | IBGE — tábuas completas de mortalidade do Brasil por sexo e idade simples (esperança de vida), 1998–2024 | 1 | 6.924 | — | IBGE — Projeção da População (revisão 2024) e Tábuas Completas de Mortalidade 1998–2024 |
| `br_icmbio_embargos` | ICMBio — termos de embargo ambiental em unidades de conservação federais (polígonos) | 1 | 14.806 | — | ICMBio — embargos |
| `br_ieps_saude` | IEPS — indicadores de saúde por município e região de saúde | 5 | 73.980 | — | Base dos Dados |
| `br_incra_acervo` | INCRA — parcelas certificadas no SIGEF (por UF) e projetos de assentamento, com centroide e área | 6 | 3.830.361 | — | INCRA — polígonos de SIGEF, SNCI e assentamentos |
| `br_inea_boletim` | INEA-RJ — boletins de serviço de licenciamento ambiental, atos e texto extraído dos PDFs | 5 | 24.931 | — | INEA — boletins de serviço, texto dos PDFs (validade/condicionantes) |
| `br_inep_ana` | INEP — Avaliação Nacional da Alfabetização | 3 | 98.778 | — | Base dos Dados |
| `br_inep_avaliacao_alfabetizacao` | INEP — avaliação da alfabetização e metas por município/UF | 7 | 6.126.610 | — | Base dos Dados |
| `br_inep_censo_educacao_superior` | INEP — Censo da Educação Superior | 3 | 3.891.339 | — | Base dos Dados |
| `br_inep_censo_escolar` | INEP — Censo Escolar, escolas e turmas | 3 | 43.369.601 | — | Base dos Dados |
| `br_inep_educacao_especial` | INEP — indicadores de educação especial/inclusiva | 15 | 12.714.398 | — | Base dos Dados |
| `br_inep_enem` | INEP — microdados do ENEM | 32 | 243.708.756 | — | Base dos Dados |
| `br_inep_formacao_docente` | INEP — formação de docentes da educação básica | 4 | 266.935 | — | INEP — adequação da formação docente (AFD), Brasil, regiões e UFs: 2021–2025 da fonte original (BD parava em 2020) |
| `br_inep_ideb` | INEP — Índice de Desenvolvimento da Educação Básica | 5 | 1.669.520 | — | Base dos Dados |
| `br_inep_indicador_nivel_socioeconomico` | INEP — indicador de nível socioeconômico das escolas | 5 | 601.601 | — | INEP — Indicador de Nível Socioeconômico (INSE) 2023, Brasil, UFs e municípios |
| `br_inep_indicadores_educacionais` | INEP — indicadores educacionais (transição de etapa, remuneração docente) | 12 | 5.135.062 | — | Base dos Dados |
| `br_inep_saeb` | INEP — SAEB, proficiência de alunos por etapa/disciplina | 11 | 201.337.763 | — | Base dos Dados |
| `br_inep_sinopse_estatistica_educacao_basica` | INEP — sinopse estatística da educação básica | 18 | 121.127.598 | — | Base dos Dados |
| `br_inmet_bdmep` | INMET — Banco de Dados Meteorológicos, séries por estação | 2 | 90.064.017 | — | Base dos Dados |
| `br_inpe_deter` | INPE DETER — alertas quase em tempo real de desmatamento | 2 | 1.429.110 | — | INPE — polígonos do PRODES (6 biomas) e do DETER |
| `br_inpe_prodes` | INPE PRODES — desmatamento anual agregado por município e bioma | 1 | 156.864 | — | Base dos Dados |
| `br_inpe_prodes_acumulado` | INPE PRODES — polígonos de desmatamento acumulado por bioma, geometria em centroide | 3 | 14.457.350 | — | INPE — polígonos do PRODES (6 biomas) e do DETER |
| `br_inpe_queimadas` | INPE — focos de queimada detectados por satélite | 1 | 24.436.867 | — | Base dos Dados |
| `br_inpe_sisam` | INPE SISAM — qualidade do ar | 1 | 158.705.816 | — | Base dos Dados |
| `br_inss_cat` | INSS — Comunicações de Acidente de Trabalho (CAT), uma linha por comunicação, com CNAE, CBO, CID e município do empregador, 2011–2026 | 1 | 7.854.484 | — | INSS — CAT, Comunicações de Acidente de Trabalho 2011-01 a 2026-09 |
| `br_ipea_acesso_oportunidades` | IPEA — grade H3 das 20 maiores cidades, 2019: população por renda e raça e contagem de escolas e unidades de saúde por hexágono (sem os indicadores de tempo de acesso) | 1 | 336.427 | — | Base dos Dados |
| `br_ipea_atlasviolencia` | IPEA — Atlas da Violência, indicadores de homicídio e letalidade | 2 | 3.006 | — | Atlas da Violência (IPEA) |
| `br_ipea_avs` | IPEA — Atlas da Vulnerabilidade Social | 1 | 319.681 | — | Base dos Dados |
| `br_mapa_psr` | MAPA — PSR, apólices de seguro rural subvencionadas (SISSER) por município, cultura e ano, 2006–2025: área, valor segurado, prêmio, subvenção e indenização | 2 | 1.712.422 | 2025-08-21 | MAPA — PSR, apólices subvencionadas do SISSER, 2006 a 2025 |
| `br_mapa_zarc` | MAPA — ZARC, tábua de risco do zoneamento agrícola de risco climático por safra, cultura, município, solo, ciclo e decêndio de plantio, 2016/17–2026/27 e perenes | 2 | 9.612.819 | 2026-07-01 | MAPA — ZARC, tábua de risco do zoneamento agrícola de risco climático (safras 2016/2017 a 2026/2027, perenes, olerícolas e sem safra) |
| `br_mapbiomas_estatisticas` | MapBiomas — estatísticas de cobertura e transição de uso do solo | 7 | 4.393.055 | — | MapBiomas — cobertura por município, coleção 11 |
| `br_mc_indicadores` | Ministério da Cidadania — Bolsa Família e CadÚnico por município e mês (famílias, pessoas, valor pago), 2004 a set/2020 | 1 | 1.118.855 | — | Base dos Dados |
| `br_mcid_mcmv` | Ministério das Cidades — Minha Casa Minha Vida: financiamento FGTS por município e empreendimentos subsidiados | 2 | 821.795 | — | Ministério das Cidades — Minha Casa Minha Vida (financiamento FGTS por município e empreendimentos subsidiados) |
| `br_mdr_snis` | SNIS/MDR — indicadores de água e esgoto por município e prestador de serviço | 2 | 245.101 | — | Base dos Dados |
| `br_mds_cadunico` | CadÚnico (MDS) — indicadores municipais mensais do Cadastro Único e Bolsa Família | 2 | 350.069.349 | — | CadÚnico — indicadores municipais (VIS DATA 3, MDS/SAGI) |
| `br_me_caged` | Ministério do Trabalho — CAGED, movimentação de empregos formais (admissões/demissões) | 6 | 770.758.064 | — | Base dos Dados |
| `br_me_clima_organizacional` | Ministério da Economia — pesquisa de clima organizacional no serviço público | 1 | 16.436 | — | Base dos Dados |
| `br_me_cno` | Cadastro Nacional de Obras (CNO) — obras e vínculos de trabalhadores da construção | 3 | 1.020.894 | — | Sem procedência registrada |
| `br_me_cnpj` | Receita Federal — cadastro completo de empresas, estabelecimentos, sócios e Simples Nacional | 8 | 540.938.835 | 2026-11-01 | Sem procedência registrada |
| `br_me_comex_stat` | Comex Stat — exportação e importação por município e NCM | 5 | 137.615.726 | — | Base dos Dados |
| `br_me_estoque_divida_publica` | Tesouro Nacional — estoque da dívida pública federal | 1 | 166.082 | — | Tesouro Nacional — estoque da Dívida Pública Federal por título, mensal (2017-09 a 2026-09) |
| `br_me_exportadoras_importadoras` | dicionário de empresas exportadoras e importadoras | 1 | 3 | — | Base dos Dados |
| `br_me_rais` | RAIS — microdados de vínculos empregatícios e estabelecimentos | 3 | 2.408.887.556 | — | Base dos Dados |
| `br_me_rais_identificada` | RAIS — estabelecimentos com identificação não anonimizada | 1 | 36.161.488 | — | RAIS Estabelecimentos (identificada) |
| `br_me_siape` | SIAPE — servidores do Poder Executivo federal | 1 | 358.869 | — | Base dos Dados |
| `br_me_sic` | SIC — Serviço de Informação ao Cidadão, pedidos de acesso à informação | 2 | 30.001 | — | Base dos Dados |
| `br_me_siconfi` | SICONFI — contas públicas de municípios, estados e União | 19 | 112.117.034 | — | Base dos Dados |
| `br_me_siorg` | SIORG — remuneração de cargos em comissão da administração federal | 1 | 258 | — | Base dos Dados |
| `br_mec_prouni` | MEC ProUni — dicionário de variáveis do programa | 1 | 20 | — | Base dos Dados |
| `br_mec_sisu` | MEC SISU — microdados de inscrição no Sistema de Seleção Unificada | 1 | 34.700.256 | — | Base dos Dados |
| `br_mf_divida_ativa` | PGFN — estoque trimestral da dívida ativa do FGTS e previdenciária, uma linha por inscrição e devedor (via Base dos Dados) | 2 | 146.548.734 | 2026-10-02 | Base dos Dados |
| `br_mg_belohorizonte_smfa_iptu` | Prefeitura de Belo Horizonte — cadastro de IPTU | 2 | 45.489.983 | — | Base dos Dados |
| `br_mgi_compras_publicas` | Compras públicas federais do Compras.gov.br (MGI) — licitações, pregões, itens, ofertas, compras sem licitação, fornecedores e catálogo de materiais e serviços | 21 | 100.278.894 | — | SEGES/Compras.gov.br — atas, contratações (Lei 14.133) e contratos SIASG em lote |
| `br_mgi_pncp` | Portal Nacional de Contratações Públicas (PNCP) via Base dos Dados — dicionário de códigos (as tabelas grandes estão sob acesso restrito no BD) | 4 | 5.983.772 | — | PNCP — API de consulta: atas de registro de preço, instrumentos de cobrança, contratações |
| `br_minc_salic` | MinC — SALIC/Lei Rouanet, projetos culturais incentivados | 18 | 4.383.156 | — | SALIC/Lei Rouanet (MinC) |
| `br_mj_consumidorgovbr` | Consumidor.gov.br — reclamações contra empresas, 2014–2025 (2025 parcial; os arquivos de 2019 vêm sem Data Abertura, usar Data Finalização; Data Finalização mistura ISO (2020–2025) e dd/mm/aaaa (2014–2021) — parsear os dois) | 1 | 16.190.283 | — | Consumidor.gov.br |
| `br_mj_sinesp` | SINESP (MJSP) via Base dos Dados — ocorrências criminais e vítimas por município e mês e por UF e mês | 3 | 9.097.924 | — | Base dos Dados |
| `br_mj_sisdepen` | SISDEPEN (MJSP) via Base dos Dados — unidades prisionais, população prisional e suas características por semestre | 7 | 3.059.458 | — | Base dos Dados |
| `br_mjsp_ckan` | MJSP — Procon (reclamações Sindec) e Infopen (censo penitenciário legado) | 2 | 15.317 | — | MJSP CKAN (broader) |
| `br_mjsp_procurados` | MJSP — lista de procurados do projeto Captura Nacional | 1 | 188 | — | Procurados (MJSP/Interpol) |
| `br_mjsp_sinesp` | SINESP — ocorrências registradas de segurança pública | 2 | 23.843 | 2022-12-01 | SINESP/MJSP |
| `br_mjsp_sisdepen` | SISDEPEN — população carcerária por unidade prisional | 1 | 38.364 | — | MJSP SISDEPEN (população carcerária) |
| `br_mma_bolsa_verde` | MMA — Programa Bolsa Verde, pagamentos mensais por beneficiário, 2023–2026 | 1 | 658.600 | — | MMA — Programa Bolsa Verde (pagamentos mensais por beneficiário, 2023–2026) |
| `br_mma_cnuc` | MMA — Cadastro Nacional de Unidades de Conservação (CNUC), todas as fotos publicadas | 1 | 44.508 | — | MMA — Cadastro Nacional de Unidades de Conservação (CNUC), todas as fotos |
| `br_mma_extincao` | MMA — listas oficiais de fauna e flora ameaçadas de extinção | 2 | 7.676 | — | Base dos Dados |
| `br_mma_sinpatinhas` | SinPatinhas (MMA) — cadastro nacional de cães e gatos, microdados | 1 | 930.442 | — | Base dos Dados |
| `br_mme_consumo_energia_eletrica` | MME — consumo de energia elétrica por UF | 1 | 44.226 | — | Base dos Dados |
| `br_mme_luz_para_todos` | MME — Programa Luz para Todos, domicílios atendidos por município e recursos aplicados | 2 | 623.580 | — | MME — Programa Luz para Todos (domicílios atendidos por município e recursos aplicados) |
| `br_mobilidados_indicadores` | MobiliDados — indicadores de mobilidade urbana (transporte, ciclovia, acidentes) | 10 | 671.362 | — | Base dos Dados |
| `br_mp_pep` | Ministério do Planejamento — cargos e funções do Poder Executivo federal | 1 | 1.799.733 | — | Base dos Dados |
| `br_mps_beneficios` | Benefícios do INSS concedidos e mantidos por município e mês, com o dicionário de espécies | 3 | 81.477.379 | — | INSS — benefícios concedidos 2026 (XLSX mensal) |
| `br_ms_atencao_basica` | Ministério da Saúde — indicadores de atenção básica por município | 1 | 901.944 | — | Base dos Dados |
| `br_ms_cnes` | CNES — Cadastro Nacional de Estabelecimentos de Saúde | 15 | 524.234.322 | — | Base dos Dados |
| `br_ms_imunizacoes` | Ministério da Saúde — cobertura vacinal por município | 1 | 149.124 | — | Base dos Dados |
| `br_ms_mais_medicos` | Ministério da Saúde — Mais Médicos (provimento e especialistas), consolidado e série histórica | 4 | 861.470 | — | Mais Médicos (PMMB e especialistas) — Ministério da Saúde |
| `br_ms_pns` | Ministério da Saúde — Pesquisa Nacional de Saúde | 3 | 521.059 | — | Base dos Dados |
| `br_ms_populacao` | Ministério da Saúde — estimativas populacionais por município | 1 | 4.919.222 | — | Base dos Dados |
| `br_ms_pro_residencia` | Ministério da Saúde — Pró-Residência: bolsas de residência médica e em área profissional, indicadores por UF | 3 | 11.849 | — | Pró-Residência em Saúde — Ministério da Saúde |
| `br_ms_sia` | SIA/SUS — produção ambulatorial e psicossocial | 3 | 7.261.667.965 | — | Base dos Dados |
| `br_ms_sih` | SIH/SUS — Autorizações de Internação Hospitalar (AIH) | 3 | 2.848.310.544 | 2026-07-31 | Base dos Dados |
| `br_ms_sim` | SIM — Sistema de Informações sobre Mortalidade | 6 | 107.245.069 | — | Base dos Dados |
| `br_ms_sinan` | SINAN — notificação compulsória de dengue e influenza/SRAG | 3 | 37.179.100 | — | Base dos Dados |
| `br_ms_sinan_acidente_trabalho_grave` | SINAN — notificação compulsória de acidente de trabalho grave (microdados do FTP do DataSUS) | 1 | 3.739.881 | — | Sem procedência registrada |
| `br_ms_sinan_acidente_trabalho_material_biologico` | SINAN — notificação compulsória de acidente de trabalho com material biológico (microdados do FTP do DataSUS) | 1 | 1.142.363 | — | Sem procedência registrada |
| `br_ms_sinan_animais_peconhentos` | SINAN — notificação compulsória de acidentes por animais peçonhentos (microdados do FTP do DataSUS) | 1 | 4.461.641 | — | Sem procedência registrada |
| `br_ms_sinan_atendimento_antirrabico` | SINAN — notificação compulsória de atendimento antirrábico humano (microdados do FTP do DataSUS) | 1 | 12.776.652 | — | Sem procedência registrada |
| `br_ms_sinan_botulismo` | SINAN — notificação compulsória de botulismo (microdados do FTP do DataSUS) | 1 | 618 | — | Sem procedência registrada |
| `br_ms_sinan_chagas` | SINAN — notificação compulsória de doença de Chagas aguda (microdados do FTP do DataSUS) | 1 | 87.636 | — | Sem procedência registrada |
| `br_ms_sinan_chikungunya` | SINAN — notificação compulsória de chikungunya | 1 | 2.518.955 | — | SINAN Chikungunya |
| `br_ms_sinan_colera` | SINAN — notificação compulsória de cólera (microdados do FTP do DataSUS) | 1 | 3 | — | Sem procedência registrada |
| `br_ms_sinan_coqueluche` | SINAN — notificação compulsória de coqueluche (microdados do FTP do DataSUS) | 1 | 170.321 | — | Sem procedência registrada |
| `br_ms_sinan_dermatoses_ocupacionais` | SINAN — notificação compulsória de dermatoses ocupacionais (microdados do FTP do DataSUS) | 1 | 12.948 | — | Sem procedência registrada |
| `br_ms_sinan_difteria` | SINAN — notificação compulsória de difteria (microdados do FTP do DataSUS) | 1 | 1.155 | — | Sem procedência registrada |
| `br_ms_sinan_doenca_creutzfeldt_jakob` | SINAN — notificação compulsória de doença de Creutzfeldt-Jakob (microdados do FTP do DataSUS) | 1 | 2.055 | — | Sem procedência registrada |
| `br_ms_sinan_esporotricose` | SINAN — notificação compulsória de esporotricose (microdados do FTP do DataSUS) | 1 | 32.492 | — | Sem procedência registrada |
| `br_ms_sinan_esquistossomose` | SINAN — notificação compulsória de esquistossomose | 1 | 169.721 | — | SINAN Esquistossomose |
| `br_ms_sinan_febre_maculosa` | SINAN — notificação compulsória de febre maculosa (microdados do FTP do DataSUS) | 1 | 82.844 | — | Sem procedência registrada |
| `br_ms_sinan_febre_tifoide` | SINAN — notificação compulsória de febre tifoide (microdados do FTP do DataSUS) | 1 | 9.502 | — | Sem procedência registrada |
| `br_ms_sinan_hanseniase` | SINAN — notificação compulsória de hanseníase (microdados do FTP do DataSUS) | 1 | 1.033.470 | — | Sem procedência registrada |
| `br_ms_sinan_hantavirose` | SINAN — notificação compulsória de hantavirose (microdados do FTP do DataSUS) | 1 | 24.594 | — | Sem procedência registrada |
| `br_ms_sinan_hepatites` | SINAN — notificação compulsória de hepatites virais (microdados do FTP do DataSUS) | 1 | 664.654 | — | Sem procedência registrada |
| `br_ms_sinan_intoxicacao_exogena` | SINAN — notificação compulsória de intoxicação exógena (microdados do FTP do DataSUS) | 1 | 2.714.557 | — | Sem procedência registrada |
| `br_ms_sinan_leishmaniose_tegumentar` | SINAN — notificação compulsória de leishmaniose tegumentar americana (microdados do FTP do DataSUS) | 1 | 554.324 | — | Sem procedência registrada |
| `br_ms_sinan_leishmaniose_visceral` | SINAN — notificação compulsória de leishmaniose visceral (microdados do FTP do DataSUS) | 1 | 207.099 | — | Sem procedência registrada |
| `br_ms_sinan_leptospirose` | SINAN — notificação compulsória de leptospirose (microdados do FTP do DataSUS) | 1 | 431.596 | — | Sem procedência registrada |
| `br_ms_sinan_ler_dort` | SINAN — notificação compulsória de LER/DORT relacionada ao trabalho (microdados do FTP do DataSUS) | 1 | 164.832 | — | Sem procedência registrada |
| `br_ms_sinan_malaria` | SINAN — notificação compulsória de malária fora da Amazônia Legal | 1 | 71.159 | — | SINAN Malária (notificação fora da Amazônia Legal) |
| `br_ms_sinan_meningite` | SINAN — notificação compulsória de meningite (microdados do FTP do DataSUS) | 1 | 529.165 | — | Sem procedência registrada |
| `br_ms_sinan_notificacao_negativa_trabalho` | SINAN — notificação compulsória de notificação negativa de agravos do trabalho (microdados do FTP do DataSUS) | 1 | 37.521 | — | Sem procedência registrada |
| `br_ms_sinan_pair_trabalho` | SINAN — notificação compulsória de perda auditiva induzida por ruído (PAIR) no trabalho (microdados do FTP do DataSUS) | 1 | 11.611 | — | Sem procedência registrada |
| `br_ms_sinan_paralisia_flacida_aguda` | SINAN — notificação compulsória de paralisia flácida aguda (microdados do FTP do DataSUS) | 1 | 10.396 | — | Sem procedência registrada |
| `br_ms_sinan_peste` | SINAN — notificação compulsória de peste (microdados do FTP do DataSUS) | 1 | 158 | — | Sem procedência registrada |
| `br_ms_sinan_pneumoconioses` | SINAN — notificação compulsória de pneumoconioses (microdados do FTP do DataSUS) | 1 | 7.191 | — | Sem procedência registrada |
| `br_ms_sinan_raiva_humana` | SINAN — notificação compulsória de raiva humana (microdados do FTP do DataSUS) | 1 | 1.725 | — | Sem procedência registrada |
| `br_ms_sinan_rotavirus` | SINAN — notificação compulsória de rotavírus (microdados do FTP do DataSUS) | 1 | 22.257 | — | Sem procedência registrada |
| `br_ms_sinan_sifilis_adquirida` | SINAN — notificação compulsória de sífilis adquirida (microdados do FTP do DataSUS) | 1 | 1.902.301 | — | Sem procedência registrada |
| `br_ms_sinan_sifilis_congenita` | SINAN — notificação compulsória de sífilis congênita (microdados do FTP do DataSUS) | 1 | 334.314 | — | Sem procedência registrada |
| `br_ms_sinan_sifilis_gestante` | SINAN — notificação compulsória de sífilis em gestante (microdados do FTP do DataSUS) | 1 | 804.888 | — | Sem procedência registrada |
| `br_ms_sinan_surto_dta` | SINAN — notificação compulsória de surtos de doenças transmitidas por alimentos (microdados do FTP do DataSUS) | 1 | 15.033 | — | Sem procedência registrada |
| `br_ms_sinan_tetano_acidental` | SINAN — notificação compulsória de tétano acidental (microdados do FTP do DataSUS) | 1 | 11.681 | — | Sem procedência registrada |
| `br_ms_sinan_tetano_neonatal` | SINAN — notificação compulsória de tétano neonatal (microdados do FTP do DataSUS) | 1 | 52 | — | Sem procedência registrada |
| `br_ms_sinan_toxoplasmose_congenita` | SINAN — notificação compulsória de toxoplasmose congênita (microdados do FTP do DataSUS) | 1 | 36.254 | — | Sem procedência registrada |
| `br_ms_sinan_toxoplasmose_gestacional` | SINAN — notificação compulsória de toxoplasmose gestacional (microdados do FTP do DataSUS) | 1 | 87.469 | — | Sem procedência registrada |
| `br_ms_sinan_tracoma` | SINAN — notificação compulsória de tracoma (microdados do FTP do DataSUS) | 1 | 181.508 | — | Sem procedência registrada |
| `br_ms_sinan_transtornos_mentais_trabalho` | SINAN — notificação compulsória de transtornos mentais relacionados ao trabalho (microdados do FTP do DataSUS) | 1 | 38.183 | — | Sem procedência registrada |
| `br_ms_sinan_tuberculose` | SINAN — notificação compulsória de tuberculose (microdados do FTP do DataSUS) | 1 | 2.361.584 | — | Sem procedência registrada |
| `br_ms_sinan_varicela` | SINAN — notificação compulsória de varicela (microdados do FTP do DataSUS) | 1 | 1.502.834 | — | Sem procedência registrada |
| `br_ms_sinan_violencia` | SINAN — notificação compulsória de violência doméstica, sexual e outras | 1 | 5.384.473 | — | SINAN Violência (violência doméstica, sexual e/ou outras) |
| `br_ms_sinan_zika` | SINAN — notificação compulsória de zika | 1 | 608.320 | — | SINAN Zika |
| `br_ms_sinasc` | SINASC — Sistema de Informações sobre Nascidos Vivos | 2 | 93.344.585 | — | Base dos Dados |
| `br_ms_siops` | SIOPS (Ministério da Saúde) — indicadores anuais de gasto em saúde declarados por municípios, estados e DF | 2 | 144.405 | — | SIOPS (Ministério da Saúde) — indicadores anuais de gasto em saúde declarados pelos entes |
| `br_ms_sipni_cobertura_historica` | SI-PNI — cobertura vacinal histórica agregada, 1994–2019, por UF e município | 1 | 2.762.327 | — | SI-PNI cobertura histórica (healthbr-data) |
| `br_ms_sipni_dicionarios` | SI-PNI — dicionários de cobertura vacinal | 4 | 224 | — | SI-PNI dicionários (healthbr-data) |
| `br_ms_sipni_doses_historicas` | SI-PNI — doses de vacina aplicadas, série histórica agregada | 1 | 93.785.056 | — | SI-PNI doses históricas (healthbr-data) |
| `br_ms_sipni_microdados` | SI-PNI — microdados de vacinação individual (2020) | 1 | 102.423.524 | — | SI-PNI microdados (healthbr-data) |
| `br_ms_sisvan` | SISVAN — Sistema de Vigilância Alimentar e Nutricional | 2 | 406.253.847 | 2023-12-31 | Base dos Dados |
| `br_ms_vacinacao_covid19` | Ministério da Saúde — vacinação contra covid-19 | 2 | 805.917 | — | Base dos Dados |
| `br_mte_listasuja` | MTE — Lista Suja do trabalho escravo (Cadastro de Empregadores) e CEAC, com CNPJ/CPF | 5 | 2.837 | — | MTE — Lista Suja do Trabalho Escravo (Cadastro de Empregadores) + CEAC |
| `br_ok_queridodiario` | Querido Diário — metadados de diários oficiais municipais | 1 | 329.642 | — | Querido Diário |
| `br_ok_queridodiario_texto` | Querido Diário — texto integral das edições de diários oficiais municipais | 1 | 335.363 | 2026-12-05 | Querido Diário — texto integral das edições |
| `br_ons_avaliacao_operacao` | ONS — avaliação da operação do Sistema Interligado Nacional (geração por usina, térmicas por motivo de despacho, restrição de eólicas, energia armazenada e afluente por reservatório) | 6 | 89.805.415 | — | Base dos Dados |
| `br_ons_dados_abertos` | ONS — todos os conjuntos tabulares de dados abertos: carga, geração, intercâmbios, CMO, capacidade, acessos à rede e eventos | 93 | 669.600.799 | — | ONS — dados abertos, 4 conjuntos que faltavam |
| `br_ons_estimativa_custos` | ONS — estimativas de custo da operação (balanço de energia por subsistema, custo marginal semanal e semi-horário, custo variável das térmicas) | 5 | 1.407.872 | — | Base dos Dados |
| `br_pgfn_dividaativa` | PGFN — dívida ativa da União (tributária, FGTS, previdenciária) | 2 | 914.557.709 | — | PGFN |
| `br_pncp` | PNCP — Portal Nacional de Contratações Públicas, licitações e contratos de todos os entes | 1 | 4.589.464 | — | PNCP — Portal Nacional de Contratações Públicas |
| `br_poder360_pesquisas` | Poder360 — pesquisas eleitorais | 1 | 162.075 | — | Base dos Dados |
| `br_presidencia_comunicabr` | Presidência — ComunicaBR, painel de 84 programas federais (Bolsa Família, MCMV, PNAE, Mais Médicos, Plano Safra…) por município, UF e Brasil, 2023–2026, agregado e com ref por variável; um parquet por coleta | 3 | 3.090.034 | — | Presidência — ComunicaBR, painel de indicadores dos programas federais por município |
| `br_prf_acidentes` | Acidentes em rodovias federais (PRF) — ocorrências, pessoas envolvidas e causas | 3 | 11.950.547 | — | PRF — acidentes 2026 (setembro) em `br_prf_acidentes` |
| `br_prf_infracoes` | PRF — autos de infração nas rodovias federais, 2007–2021 | 1 | 63.217.947 | — | PRF — infrações (autos) em rodovias federais |
| `br_rf_arrecadacao` | Receita Federal — arrecadação tributária federal | 5 | 535.465 | — | Base dos Dados |
| `br_rf_cafir` | Receita Federal — Cadastro de Imóveis Rurais (CAFIR) | 2 | 179.992.711 | — | Base dos Dados |
| `br_rf_cno` | Receita Federal — Cadastro Nacional de Obras | 9 | 39.403.764 | — | Sem procedência registrada |
| `br_rf_dirpf` | Receita Federal — fundos habilitados e repasses via destinação de IRPF (FDCA/FDI) | 2 | 35.356 | — | Receita Federal — DIRPF repasses FDCA/FDI (valores) |
| `br_rf_simples_estatisticas` | Receita Federal — estatísticas do Simples Nacional e do MEI (optantes por município e eventos por mês) | 2 | 4.287.160 | — | Receita Federal — Estatísticas do Simples Nacional (Sinac/SIMEI) |
| `br_rj_isp_estatisticas_seguranca` | ISP-RJ — estatísticas de segurança pública do estado do Rio de Janeiro | 14 | 168.346 | — | Base dos Dados |
| `br_rodado_eleicoes` | Rodado — ponte entre seção eleitoral (TSE, 2022 e 2026) e setor censitário do Censo 2022 | 5 | 2.207.335 | — | IBGE CNEFE 2022 × TSE locais de votação 2026 — coordenada estimada para os locais que o TSE não georreferenciou |
| `br_rodado_indicadores_municipais` | Rodado — os indicadores do painel municipal em formato longo: 987 indicadores em 19 seções (segurança, saúde, educação, benefícios…) para os 5.571 municípios, uma linha por município × indicador × ano/mês/dimensão | 1 | 12.382.056 | — | Sem procedência registrada |
| `br_saude_bps` | Boletim de Pessoal da Saúde — dados de profissionais de saúde | 1 | 376.508 | — | BPS |
| `br_saude_farmaciapopular` | Farmácia Popular — estabelecimentos credenciados | 3 | 522.807 | — | Farmácia Popular — pessoas atendidas por município (MGDI, Ministério da Saúde) |
| `br_sedec_desastres` | SEDEC/Defesa Civil — reconhecimentos vigentes de situação de emergência ou calamidade | 2 | 68.097 | — | Base dos Dados — reconhecimentos de emergência/calamidade realizados (Sedec), 2013-2026 |
| `br_seeg_emissoes` | SEEG — emissões estimadas de gases de efeito estufa por município e setor | 3 | 191.801.271 | — | Base dos Dados |
| `br_sema_mt_embargos` | SEMA-MT — áreas embargadas e desembargadas no Mato Grosso (polígonos) | 2 | 27.093 | — | SEMA-MT — áreas embargadas e desembargadas |
| `br_semas_pa_ldi` | SEMAS-PA — Lista de Desmatamento Ilegal (LDI), áreas embargadas no Pará | 1 | 5.387 | — | SEMAS-PA — Lista de Desmatamento Ilegal (LDI) |
| `br_senado_ceaps` | Senado Federal — Cota para Exercício da Atividade Parlamentar (CEAPS) | 1 | 399.790 | — | Senado CEAPS (cota parlamentar) |
| `br_senado_dados_abertos` | Senado Federal — senadores, votações, discursos, comissões | 18 | 612.356 | — | Base dos Dados |
| `br_senado_dados_abertos_administrativos` | Senado Federal — dados administrativos (CEAPS, remuneração de servidores) | 40 | 641.617 | — | Base dos Dados |
| `br_senado_dadosabertos` | Senado Federal — comissões, matérias, senadores e votações (fonte alternativa) | 4 | 167.221 | — | Senado (geral) |
| `br_senatran_estatisticas` | Frota de veículos por UF e tipo (SENATRAN, via Base dos Dados) | 7 | 244.660.695 | — | Base dos Dados — SENATRAN, frota por município x ano de fabricação/modelo, CEP, cor, potência, restrição e tipo/espécie/eixos, 2014-09 a 2026-09 |
| `br_senatran_frota` | SENATRAN — frota de veículos por município e tipo, mensal desde 2013 | 1 | 20.346.370 | — | SENATRAN — frota de veículos por município e tipo |
| `br_sfb_cnfp` | Serviço Florestal Brasileiro — Cadastro Nacional de Florestas Públicas (CNFP), 2025 | 1 | 12.874 | — | SFB — Cadastro Nacional de Florestas Públicas 2025 |
| `br_sfb_concessoes` | Serviço Florestal Brasileiro — concessões florestais federais (contratos e produção) | 2 | 75 | — | Serviço Florestal Brasileiro — concessões florestais federais (contratos e produção) |
| `br_sfb_sicar` | SICAR/SFB — Cadastro Ambiental Rural | 12 | 72.747.267 | — | SFB — SICAR, as 5 tabelas restantes, sem geometria |
| `br_sgb_setorizacao_risco` | Serviço Geológico do Brasil — setores de risco geológico alto e muito alto (polígonos) | 1 | 18.936 | — | SGB — Setorização de riscos geológicos (setores de risco alto e muito alto) |
| `br_simet_educacao_conectada` | Programa Educação Conectada — conectividade de internet em escolas | 1 | 137.914 | — | Base dos Dados |
| `br_siop_orcamento` | SIOP — Sistema Integrado de Planejamento e Orçamento federal | 4 | 37.247 | — | SIOP |
| `br_sp_alesp` | ALESP — deputados estaduais de SP, despesas de gabinete e lotação de funcionários | 3 | 686.545 | — | ALESP — deputados, despesas de gabinete e lotação de funcionários |
| `br_sp_gov_ssp` | SSP-SP — SPDados criminais, um registro por rubrica de boletim de ocorrência, 2022–2026 | 1 | 5.607.730 | — | SSP-SP — SPDados criminais, um registro por rubrica de boletim de ocorrência |
| `br_sp_saopaulo_geosampa_iptu` | Prefeitura de São Paulo — cadastro de IPTU (GeoSampa) | 1 | 93.430.758 | — | Base dos Dados |
| `br_stf_corte_aberta` | STF — decisões do projeto Corte Aberta | 2 | 2.708.896 | — | Base dos Dados |
| `br_stj_dadosabertos` | STJ — decisões monocráticas e acórdãos publicados em 2021 (só este ano) | 1 | 3.640.441 | — | STJ dados abertos |
| `br_stn_capag` | Tesouro Nacional — CAPAG, base de cálculo do indicador por município (2024–2026) | 1 | 2.968.462 | — | Base dos Dados — CAPAG, base de cálculo dos municípios (STN), 2024-2026 |
| `br_susep_dados_abertos` | SUSEP — dados abertos (API Olinda): cadastro de empresas, administradores, produtos, receitas, despesas, provisões e demonstrações contábeis | 22 | 11.940.674 | — | SUSEP — dados abertos pela API Olinda (cadastro, administradores, produtos, receitas, despesas, provisões, contábeis) |
| `br_tce_es` | TCE-ES — fiscalização de contas de municípios e do estado | 5 | 13.012 | — | TCE-ES |
| `br_tce_pi` | TCE-PI — despesas, licitações e receitas de municípios | 5 | 405 | — | TCE-PI |
| `br_tce_rj` | TCE-RJ — contratos, licitações, convênios e gastos com pessoal | 6 | 225.683 | — | TCE-RJ |
| `br_tce_sp` | TCE-SP — municípios fiscalizados | 1 | 644 | — | TCE-SP |
| `br_tce_to` | TCE-TO — pautas de julgamento | 1 | 50 | — | TCE-TO |
| `br_tcu_dadosabertos` | TCU — acórdãos (Plenário e Câmaras) com relator, sumário e link, 2024–2026 | 1 | 40.094 | — | TCU |
| `br_tcu_inidoneos` | TCU — empresas e responsáveis inidôneos ou inabilitados | 4 | 58.819 | — | TCU inidôneos e suspensos |
| `br_tesouro_capag` | Tesouro Nacional — Capacidade de Pagamento (CAPAG) de estados e municípios | 2 | 5.842 | — | CAPAG (capacidade de pagamento, entes SICONFI) |
| `br_tesouro_cauc` | Tesouro Transparente — CAUC, regularidade fiscal de estados e municípios | 3 | 5.674 | — | Tesouro Transparente — CAUC |
| `br_tesouro_transferencias` | Tesouro Transparente — transferências constitucionais (FPM, FPE, Fundeb, royalties) a estados e municípios | 2 | 25.346.631 | — | Tesouro Transparente — transferências constitucionais (FPM, FPE, Fundeb, royalties…) para municípios e estados |
| `br_transferegov` | TransfereGov — planos de ação, programas e transferências (API normalizada) | 3 | 30.346 | — | TransfereGov |
| `br_transferegov_siconv` | TransfereGov/SICONV — convênios, contratos de repasse e execução física/financeira completa | 62 | 69.060.758 | — | Transferegov/SICONV completo |
| `br_trase_supply_chain` | Trase — cadeia de suprimentos de soja e carne bovina, do frigorífico/esmagadora à origem | 7 | 1.824.843 | — | Sem procedência registrada |
| `br_tse_eleicoes` | TSE — eleições 2026 (candidatos, votação, resultados, bens, receitas) | 32 | 1.719.636.560 | 2026-10-25 | Base dos Dados |
| `br_tse_filiacao_partidaria` | TSE — filiação partidária | 2 | 42.201.443 | — | Base dos Dados |
| `br_ufmg_censo_demografico_1872` | Recenseamento Geral do Império do Brasil de 1872 (UFMG) por província, município e paróquia, nos dados originais e corrigidos | 58 | 1.251.630 | — | Base dos Dados |
| `eu_sanctions` | União Europeia — lista de sanções | 1 | 44.286 | — | EU Sanctions |
| `global_ibge_tabua_mares` | IBGE — tábua de marés | 2 | 1.261.446 | — | Tábua de Marés |
| `global_icij_offshoreleaks` | ICIJ Offshore Leaks — empresas offshore, intermediários e beneficiários | 6 | 5.348.752 | — | ICIJ Offshore Leaks |
| `global_ofac_sanctions` | OFAC (EUA) — lista de sanções | 1 | 19.599 | — | OFAC |
| `global_opensanctions` | OpenSanctions — consolidado mundial de listas de sanções e PEP | 1 | 1.254.431 | — | OpenSanctions |
| `mundo_transfermarkt_competicoes` | Transfermarkt — Campeonato Brasileiro Série A e Copa do Brasil | 2 | 9.054 | — | Base dos Dados |
| `mundo_transfermarkt_competicoes_internacionais` | Transfermarkt — Champions League | 1 | 2.617 | — | Base dos Dados |
| `politicos` | Base dos Dados — contatos de políticos | 1 | 7.664 | — | Políticos — contato (Câmara + Senado) |
| `un_sanctions` | ONU — lista de sanções | 1 | 1.007 | — | UN Sanctions |
| `us_harvard_ned` | Harvard NED — eleições parlamentares e presidenciais internacionais | 2 | 6.309 | — | Base dos Dados |
| `world_ampas_oscar` | Oscar (AMPAS) — demografia de vencedores | 1 | 415 | — | Base dos Dados |
| `world_iea_pirls` | IEA PIRLS — avaliação internacional de leitura do 4º ano, 51 países, sem o Brasil nem outro país latino-americano (filtrar pirls_type = Normal) | 8 | 1.941.828 | — | Base dos Dados |
| `world_iea_timss` | IEA TIMSS 2023 — matemática e ciências do 4º e 8º anos, 59 países, com o Brasil | 11 | 1.929.595 | — | Base dos Dados |
| `world_imdb_movies` | IMDB — filmes mais bem avaliados por ano | 1 | 33.600 | — | Base dos Dados |
| `world_noaa_etopo` | NOAA — ETOPO 2022, relevo e batimetria globais a 60 segundos de arco, recorte da América do Sul | 1 | 10.407.600 | — | NOAA NCEI, ETOPO 2022 v1, 60 arco-segundos, superfície — https://www.ngdc.noaa.gov/thredds/dodsC/global/ETOPO2022/60s/60s_surface_elev_netcdf/ (citação: NOAA NCEI 2022, doi:10.25921/fd45-gt74) |
| `world_oecd_pisa` | OCDE PISA — avaliação internacional de estudantes | 1 | 2.500.803 | — | Base dos Dados |
| `world_oecd_public_finance` | OCDE — finanças públicas por país | 1 | 2.646 | — | Base dos Dados |
| `world_olympedia_olympics` | Olympedia — atletas e resultados olímpicos históricos | 6 | 482.195 | — | Base dos Dados |
| `world_sofascore_competicoes_futebol` | Sofascore — Campeonato Brasileiro Série A e Champions League | 2 | 11.324 | — | Base dos Dados |
| `world_wb_mides` | World Bank/MIDES — licitações e execução orçamentária (dataset internacional de referência) | 9 | 1.283.413.820 | 2026-09-17 | Base dos Dados |
| `world_wwf_hydrosheds` | WWF HydroSHEDS — bacias, lagos e rios do mundo, dataset hidrográfico de referência | 3 | 15.119.487 | — | Base dos Dados |
