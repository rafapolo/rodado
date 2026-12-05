# Flow — o espelho por domínio

Os 355 datasets do espelho e as chaves com que cada um alcança os hubs de referência, um diagrama por domínio.

Gerado por `scripts/gera_flow.py` a partir de `schemas.json` em 2026-12-05 — não edite à mão, regenere.

- **caixa** = dataset; um diagrama por domínio;
- **cápsula** = hub de referência, agrupado por família num `subgraph` e
  repetido em cada diagrama para manter as arestas curtas;
- **seta cheia** (`-->`) = a chave está lá com o nome canônico, join direto;
- **seta pontilhada** (`-.->`) = a chave está com outro nome ou formato,
  normalize antes — receita em [`docs/context/join_keys.md`](docs/context/join_keys.md);
- a lista de tabelas de cada dataset ficou de fora de propósito; está no
  [`ERD.md`](ERD.md).

## Panorama

Quantos datasets de cada domínio chegam a cada hub (ligações de 3 datasets para cima).

```mermaid
flowchart LR
    subgraph doms["Domínios"]
        direction TB
        D_referencia["Diretórios e tabelas de referência<br/>11 datasets"]
        D_saude["Saúde<br/>74 datasets"]
        D_educacao["Educação e ciência<br/>20 datasets"]
        D_economia["Trabalho, empresas e economia<br/>57 datasets"]
        D_governo["Governo, orçamento e compras<br/>41 datasets"]
        D_politica["Política e eleições<br/>9 datasets"]
        D_justica["Justiça, segurança e sanções<br/>24 datasets"]
        D_territorio["Território, ambiente e infraestrutura<br/>33 datasets"]
        D_demografia["Demografia e indicadores sociais<br/>32 datasets"]
        D_internacional["Internacional, cultura e esporte<br/>10 datasets"]
        D_outros["Outros<br/>44 datasets"]
    end
    subgraph g_territ_rio["Território"]
        direction TB
        MUNICIPIO(["MUNICIPIO"])
        UF(["UF"])
        SETOR_CENSITARIO(["SETOR_CENSITARIO"])
        CEP(["CEP"])
    end
    subgraph g_pessoas_e_empresas["Pessoas e empresas"]
        direction TB
        EMPRESA_CNPJ(["EMPRESA_CNPJ"])
        PESSOA_CPF(["PESSOA_CPF"])
        CNAE(["CNAE"])
        CBO(["CBO"])
    end
    subgraph g_equipamentos["Equipamentos"]
        direction TB
        ESCOLA(["ESCOLA"])
        IES(["IES"])
        CNES(["CNES"])
        CID10(["CID10"])
    end
    subgraph g_estado_e_economia["Estado e economia"]
        direction TB
        ORGAO(["ORGAO"])
        UNIDADE_GESTORA(["UNIDADE_GESTORA"])
        FUNCAO_PROGRAMA(["FUNCAO_PROGRAMA"])
        PARTIDO(["PARTIDO"])
        NCM_SH(["NCM_SH"])
        PAIS(["PAIS"])
    end
    D_demografia -->|"3"| CEP
    D_demografia -->|"22"| MUNICIPIO
    D_demografia -->|"13"| UF
    D_economia -->|"8"| CEP
    D_economia -->|"7"| CID10
    D_economia -->|"9"| CNAE
    D_economia -->|"18"| EMPRESA_CNPJ
    D_economia -->|"39"| MUNICIPIO
    D_economia -->|"4"| PAIS
    D_economia -->|"7"| PESSOA_CPF
    D_economia -->|"41"| UF
    D_educacao -->|"9"| ESCOLA
    D_educacao -->|"3"| IES
    D_educacao -->|"15"| MUNICIPIO
    D_educacao -->|"15"| UF
    D_governo -->|"10"| EMPRESA_CNPJ
    D_governo -->|"4"| FUNCAO_PROGRAMA
    D_governo -->|"25"| MUNICIPIO
    D_governo -->|"9"| ORGAO
    D_governo -->|"14"| PESSOA_CPF
    D_governo -->|"26"| UF
    D_governo -->|"8"| UNIDADE_GESTORA
    D_justica -->|"4"| EMPRESA_CNPJ
    D_justica -->|"9"| MUNICIPIO
    D_justica -->|"3"| PESSOA_CPF
    D_justica -->|"12"| UF
    D_outros -->|"6"| CEP
    D_outros -->|"18"| EMPRESA_CNPJ
    D_outros -->|"34"| MUNICIPIO
    D_outros -->|"11"| PESSOA_CPF
    D_outros -->|"28"| UF
    D_politica -->|"4"| EMPRESA_CNPJ
    D_politica -->|"5"| MUNICIPIO
    D_politica -->|"6"| PARTIDO
    D_politica -->|"5"| PESSOA_CPF
    D_politica -->|"8"| UF
    D_referencia -->|"3"| CID10
    D_referencia -->|"6"| MUNICIPIO
    D_referencia -->|"6"| UF
    D_saude -->|"10"| CID10
    D_saude -->|"8"| CNES
    D_saude -->|"9"| EMPRESA_CNPJ
    D_saude -->|"70"| MUNICIPIO
    D_saude -->|"67"| UF
    D_territorio -->|"4"| CID10
    D_territorio -->|"6"| EMPRESA_CNPJ
    D_territorio -->|"25"| MUNICIPIO
    D_territorio -->|"4"| PESSOA_CPF
    D_territorio -->|"20"| UF
```

## Diretórios e tabelas de referência

11 datasets · 1 sem ligação documentada

```mermaid
flowchart LR
    referencia_br_bd_diretorios_brasil["bd_diretorios_brasil"]
    referencia_br_bd_diretorios_mundo["bd_diretorios_mundo"]
    referencia_br_bd_diretorios_us["bd_diretorios_us"]
    referencia_br_bd_execucao_estadual["bd_execucao_estadual"]
    referencia_br_bd_metadados["bd_metadados"]
    referencia_br_bd_vizinhanca["bd_vizinhanca"]
    referencia_br_brasilapi["brasilapi"]
    referencia_br_datasus_cid10["datasus_cid10"]
    referencia_br_ibge_amc["ibge_amc"]
    referencia_br_ibge_cbo_2002["ibge_cbo_2002"]
    subgraph referencia_g_territ_rio["Território"]
        direction TB
        referencia_MUNICIPIO(["MUNICIPIO"])
        referencia_UF(["UF"])
        referencia_SETOR_CENSITARIO(["SETOR_CENSITARIO"])
        referencia_CEP(["CEP"])
    end
    subgraph referencia_g_pessoas_e_empresas["Pessoas e empresas"]
        direction TB
        referencia_EMPRESA_CNPJ(["EMPRESA_CNPJ"])
        referencia_CNAE(["CNAE"])
        referencia_CBO(["CBO"])
    end
    subgraph referencia_g_equipamentos["Equipamentos"]
        direction TB
        referencia_ESCOLA(["ESCOLA"])
        referencia_IES(["IES"])
        referencia_CID10(["CID10"])
    end
    subgraph referencia_g_estado_e_economia["Estado e economia"]
        direction TB
        referencia_ORGAO(["ORGAO"])
        referencia_UNIDADE_GESTORA(["UNIDADE_GESTORA"])
        referencia_FUNCAO_PROGRAMA(["FUNCAO_PROGRAMA"])
        referencia_NCM_SH(["NCM_SH"])
    end
    referencia_br_bd_diretorios_brasil --> referencia_CBO
    referencia_br_bd_diretorios_brasil --> referencia_CEP
    referencia_br_bd_diretorios_brasil -.-> referencia_CID10
    referencia_br_bd_diretorios_brasil --> referencia_CNAE
    referencia_br_bd_diretorios_brasil --> referencia_EMPRESA_CNPJ
    referencia_br_bd_diretorios_brasil --> referencia_ESCOLA
    referencia_br_bd_diretorios_brasil --> referencia_IES
    referencia_br_bd_diretorios_brasil --> referencia_MUNICIPIO
    referencia_br_bd_diretorios_brasil --> referencia_SETOR_CENSITARIO
    referencia_br_bd_diretorios_brasil --> referencia_UF
    referencia_br_bd_diretorios_mundo --> referencia_NCM_SH
    referencia_br_bd_diretorios_mundo -.-> referencia_UF
    referencia_br_bd_diretorios_us -.-> referencia_MUNICIPIO
    referencia_br_bd_execucao_estadual -.-> referencia_CID10
    referencia_br_bd_execucao_estadual -.-> referencia_EMPRESA_CNPJ
    referencia_br_bd_execucao_estadual -.-> referencia_FUNCAO_PROGRAMA
    referencia_br_bd_execucao_estadual --> referencia_MUNICIPIO
    referencia_br_bd_execucao_estadual --> referencia_ORGAO
    referencia_br_bd_execucao_estadual --> referencia_UF
    referencia_br_bd_execucao_estadual --> referencia_UNIDADE_GESTORA
    referencia_br_bd_metadados -.-> referencia_UF
    referencia_br_bd_vizinhanca --> referencia_MUNICIPIO
    referencia_br_bd_vizinhanca --> referencia_UF
    referencia_br_brasilapi -.-> referencia_MUNICIPIO
    referencia_br_brasilapi -.-> referencia_UF
    referencia_br_datasus_cid10 -.-> referencia_CID10
    referencia_br_ibge_amc --> referencia_MUNICIPIO
    referencia_br_ibge_cbo_2002 --> referencia_CBO
```

## Saúde

74 datasets · 1 sem ligação documentada

