# Research 001 — Diagnóstico da disponibilidade de dados

| Campo | Valor |
|---|---|
| Documento | `data_inventory.md` |
| Versão | 1.0 |
| Data | 2026-12-20 |
| Escopo | Camadas A (secular), B (curva / títulos sintéticos) e C (futuros CME) |

**Método do diagnóstico.** Em 2026-12-20 testei o acesso a cada fonte pública a partir do ambiente de execução (container em nuvem). Para as fontes acessíveis, baixei o arquivo e medi **apenas a cobertura** (primeira data, última data, número de observações e colunas). **Não calculei retornos nem qualquer estatística de desempenho.** Os arquivos de inspeção ficaram fora do repositório. Nenhum dado foi comprado e nenhum serviço foi contratado.

Legenda de confiabilidade: **A** = oficial/primária e metodologia publicada; **B** = acadêmica reconhecida, com limitações conhecidas; **C** = aproximação ou reconstrução; **?** = não avaliada.

---

## 1. Resumo executivo do diagnóstico

| Camada | Situação | Gargalo |
|---|---|---|
| A — Secular (1900/1926→) | **Parcial.** Gratuitas e acessíveis: RF 1M desde 1926 (Ken French/Ibbotson), Damodaran anual desde 1928 e JST desde 1870. Retornos por maturidade desde 1926 (CFI/CRSP) e desde 1900 (DMS) **exigem licença**. | Sem CRSP, DMS ou CFI, a Camada A fica restrita a um “10Y aproximado” e a bonds “longos” mal definidos. |
| B — Curva (1961→) | **Boa e gratuita.** A curva GSW diária desde 1961 permite reconstruir títulos sintéticos de qualquer cupom e maturidade dentro da faixa coberta. H.15 CMT desde 1962. ACM e KW disponíveis. Leilões do Tesouro desde 1979. | Antes de 1971 a curva só chega a 7 anos; 20Y só desde 1981 e 30Y só desde 1985. Preços de títulos individuais exigem CRSP. |
| C — Futuros (1977→) | **Indisponível neste ambiente.** O site da CME bloqueia acesso automatizado (HTTP 403), e não há fonte gratuita confiável de settlements por contrato. | Precisa de **Bloomberg** (se você tiver terminal), **Databento** (pago por uso, desde jun/2010) ou **CME DataMine** (pago). Especificação de exportação na §5. |

---

## 2. Camada A — História secular

| # | Fonte | Link | Cobertura | Freq. | Metodologia | Acesso / custo | Status nesta sessão | Limitações | Conf. |
|---|---|---|---|---|---|---|---|---|---|
| A1 | **Ken French Data Library — RF** | https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html | 1926-07 → 2026-10 (arquivo criado com a base CRSP de 2026-10) | Mensal | T-bill de 1 mês (Ibbotson Associates) até 2024-05; ICE BofA US 1-Month T-Bill Index a partir de 2024-06 | Gratuito | **Baixado; cobertura medida** | Quebra de fonte em 2024-06; é 1M, não 3M | A |
| A2 | **Damodaran — Historical Returns** | https://pages.stern.nyu.edu/~adamodar/pc/datasets/histretSP.xls | 1928 → 2025 | Anual | T-bill 3M (média anual de taxas) e T-bond 10Y (retorno aproximado a partir do yield) | Gratuito | **Baixado** (não processado) | O retorno do bond é aproximação de fórmula; anual; não é investível | C |
| A3 | **JST Macrohistory Database** (Jordà et al., QJE 2019) | https://www.macrohistory.net/database/ | 1870 → ~2020 (conferir release) | Anual | Bills e bonds governamentais por país | Gratuito; **conferir licença** | Site acessível; não baixado | Bond “representativo” sem maturidade constante; anual | B |
| A4 | **Shiller — long rate (GS10) e CPI** | https://shillerdata.com/ | 1871 → presente | Mensal | Yield longo (não retorno) | Gratuito | Site acessível (o link antigo de Yale falhou) | Só yields; reconstruir retorno exige hipóteses fortes | C |
| A5 | **CFI / Ibbotson Bond Indices** (*Exponential Wealth*, cap. 7–8) | https://doi.org/10.56227/26.1.26 | 1926 → 2025 | Mensal | Curvas forward estimadas sobre todos os preços CRSP; par bonds 1M–20Y + Long; trata tributação, callables e flower bonds | **Desconhecido** (livro gratuito; séries não localizadas) | Livro lido (cap. 7–8) | Licença incerta; a série “Long” tem maturidade variável (14,5–40 anos) | A (método), ? (acesso) |
| A6 | **SBBI Yearbook** (Kroll) | https://learn.kroll.com/sbbi-yearbook | 1926 → presente | Mensal/anual | Long-term govt (~20Y), intermediate (~5Y), T-bills | **Pago** (Kroll). O CFA Institute deixou de publicar a Summary Edition (última: 2021) | Não adquirido | Redistribuição proibida sem licença | A |
| A7 | **DMS / UBS Global Investment Returns Yearbook** | https://www.ubs.com/global/en/investment-bank/insights-and-data/articles/global-investment-returns-yearbook-2026.html | 1900 → 2025 | Anual | Bills e bonds longos por país (EUA incluso) | **Pago** (módulo de dados DMS via UBS/LBS/Morningstar) | Não adquirido | Anual; “long bond” com maturidade-alvo de ~20 anos (conferir) | A |
| A8 | **CRSP US Treasury Database** (via WRDS) | https://www.crsp.org/research/crsp-us-treasury-database/ | Mensal desde 1925-12; diário desde 1961 | M/D | Preços de todos os títulos; Fixed-Term Indexes (1, 2, 5, 7, 10, 20, 30Y); Fama–Bliss discount bonds (desde 1952) | **Pago** (assinatura WRDS) | Não disponível | Licença proíbe redistribuição; a data inicial dos Fixed-Term Indexes **não foi confirmada** | A |
| A9 | **Global Financial Data** | https://www.globalfinancialdata.com/ | Séculos | M/A | Reconstruções históricas | **Pago** | Não adquirido | Metodologia por série varia | B |