```mermaid
flowchart LR
    saude_br_ans_beneficiario["ans_beneficiario"]
    saude_br_ans_operadoras["ans_operadoras"]
    saude_br_anvisa_cmed["anvisa_cmed"]
    saude_br_anvisa_consultas["anvisa_consultas"]
    saude_br_anvisa_medicamentos_industrializados["anvisa_medicamentos_industrializados"]
    saude_br_ieps_saude["ieps_saude"]
    saude_br_ms_atencao_basica["ms_atencao_basica"]
    saude_br_ms_cnes["ms_cnes"]
    saude_br_ms_imunizacoes["ms_imunizacoes"]
    saude_br_ms_mais_medicos["ms_mais_medicos"]
    saude_br_ms_pns["ms_pns"]
    saude_br_ms_populacao["ms_populacao"]
    saude_br_ms_pro_residencia["ms_pro_residencia"]
    saude_br_ms_sia["ms_sia"]
    saude_br_ms_sih["ms_sih"]
    saude_br_ms_sim["ms_sim"]
    saude_br_ms_sinan["ms_sinan"]
    saude_br_ms_sinan_acidente_trabalho_grave["ms_sinan_acidente_trabalho_grave"]
    saude_br_ms_sinan_acidente_trabalho_material_biologico["ms_sinan_acidente_trabalho_material_biologico"]
    saude_br_ms_sinan_animais_peconhentos["ms_sinan_animais_peconhentos"]
    saude_br_ms_sinan_atendimento_antirrabico["ms_sinan_atendimento_antirrabico"]
    saude_br_ms_sinan_botulismo["ms_sinan_botulismo"]
    saude_br_ms_sinan_chagas["ms_sinan_chagas"]
    saude_br_ms_sinan_chikungunya["ms_sinan_chikungunya"]
    saude_br_ms_sinan_colera["ms_sinan_colera"]
    saude_br_ms_sinan_coqueluche["ms_sinan_coqueluche"]
    saude_br_ms_sinan_dermatoses_ocupacionais["ms_sinan_dermatoses_ocupacionais"]
    saude_br_ms_sinan_difteria["ms_sinan_difteria"]
    saude_br_ms_sinan_doenca_creutzfeldt_jakob["ms_sinan_doenca_creutzfeldt_jakob"]
    saude_br_ms_sinan_esporotricose["ms_sinan_esporotricose"]
    saude_br_ms_sinan_esquistossomose["ms_sinan_esquistossomose"]
    saude_br_ms_sinan_febre_maculosa["ms_sinan_febre_maculosa"]
    saude_br_ms_sinan_febre_tifoide["ms_sinan_febre_tifoide"]
    saude_br_ms_sinan_hanseniase["ms_sinan_hanseniase"]
    saude_br_ms_sinan_hantavirose["ms_sinan_hantavirose"]
    saude_br_ms_sinan_hepatites["ms_sinan_hepatites"]
    saude_br_ms_sinan_intoxicacao_exogena["ms_sinan_intoxicacao_exogena"]
    saude_br_ms_sinan_leishmaniose_tegumentar["ms_sinan_leishmaniose_tegumentar"]
    saude_br_ms_sinan_leishmaniose_visceral["ms_sinan_leishmaniose_visceral"]
    saude_br_ms_sinan_leptospirose["ms_sinan_leptospirose"]
    saude_br_ms_sinan_ler_dort["ms_sinan_ler_dort"]
    saude_br_ms_sinan_malaria["ms_sinan_malaria"]
    saude_br_ms_sinan_meningite["ms_sinan_meningite"]
    saude_br_ms_sinan_notificacao_negativa_trabalho["ms_sinan_notificacao_negativa_trabalho"]
    saude_br_ms_sinan_pair_trabalho["ms_sinan_pair_trabalho"]
    saude_br_ms_sinan_paralisia_flacida_aguda["ms_sinan_paralisia_flacida_aguda"]
    saude_br_ms_sinan_peste["ms_sinan_peste"]
    saude_br_ms_sinan_pneumoconioses["ms_sinan_pneumoconioses"]
    saude_br_ms_sinan_raiva_humana["ms_sinan_raiva_humana"]
    saude_br_ms_sinan_rotavirus["ms_sinan_rotavirus"]
    saude_br_ms_sinan_sifilis_adquirida["ms_sinan_sifilis_adquirida"]
    saude_br_ms_sinan_sifilis_congenita["ms_sinan_sifilis_congenita"]
    saude_br_ms_sinan_sifilis_gestante["ms_sinan_sifilis_gestante"]
    saude_br_ms_sinan_surto_dta["ms_sinan_surto_dta"]
    saude_br_ms_sinan_tetano_acidental["ms_sinan_tetano_acidental"]
    saude_br_ms_sinan_tetano_neonatal["ms_sinan_tetano_neonatal"]
    saude_br_ms_sinan_toxoplasmose_congenita["ms_sinan_toxoplasmose_congenita"]
    saude_br_ms_sinan_toxoplasmose_gestacional["ms_sinan_toxoplasmose_gestacional"]
    saude_br_ms_sinan_tracoma["ms_sinan_tracoma"]
    saude_br_ms_sinan_transtornos_mentais_trabalho["ms_sinan_transtornos_mentais_trabalho"]
    saude_br_ms_sinan_tuberculose["ms_sinan_tuberculose"]
    saude_br_ms_sinan_varicela["ms_sinan_varicela"]
    saude_br_ms_sinan_violencia["ms_sinan_violencia"]
    saude_br_ms_sinan_zika["ms_sinan_zika"]
    saude_br_ms_sinasc["ms_sinasc"]
    saude_br_ms_siops["ms_siops"]
    saude_br_ms_sipni_cobertura_historica["ms_sipni_cobertura_historica"]
    saude_br_ms_sipni_doses_historicas["ms_sipni_doses_historicas"]
    saude_br_ms_sipni_microdados["ms_sipni_microdados"]
    saude_br_ms_sisvan["ms_sisvan"]
    saude_br_ms_vacinacao_covid19["ms_vacinacao_covid19"]
    saude_br_saude_bps["saude_bps"]
    saude_br_saude_farmaciapopular["saude_farmaciapopular"]
    subgraph saude_g_territ_rio["Território"]
        direction TB
        saude_MUNICIPIO(["MUNICIPIO"])
        saude_UF(["UF"])
        saude_CEP(["CEP"])
    end
    subgraph saude_g_pessoas_e_empresas["Pessoas e empresas"]
        direction TB
        saude_EMPRESA_CNPJ(["EMPRESA_CNPJ"])
        saude_PESSOA_CPF(["PESSOA_CPF"])
        saude_CBO(["CBO"])
    end
    subgraph saude_g_equipamentos["Equipamentos"]
        direction TB
        saude_IES(["IES"])
        saude_CNES(["CNES"])
        saude_CID10(["CID10"])
    end
    saude_br_ans_beneficiario --> saude_EMPRESA_CNPJ
    saude_br_ans_beneficiario --> saude_MUNICIPIO
    saude_br_ans_beneficiario --> saude_UF
    saude_br_ans_operadoras -.-> saude_EMPRESA_CNPJ
    saude_br_ans_operadoras -.-> saude_MUNICIPIO
    saude_br_ans_operadoras -.-> saude_UF
    saude_br_anvisa_cmed --> saude_EMPRESA_CNPJ
    saude_br_anvisa_consultas -.-> saude_EMPRESA_CNPJ
    saude_br_anvisa_medicamentos_industrializados --> saude_MUNICIPIO
    saude_br_anvisa_medicamentos_industrializados --> saude_UF
    saude_br_ieps_saude --> saude_MUNICIPIO
    saude_br_ieps_saude --> saude_UF
    saude_br_ms_atencao_basica --> saude_MUNICIPIO
    saude_br_ms_atencao_basica --> saude_UF
    saude_br_ms_cnes --> saude_CBO
    saude_br_ms_cnes --> saude_CEP
    saude_br_ms_cnes --> saude_CNES
    saude_br_ms_cnes --> saude_EMPRESA_CNPJ
    saude_br_ms_cnes -.-> saude_IES
    saude_br_ms_cnes --> saude_MUNICIPIO
    saude_br_ms_cnes -.-> saude_PESSOA_CPF
    saude_br_ms_cnes --> saude_UF
    saude_br_ms_imunizacoes --> saude_MUNICIPIO
    saude_br_ms_imunizacoes --> saude_UF
    saude_br_ms_mais_medicos --> saude_CNES
    saude_br_ms_mais_medicos --> saude_MUNICIPIO
    saude_br_ms_mais_medicos -.-> saude_UF
    saude_br_ms_pns --> saude_UF
    saude_br_ms_populacao --> saude_MUNICIPIO
    saude_br_ms_pro_residencia -.-> saude_EMPRESA_CNPJ
    saude_br_ms_pro_residencia --> saude_MUNICIPIO
    saude_br_ms_pro_residencia --> saude_UF
    saude_br_ms_sia --> saude_CID10
    saude_br_ms_sia --> saude_CNES
    saude_br_ms_sia --> saude_MUNICIPIO
    saude_br_ms_sia --> saude_UF
    saude_br_ms_sih --> saude_CBO
    saude_br_ms_sih --> saude_CID10
    saude_br_ms_sih --> saude_CNES
    saude_br_ms_sih --> saude_EMPRESA_CNPJ
    saude_br_ms_sih -.-> saude_IES
    saude_br_ms_sih --> saude_MUNICIPIO
    saude_br_ms_sih --> saude_PESSOA_CPF
    saude_br_ms_sih --> saude_UF
    saude_br_ms_sim -.-> saude_CNES
    saude_br_ms_sim --> saude_MUNICIPIO
    saude_br_ms_sim --> saude_UF
    saude_br_ms_sinan --> saude_CNES
    saude_br_ms_sinan --> saude_MUNICIPIO
    saude_br_ms_sinan --> saude_UF
    saude_br_ms_sinan_acidente_trabalho_grave -.-> saude_CID10
    saude_br_ms_sinan_acidente_trabalho_grave -.-> saude_MUNICIPIO
    saude_br_ms_sinan_acidente_trabalho_grave -.-> saude_UF
    saude_br_ms_sinan_acidente_trabalho_material_biologico -.-> saude_CID10
    saude_br_ms_sinan_acidente_trabalho_material_biologico -.-> saude_MUNICIPIO
    saude_br_ms_sinan_acidente_trabalho_material_biologico -.-> saude_UF
    saude_br_ms_sinan_animais_peconhentos -.-> saude_MUNICIPIO
    saude_br_ms_sinan_animais_peconhentos -.-> saude_UF
    saude_br_ms_sinan_atendimento_antirrabico -.-> saude_MUNICIPIO
    saude_br_ms_sinan_atendimento_antirrabico -.-> saude_UF
    saude_br_ms_sinan_botulismo -.-> saude_MUNICIPIO
    saude_br_ms_sinan_botulismo -.-> saude_UF
    saude_br_ms_sinan_chagas -.-> saude_MUNICIPIO
    saude_br_ms_sinan_chagas -.-> saude_UF
    saude_br_ms_sinan_chikungunya -.-> saude_MUNICIPIO
    saude_br_ms_sinan_chikungunya -.-> saude_UF
    saude_br_ms_sinan_colera -.-> saude_MUNICIPIO
    saude_br_ms_sinan_colera -.-> saude_UF
    saude_br_ms_sinan_coqueluche -.-> saude_MUNICIPIO
    saude_br_ms_sinan_coqueluche -.-> saude_UF
    saude_br_ms_sinan_dermatoses_ocupacionais -.-> saude_CID10
    saude_br_ms_sinan_dermatoses_ocupacionais -.-> saude_MUNICIPIO
    saude_br_ms_sinan_dermatoses_ocupacionais -.-> saude_UF
    saude_br_ms_sinan_difteria -.-> saude_MUNICIPIO
    saude_br_ms_sinan_difteria -.-> saude_UF
    saude_br_ms_sinan_doenca_creutzfeldt_jakob -.-> saude_MUNICIPIO
    saude_br_ms_sinan_doenca_creutzfeldt_jakob -.-> saude_UF
    saude_br_ms_sinan_esporotricose -.-> saude_MUNICIPIO
    saude_br_ms_sinan_esquistossomose -.-> saude_MUNICIPIO
    saude_br_ms_sinan_esquistossomose -.-> saude_UF
    saude_br_ms_sinan_febre_maculosa -.-> saude_MUNICIPIO
    saude_br_ms_sinan_febre_maculosa -.-> saude_UF
    saude_br_ms_sinan_febre_tifoide -.-> saude_MUNICIPIO
    saude_br_ms_sinan_febre_tifoide -.-> saude_UF
    saude_br_ms_sinan_hanseniase -.-> saude_MUNICIPIO
    saude_br_ms_sinan_hanseniase -.-> saude_UF
    saude_br_ms_sinan_hantavirose -.-> saude_MUNICIPIO
    saude_br_ms_sinan_hantavirose -.-> saude_UF
    saude_br_ms_sinan_hepatites -.-> saude_MUNICIPIO
    saude_br_ms_sinan_hepatites -.-> saude_UF
    saude_br_ms_sinan_intoxicacao_exogena -.-> saude_CID10
    saude_br_ms_sinan_intoxicacao_exogena -.-> saude_MUNICIPIO
    saude_br_ms_sinan_intoxicacao_exogena -.-> saude_UF
    saude_br_ms_sinan_leishmaniose_tegumentar -.-> saude_MUNICIPIO
    saude_br_ms_sinan_leishmaniose_tegumentar -.-> saude_UF
    saude_br_ms_sinan_leishmaniose_visceral -.-> saude_MUNICIPIO
    saude_br_ms_sinan_leishmaniose_visceral -.-> saude_UF
    saude_br_ms_sinan_leptospirose -.-> saude_MUNICIPIO
    saude_br_ms_sinan_leptospirose -.-> saude_UF
    saude_br_ms_sinan_ler_dort -.-> saude_CID10
    saude_br_ms_sinan_ler_dort -.-> saude_MUNICIPIO
    saude_br_ms_sinan_ler_dort -.-> saude_UF
    saude_br_ms_sinan_malaria -.-> saude_MUNICIPIO
    saude_br_ms_sinan_malaria -.-> saude_UF
    saude_br_ms_sinan_meningite -.-> saude_MUNICIPIO
    saude_br_ms_sinan_meningite -.-> saude_UF
    saude_br_ms_sinan_notificacao_negativa_trabalho -.-> saude_MUNICIPIO
    saude_br_ms_sinan_pair_trabalho -.-> saude_CID10
    saude_br_ms_sinan_pair_trabalho -.-> saude_MUNICIPIO
    saude_br_ms_sinan_pair_trabalho -.-> saude_UF
    saude_br_ms_sinan_paralisia_flacida_aguda -.-> saude_MUNICIPIO
    saude_br_ms_sinan_paralisia_flacida_aguda -.-> saude_UF
    saude_br_ms_sinan_peste -.-> saude_MUNICIPIO
    saude_br_ms_sinan_peste -.-> saude_UF
    saude_br_ms_sinan_pneumoconioses -.-> saude_CID10
    saude_br_ms_sinan_pneumoconioses -.-> saude_MUNICIPIO
    saude_br_ms_sinan_pneumoconioses -.-> saude_UF
    saude_br_ms_sinan_raiva_humana -.-> saude_MUNICIPIO
    saude_br_ms_sinan_raiva_humana -.-> saude_UF
    saude_br_ms_sinan_rotavirus -.-> saude_MUNICIPIO
    saude_br_ms_sinan_rotavirus -.-> saude_UF
    saude_br_ms_sinan_sifilis_adquirida -.-> saude_MUNICIPIO
    saude_br_ms_sinan_sifilis_adquirida -.-> saude_UF
    saude_br_ms_sinan_sifilis_congenita -.-> saude_MUNICIPIO
    saude_br_ms_sinan_sifilis_congenita -.-> saude_UF
    saude_br_ms_sinan_sifilis_gestante -.-> saude_MUNICIPIO
    saude_br_ms_sinan_sifilis_gestante -.-> saude_UF
    saude_br_ms_sinan_surto_dta -.-> saude_MUNICIPIO
    saude_br_ms_sinan_surto_dta -.-> saude_UF
    saude_br_ms_sinan_tetano_acidental -.-> saude_MUNICIPIO
    saude_br_ms_sinan_tetano_acidental -.-> saude_UF
    saude_br_ms_sinan_tetano_neonatal -.-> saude_MUNICIPIO
    saude_br_ms_sinan_tetano_neonatal -.-> saude_UF
    saude_br_ms_sinan_toxoplasmose_congenita -.-> saude_MUNICIPIO
    saude_br_ms_sinan_toxoplasmose_congenita -.-> saude_UF
    saude_br_ms_sinan_toxoplasmose_gestacional -.-> saude_MUNICIPIO
    saude_br_ms_sinan_toxoplasmose_gestacional -.-> saude_UF
    saude_br_ms_sinan_tracoma -.-> saude_MUNICIPIO
    saude_br_ms_sinan_tracoma -.-> saude_UF
    saude_br_ms_sinan_transtornos_mentais_trabalho -.-> saude_CID10
    saude_br_ms_sinan_transtornos_mentais_trabalho -.-> saude_MUNICIPIO
    saude_br_ms_sinan_transtornos_mentais_trabalho -.-> saude_UF
    saude_br_ms_sinan_tuberculose -.-> saude_MUNICIPIO
    saude_br_ms_sinan_tuberculose -.-> saude_UF
    saude_br_ms_sinan_varicela -.-> saude_MUNICIPIO
    saude_br_ms_sinan_varicela -.-> saude_UF
    saude_br_ms_sinan_violencia -.-> saude_MUNICIPIO
    saude_br_ms_sinan_violencia -.-> saude_UF
    saude_br_ms_sinan_zika -.-> saude_MUNICIPIO
    saude_br_ms_sinan_zika -.-> saude_UF
    saude_br_ms_sinasc -.-> saude_CNES
    saude_br_ms_sinasc --> saude_MUNICIPIO
    saude_br_ms_sinasc --> saude_UF
    saude_br_ms_siops --> saude_MUNICIPIO
    saude_br_ms_siops --> saude_UF
    saude_br_ms_sipni_cobertura_historica -.-> saude_MUNICIPIO
    saude_br_ms_sipni_cobertura_historica -.-> saude_UF
    saude_br_ms_sipni_doses_historicas -.-> saude_MUNICIPIO
    saude_br_ms_sipni_doses_historicas -.-> saude_UF
    saude_br_ms_sipni_microdados -.-> saude_MUNICIPIO
    saude_br_ms_sipni_microdados -.-> saude_UF
    saude_br_ms_sisvan --> saude_MUNICIPIO
    saude_br_ms_sisvan --> saude_UF
    saude_br_ms_vacinacao_covid19 -.-> saude_CNES
    saude_br_ms_vacinacao_covid19 --> saude_MUNICIPIO
    saude_br_ms_vacinacao_covid19 --> saude_UF
    saude_br_saude_bps --> saude_EMPRESA_CNPJ
    saude_br_saude_bps -.-> saude_MUNICIPIO
    saude_br_saude_farmaciapopular -.-> saude_EMPRESA_CNPJ
    saude_br_saude_farmaciapopular --> saude_MUNICIPIO
    saude_br_saude_farmaciapopular --> saude_UF
```

## Educação e ciência

20 datasets · 3 sem ligação documentada

```mermaid
flowchart LR
    educacao_br_capes_bolsas["capes_bolsas"]
    educacao_br_cnpq_bolsas["cnpq_bolsas"]
    educacao_br_inep_ana["inep_ana"]
    educacao_br_inep_avaliacao_alfabetizacao["inep_avaliacao_alfabetizacao"]
    educacao_br_inep_censo_educacao_superior["inep_censo_educacao_superior"]
    educacao_br_inep_censo_escolar["inep_censo_escolar"]
    educacao_br_inep_educacao_especial["inep_educacao_especial"]
    educacao_br_inep_enem["inep_enem"]
    educacao_br_inep_formacao_docente["inep_formacao_docente"]
    educacao_br_inep_ideb["inep_ideb"]
    educacao_br_inep_indicador_nivel_socioeconomico["inep_indicador_nivel_socioeconomico"]
    educacao_br_inep_indicadores_educacionais["inep_indicadores_educacionais"]
    educacao_br_inep_saeb["inep_saeb"]
    educacao_br_inep_sinopse_estatistica_educacao_basica["inep_sinopse_estatistica_educacao_basica"]
    educacao_br_mec_sisu["mec_sisu"]
    educacao_br_simet_educacao_conectada["simet_educacao_conectada"]
    educacao_world_oecd_pisa["world_oecd_pisa"]
    subgraph educacao_g_territ_rio["Território"]
        direction TB
        educacao_MUNICIPIO(["MUNICIPIO"])
        educacao_UF(["UF"])
        educacao_CEP(["CEP"])
    end
    subgraph educacao_g_pessoas_e_empresas["Pessoas e empresas"]
        direction TB
        educacao_EMPRESA_CNPJ(["EMPRESA_CNPJ"])
        educacao_PESSOA_CPF(["PESSOA_CPF"])
    end
    subgraph educacao_g_equipamentos["Equipamentos"]
        direction TB
        educacao_ESCOLA(["ESCOLA"])
        educacao_IES(["IES"])
    end
    educacao_br_capes_bolsas --> educacao_PESSOA_CPF
    educacao_br_cnpq_bolsas -.-> educacao_MUNICIPIO
    educacao_br_cnpq_bolsas --> educacao_UF
    educacao_br_inep_ana --> educacao_ESCOLA
    educacao_br_inep_ana --> educacao_MUNICIPIO
    educacao_br_inep_ana --> educacao_UF
    educacao_br_inep_avaliacao_alfabetizacao --> educacao_ESCOLA
    educacao_br_inep_avaliacao_alfabetizacao --> educacao_MUNICIPIO
    educacao_br_inep_avaliacao_alfabetizacao --> educacao_UF
    educacao_br_inep_censo_educacao_superior --> educacao_CEP
    educacao_br_inep_censo_educacao_superior --> educacao_IES
    educacao_br_inep_censo_educacao_superior --> educacao_MUNICIPIO
    educacao_br_inep_censo_educacao_superior --> educacao_UF
    educacao_br_inep_censo_escolar --> educacao_EMPRESA_CNPJ
    educacao_br_inep_censo_escolar --> educacao_ESCOLA
    educacao_br_inep_censo_escolar -.-> educacao_IES
    educacao_br_inep_censo_escolar --> educacao_MUNICIPIO
    educacao_br_inep_censo_escolar --> educacao_UF
    educacao_br_inep_educacao_especial --> educacao_MUNICIPIO
    educacao_br_inep_educacao_especial --> educacao_UF
    educacao_br_inep_enem --> educacao_ESCOLA
    educacao_br_inep_enem --> educacao_MUNICIPIO
    educacao_br_inep_enem --> educacao_UF
    educacao_br_inep_formacao_docente --> educacao_UF
    educacao_br_inep_ideb --> educacao_ESCOLA
    educacao_br_inep_ideb --> educacao_MUNICIPIO
    educacao_br_inep_ideb --> educacao_UF
    educacao_br_inep_indicador_nivel_socioeconomico --> educacao_ESCOLA
    educacao_br_inep_indicador_nivel_socioeconomico --> educacao_MUNICIPIO
    educacao_br_inep_indicador_nivel_socioeconomico --> educacao_UF
    educacao_br_inep_indicadores_educacionais --> educacao_ESCOLA
    educacao_br_inep_indicadores_educacionais --> educacao_MUNICIPIO
    educacao_br_inep_indicadores_educacionais --> educacao_UF
    educacao_br_inep_saeb --> educacao_ESCOLA
    educacao_br_inep_saeb --> educacao_MUNICIPIO
    educacao_br_inep_saeb --> educacao_UF
    educacao_br_inep_sinopse_estatistica_educacao_basica --> educacao_MUNICIPIO
    educacao_br_inep_sinopse_estatistica_educacao_basica --> educacao_UF
    educacao_br_mec_sisu --> educacao_IES
    educacao_br_mec_sisu --> educacao_MUNICIPIO
    educacao_br_mec_sisu --> educacao_PESSOA_CPF
    educacao_br_mec_sisu --> educacao_UF
    educacao_br_simet_educacao_conectada --> educacao_ESCOLA
    educacao_br_simet_educacao_conectada --> educacao_MUNICIPIO
    educacao_br_simet_educacao_conectada --> educacao_UF
    educacao_world_oecd_pisa -.-> educacao_MUNICIPIO
```

## Trabalho, empresas e economia

57 datasets · 9 sem ligação documentada