**Conclusão para a Camada A.** Com dados gratuitos, o estudo secular rigoroso por maturidade **não é viável** antes de 1961. O que dá para fazer: (i) RF 1M desde 1926; (ii) “10Y aproximado” (Damodaran) desde 1928; (iii) bonds e bills JST desde 1870; (iv) as estatísticas publicadas de CFI usadas como benchmark de validação (citadas, sem redistribuir dados). **Para responder bem às perguntas (b) e (c) em regimes pré-1961, recomendo obter CRSP (via WRDS) ou licenciar as séries CFI/Ibbotson.**

---

## 3. Camada B — Curva de juros e títulos sintéticos

| # | Fonte | Link | Cobertura medida | Freq. | Metodologia | Acesso | Status | Limitações | Conf. |
|---|---|---|---|---|---|---|---|---|---|
| B1 | **GSW (Fed) — feds200628** | https://www.federalreserve.gov/data/yield-curve-tables/feds200628.csv | **1961-06-14 → 2026-12-11.** SVENY01–07 desde 1961-06-14; SVENY10 desde 1971-08-16; SVENY20 desde 1981-07-02; SVENY25/30 desde 1985-11-25. Inclui parâmetros Svensson (BETA0–3, TAU1–2) | Diária | Nelson–Siegel–Svensson ajustado a notes e bonds off-the-run; exclui bills e on-the-runs | Gratuito, domínio público (Fed) | **Baixado; cobertura medida** | Não é release oficial (pode ser revisado); não usar abaixo de ~1 ano; a forma funcional suaviza a curva e erra o rolldown local | A/B |
| B2 | **Fed H.15 — CMT** (Data Download Program) | https://www.federalreserve.gov/datadownload/ (release H15) | **1M: 2001-07-31→; 3M/6M: 1981-09-01→; 1Y/3Y/5Y/10Y: 1962-01-02→; 2Y: 1976-06-01→; 7Y: 1969-07-01→; 20Y: 1962→ (com lacuna 1987–1993); 30Y: 1977-02-15→ (com lacuna 2002–2006).** Última obs.: 2026-12-17 | Diária | Par yields interpolados (Tesouro) | Gratuito | **Baixado; cobertura medida** | Yields discretos não dão o rolldown exato (Coleman & Ibbotson, cap. 8) | A |
| B3 | **Fed H.15 — T-bill 3M secundário (taxa de desconto) e EFFR** | DDP H.15 | T-bill 3M: tipicamente desde 1934 (mensal) e 1954 (diário); EFFR desde 1954-07 | D/M | Taxa de desconto (secundário) | Gratuito | **Mnemônicos ainda não identificados no DDP; a fazer na fase de execução** | Base de desconto, não BEY: exige conversão | A |
| B4 | **FRED** (St. Louis Fed) | https://fred.stlouisfed.org | — | — | Redistribui H.15 e outras séries | Gratuito | **Bloqueado neste ambiente** (HTTP 403 do Akamai para o CSV; a API exige chave) | Usar o DDP do Fed como fonte primária equivalente | A |
| B5 | **Tesouro — Daily Par Yield Curve** | https://home.treasury.gov/resource-center/data-chart-center/interest-rates/ | 1990 → presente | Diária | Curva par oficial (monotone convex desde 2021) | Gratuito | Acessível | Curta | A |
| B6 | **ACM Term Premium** (NY Fed) | https://www.newyorkfed.org/research/data_indicators/term-premia-tabs | **Diária 1961-06-14 → 2026-12-17; mensal 1961-06 → 2026-11** | D/M | Modelo afim, regressões lineares | Gratuito | **Baixado; cobertura medida** | Estimativa de modelo, não observável | B |
| B7 | **Kim–Wright** (Fed) — feds200533 | https://www.federalreserve.gov/data/yield-curve-tables/feds200533.csv | **1990-01-02 → 2026-12-11** | Diária | Modelo afim de 3 fatores com surveys | Gratuito | **Baixado; cobertura medida** | Modelo; começa só em 1990 | B |
| B8 | **Swinkels (2019)** — retorno do 10Y desde 1962 | https://doi.org/10.3390/data4030091 | 1962 → ~2018/2022 | Mensal | Reconstrução a partir do CMT 10Y | Gratuito, CC-BY | Repositório EUR não respondeu (timeout) | Só 10Y | B |
| B9 | **Leilões do Tesouro** (FiscalData `auctions_query`; TreasuryDirect) | https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/auctions_query | **Desde 1979-11** (1º registro: 10Y, CUSIP 912827KC5, emitido em 1979-11-15) | Por evento | CUSIP, cupom, emissão, vencimento, prazo original, callable | Gratuito (API) | **Acessível; registro inspecionado** | Antes de 1979, só CRSP | A |
| B10 | **CRSP Treasury** (WRDS) | ver A8 | 1925 → presente | M/D | Preços de cada título | **Pago** | Não disponível | — | A |
| B11 | **SOFR / BGCR / TGCR** (NY Fed) | https://markets.newyorkfed.org/api/rates/secured/sofr/last/1.json | SOFR desde 2018-04 | Diária | Repo overnight colateralizado por Treasuries | Gratuito (API) | **API acessível** | Curta | A |
| B12 | **SPF — Philadelphia Fed** | https://www.philadelphiafed.org/surveys-and-data/real-time-data-research/spf-historical-data | Desde 1968T4 (variáveis variam; CPI desde 1981T3) | Trimestral | Mediana de previsões | Gratuito | **Acessível** (planilha `medianLevel.xlsx` responde) | Trimestral; não é consenso pré-divulgação mensal | A |
| B13 | **CFTC Traders in Financial Futures (TFF)** | https://www.cftc.gov/MarketReports/CommitmentsofTraders | ~2006/2010 → presente | Semanal | Posição por tipo de trader (asset managers, leveraged funds) | Gratuito | Não testado | Só para H7 (mecanismo) | A |

**Conclusão para a Camada B.** É a camada com melhor relação qualidade/custo e será a **base primária para as perguntas (a)–(f)** a partir de 1961, com títulos sintéticos reprecificados pelos parâmetros Svensson da GSW. **Riscos conhecidos:** (i) o ajuste paramétrico suaviza a curva. Para checar, o rolldown e o retorno do 10Y serão comparados com Swinkels (2019) e, se houver licença, com CRSP. (ii) Maturidades de 10, 20 e 30 anos têm históricos que começam em 1971, 1981 e 1985. (iii) A curva começa em ~1 ano; o caixa vem do H.15 e de Ken French.

---

## 4. Camada C — Futuros efetivamente negociados

### 4.1 Contratos do universo

**Todas as especificações abaixo estão marcadas “a confirmar no Rulebook CBOT”.** O site da CME está bloqueado para este ambiente, então os dados vêm de conhecimento de mercado e de fontes secundárias verificadas parcialmente. Serão conferidos contra o Rulebook (caps. 18–26 CBOT) antes da execução.

| Contrato | Código CME (Globex) | Código Bloomberg | Início (a confirmar) | Face | Cesta entregável (prazo remanescente; a confirmar) | Tick (a confirmar) |
|---|---|---|---|---|---|---|
| 2-Year T-Note | ZT | TU | 1990 | US$ 200 mil | prazo original ≤ 5a3m; remanescente 1a9m–2a | 1/8 de 1/32 |
| 3-Year T-Note | Z3N | (confirmar; ex. “3Y”) | 23/03/2009 [V-WEB]; relançado “enhanced” em jul/2020 [V-WEB] | US$ 200 mil | remanescente 2a9m–3a; inclui notes de 7a desde 2020 [V-WEB] | 1/8 de 1/32 |
| 5-Year T-Note | ZF | FV | 1988 | US$ 100 mil | prazo original ≤ 5a3m; remanescente ≥ 4a2m | 1/4 de 1/32 |
| 10-Year T-Note | ZN | TY | 1982 | US$ 100 mil | remanescente 6a6m–10a (cesta efetiva ~6,5–8a; houve proposta CME de mudança em 2022, ver doc. `10-year-ty-delivery-basket-proposal.pdf`) | 1/2 de 1/32 |
| Ultra 10-Year | TN | UXY | 2016 [V-WEB, só o ano] | US$ 100 mil | 10Y originais com remanescente 9a5m–10a [V-WEB parcial] | 1/2 de 1/32 |
| T-Bond (“Classic”) | ZB | US | 1977 | US$ 100 mil | remanescente 15a–<25a (desde a criação do Ultra) | 1/32 |
| Ultra T-Bond | UB | WN | 2010 [V-WEB, só o ano] | US$ 100 mil | remanescente ≥ 25a | 1/32 |