```mermaid
flowchart LR
    economia_br_anp_combustiveis["anp_combustiveis"]
    economia_br_anp_dados_abertos["anp_dados_abertos"]
    economia_br_anp_geo["anp_geo"]
    economia_br_anp_precos_combustiveis["anp_precos_combustiveis"]
    economia_br_anp_producao["anp_producao"]
    economia_br_bcb_agencia["bcb_agencia"]
    economia_br_bcb_estban["bcb_estban"]
    economia_br_bcb_ifdata["bcb_ifdata"]
    economia_br_bcb_pix_municipio["bcb_pix_municipio"]
    economia_br_bcb_scrdata["bcb_scrdata"]
    economia_br_bcb_sicor["bcb_sicor"]
    economia_br_bndes_desembolsos["bndes_desembolsos"]
    economia_br_bndes_operacoes_contratadas["bndes_operacoes_contratadas"]
    economia_br_brasilio_holdings["brasilio_holdings"]
    economia_br_caixa_sinapi["caixa_sinapi"]
    economia_br_clp_ranking_competitividade["clp_ranking_competitividade"]
    economia_br_conab_mercado["conab_mercado"]
    economia_br_cvm_administradores_carteira["cvm_administradores_carteira"]
    economia_br_cvm_cia_aberta["cvm_cia_aberta"]
    economia_br_cvm_fundos["cvm_fundos"]
    economia_br_cvm_oferta_publica_distribuicao["cvm_oferta_publica_distribuicao"]
    economia_br_datahackers_state_data["datahackers_state_data"]
    economia_br_firjan_ifgf["firjan_ifgf"]
    economia_br_ibge_inpc["ibge_inpc"]
    economia_br_ibge_ipca["ibge_ipca"]
    economia_br_ibge_ipca15["ibge_ipca15"]
    economia_br_ibge_pam["ibge_pam"]
    economia_br_ibge_pevs["ibge_pevs"]
    economia_br_ibge_pib["ibge_pib"]
    economia_br_ibge_ppm["ibge_ppm"]
    economia_br_mapa_psr["mapa_psr"]
    economia_br_mapa_zarc["mapa_zarc"]
    economia_br_mc_indicadores["mc_indicadores"]
    economia_br_me_caged["me_caged"]
    economia_br_me_clima_organizacional["me_clima_organizacional"]
    economia_br_me_cno["me_cno"]
    economia_br_me_cnpj["me_cnpj"]
    economia_br_me_comex_stat["me_comex_stat"]
    economia_br_me_rais["me_rais"]
    economia_br_me_rais_identificada["me_rais_identificada"]
    economia_br_mme_consumo_energia_eletrica["mme_consumo_energia_eletrica"]
    economia_br_mme_luz_para_todos["mme_luz_para_todos"]
    economia_br_rf_arrecadacao["rf_arrecadacao"]
    economia_br_rf_cafir["rf_cafir"]
    economia_br_rf_cno["rf_cno"]
    economia_br_rf_dirpf["rf_dirpf"]
    economia_br_rf_simples_estatisticas["rf_simples_estatisticas"]
    economia_br_trase_supply_chain["trase_supply_chain"]
    subgraph economia_g_territ_rio["Território"]
        direction TB
        economia_MUNICIPIO(["MUNICIPIO"])
        economia_UF(["UF"])
        economia_CEP(["CEP"])
    end
    subgraph economia_g_pessoas_e_empresas["Pessoas e empresas"]
        direction TB
        economia_EMPRESA_CNPJ(["EMPRESA_CNPJ"])
        economia_PESSOA_CPF(["PESSOA_CPF"])
        economia_CNAE(["CNAE"])
        economia_CBO(["CBO"])
    end
    subgraph economia_g_equipamentos["Equipamentos"]
        direction TB
        economia_CID10(["CID10"])
    end
    subgraph economia_g_estado_e_economia["Estado e economia"]
        direction TB
        economia_FUNCAO_PROGRAMA(["FUNCAO_PROGRAMA"])
        economia_NCM_SH(["NCM_SH"])
        economia_PAIS(["PAIS"])
    end
    economia_br_anp_combustiveis --> economia_CEP
    economia_br_anp_combustiveis --> economia_EMPRESA_CNPJ
    economia_br_anp_combustiveis -.-> economia_MUNICIPIO
    economia_br_anp_combustiveis -.-> economia_UF
    economia_br_anp_dados_abertos --> economia_CEP
    economia_br_anp_dados_abertos --> economia_EMPRESA_CNPJ
    economia_br_anp_dados_abertos -.-> economia_MUNICIPIO
    economia_br_anp_dados_abertos -.-> economia_PESSOA_CPF
    economia_br_anp_dados_abertos --> economia_UF
    economia_br_anp_geo -.-> economia_CID10
    economia_br_anp_geo -.-> economia_EMPRESA_CNPJ
    economia_br_anp_geo -.-> economia_MUNICIPIO
    economia_br_anp_geo -.-> economia_PESSOA_CPF
    economia_br_anp_geo -.-> economia_UF
    economia_br_anp_precos_combustiveis --> economia_EMPRESA_CNPJ
    economia_br_anp_precos_combustiveis --> economia_MUNICIPIO
    economia_br_anp_precos_combustiveis --> economia_UF
    economia_br_anp_producao -.-> economia_UF
    economia_br_bcb_agencia --> economia_CEP
    economia_br_bcb_agencia --> economia_EMPRESA_CNPJ
    economia_br_bcb_agencia -.-> economia_MUNICIPIO
    economia_br_bcb_agencia -.-> economia_UF
    economia_br_bcb_estban --> economia_EMPRESA_CNPJ
    economia_br_bcb_estban --> economia_MUNICIPIO
    economia_br_bcb_estban --> economia_UF
    economia_br_bcb_ifdata --> economia_EMPRESA_CNPJ
    economia_br_bcb_ifdata --> economia_MUNICIPIO
    economia_br_bcb_ifdata --> economia_UF
    economia_br_bcb_pix_municipio -.-> economia_MUNICIPIO
    economia_br_bcb_pix_municipio -.-> economia_UF
    economia_br_bcb_scrdata --> economia_CNAE
    economia_br_bcb_scrdata -.-> economia_UF
    economia_br_bcb_sicor --> economia_EMPRESA_CNPJ
    economia_br_bcb_sicor --> economia_FUNCAO_PROGRAMA
    economia_br_bcb_sicor --> economia_MUNICIPIO
    economia_br_bcb_sicor --> economia_PESSOA_CPF
    economia_br_bcb_sicor --> economia_UF
    economia_br_bndes_desembolsos --> economia_MUNICIPIO
    economia_br_bndes_desembolsos --> economia_UF
    economia_br_bndes_operacoes_contratadas -.-> economia_CID10
    economia_br_bndes_operacoes_contratadas --> economia_EMPRESA_CNPJ
    economia_br_bndes_operacoes_contratadas --> economia_MUNICIPIO
    economia_br_bndes_operacoes_contratadas --> economia_UF
    economia_br_brasilio_holdings --> economia_EMPRESA_CNPJ
    economia_br_caixa_sinapi -.-> economia_UF
    economia_br_clp_ranking_competitividade --> economia_MUNICIPIO
    economia_br_clp_ranking_competitividade --> economia_UF
    economia_br_conab_mercado --> economia_MUNICIPIO
    economia_br_conab_mercado --> economia_UF
    economia_br_cvm_administradores_carteira --> economia_CEP
    economia_br_cvm_administradores_carteira --> economia_EMPRESA_CNPJ
    economia_br_cvm_administradores_carteira -.-> economia_MUNICIPIO
    economia_br_cvm_administradores_carteira --> economia_UF
    economia_br_cvm_cia_aberta -.-> economia_EMPRESA_CNPJ
    economia_br_cvm_cia_aberta -.-> economia_MUNICIPIO
    economia_br_cvm_cia_aberta -.-> economia_PESSOA_CPF
    economia_br_cvm_cia_aberta -.-> economia_UF
    economia_br_cvm_fundos -.-> economia_CNAE
    economia_br_cvm_fundos --> economia_EMPRESA_CNPJ
    economia_br_cvm_fundos -.-> economia_PAIS
    economia_br_cvm_fundos -.-> economia_PESSOA_CPF
    economia_br_cvm_oferta_publica_distribuicao --> economia_EMPRESA_CNPJ
    economia_br_cvm_oferta_publica_distribuicao -.-> economia_MUNICIPIO
    economia_br_datahackers_state_data -.-> economia_UF
    economia_br_firjan_ifgf --> economia_MUNICIPIO
    economia_br_firjan_ifgf --> economia_UF
    economia_br_ibge_inpc -.-> economia_CID10
    economia_br_ibge_inpc --> economia_MUNICIPIO
    economia_br_ibge_inpc --> economia_UF
    economia_br_ibge_ipca -.-> economia_CID10
    economia_br_ibge_ipca --> economia_MUNICIPIO
    economia_br_ibge_ipca --> economia_UF
    economia_br_ibge_ipca15 -.-> economia_CID10
    economia_br_ibge_ipca15 --> economia_MUNICIPIO
    economia_br_ibge_ipca15 --> economia_UF
    economia_br_ibge_pam --> economia_MUNICIPIO
    economia_br_ibge_pam --> economia_UF
    economia_br_ibge_pevs --> economia_MUNICIPIO
    economia_br_ibge_pib --> economia_MUNICIPIO
    economia_br_ibge_pib --> economia_UF
    economia_br_ibge_ppm --> economia_MUNICIPIO
    economia_br_ibge_ppm --> economia_UF
    economia_br_mapa_psr --> economia_MUNICIPIO
    economia_br_mapa_psr --> economia_UF
    economia_br_mapa_zarc --> economia_MUNICIPIO
    economia_br_mapa_zarc --> economia_UF
    economia_br_mc_indicadores --> economia_MUNICIPIO
    economia_br_me_caged --> economia_CBO
    economia_br_me_caged -.-> economia_CID10
    economia_br_me_caged --> economia_CNAE
    economia_br_me_caged --> economia_MUNICIPIO
    economia_br_me_caged --> economia_UF
    economia_br_me_clima_organizacional -.-> economia_CNAE
    economia_br_me_cno --> economia_CNAE
    economia_br_me_cnpj --> economia_CEP
    economia_br_me_cnpj --> economia_CNAE
    economia_br_me_cnpj --> economia_EMPRESA_CNPJ
    economia_br_me_cnpj --> economia_MUNICIPIO
    economia_br_me_cnpj --> economia_PAIS
    economia_br_me_cnpj --> economia_PESSOA_CPF
    economia_br_me_cnpj --> economia_UF
    economia_br_me_comex_stat --> economia_MUNICIPIO
    economia_br_me_comex_stat --> economia_NCM_SH
    economia_br_me_comex_stat --> economia_PAIS
    economia_br_me_comex_stat --> economia_UF
    economia_br_me_rais --> economia_CBO
    economia_br_me_rais --> economia_CEP
    economia_br_me_rais --> economia_CNAE
    economia_br_me_rais --> economia_MUNICIPIO
    economia_br_me_rais --> economia_UF
    economia_br_me_rais_identificada --> economia_CNAE
    economia_br_me_rais_identificada --> economia_EMPRESA_CNPJ
    economia_br_me_rais_identificada --> economia_MUNICIPIO
    economia_br_me_rais_identificada --> economia_UF
    economia_br_mme_consumo_energia_eletrica --> economia_UF
    economia_br_mme_luz_para_todos --> economia_MUNICIPIO
    economia_br_mme_luz_para_todos --> economia_UF
    economia_br_rf_arrecadacao --> economia_MUNICIPIO
    economia_br_rf_arrecadacao --> economia_UF
    economia_br_rf_cafir --> economia_CEP
    economia_br_rf_cafir --> economia_MUNICIPIO
    economia_br_rf_cafir --> economia_UF
    economia_br_rf_cno --> economia_CEP
    economia_br_rf_cno -.-> economia_CID10
    economia_br_rf_cno --> economia_CNAE
    economia_br_rf_cno --> economia_MUNICIPIO
    economia_br_rf_cno --> economia_PAIS
    economia_br_rf_cno --> economia_UF
    economia_br_rf_dirpf --> economia_EMPRESA_CNPJ
    economia_br_rf_dirpf --> economia_MUNICIPIO
    economia_br_rf_dirpf -.-> economia_UF
    economia_br_rf_simples_estatisticas --> economia_MUNICIPIO
    economia_br_rf_simples_estatisticas --> economia_UF
    economia_br_trase_supply_chain --> economia_EMPRESA_CNPJ
    economia_br_trase_supply_chain -.-> economia_MUNICIPIO
    economia_br_trase_supply_chain -.-> economia_PESSOA_CPF
    economia_br_trase_supply_chain -.-> economia_UF
```

## Governo, orçamento e compras

41 datasets · 5 sem ligação documentada

```mermaid
flowchart LR
    governo_br_ba_feiradesantana_camara_leis["ba_feiradesantana_camara_leis"]
    governo_br_cgu_beneficios_cidadao["cgu_beneficios_cidadao"]
    governo_br_cgu_cartao_pagamento["cgu_cartao_pagamento"]
    governo_br_cgu_dados_abertos["cgu_dados_abertos"]
    governo_br_cgu_despesas_publicas["cgu_despesas_publicas"]
    governo_br_cgu_ebt["cgu_ebt"]
    governo_br_cgu_fef["cgu_fef"]
    governo_br_cgu_garantia_safra["cgu_garantia_safra"]
    governo_br_cgu_gas_do_povo["cgu_gas_do_povo"]
    governo_br_cgu_licitacao_contrato["cgu_licitacao_contrato"]
    governo_br_cgu_novo_bolsa_familia["cgu_novo_bolsa_familia"]
    governo_br_cgu_orcamento_publico["cgu_orcamento_publico"]
    governo_br_cgu_pe_de_meia["cgu_pe_de_meia"]
    governo_br_cgu_pessoal_executivo_federal["cgu_pessoal_executivo_federal"]
    governo_br_cgu_receitas_publicas["cgu_receitas_publicas"]
    governo_br_cgu_sancoes["cgu_sancoes"]
    governo_br_cgu_seguro_defeso["cgu_seguro_defeso"]
    governo_br_cgu_servidores_executivo_federal["cgu_servidores_executivo_federal"]
    governo_br_cgu_transferencias["cgu_transferencias"]
    governo_br_cgu_viagens["cgu_viagens"]
    governo_br_comprasgov_catmatcatser["comprasgov_catmatcatser"]
    governo_br_comprasgov_sicaf["comprasgov_sicaf"]
    governo_br_me_siconfi["me_siconfi"]
    governo_br_mp_pep["mp_pep"]
    governo_br_ok_queridodiario["ok_queridodiario"]
    governo_br_ok_queridodiario_texto["ok_queridodiario_texto"]
    governo_br_siop_orcamento["siop_orcamento"]
    governo_br_tce_es["tce_es"]
    governo_br_tce_pi["tce_pi"]
    governo_br_tce_rj["tce_rj"]
    governo_br_tce_sp["tce_sp"]
    governo_br_tesouro_capag["tesouro_capag"]
    governo_br_tesouro_cauc["tesouro_cauc"]
    governo_br_tesouro_transferencias["tesouro_transferencias"]
    governo_br_transferegov["transferegov"]
    governo_br_transferegov_siconv["transferegov_siconv"]
    subgraph governo_g_territ_rio["Território"]
        direction TB
        governo_MUNICIPIO(["MUNICIPIO"])
        governo_UF(["UF"])
    end
    subgraph governo_g_pessoas_e_empresas["Pessoas e empresas"]
        direction TB
        governo_EMPRESA_CNPJ(["EMPRESA_CNPJ"])
        governo_PESSOA_CPF(["PESSOA_CPF"])
        governo_CNAE(["CNAE"])
    end
    subgraph governo_g_equipamentos["Equipamentos"]
        direction TB
        governo_CID10(["CID10"])
    end
    subgraph governo_g_estado_e_economia["Estado e economia"]
        direction TB
        governo_ORGAO(["ORGAO"])
        governo_UNIDADE_GESTORA(["UNIDADE_GESTORA"])
        governo_FUNCAO_PROGRAMA(["FUNCAO_PROGRAMA"])
        governo_NCM_SH(["NCM_SH"])
    end
    governo_br_ba_feiradesantana_camara_leis -.-> governo_CID10
    governo_br_cgu_beneficios_cidadao --> governo_MUNICIPIO
    governo_br_cgu_beneficios_cidadao --> governo_PESSOA_CPF
    governo_br_cgu_beneficios_cidadao --> governo_UF
    governo_br_cgu_cartao_pagamento --> governo_EMPRESA_CNPJ
    governo_br_cgu_cartao_pagamento --> governo_ORGAO
    governo_br_cgu_cartao_pagamento --> governo_PESSOA_CPF
    governo_br_cgu_cartao_pagamento --> governo_UNIDADE_GESTORA
    governo_br_cgu_dados_abertos --> governo_MUNICIPIO
    governo_br_cgu_dados_abertos --> governo_UF
    governo_br_cgu_despesas_publicas -.-> governo_FUNCAO_PROGRAMA
    governo_br_cgu_despesas_publicas -.-> governo_MUNICIPIO
    governo_br_cgu_despesas_publicas --> governo_ORGAO
    governo_br_cgu_despesas_publicas --> governo_UF
    governo_br_cgu_despesas_publicas --> governo_UNIDADE_GESTORA
    governo_br_cgu_ebt --> governo_MUNICIPIO
    governo_br_cgu_ebt --> governo_UF
    governo_br_cgu_fef --> governo_MUNICIPIO
    governo_br_cgu_fef --> governo_UF
    governo_br_cgu_garantia_safra -.-> governo_MUNICIPIO
    governo_br_cgu_garantia_safra -.-> governo_UF
    governo_br_cgu_gas_do_povo --> governo_EMPRESA_CNPJ
    governo_br_cgu_gas_do_povo -.-> governo_MUNICIPIO
    governo_br_cgu_gas_do_povo --> governo_PESSOA_CPF
    governo_br_cgu_gas_do_povo -.-> governo_UF
    governo_br_cgu_licitacao_contrato -.-> governo_EMPRESA_CNPJ
    governo_br_cgu_licitacao_contrato --> governo_MUNICIPIO
    governo_br_cgu_licitacao_contrato --> governo_ORGAO
    governo_br_cgu_licitacao_contrato -.-> governo_PESSOA_CPF
    governo_br_cgu_licitacao_contrato --> governo_UF
    governo_br_cgu_licitacao_contrato --> governo_UNIDADE_GESTORA
    governo_br_cgu_novo_bolsa_familia -.-> governo_MUNICIPIO
    governo_br_cgu_novo_bolsa_familia --> governo_PESSOA_CPF
    governo_br_cgu_novo_bolsa_familia -.-> governo_UF
    governo_br_cgu_orcamento_publico --> governo_FUNCAO_PROGRAMA
    governo_br_cgu_orcamento_publico --> governo_ORGAO
    governo_br_cgu_orcamento_publico --> governo_UNIDADE_GESTORA
    governo_br_cgu_pe_de_meia -.-> governo_MUNICIPIO
    governo_br_cgu_pe_de_meia --> governo_PESSOA_CPF
    governo_br_cgu_pe_de_meia -.-> governo_UF
    governo_br_cgu_pessoal_executivo_federal --> governo_EMPRESA_CNPJ
    governo_br_cgu_pessoal_executivo_federal -.-> governo_ORGAO
    governo_br_cgu_pessoal_executivo_federal --> governo_PESSOA_CPF
    governo_br_cgu_pessoal_executivo_federal --> governo_UNIDADE_GESTORA
    governo_br_cgu_receitas_publicas --> governo_ORGAO
    governo_br_cgu_receitas_publicas --> governo_UNIDADE_GESTORA
    governo_br_cgu_sancoes --> governo_EMPRESA_CNPJ
    governo_br_cgu_sancoes -.-> governo_PESSOA_CPF
    governo_br_cgu_sancoes --> governo_UF
    governo_br_cgu_seguro_defeso -.-> governo_MUNICIPIO
    governo_br_cgu_seguro_defeso --> governo_PESSOA_CPF
    governo_br_cgu_seguro_defeso -.-> governo_UF
    governo_br_cgu_servidores_executivo_federal --> governo_PESSOA_CPF
    governo_br_cgu_servidores_executivo_federal --> governo_UF
    governo_br_cgu_transferencias -.-> governo_FUNCAO_PROGRAMA
    governo_br_cgu_transferencias -.-> governo_MUNICIPIO
    governo_br_cgu_transferencias --> governo_ORGAO
    governo_br_cgu_transferencias -.-> governo_UF
    governo_br_cgu_transferencias --> governo_UNIDADE_GESTORA
    governo_br_cgu_viagens --> governo_ORGAO
    governo_br_cgu_viagens --> governo_PESSOA_CPF
    governo_br_cgu_viagens -.-> governo_UF
    governo_br_comprasgov_catmatcatser -.-> governo_NCM_SH
    governo_br_comprasgov_sicaf -.-> governo_CNAE
    governo_br_comprasgov_sicaf --> governo_EMPRESA_CNPJ
    governo_br_comprasgov_sicaf -.-> governo_MUNICIPIO
    governo_br_comprasgov_sicaf --> governo_PESSOA_CPF
    governo_br_comprasgov_sicaf -.-> governo_UF
    governo_br_me_siconfi --> governo_MUNICIPIO
    governo_br_me_siconfi --> governo_UF
    governo_br_mp_pep --> governo_UF
    governo_br_ok_queridodiario -.-> governo_MUNICIPIO
    governo_br_ok_queridodiario -.-> governo_UF
    governo_br_ok_queridodiario_texto -.-> governo_MUNICIPIO
    governo_br_ok_queridodiario_texto -.-> governo_UF
    governo_br_siop_orcamento -.-> governo_MUNICIPIO
    governo_br_siop_orcamento -.-> governo_UF
    governo_br_tce_es -.-> governo_CID10
    governo_br_tce_es -.-> governo_EMPRESA_CNPJ
    governo_br_tce_es -.-> governo_MUNICIPIO
    governo_br_tce_pi -.-> governo_MUNICIPIO
    governo_br_tce_pi -.-> governo_UF
    governo_br_tce_rj -.-> governo_EMPRESA_CNPJ
    governo_br_tce_rj -.-> governo_MUNICIPIO
    governo_br_tce_rj -.-> governo_PESSOA_CPF
    governo_br_tce_sp -.-> governo_MUNICIPIO
    governo_br_tesouro_capag -.-> governo_MUNICIPIO
    governo_br_tesouro_capag -.-> governo_UF
    governo_br_tesouro_cauc -.-> governo_MUNICIPIO
    governo_br_tesouro_cauc -.-> governo_UF
    governo_br_tesouro_transferencias --> governo_MUNICIPIO
    governo_br_tesouro_transferencias --> governo_UF
    governo_br_transferegov --> governo_EMPRESA_CNPJ
    governo_br_transferegov --> governo_FUNCAO_PROGRAMA
    governo_br_transferegov --> governo_ORGAO
    governo_br_transferegov --> governo_UNIDADE_GESTORA
    governo_br_transferegov_siconv -.-> governo_EMPRESA_CNPJ
    governo_br_transferegov_siconv -.-> governo_MUNICIPIO
    governo_br_transferegov_siconv --> governo_PESSOA_CPF
    governo_br_transferegov_siconv --> governo_UF
```

## Política e eleições

9 datasets