Mudanças históricas relevantes e confirmadas: **cupom nocional de 8% → 6% a partir dos contratos de março/2000** [V-WEB]. Outras alterações de cesta, tick e calendário serão levantadas no Rulebook e registradas em `configs/contract_specs.yaml` com data de vigência.

### 4.2 Fontes candidatas

| # | Fonte | Cobertura | O que oferece | Custo / acesso | Status | Avaliação |
|---|---|---|---|---|---|---|
| C1 | **Bloomberg Terminal** (BDH/BDP/BDS) | Contratos expirados desde o início de cada contrato (a confirmar contrato a contrato) | Settlement, volume, OI, datas, cesta entregável, CF, CTD e basis (cobertura histórica limitada para CTD) | Depende do seu terminal; **sem custo adicional se você já tiver um** | Sem acesso neste ambiente | **Melhor opção custo/benefício se você tiver terminal.** Especificação de exportação na §5 |
| C2 | **Databento — GLBX.MDP3** | **Desde jun/2010** [V-WEB]; settlement sob regras diferentes antes de 2015-11-20; protocolo FIX/FAST antes de mai/2017 [V-WEB] | Esquemas `definition`, `statistics` (settlement, cleared volume, OI), `ohlcv-1d`, `mbp-1`/`bbo` (bid-ask), spreads calendário como instrumentos | **Pago por uso** (cobrança por volume de dados); não contratado | Não acessado | Excelente para 2010+ e microestrutura da rolagem; **não cobra 1982–2010** |
| C3 | **CME DataMine** | EOD histórico (início por contrato a confirmar com a CME) | Settlements, volume, OI, spreads | **Pago** | Site bloqueado aqui | Fonte oficial; útil para 1980–2010 |
| C4 | **LSEG/Refinitiv** (Datastream/Workspace) | Contratos individuais e contínuos | Settlement, volume, OI | Pago | Não disponível | Alternativa ao Bloomberg |
| C5 | **CME Continuous Price Series** (Front/Active) | Desde o lançamento em 2025 (histórico recalculado a confirmar) | Série contínua oficial | Via MDP/DataMine | Não acessado | **Só para validação**, não como série de retorno |
| C6 | **CME — tabelas de CF, calendários, margens históricas, Pace of the Roll** | Variável | Fatores de conversão, datas, margens (advisories de clearing) | Gratuito (web) | **Bloqueado neste ambiente (403)** | Você pode baixar manualmente; posso fornecer a lista |
| C7 | Nasdaq Data Link (ex-Quandl CHRIS) | Contínuos, metodologia simples | Contínuos | Gratuito/pago (base CHRIS descontinuada) | Não testado | **Não usar como fonte primária** (metodologia de rolagem do provedor) |