```mermaid
flowchart LR
    politica_br_camara_dados_abertos["camara_dados_abertos"]
    politica_br_cgu_emendas_parlamentares["cgu_emendas_parlamentares"]
    politica_br_poder360_pesquisas["poder360_pesquisas"]
    politica_br_senado_ceaps["senado_ceaps"]
    politica_br_senado_dados_abertos["senado_dados_abertos"]
    politica_br_senado_dados_abertos_administrativos["senado_dados_abertos_administrativos"]
    politica_br_senado_dadosabertos["senado_dadosabertos"]
    politica_br_tse_eleicoes["tse_eleicoes"]
    politica_br_tse_filiacao_partidaria["tse_filiacao_partidaria"]
    subgraph politica_g_territ_rio["Território"]
        direction TB
        politica_MUNICIPIO(["MUNICIPIO"])
        politica_UF(["UF"])
        politica_CEP(["CEP"])
    end
    subgraph politica_g_pessoas_e_empresas["Pessoas e empresas"]
        direction TB
        politica_EMPRESA_CNPJ(["EMPRESA_CNPJ"])
        politica_PESSOA_CPF(["PESSOA_CPF"])
        politica_CNAE(["CNAE"])
    end
    subgraph politica_g_equipamentos["Equipamentos"]
        direction TB
        politica_CID10(["CID10"])
    end
    subgraph politica_g_estado_e_economia["Estado e economia"]
        direction TB
        politica_ORGAO(["ORGAO"])
        politica_FUNCAO_PROGRAMA(["FUNCAO_PROGRAMA"])
        politica_PARTIDO(["PARTIDO"])
    end
    politica_br_camara_dados_abertos --> politica_EMPRESA_CNPJ
    politica_br_camara_dados_abertos --> politica_MUNICIPIO
    politica_br_camara_dados_abertos --> politica_PARTIDO
    politica_br_camara_dados_abertos --> politica_PESSOA_CPF
    politica_br_camara_dados_abertos --> politica_UF
    politica_br_cgu_emendas_parlamentares --> politica_FUNCAO_PROGRAMA
    politica_br_cgu_emendas_parlamentares --> politica_MUNICIPIO
    politica_br_cgu_emendas_parlamentares --> politica_UF
    politica_br_poder360_pesquisas -.-> politica_MUNICIPIO
    politica_br_poder360_pesquisas --> politica_PARTIDO
    politica_br_poder360_pesquisas --> politica_UF
    politica_br_senado_ceaps -.-> politica_EMPRESA_CNPJ
    politica_br_senado_ceaps -.-> politica_PESSOA_CPF
    politica_br_senado_dados_abertos --> politica_PARTIDO
    politica_br_senado_dados_abertos --> politica_UF
    politica_br_senado_dados_abertos_administrativos -.-> politica_CID10
    politica_br_senado_dados_abertos_administrativos -.-> politica_EMPRESA_CNPJ
    politica_br_senado_dados_abertos_administrativos --> politica_ORGAO
    politica_br_senado_dados_abertos_administrativos --> politica_PARTIDO
    politica_br_senado_dados_abertos_administrativos --> politica_PESSOA_CPF
    politica_br_senado_dados_abertos_administrativos --> politica_UF
    politica_br_senado_dadosabertos -.-> politica_UF
    politica_br_tse_eleicoes --> politica_CEP
    politica_br_tse_eleicoes --> politica_CNAE
    politica_br_tse_eleicoes --> politica_EMPRESA_CNPJ
    politica_br_tse_eleicoes --> politica_MUNICIPIO
    politica_br_tse_eleicoes --> politica_PARTIDO
    politica_br_tse_eleicoes --> politica_PESSOA_CPF
    politica_br_tse_eleicoes --> politica_UF
    politica_br_tse_filiacao_partidaria --> politica_MUNICIPIO
    politica_br_tse_filiacao_partidaria --> politica_PARTIDO
    politica_br_tse_filiacao_partidaria --> politica_PESSOA_CPF
    politica_br_tse_filiacao_partidaria --> politica_UF
```

## Justiça, segurança e sanções

24 datasets · 9 sem ligação documentada

```mermaid
flowchart LR
    justica_br_bcb_penalidades["bcb_penalidades"]
    justica_br_cnj_datajud["cnj_datajud"]
    justica_br_cnj_estatisticas_poder_judiciario["cnj_estatisticas_poder_judiciario"]
    justica_br_cnj_improbidade_administrativa["cnj_improbidade_administrativa"]
    justica_br_fbsp_absp["fbsp_absp"]
    justica_br_mj_consumidorgovbr["mj_consumidorgovbr"]
    justica_br_mj_sinesp["mj_sinesp"]
    justica_br_mj_sisdepen["mj_sisdepen"]
    justica_br_mjsp_ckan["mjsp_ckan"]
    justica_br_mjsp_procurados["mjsp_procurados"]
    justica_br_mjsp_sinesp["mjsp_sinesp"]
    justica_br_mjsp_sisdepen["mjsp_sisdepen"]
    justica_br_pgfn_dividaativa["pgfn_dividaativa"]
    justica_br_rj_isp_estatisticas_seguranca["rj_isp_estatisticas_seguranca"]
    justica_br_tcu_inidoneos["tcu_inidoneos"]
    subgraph justica_g_territ_rio["Território"]
        direction TB
        justica_MUNICIPIO(["MUNICIPIO"])
        justica_UF(["UF"])
        justica_CEP(["CEP"])
    end
    subgraph justica_g_pessoas_e_empresas["Pessoas e empresas"]
        direction TB
        justica_EMPRESA_CNPJ(["EMPRESA_CNPJ"])
        justica_PESSOA_CPF(["PESSOA_CPF"])
    end
    subgraph justica_g_equipamentos["Equipamentos"]
        direction TB
        justica_CID10(["CID10"])
    end
    justica_br_bcb_penalidades -.-> justica_EMPRESA_CNPJ
    justica_br_bcb_penalidades -.-> justica_PESSOA_CPF
    justica_br_cnj_datajud --> justica_UF
    justica_br_cnj_estatisticas_poder_judiciario --> justica_UF
    justica_br_cnj_improbidade_administrativa -.-> justica_MUNICIPIO
    justica_br_cnj_improbidade_administrativa --> justica_UF
    justica_br_fbsp_absp --> justica_MUNICIPIO
    justica_br_fbsp_absp --> justica_UF
    justica_br_mj_consumidorgovbr -.-> justica_UF
    justica_br_mj_sinesp --> justica_MUNICIPIO
    justica_br_mj_sinesp --> justica_UF
    justica_br_mj_sisdepen -.-> justica_CID10
    justica_br_mj_sisdepen --> justica_MUNICIPIO
    justica_br_mj_sisdepen --> justica_UF
    justica_br_mjsp_ckan -.-> justica_EMPRESA_CNPJ
    justica_br_mjsp_ckan -.-> justica_MUNICIPIO
    justica_br_mjsp_ckan -.-> justica_UF
    justica_br_mjsp_procurados -.-> justica_UF
    justica_br_mjsp_sinesp -.-> justica_MUNICIPIO
    justica_br_mjsp_sinesp --> justica_UF
    justica_br_mjsp_sisdepen --> justica_CEP
    justica_br_mjsp_sisdepen -.-> justica_MUNICIPIO
    justica_br_mjsp_sisdepen -.-> justica_UF
    justica_br_pgfn_dividaativa -.-> justica_CID10
    justica_br_pgfn_dividaativa --> justica_EMPRESA_CNPJ
    justica_br_pgfn_dividaativa -.-> justica_PESSOA_CPF
    justica_br_rj_isp_estatisticas_seguranca --> justica_MUNICIPIO
    justica_br_tcu_inidoneos -.-> justica_EMPRESA_CNPJ
    justica_br_tcu_inidoneos -.-> justica_MUNICIPIO
    justica_br_tcu_inidoneos -.-> justica_PESSOA_CPF
    justica_br_tcu_inidoneos -.-> justica_UF
```

## Território, ambiente e infraestrutura

33 datasets · 5 sem ligação documentada

```mermaid
flowchart LR
    territorio_br_ana_atlas_esgotos["ana_atlas_esgotos"]
    territorio_br_ana_outorgas["ana_outorgas"]
    territorio_br_ana_telemetria["ana_telemetria"]
    territorio_br_anatel_banda_larga_fixa["anatel_banda_larga_fixa"]
    territorio_br_anatel_indice_brasileiro_conectividade["anatel_indice_brasileiro_conectividade"]
    territorio_br_anatel_telefonia_movel["anatel_telefonia_movel"]
    territorio_br_geobr_mapas["geobr_mapas"]
    territorio_br_ibama_autos["ibama_autos"]
    territorio_br_ibama_ctf["ibama_ctf"]
    territorio_br_ibama_embargos_novo["ibama_embargos_novo"]
    territorio_br_inmet_bdmep["inmet_bdmep"]
    territorio_br_inpe_deter["inpe_deter"]
    territorio_br_inpe_prodes["inpe_prodes"]
    territorio_br_inpe_prodes_acumulado["inpe_prodes_acumulado"]
    territorio_br_inpe_queimadas["inpe_queimadas"]
    territorio_br_inpe_sisam["inpe_sisam"]
    territorio_br_ipea_acesso_oportunidades["ipea_acesso_oportunidades"]
    territorio_br_mapbiomas_estatisticas["mapbiomas_estatisticas"]
    territorio_br_mdr_snis["mdr_snis"]
    territorio_br_mma_bolsa_verde["mma_bolsa_verde"]
    territorio_br_mma_cnuc["mma_cnuc"]
    territorio_br_mma_extincao["mma_extincao"]
    territorio_br_mma_sinpatinhas["mma_sinpatinhas"]
    territorio_br_mobilidados_indicadores["mobilidados_indicadores"]
    territorio_br_seeg_emissoes["seeg_emissoes"]
    territorio_br_sfb_cnfp["sfb_cnfp"]
    territorio_br_sfb_sicar["sfb_sicar"]
    territorio_world_wwf_hydrosheds["world_wwf_hydrosheds"]
    subgraph territorio_g_territ_rio["Território"]
        direction TB
        territorio_MUNICIPIO(["MUNICIPIO"])
        territorio_UF(["UF"])
        territorio_SETOR_CENSITARIO(["SETOR_CENSITARIO"])
    end
    subgraph territorio_g_pessoas_e_empresas["Pessoas e empresas"]
        direction TB
        territorio_EMPRESA_CNPJ(["EMPRESA_CNPJ"])
        territorio_PESSOA_CPF(["PESSOA_CPF"])
    end
    subgraph territorio_g_equipamentos["Equipamentos"]
        direction TB
        territorio_ESCOLA(["ESCOLA"])
        territorio_CID10(["CID10"])
    end
    subgraph territorio_g_estado_e_economia["Estado e economia"]
        direction TB
        territorio_PAIS(["PAIS"])
    end
    territorio_br_ana_atlas_esgotos --> territorio_MUNICIPIO
    territorio_br_ana_atlas_esgotos --> territorio_UF
    territorio_br_ana_outorgas -.-> territorio_EMPRESA_CNPJ
    territorio_br_ana_outorgas -.-> territorio_MUNICIPIO
    territorio_br_ana_outorgas -.-> territorio_PESSOA_CPF
    territorio_br_ana_telemetria -.-> territorio_MUNICIPIO
    territorio_br_ana_telemetria -.-> territorio_UF
    territorio_br_anatel_banda_larga_fixa --> territorio_EMPRESA_CNPJ
    territorio_br_anatel_banda_larga_fixa --> territorio_MUNICIPIO
    territorio_br_anatel_banda_larga_fixa --> territorio_UF
    territorio_br_anatel_indice_brasileiro_conectividade --> territorio_MUNICIPIO
    territorio_br_anatel_indice_brasileiro_conectividade --> territorio_UF
    territorio_br_anatel_telefonia_movel --> territorio_EMPRESA_CNPJ
    territorio_br_anatel_telefonia_movel --> territorio_MUNICIPIO
    territorio_br_anatel_telefonia_movel --> territorio_UF
    territorio_br_geobr_mapas -.-> territorio_CID10
    territorio_br_geobr_mapas --> territorio_ESCOLA
    territorio_br_geobr_mapas --> territorio_MUNICIPIO
    territorio_br_geobr_mapas --> territorio_SETOR_CENSITARIO
    territorio_br_geobr_mapas --> territorio_UF
    territorio_br_ibama_autos -.-> territorio_EMPRESA_CNPJ
    territorio_br_ibama_autos -.-> territorio_MUNICIPIO
    territorio_br_ibama_autos -.-> territorio_PESSOA_CPF
    territorio_br_ibama_autos -.-> territorio_UF
    territorio_br_ibama_ctf --> territorio_EMPRESA_CNPJ
    territorio_br_ibama_ctf -.-> territorio_MUNICIPIO
    territorio_br_ibama_ctf -.-> territorio_UF
    territorio_br_ibama_embargos_novo -.-> territorio_EMPRESA_CNPJ
    territorio_br_ibama_embargos_novo -.-> territorio_MUNICIPIO
    territorio_br_ibama_embargos_novo -.-> territorio_PESSOA_CPF
    territorio_br_ibama_embargos_novo -.-> territorio_UF
    territorio_br_inmet_bdmep --> territorio_MUNICIPIO
    territorio_br_inpe_deter -.-> territorio_MUNICIPIO
    territorio_br_inpe_deter -.-> territorio_UF
    territorio_br_inpe_prodes --> territorio_MUNICIPIO
    territorio_br_inpe_prodes_acumulado --> territorio_MUNICIPIO
    territorio_br_inpe_prodes_acumulado --> territorio_UF
    territorio_br_inpe_queimadas --> territorio_MUNICIPIO
    territorio_br_inpe_queimadas --> territorio_UF
    territorio_br_inpe_sisam --> territorio_MUNICIPIO
    territorio_br_inpe_sisam --> territorio_UF
    territorio_br_ipea_acesso_oportunidades --> territorio_MUNICIPIO
    territorio_br_mapbiomas_estatisticas --> territorio_MUNICIPIO
    territorio_br_mapbiomas_estatisticas --> territorio_UF
    territorio_br_mdr_snis --> territorio_MUNICIPIO
    territorio_br_mdr_snis --> territorio_UF
    territorio_br_mma_bolsa_verde --> territorio_PESSOA_CPF
    territorio_br_mma_cnuc -.-> territorio_MUNICIPIO
    territorio_br_mma_cnuc -.-> territorio_UF
    territorio_br_mma_extincao -.-> territorio_CID10
    territorio_br_mma_sinpatinhas --> territorio_MUNICIPIO
    territorio_br_mobilidados_indicadores --> territorio_MUNICIPIO
    territorio_br_mobilidados_indicadores --> territorio_UF
    territorio_br_seeg_emissoes -.-> territorio_CID10
    territorio_br_seeg_emissoes --> territorio_MUNICIPIO
    territorio_br_seeg_emissoes --> territorio_UF
    territorio_br_sfb_cnfp -.-> territorio_CID10
    territorio_br_sfb_cnfp -.-> territorio_MUNICIPIO
    territorio_br_sfb_cnfp -.-> territorio_UF
    territorio_br_sfb_sicar --> territorio_MUNICIPIO
    territorio_br_sfb_sicar --> territorio_UF
    territorio_world_wwf_hydrosheds -.-> territorio_PAIS
```