**Reconstruções independentes possíveis sem dados pagos (validação, nunca “histórico negociado”):**
1. **Cesta entregável e fatores de conversão:** podem ser reconstruídos com os dados de leilão (B9), as regras do Rulebook e a fórmula pública de CF da CME. Isso serve de **segunda implementação independente**, a validar contra as tabelas oficiais de CF.
2. **CTD e DV01 aproximados:** precificar cada título entregável pela curva GSW (preço de modelo) e escolher o de menor custo de entrega (maior implied repo, ou menor net basis aproximado). **Limitação:** erro de alguns bps no preço de modelo pode inverter o CTD perto de pontos de troca. Essas séries serão rotuladas **“CTD-modelo”** e nunca apresentadas como CTD observado.

### 4.3 O que falta para a Camada C (e por que importa)

| Item | Necessário para | Fonte mínima |
|---|---|---|
| Settlement diário de cada contrato (front e próximo) | P&L, rolagens | Bloomberg ou Databento (2010+) ou DataMine |
| Volume e OI por contrato | Regras de rolagem por liquidez (B1/B2), capacidade | Idem |
| Bid-ask e preço do calendar spread | Custos e regra D (spread vs. pernas) | Databento (2010+); Bloomberg tem bid/ask EOD limitado |
| Preço dos títulos da cesta (CTD) | DV01, basis, implied repo, H8 | Bloomberg (BVAL/BGN) ou CRSP diário |
| Repo GC histórico | Implied repo vs. repo; H8 | SOFR/BGCR/TGCR (2018+); antes disso, DTCC GCF Repo Index (desde 2005, a confirmar) ou Bloomberg |
| Margens históricas | Stress de margem | Advisories CME (arquivo histórico) ou Bloomberg; senão, cenários |

---

## 5. Especificação de exportação — Bloomberg (se disponível)

> **Atenção:** os mnemônicos abaixo devem ser conferidos no terminal (`FLDS <GO>`) antes da exportação. Alguns nomes de campo variam, e não tenho como validá-los deste ambiente. **Não exporte dados cuja licença você não possa armazenar.** Os arquivos ficam em `data/raw/bloomberg/` (fora do Git, ver `.gitignore`).

**5.1 Lista de contratos.** Para cada raiz `TU, 3Y(?), FV, TY, UXY, US, WN`, puxe a cadeia completa com expirados: `BDS("TYA Comdty","FUT_CHAIN","INCLUDE_EXPIRED_CONTRACTS=Y")`. O mesmo vale para as outras raízes. Período: do primeiro contrato listado até o vencimento corrente mais distante.

**5.2 Estáticos por contrato (BDP),** um arquivo `contracts_static_<root>.csv`:
`FUT_FIRST_TRADE_DT, LAST_TRADEABLE_DT, FUT_NOTICE_FIRST, FUT_DLV_DT_FIRST, FUT_DLV_DT_LAST, FUT_CONT_SIZE, FUT_TICK_SIZE, FUT_TICK_VAL, FUT_VAL_PT, CRNCY, NAME`
Cesta entregável com fatores de conversão (BDS): `FUT_DELIVERABLE_BONDS` (ou equivalente em `DLV`). Por título: `ID_CUSIP, CPN, MATURITY, FUT_CNVS_FACTOR`.

**5.3 Séries diárias por contrato (BDH, dias úteis, sem preenchimento),** um arquivo `contract_daily_<ticker>.csv` cobrindo a vida inteira do contrato:
`PX_SETTLE` (se indisponível, `PX_LAST` com a fonte documentada), `PX_OPEN, PX_HIGH, PX_LOW, PX_VOLUME, OPEN_INT, PX_BID, PX_ASK`.
Se disponíveis historicamente: `FUT_CTD_CUSIP` (ou o campo de CTD equivalente), `FUT_IMPLIED_REPO_RT, FUT_CTD_GROSS_BASIS, FUT_CTD_NET_BASIS, FUT_EQV_DUR_NOTL, FUT_EQV_CNVX_NOTL`.
**Indique para cada campo se o histórico existe ou se o valor é apenas o atual.** Campos “só atuais” **não** devem ser usados historicamente (look-ahead).

**5.4 Títulos da cesta (BDH diário), por CUSIP de qualquer cesta 1990→:**
`PX_BID, PX_ASK, PX_LAST` (fonte BGN, BVAL ou CBBT, documentada), `YLD_YTM_MID, DUR_ADJ_MID, CONVEXITY_MID, INT_ACC`. Estáticos: `CPN, MATURITY, ISSUE_DT, AMT_OUTSTANDING`.

**5.5 Calendar spreads (se existirem no terminal):** preços EOD dos spreads front–next por raiz e trimestre, nas 15 sessões antes do First Position Day.

**5.6 Financiamento:** séries diárias de repo GC overnight Treasury disponíveis no terminal desde 1990 (informe tickers e fonte), além de SOFR, BGCR e TGCR.

**5.7 Prioridade, se o tempo de exportação for limitado:**
(1) TY, FV, TU e US: 5.1–5.3 desde 1990;
(2) WN desde 2010 e UXY desde 2016;
(3) 5.4 apenas para os CTDs;
(4) 3Y;
(5) calendar spreads.

## 6. Alternativa Databento (se preferir comprar)

**Somente com sua autorização e orçamento:**
- Dataset: `GLBX.MDP3`.
- *Parents*: `ZT.FUT, Z3N.FUT, ZF.FUT, ZN.FUT, TN.FUT, ZB.FUT, UB.FUT`, incluindo os instrumentos de spread calendário.
- Esquemas: `definition`, `statistics`, `ohlcv-1d`; `bbo-1m`, ou `mbp-1` agregado, só nas janelas de rolagem.
- Período: 2010-06-06 → presente.

Peço uma estimativa de custo com o endpoint de custo da API *antes* de qualquer compra.

## 7. Política de armazenamento e licenças

- O Git recebe **apenas** código, configs, documentação, manifestos (hashes SHA-256) e resultados agregados.
- Dados brutos ficam em `data/raw/` (ignorado pelo Git). Fontes públicas são baixadas por script, com hash e data de download registrados em `data/manifest.csv`.
- Dados licenciados (Bloomberg, CRSP, DMS, Databento, Kroll) **nunca** são publicados no GitHub. Tabelas derivadas só são publicadas se a licença permitir, e mesmo assim de forma agregada.
- O livro *Exponential Wealth* é © CFA Institute Research Foundation. Seus números são **citados**, nunca redistribuídos como dataset.


## Adendo (fase de diversificação, 2026-12-20)

| Fonte | Uso | Cobertura | Acesso | Licença |
|---|---|---|---|---|
| BLS CPI-U NSA (CUUR0000SA0), API pública v1 sem chave | Regimes de inflação (§12.2) | 1947-01→2026-11; out/2025 não publicado (shutdown) | `td/download_extra.py`, manifesto | Domínio público |
| NBER Business Cycle Dating Committee | Meses de recessão | Picos/vales 1960→2020 | nber.org e FRED bloqueados (403); datas codificadas em `td/diversification.py` e conferidas na Wikipedia. **Verificar na fonte primária** | Uso livre com citação |

### Orçamento Databento (2026-12-20, só cotação; nada comprado)

`metadata.get_cost`: dataset GLBX.MDP3; símbolos-pai ZT, ZF, ZN, TN, ZB e UB (`.FUT`); período 2010-06-06→2026-12-01. Valores em `data/databento_quote_2026-12-20.csv`. O núcleo (definition + statistics + ohlcv-1d) custa ≈ US$ 1,85. Bid-ask por minuto (bbo-1m) custa ≈ US$ 91 para o período inteiro. Os preços são da API na data da consulta.

### Dados Databento adquiridos (2026-12-20, com autorização do gestor; crédito gratuito da conta)

| Arquivo (data/raw/databento/, fora do Git) | Schema | Custo |
|---|---|---|
| glbx_tsy_definition_2010-2026.csv.zst | definition | US$ 0,54 |
| glbx_tsy_statistics_2010-2026.csv.zst | statistics (settlement, OI, volume compensado) | US$ 0,49 |
| glbx_tsy_ohlcv-1d_2010-2026.csv.zst | ohlcv-1d | US$ 0,83 |
| bbo1m_roll_windows/*.csv.zst (368) | bbo-1m, FPD−15…FPD−2, vincendo + seguinte + spread | US$ 22,83 |

**Licença:** uso interno; **proibido redistribuir**. Só agregados vão para `outputs/`. SHA-256 em `data/manifest.csv`.