## Demografia e indicadores sociais

32 datasets · 2 sem ligação documentada

```mermaid
flowchart LR
    demografia_br_abrinq_oca["abrinq_oca"]
    demografia_br_ibge_areas_risco["ibge_areas_risco"]
    demografia_br_ibge_cempre["ibge_cempre"]
    demografia_br_ibge_censo2022_raca["ibge_censo2022_raca"]
    demografia_br_ibge_censo2022_religiao["ibge_censo2022_religiao"]
    demografia_br_ibge_censo_2022["ibge_censo_2022"]
    demografia_br_ibge_censo_agropecuario["ibge_censo_agropecuario"]
    demografia_br_ibge_censo_demografico["ibge_censo_demografico"]
    demografia_br_ibge_cnefe["ibge_cnefe"]
    demografia_br_ibge_estadic["ibge_estadic"]
    demografia_br_ibge_lspa["ibge_lspa"]
    demografia_br_ibge_munic["ibge_munic"]
    demografia_br_ibge_nomes_brasil["ibge_nomes_brasil"]
    demografia_br_ibge_pac["ibge_pac"]
    demografia_br_ibge_paic["ibge_paic"]
    demografia_br_ibge_pas["ibge_pas"]
    demografia_br_ibge_pense["ibge_pense"]
    demografia_br_ibge_pia["ibge_pia"]
    demografia_br_ibge_pnad["ibge_pnad"]
    demografia_br_ibge_pnad_covid["ibge_pnad_covid"]
    demografia_br_ibge_pnadc["ibge_pnadc"]
    demografia_br_ibge_pof["ibge_pof"]
    demografia_br_ibge_populacao["ibge_populacao"]
    demografia_br_ibge_projecao_populacao["ibge_projecao_populacao"]
    demografia_br_ibge_registro_civil["ibge_registro_civil"]
    demografia_br_ipea_avs["ipea_avs"]
    demografia_br_mg_belohorizonte_smfa_iptu["mg_belohorizonte_smfa_iptu"]
    demografia_br_sp_alesp["sp_alesp"]
    demografia_br_sp_gov_ssp["sp_gov_ssp"]
    demografia_br_sp_saopaulo_geosampa_iptu["sp_saopaulo_geosampa_iptu"]
    subgraph demografia_g_territ_rio["Território"]
        direction TB
        demografia_MUNICIPIO(["MUNICIPIO"])
        demografia_UF(["UF"])
        demografia_SETOR_CENSITARIO(["SETOR_CENSITARIO"])
        demografia_CEP(["CEP"])
    end
    subgraph demografia_g_pessoas_e_empresas["Pessoas e empresas"]
        direction TB
        demografia_EMPRESA_CNPJ(["EMPRESA_CNPJ"])
        demografia_PESSOA_CPF(["PESSOA_CPF"])
    end
    subgraph demografia_g_estado_e_economia["Estado e economia"]
        direction TB
        demografia_PARTIDO(["PARTIDO"])
    end
    demografia_br_abrinq_oca --> demografia_MUNICIPIO
    demografia_br_ibge_areas_risco --> demografia_MUNICIPIO
    demografia_br_ibge_areas_risco --> demografia_UF
    demografia_br_ibge_cempre -.-> demografia_MUNICIPIO
    demografia_br_ibge_censo2022_raca --> demografia_MUNICIPIO
    demografia_br_ibge_censo2022_religiao --> demografia_MUNICIPIO
    demografia_br_ibge_censo_2022 --> demografia_CEP
    demografia_br_ibge_censo_2022 --> demografia_MUNICIPIO
    demografia_br_ibge_censo_2022 --> demografia_SETOR_CENSITARIO
    demografia_br_ibge_censo_2022 --> demografia_UF
    demografia_br_ibge_censo_agropecuario -.-> demografia_MUNICIPIO
    demografia_br_ibge_censo_demografico --> demografia_MUNICIPIO
    demografia_br_ibge_censo_demografico -.-> demografia_PESSOA_CPF
    demografia_br_ibge_censo_demografico --> demografia_SETOR_CENSITARIO
    demografia_br_ibge_censo_demografico --> demografia_UF
    demografia_br_ibge_cnefe -.-> demografia_MUNICIPIO
    demografia_br_ibge_estadic --> demografia_UF
    demografia_br_ibge_lspa -.-> demografia_MUNICIPIO
    demografia_br_ibge_munic --> demografia_MUNICIPIO
    demografia_br_ibge_munic --> demografia_UF
    demografia_br_ibge_nomes_brasil --> demografia_MUNICIPIO
    demografia_br_ibge_pac -.-> demografia_MUNICIPIO
    demografia_br_ibge_paic -.-> demografia_MUNICIPIO
    demografia_br_ibge_pas -.-> demografia_MUNICIPIO
    demografia_br_ibge_pense -.-> demografia_MUNICIPIO
    demografia_br_ibge_pense -.-> demografia_UF
    demografia_br_ibge_pia -.-> demografia_MUNICIPIO
    demografia_br_ibge_pnad -.-> demografia_PESSOA_CPF
    demografia_br_ibge_pnad --> demografia_UF
    demografia_br_ibge_pnad_covid --> demografia_UF
    demografia_br_ibge_pnadc --> demografia_MUNICIPIO
    demografia_br_ibge_pnadc --> demografia_UF
    demografia_br_ibge_pof --> demografia_UF
    demografia_br_ibge_populacao --> demografia_MUNICIPIO
    demografia_br_ibge_populacao --> demografia_UF
    demografia_br_ibge_projecao_populacao --> demografia_UF
    demografia_br_ibge_registro_civil -.-> demografia_MUNICIPIO
    demografia_br_ipea_avs --> demografia_MUNICIPIO
    demografia_br_ipea_avs --> demografia_UF
    demografia_br_mg_belohorizonte_smfa_iptu --> demografia_CEP
    demografia_br_sp_alesp --> demografia_EMPRESA_CNPJ
    demografia_br_sp_alesp -.-> demografia_PARTIDO
    demografia_br_sp_gov_ssp --> demografia_MUNICIPIO
    demografia_br_sp_saopaulo_geosampa_iptu --> demografia_CEP
```

## Internacional, cultura e esporte

10 datasets · 7 sem ligação documentada

```mermaid
flowchart LR
    internacional_world_oecd_public_finance["world_oecd_public_finance"]
    internacional_world_olympedia_olympics["world_olympedia_olympics"]
    internacional_world_wb_mides["world_wb_mides"]
    subgraph internacional_g_territ_rio["Território"]
        direction TB
        internacional_MUNICIPIO(["MUNICIPIO"])
        internacional_UF(["UF"])
        internacional_CEP(["CEP"])
    end
    subgraph internacional_g_pessoas_e_empresas["Pessoas e empresas"]
        direction TB
        internacional_EMPRESA_CNPJ(["EMPRESA_CNPJ"])
    end
    subgraph internacional_g_estado_e_economia["Estado e economia"]
        direction TB
        internacional_ORGAO(["ORGAO"])
        internacional_UNIDADE_GESTORA(["UNIDADE_GESTORA"])
        internacional_PAIS(["PAIS"])
    end
    internacional_world_oecd_public_finance -.-> internacional_PAIS
    internacional_world_olympedia_olympics -.-> internacional_MUNICIPIO
    internacional_world_olympedia_olympics -.-> internacional_PAIS
    internacional_world_wb_mides --> internacional_CEP
    internacional_world_wb_mides -.-> internacional_EMPRESA_CNPJ
    internacional_world_wb_mides --> internacional_MUNICIPIO
    internacional_world_wb_mides -.-> internacional_ORGAO
    internacional_world_wb_mides --> internacional_UF
    internacional_world_wb_mides --> internacional_UNIDADE_GESTORA
```

## Outros

44 datasets · 5 sem ligação documentada

```mermaid
flowchart LR
    outros_br_aneel_dadosabertos["aneel_dadosabertos"]
    outros_br_aneel_sigel["aneel_sigel"]
    outros_br_anm["anm"]
    outros_br_anm_barragens["anm_barragens"]
    outros_br_antt_dadosabertos["antt_dadosabertos"]
    outros_br_ccee_dadosabertos["ccee_dadosabertos"]
    outros_br_epe_webmap["epe_webmap"]
    outros_br_fnde_fundeb["fnde_fundeb"]
    outros_br_fnde_pnae["fnde_pnae"]
    outros_br_fnde_pnate["fnde_pnate"]
    outros_br_funai_terras_indigenas["funai_terras_indigenas"]
    outros_br_gbif_aves_marinhas["gbif_aves_marinhas"]
    outros_br_icmbio_embargos["icmbio_embargos"]
    outros_br_incra_acervo["incra_acervo"]
    outros_br_inss_cat["inss_cat"]
    outros_br_mcid_mcmv["mcid_mcmv"]
    outros_br_mds_cadunico["mds_cadunico"]
    outros_br_mf_divida_ativa["mf_divida_ativa"]
    outros_br_mgi_compras_publicas["mgi_compras_publicas"]
    outros_br_mgi_pncp["mgi_pncp"]
    outros_br_minc_salic["minc_salic"]
    outros_br_mps_beneficios["mps_beneficios"]
    outros_br_mte_listasuja["mte_listasuja"]
    outros_br_ons_avaliacao_operacao["ons_avaliacao_operacao"]
    outros_br_presidencia_comunicabr["presidencia_comunicabr"]
    outros_br_prf_acidentes["prf_acidentes"]
    outros_br_prf_infracoes["prf_infracoes"]
    outros_br_rodado_eleicoes["rodado_eleicoes"]
    outros_br_rodado_indicadores_municipais["rodado_indicadores_municipais"]
    outros_br_sedec_desastres["sedec_desastres"]
    outros_br_sema_mt_embargos["sema_mt_embargos"]
    outros_br_semas_pa_ldi["semas_pa_ldi"]
    outros_br_senatran_estatisticas["senatran_estatisticas"]
    outros_br_senatran_frota["senatran_frota"]
    outros_br_sgb_setorizacao_risco["sgb_setorizacao_risco"]
    outros_br_stn_capag["stn_capag"]
    outros_br_susep_dados_abertos["susep_dados_abertos"]
    outros_br_ufmg_censo_demografico_1872["ufmg_censo_demografico_1872"]
    outros_politicos["politicos"]
    subgraph outros_g_territ_rio["Território"]
        direction TB
        outros_MUNICIPIO(["MUNICIPIO"])
        outros_UF(["UF"])
        outros_SETOR_CENSITARIO(["SETOR_CENSITARIO"])
        outros_CEP(["CEP"])
    end
    subgraph outros_g_pessoas_e_empresas["Pessoas e empresas"]
        direction TB
        outros_EMPRESA_CNPJ(["EMPRESA_CNPJ"])
        outros_PESSOA_CPF(["PESSOA_CPF"])
        outros_CNAE(["CNAE"])
        outros_CBO(["CBO"])
    end
    subgraph outros_g_equipamentos["Equipamentos"]
        direction TB
        outros_CID10(["CID10"])
    end
    subgraph outros_g_estado_e_economia["Estado e economia"]
        direction TB
        outros_ORGAO(["ORGAO"])
        outros_PARTIDO(["PARTIDO"])
        outros_NCM_SH(["NCM_SH"])
        outros_PAIS(["PAIS"])
    end
    outros_br_aneel_dadosabertos -.-> outros_EMPRESA_CNPJ
    outros_br_aneel_dadosabertos -.-> outros_MUNICIPIO
    outros_br_aneel_dadosabertos -.-> outros_PESSOA_CPF
    outros_br_aneel_sigel --> outros_EMPRESA_CNPJ
    outros_br_aneel_sigel -.-> outros_MUNICIPIO
    outros_br_aneel_sigel -.-> outros_UF
    outros_br_anm -.-> outros_EMPRESA_CNPJ
    outros_br_anm -.-> outros_MUNICIPIO
    outros_br_anm -.-> outros_PESSOA_CPF
    outros_br_anm -.-> outros_UF
    outros_br_anm_barragens -.-> outros_EMPRESA_CNPJ
    outros_br_anm_barragens -.-> outros_MUNICIPIO
    outros_br_anm_barragens -.-> outros_PESSOA_CPF
    outros_br_anm_barragens -.-> outros_UF
    outros_br_antt_dadosabertos --> outros_CEP
    outros_br_antt_dadosabertos -.-> outros_EMPRESA_CNPJ
    outros_br_antt_dadosabertos -.-> outros_MUNICIPIO
    outros_br_antt_dadosabertos -.-> outros_NCM_SH
    outros_br_antt_dadosabertos -.-> outros_PESSOA_CPF
    outros_br_antt_dadosabertos -.-> outros_UF
    outros_br_ccee_dadosabertos -.-> outros_EMPRESA_CNPJ
    outros_br_ccee_dadosabertos -.-> outros_MUNICIPIO
    outros_br_ccee_dadosabertos -.-> outros_UF
    outros_br_epe_webmap -.-> outros_CID10
    outros_br_epe_webmap --> outros_EMPRESA_CNPJ
    outros_br_epe_webmap -.-> outros_MUNICIPIO
    outros_br_epe_webmap --> outros_UF
    outros_br_fnde_fundeb --> outros_MUNICIPIO
    outros_br_fnde_fundeb --> outros_UF
    outros_br_fnde_pnae --> outros_MUNICIPIO
    outros_br_fnde_pnae --> outros_UF
    outros_br_fnde_pnate --> outros_EMPRESA_CNPJ
    outros_br_fnde_pnate --> outros_MUNICIPIO
    outros_br_fnde_pnate --> outros_UF
    outros_br_funai_terras_indigenas -.-> outros_MUNICIPIO
    outros_br_gbif_aves_marinhas -.-> outros_PAIS
    outros_br_icmbio_embargos -.-> outros_EMPRESA_CNPJ
    outros_br_icmbio_embargos -.-> outros_MUNICIPIO
    outros_br_icmbio_embargos -.-> outros_PESSOA_CPF
    outros_br_icmbio_embargos -.-> outros_UF
    outros_br_incra_acervo -.-> outros_MUNICIPIO
    outros_br_incra_acervo --> outros_UF
    outros_br_inss_cat --> outros_CBO
    outros_br_inss_cat --> outros_CNAE
    outros_br_inss_cat --> outros_EMPRESA_CNPJ
    outros_br_inss_cat --> outros_MUNICIPIO
    outros_br_mcid_mcmv --> outros_CEP
    outros_br_mcid_mcmv --> outros_EMPRESA_CNPJ
    outros_br_mcid_mcmv --> outros_MUNICIPIO
    outros_br_mcid_mcmv --> outros_UF
    outros_br_mds_cadunico --> outros_MUNICIPIO
    outros_br_mf_divida_ativa -.-> outros_EMPRESA_CNPJ
    outros_br_mf_divida_ativa -.-> outros_PESSOA_CPF
    outros_br_mf_divida_ativa --> outros_UF
    outros_br_mgi_compras_publicas -.-> outros_CID10
    outros_br_mgi_compras_publicas --> outros_EMPRESA_CNPJ
    outros_br_mgi_compras_publicas --> outros_MUNICIPIO
    outros_br_mgi_compras_publicas -.-> outros_NCM_SH
    outros_br_mgi_compras_publicas --> outros_ORGAO
    outros_br_mgi_compras_publicas --> outros_PESSOA_CPF
    outros_br_mgi_compras_publicas --> outros_UF
    outros_br_mgi_pncp --> outros_EMPRESA_CNPJ
    outros_br_minc_salic --> outros_CEP
    outros_br_minc_salic --> outros_EMPRESA_CNPJ
    outros_br_minc_salic -.-> outros_MUNICIPIO
    outros_br_minc_salic -.-> outros_PESSOA_CPF
    outros_br_minc_salic -.-> outros_UF
    outros_br_mps_beneficios --> outros_MUNICIPIO
    outros_br_mps_beneficios --> outros_UF
    outros_br_mte_listasuja --> outros_CNAE
    outros_br_mte_listasuja --> outros_EMPRESA_CNPJ
    outros_br_mte_listasuja --> outros_MUNICIPIO
    outros_br_mte_listasuja --> outros_PESSOA_CPF
    outros_br_mte_listasuja --> outros_UF
    outros_br_ons_avaliacao_operacao --> outros_UF
    outros_br_presidencia_comunicabr --> outros_MUNICIPIO
    outros_br_presidencia_comunicabr --> outros_UF
    outros_br_prf_acidentes --> outros_MUNICIPIO
    outros_br_prf_acidentes --> outros_UF
    outros_br_prf_infracoes --> outros_MUNICIPIO
    outros_br_prf_infracoes --> outros_UF
    outros_br_rodado_eleicoes --> outros_CEP
    outros_br_rodado_eleicoes --> outros_MUNICIPIO
    outros_br_rodado_eleicoes --> outros_SETOR_CENSITARIO
    outros_br_rodado_eleicoes --> outros_UF
    outros_br_rodado_indicadores_municipais --> outros_MUNICIPIO
    outros_br_rodado_indicadores_municipais --> outros_UF
    outros_br_sedec_desastres --> outros_MUNICIPIO
    outros_br_sedec_desastres --> outros_UF
    outros_br_sema_mt_embargos -.-> outros_EMPRESA_CNPJ
    outros_br_sema_mt_embargos -.-> outros_MUNICIPIO
    outros_br_sema_mt_embargos -.-> outros_PESSOA_CPF
    outros_br_semas_pa_ldi -.-> outros_MUNICIPIO
    outros_br_senatran_estatisticas --> outros_CEP
    outros_br_senatran_estatisticas --> outros_MUNICIPIO
    outros_br_senatran_estatisticas --> outros_UF
    outros_br_senatran_frota --> outros_MUNICIPIO
    outros_br_senatran_frota --> outros_UF
    outros_br_sgb_setorizacao_risco --> outros_MUNICIPIO
    outros_br_sgb_setorizacao_risco --> outros_UF
    outros_br_stn_capag --> outros_MUNICIPIO
    outros_br_susep_dados_abertos --> outros_CEP
    outros_br_susep_dados_abertos --> outros_EMPRESA_CNPJ
    outros_br_ufmg_censo_demografico_1872 --> outros_MUNICIPIO
    outros_politicos -.-> outros_MUNICIPIO
    outros_politicos -.-> outros_PARTIDO
    outros_politicos --> outros_PESSOA_CPF
    outros_politicos -.-> outros_UF
```

## Sem ligação documentada

47 datasets não têm nenhuma chave que chegue a um hub — estão no espelho, mas nada documentado os liga a mais nada:

- `br_ana_bho`
- `br_ana_reservatorios`
- `br_anac_dadosabertos`
- `br_b3_cotacoes`
- `br_bcb_desenrola`
- `br_bcb_ptax`
- `br_bcb_sgs`
- `br_bd_diretorios_data_tempo`
- `br_caixa_sorteios`
- `br_ce_fortaleza_sefin_iptu`
- `br_fgv_igp`
- `br_fipe_veiculos`
- `br_ggb_relatorio_lgbtqi`
- `br_ibge_ipp`
- `br_ibge_tabuas_mortalidade`
- `br_inea_boletim`
- `br_ipea_atlasviolencia`
- `br_me_estoque_divida_publica`
- `br_me_exportadoras_importadoras`
- `br_me_siape`
- `br_me_sic`
- `br_me_siorg`
- `br_mec_prouni`
- `br_ms_sipni_dicionarios`
- `br_ons_dados_abertos`
- `br_ons_estimativa_custos`
- `br_pncp`
- `br_sfb_concessoes`
- `br_stf_corte_aberta`
- `br_stj_dadosabertos`
- `br_tce_to`
- `br_tcu_dadosabertos`
- `eu_sanctions`
- `global_ibge_tabua_mares`
- `global_icij_offshoreleaks`
- `global_ofac_sanctions`
- `global_opensanctions`
- `mundo_transfermarkt_competicoes`
- `mundo_transfermarkt_competicoes_internacionais`
- `un_sanctions`
- `us_harvard_ned`
- `world_ampas_oscar`
- `world_iea_pirls`
- `world_iea_timss`
- `world_imdb_movies`
- `world_noaa_etopo`
- `world_sofascore_competicoes_futebol`
