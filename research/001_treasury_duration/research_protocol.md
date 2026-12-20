# Research 001 — US Treasury Duration Risk Premium
# PROTOCOLO DE PESQUISA PRÉ-REGISTRADO

| Campo | Valor |
|---|---|
| Projeto | Fundo Novo |
| Estudo | Research 001 — Prêmio de risco de duration em Treasuries nominais dos EUA |
| Documento | `research_protocol.md` |
| **Versão** | **1.0 (aprovada)** |
| **Data** | **2026-12-20** |
| **Status** | **APROVADO pelo gestor em 2026-12-20, com as emendas E1–E5 (`protocol_amendments.md`), todas feitas antes de qualquer resultado. A partir daqui, o protocolo está congelado.** |
| Parâmetros congelados | `configs/protocol_v1.yaml` (espelha este documento; em caso de conflito, prevalece este documento) |
| Documentos associados | `literature_review.md`, `data_inventory.md`, `protocol_amendments.md` |
| Registro | Commit Git do branch de pesquisa. O hash do commit que contiver a versão aprovada (1.0) será anotado em `protocol_amendments.md` |

> **Regra de governança.** Após a aprovação, este documento vira a versão 1.0 e fica congelado. Qualquer alteração posterior é registrada em `protocol_amendments.md` com data, motivo, se foi feita antes ou depois de observar resultados e a classificação **EXPLORATÓRIA**. Nenhuma alteração é silenciosa.

---

## 0. Sumário em 1 página

- **Pergunta:** quais exposições estruturais a Treasuries nominais são fontes economicamente fundamentadas, robustas e implementáveis de prêmio de risco para um fundo All Weather sem timing?
- **Hipóteses:** H1–H7, com reformulações justificadas, mais **H8 (nova):** futuros vs. cash.
- **Testes primários (confirmatórios):** P1–P9, poucos e definidos antes de qualquer resultado. Controle de multiplicidade por Holm.
- **Dados:** Camada B (curva GSW 1961→, gratuita) é a base primária para prêmio por maturidade. Camada C (futuros) depende de dados que você precisa fornecer ou autorizar (Bloomberg, Databento ou DataMine). Camada A é parcial sem CRSP/DMS/CFI.
- **Comparação primária entre vencimentos:** mesmo DV01 e mesma volatilidade ex ante, com rebalanceamento mensal.
- **Regra de rolagem primária (proposta):** rolagem trimestral via calendar spread, **5 dias úteis antes do *First Position Day***, com ajuste de quantidade para preservar o DV01. As demais regras são comparadas por critérios operacionais, nunca por retorno.
- **Divisão cronológica:** desenvolvimento / validação / teste reservado, fixada aqui antes de qualquer resultado (§11).
- **Decisão:** a classificação da evidência (forte, moderada, fraca, inconclusiva) segue as regras da §14. Se a evidência não diferenciar vencimentos, o resultado é declarado inconclusivo e o desempate é feito por implementabilidade e simplicidade, **não** por Sharpe.

---

## 1. Escopo e definições

### 1.1 Escopo

**Incluído:**
- Treasuries nominais dos EUA (bills, notes e bonds), via títulos sintéticos e índices;
- futuros CME/CBOT de notes e bonds;
- caixa em USD (T-bills, EFFR, SOFR).

**Excluído da análise principal:**
- crédito, TIPS (inclusive como fonte de taxa real), câmbio, swaps e opções;
- estratégias de timing e overlays (estes só aparecem em seção exploratória separada).

**Exposição cambial:** o estudo é feito em USD. A ausência de exposição estrutural ao USD é um problema de implementação no fundo (hedge cambial da margem e do NAV) e fica fora deste estudo. Futuros são *unfunded*, então o risco cambial se limita à margem e ao P&L acumulado. Isso fica registrado para um estudo posterior.

### 1.2 Definições de retorno (usadas sem ambiguidade em todo o estudo)

| Sigla | Definição |
|---|---|
| R_tot | Retorno nominal total do título ou estratégia no período (preço sujo + cupons) |
| R_real | (1+R_tot)/(1+π) − 1, com π = inflação CPI-U do período (BLS; índice NSA) |
| R_cash | Retorno realizado do benchmark de caixa no mesmo período (§4) |
| XR | Retorno excedente simples: R_tot − R_cash (base das médias aritméticas e do Sharpe) |
| E[XR] | Média aritmética de XR (mensal, anualizada ×12) |
| CAGR | Retorno composto anualizado de cada estratégia |
| ΔCAGR | CAGR(estratégia) − CAGR(caixa) |
| GRR | Retorno geométrico relativo: [(1+CAGR_estr)/(1+CAGR_cash)] − 1 |
| P&L_fut | P&L de futuros por mark-to-market (variation margin) sobre o NAV, **sem** remuneração do colateral. É um retorno excedente por construção, porque o financiamento está embutido no preço futuro |
| R_fut,tot | P&L_fut + retorno do colateral (o NAV inteiro aplicado no benchmark de caixa). **O retorno do colateral é somado uma única vez** |
| TP | Term premium esperado (não observável). **Só** via modelos (ACM, KW) ou medidas ex ante (carry + rolldown). Nunca é igualado ao XR realizado |

**Regra anti-dupla contagem:**
- Para futuros: XR_fut = P&L_fut e R_fut,tot = XR_fut + R_cash.
- Para cash bonds com alavancagem: R = R_tot × L − (L − 1) × custo de financiamento, este explicitado (§9.2).
- Carry, rolldown e basis são componentes de **atribuição** (§13). Nunca são somados ao retorno.

---

## 2. Conhecimento prévio declarado (risco de contaminação)

Antes de calcular qualquer resultado novo, declaro o que já é conhecido e pode ter influenciado as hipóteses:

1. **Estatísticas publicadas de CFI 1926–2025** (*Exponential Wealth*, cap. 7, lido em 2026-12-20). O retorno composto total para de crescer com a maturidade entre 10Y e Long, enquanto a volatilidade sobe. O “return in excess of yield” é negativo em 1925–1980 e positivo em 1981–2025.
2. **Frazzini & Pedersen (2014):** evidência de Sharpe decrescente na maturidade em Treasuries (em linhas gerais).
3. **Trajetória macro conhecida:** alta dos yields até 1981, queda secular até 2020, choque de 2022.
4. **Diagnóstico de dados (§ `data_inventory.md`):** inspecionei apenas datas de cobertura, sem estatísticas de retorno.

**Consequência:** as hipóteses H2 e H3 **não** são cegas. A validação histórica é **pseudo-fora-da-amostra**. Por isso o protocolo dá peso a: (i) mecanismo econômico, (ii) consistência entre subperíodos e bases, (iii) magnitude econômica, mais do que à significância isolada.

---

## 3. Hipóteses

Formato de cada hipótese: (a) enunciado operacional; (b) fundamentação; (c) argumentos favoráveis; (d) contrários; (e) evidência acadêmica; (f) resultado esperado; (g) o que invalida; (h) variáveis de confusão; (i) pressupostos e simplificações.

### H1 — Prêmio estrutural de duration

**(a) Enunciado.** O retorno excedente *esperado* de Treasuries de maturidade ≥ 2 anos sobre o caixa (T-bill 3M) é positivo no longo prazo. O retorno excedente *realizado* pode ficar negativo por décadas.

**Reformulação justificada.** “Prêmio esperado” não é observável. A hipótese é dividida em:
- **H1a (realizado):** E[XR] > 0 no período completo para maturidades intermediárias (2–10Y), com evidência que não dependa de um único subperíodo.
- **H1b (ex ante):** as medidas observáveis ex ante (carry + rolldown sob curva constante; term spread) e as estimativas de modelo (ACM 1961→, KW 1990→) são, em média, positivas.

H1b é mais próxima do conceito de “prêmio esperado”, mas depende de modelo (no caso de ACM e KW) ou de hipótese de passeio aleatório (no caso de carry + rolldown).

**(b) Fundamentação.** Preferência por liquidez; risco de inflação nos bonds nominais; prêmio de equilíbrio quando bonds covariam positivamente com o consumo (Wachter 2006; Piazzesi & Schneider 2007; Rudebusch & Swanson 2012).

**(c) Favoráveis.** Curva em média positivamente inclinada (CFI, Exhibit 7.8: curvas médias por década positivamente inclinadas, exceto 1926–1929 e a ponta curta em 2020–2025); rejeição da EH estrita (Fama & Bliss 1987; Campbell & Shiller 1991; Cochrane & Piazzesi 2005).

**(d) Contrários.** Quando bonds são hedge (correlação ação–bond negativa, ~2000–2020), o prêmio teórico pode ser ≈ 0 ou negativo (Campbell, Sunderam & Viceira 2017). O ACM ficou negativo por longos trechos pós-2010. O prêmio realizado pré-1981 foi negativo (CFI). A demanda de LDI comprime o extremo longo.

**(e) Evidência.** Seções 1.1, 1.4, 1.5 e 2 da revisão.

**(f) Esperado.**
- H1a: E[XR] > 0 de 2Y a 10Y no período 1961→ completo, mas com sinal negativo em subperíodos pré-1982.
- H1b: carry + rolldown médio > 0; ACM médio > 0 no período completo, com trechos negativos.

**(g) Invalida.**
- H1a é refutada se E[XR] ≤ 0 para **todas** as maturidades 2–10Y no período completo e na média dos blocos não sobrepostos.
- H1b é refutada se carry + rolldown médio ≤ 0 **e** ACM médio ≤ 0.
- Se H1a vier positiva mas H1b vier ≈ 0, a leitura é “prêmio realizado explicado por surpresas” e remete a H5.

**(h) Confusão.** Tendência secular dos yields (1981–2020); repressão financeira (1942–1951, pré-GSW); mudanças de regime monetário; viés de sobrevivência do mercado dos EUA (Dimson et al.).

**(i) Pressupostos.** O caixa (3M) é livre de risco no horizonte de 1 mês; a curva GSW representa preços negociáveis; impostos são ignorados.

### H2 — Prêmio não proporcional à duration

**(a) Enunciado.** O prêmio médio por unidade de **duration modificada (DV01 por US$ de valor de mercado)** é decrescente na maturidade: E[XR]/D cai de 2Y para 10Y e de 10Y para 30Y.

**Separado explicitamente de H3.** Como a volatilidade dos yields longos é menor que a dos curtos, H2 (por DV01) e H3 (por volatilidade) podem dar respostas diferentes.

**(b) Fundamentação.** Leverage aversion (Black 1972; Frazzini & Pedersen 2014); habitat preferido de LDI no extremo longo (Greenwood & Vayanos 2014; Domanski, Shin & Sushko 2017; Greenwood & Vissing-Jorgensen 2018); convexidade precificada no extremo longo.

**(c) Favoráveis.** Mecanismos acima; os números publicados de CFI são compatíveis (mas ver §2).

**(d) Contrários.** Em modelos afins com um fator de nível dominante, o prêmio é ≈ proporcional à duration. O mecanismo de leverage aversion perde força para investidores com alavancagem barata (que arbitrariam a diferença). A oferta do Tesouro concentrada em vencimentos longos (Greenwood & Vayanos) pode *elevar* o prêmio longo.

**(e) Evidência.** Revisão, §§1.2, 1.3 e 3.

**(f) Esperado.** E[XR]/D cai com a maturidade. A diferença 2Y vs. 30Y é economicamente relevante, mas talvez estatisticamente frágil.

**(g) Invalida.** E[XR]/D constante (IC de 90% da inclinação contém 0 e o ponto estimado é ≥ 0) ou crescente na maturidade, com o mesmo sinal em ≥ 2 de 3 blocos cronológicos.

**(h) Confusão.** A duration varia com o nível dos yields (é maior quando os yields são baixos). Por isso a normalização é por **DV01 ex ante**, mês a mês, e não pela duration média. Também confundem a convexidade e a amostra mais curta do 30Y (1985→, quase só bull market).

**(i) Pressupostos.** A duration modificada é uma métrica de risco suficiente para choques pequenos; os efeitos de 2ª ordem vão para a atribuição.

### H3 — Segmento intermediário com Sharpe superior ao extremo longo

**(a) Enunciado.** O Sharpe do XR de maturidades intermediárias (5Y, primário; 2–7Y, robustez) é maior que o do extremo longo (20Y e 30Y).

**(b)–(e) Fundamentação e evidência.** As mesmas de H2 (leverage aversion, habitat preferido, segmentação, demanda de pensão e seguro). Somam-se o argumento de liquidez e custo (o ZF e o ZN estão entre os contratos mais líquidos) e o contra-argumento de que a menor volatilidade dos yields longos pode compensar a menor razão prêmio/DV01.

**(f) Esperado.** Sharpe(5Y) > Sharpe(30Y). Diferença na faixa de 0,1–0,3. **Possivelmente sem significância estatística**, e esse é um resultado aceitável e informativo.

**(g) Invalida.** Sharpe(30Y) ≥ Sharpe(5Y) com IC de 90% da diferença excluindo valores positivos relevantes (≥ 0,10). Ou a inversão de sinal em ≥ 2 de 3 blocos.

**(h) Confusão.** Amostras desiguais. O 30Y começa em 1985, então a comparação primária usa o **intervalo comum**. Também confundem o regime de bull market e a diferença entre dados GSW e futuros.

**(i) Pressupostos.** O Sharpe é calculado sobre XR mensal. A alavancagem necessária para igualar o risco é financiada à taxa do caixa (hipótese a testar na §12 e em H8).

### H4 — Proteção macro do extremo longo não deve ser presumida

**(a) Enunciado.** Quando as posições são comparadas **com o mesmo DV01** e **com a mesma volatilidade ex ante**, o extremo longo (20–30Y) **não** oferece proteção macro sistematicamente superior à do segmento intermediário (2–10Y).

Proteção macro é medida por:
- (i) beta e correlação com o excesso de retorno de ações dos EUA (Ken French, Mkt-RF);
- (ii) retorno médio nos 10% piores meses de ações;
- (iii) retorno nos episódios de recessão e de crise pré-definidos (§12);
- (iv) sensibilidade a surpresas de crescimento e de inflação (SPF, §12.3).

**(b) Fundamentação.** Em crises de demanda, o Fed corta juros e a curva tende a fazer *bull steepening*: o yield curto cai mais. Por unidade de DV01, portanto, a ponta curta e a intermediária ganham mais. Em crises deflacionárias severas, porém, o longo também rali forte, e a convexidade ajuda.

**(c) Favoráveis.** Dinâmica de bull steepening; a menor volatilidade do yield longo reduz o ganho por DV01.

**(d) Contrários.** Por volatilidade, o longo exige menos notional, e o ganho em crise *por unidade de vol* pode ser maior em choques de *flight-to-quality* de prazo longo (2008, 2020, a confirmar). Em choques inflacionários (2022), o longo sofre mais por DV01 se houver bear steepening.

**(f) Esperado.** Diferenças pequenas e de sinal instável entre episódios. Inconclusivo ou levemente favorável ao intermediário por DV01.

**(g) Invalida.** O ganho médio por unidade de vol do longo nos episódios de crise de crescimento é maior, com IC de 90% excluindo 0, **e** o sinal é o mesmo em ≥ 2/3 dos episódios de crise de crescimento pré-definidos. Nesse caso, H4 é rejeitada e o longo tem valor de hedge adicional.

**(h) Confusão.** Regime da correlação ação–bond; a política monetária em cada crise; o número pequeno de episódios. Com N pequeno, prevalece a interpretação econômica.

**(i) Pressupostos.** Os episódios e as classificações de regime são ex post e servem só para diagnóstico (§12).

### H5 — Parte relevante do prêmio realizado vem de surpresas nas trajetórias de juros e inflação

**(a) Enunciado.** XR_t = C_t + S_t, onde:
- C_t (ex ante) = carry + rolldown sob curva inalterada, conhecido em t;
- S_t (surpresa) = XR_t − C_t.

No pós-1982, a média de S é positiva e responde por ≥ 1/3 do E[XR] para maturidades ≥ 5Y. No pré-1982, a média de S é negativa.

**(b) Fundamentação.** Em todo o período, os yields caíram mais do que a curva antecipava (desinflação não esperada pelo mercado) ou subiram mais (1960–1981). Expectativas racionais com *peso problems* (Bekaert et al. 2001) permitem desvios persistentes entre XR realizado e esperado.

**(c) Favoráveis.** Decomposição CFI (return in excess of yield negativo e depois positivo); a queda de ~1.500 bps nos yields longos entre 1981 e 2020.

**(d) Contrários.** C_t não é o retorno esperado verdadeiro: o carry pressupõe curva constante, e o mercado esperava parte das mudanças. Uma alternativa é ACM como retorno esperado, que depende de modelo. Por isso a robustez usa ACM.

**(f) Esperado.** Média de S > 0 em 1982–2020, < 0 em 1961–1981 e ≈ 0 no período completo 1961→.

**(g) Invalida.** Média de S ≈ 0 em ambos os subperíodos (IC contendo 0 e |S| < 1/3 de |E[XR]|), com XR explicado essencialmente por C.

**(h) Confusão.** Mudança no nível médio dos yields, que afeta C; erro de modelagem da curva no rolldown.

**(i) Pressupostos.** Curva constante como benchmark ex ante (simplificação deliberada, transparente e livre de estimação).

### H6 — Rolagem por liquidez e previsibilidade é mais robusta que rolagem escolhida pelo retorno

**(a) Enunciado.** Entre as regras pré-especificadas (§8.3):
- (i) as diferenças de retorno bruto entre regras são economicamente pequenas (< 3 bp/ano por unidade de DV01 equivalente a 10Y) frente às diferenças de custo e risco operacional;
- (ii) o ranking das regras por retorno no desenvolvimento **não** se mantém na validação (Spearman ≤ 0,5);
- (iii) a regra primária, escolhida por critérios operacionais, não é dominada fora da amostra, líquida de custos.

**(b) Fundamentação.** Spreads calendário de Treasuries são precificados pelo carry e pelas opções de entrega, num mercado muito líquido e arbitrado. Não há razão para um prêmio de timing grande e persistente.

**(d) Contrários.** Fluxos de rolagem previsíveis podem gerar pressão de preço (Bessembinder et al. 2016; Mou 2010 em commodities). A rolagem em data fixa expõe o fundo a front-running.

**(f) Esperado.** H6 confirmada; diferenças brutas pequenas e instáveis.

**(g) Invalida.** Uma regra não primária supera a primária, líquida de custos, em ≥ 3 bp/ano **nos três blocos** (desenvolvimento, validação e teste), com sinal estável e mecanismo identificável (ver H7).

**(h) Confusão.** Mudanças de CTD perto da rolagem; liquidez histórica diferente (pregão viva-voz vs. eletrônico); custos mal especificados.

### H7 — Prêmio de timing de rolagem só é aceitável com mecanismo independente

**(a) Enunciado (exploratório).** Se existir prêmio sistemático associado ao timing da rolagem, ele deve aparecer como desvio do spread calendário em relação ao seu valor justo de carry (net basis) durante a janela de rolagem. O desvio deve ser maior quando o posicionamento comprado de *asset managers* (CFTC TFF) é maior, porque esse é o fluxo previsível de rolagem.

**(b) Mecanismo.** Asset managers estruturalmente comprados vendem o front e compram o próximo contrato numa janela previsível. Com capital de arbitragem limitado, o front barateia em relação ao próximo durante a janela.

**(f) Esperado.** Efeito pequeno, abaixo dos custos para a maior parte do histórico, e possivelmente concentrado em episódios de estresse de balanço dos dealers.

**(g) Invalida.** Nenhuma relação entre o desvio do spread e o posicionamento TFF, ou um efeito economicamente menor que meio tick.

**Classificação.** **REMOVIDA DO ESCOPO (emenda E5, 2026-12-20).** Fica registrada apenas como ideia para eventual estudo de overlay.

### H8 — NOVA: implementação por futuros vs. cash

**Justificativa da inclusão.** A pergunta (g) do mandato e a evidência do basis trade (Barth & Kahn 2021) indicam um mecanismo econômico específico. A demanda estrutural por duration *unfunded* (asset managers comprados em futuros) e o custo de balanço dos arbitradores tornam o futuro “caro” em relação ao cash. Isso cria um arrasto para o comprado.

**(a) Enunciado.** O XR de uma posição em futuros (P&L_fut/NAV) é, em média, ligeiramente **inferior** ao XR de uma posição cash de mesmo DV01 e mesma exposição de curva, financiada a repo GC. A diferença é aproximadamente igual a (repo GC − implied repo do CTD) × fração do ano, mais a variação do valor das opções de entrega. O arrasto é pequeno (ordem de bps a algumas dezenas de bps por ano) e variável no tempo.

**(f) Esperado.** Arrasto médio de 0 a 30 bp/ano, maior em 2018–2020.

**(g) Invalida.** Diferença média ≥ 0 com IC de 90% excluindo arrasto.

**(h) Confusão.** Descasamento de maturidade entre o CTD e o título sintético GSW. A comparação usa um **título sintético com o mesmo cupom e vencimento do CTD**, precificado pela GSW, e reporta o resíduo de modelo.

**Dados.** Exige CTD, preços dos títulos da cesta e repo (Camada C). Sem eles, H8 é **inconclusiva por falta de dados**. **Emenda E4:** H8 fica adiada até haver acesso a Bloomberg.

---

## 4. Benchmark de caixa

**Primário: escada de T-bills de 3 meses (investível, reinvestimento mensal).**
- No fim de cada mês, 1/3 do caixa é aplicado em um T-bill novo de 3M, mantido até o vencimento.
- O retorno mensal da carteira é a média dos accruals das três safras, cada uma à sua taxa travada na compra.
- Taxa: T-bill 3M do mercado secundário (H.15, base de desconto), convertida para retorno de holding período: P = 100 × (1 − d·n/360), retorno = 100/P − 1, distribuído linearmente por dia corrido.
- Antes de 1934, ou quando a série 3M não existir: RF 1M de Ken French (Ibbotson), com a costura documentada.

**Robustez:**
- (i) T-bill 1M (Ken French RF; atenção à quebra de fonte em 2024-06);
- (ii) EFFR (H.15, 1954→);
- (iii) SOFR (2018→);
- (iv) “3M rolado mensalmente”, com a taxa 3M do início do mês aplicada por um mês;
- (v) retorno efetivo do colateral para os futuros = benchmark primário menos um *haircut* de remuneração de 0 bp (base) e 10 bp/ano (stress).

**Para os futuros:** o colateral é 100% do NAV aplicado no benchmark primário. A margem inicial é depositada em T-bills (aceitos pela CME), sem perda de remuneração no caso base. No stress, a margem rende 0.

---

## 5. Dados — seleção, hierarquia e congelamento

### 5.1 Hierarquia por camada

| Camada | Primária | Robustez / validação |
|---|---|---|
| A (1926→) | **Emenda E3: sem compra de dados.** Ken French RF + Damodaran 10Y + JST (anual, desde 1870) | Estatísticas publicadas de CFI (validação de ordem de grandeza) |
| B (1961→) | Curva GSW (parâmetros Svensson, diária) → títulos sintéticos | H.15 CMT; Swinkels (2019) 10Y; CRSP Fixed-Term (se licenciado); ACM e KW (só ex ante) |
| C (contratos) | Contratos individuais (Bloomberg, Databento ou DataMine) | CME Continuous Price Series; contínuos de provedores; exposição cash equivalente por DV01 (Camada B) |

### 5.2 Regras de qualidade e de uso point-in-time

1. A maturidade m só é usada na data t se a GSW publicar o zero yield de maturidade ⌈m⌉ em t (respeita o suporte do ajuste).
2. Nenhuma série é preenchida (forward-fill) por mais de 5 dias úteis. Lacunas maiores são marcadas e excluídas da estatística afetada.
3. As decisões de posição em t usam apenas dados publicados até o fechamento de t−1 (diário) ou até o fim do mês anterior (mensal):
   - settlement CME: disponível após o fechamento de t;
   - volume e OI: o OI de t só é publicado em t+1. **Regras de liquidez usam OI e volume de t−1**;
   - H.15: publicado com 1 dia de defasagem;
   - GSW: revisável. Uso o vintage baixado e registro o hash.
4. **Congelamento:** na execução, todos os dados são baixados uma vez, com SHA-256 e data registrados em `data/manifest.csv`. Os resultados confirmatórios usam apenas esse snapshot.
5. **Data de corte:** o último mês completo antes da execução. As análises anuais vão até 2025-12. O ano de 2026 aparece separado, como “ano corrente incompleto”.

### 5.3 Universo por camada

| Instrumento | Camada B (sintético GSW) | Camada C (futuros) |
|---|---|---|
| Caixa 1M/3M | H.15 / Ken French | — |
| 1Y | 1961-06→ | — |
| 2Y | 1961-06→ | ZT (1990→, a confirmar) |
| 3Y | 1961-06→ | Z3N (2009→; 2020→ enhanced) |
| 5Y | 1961-06→ | ZF (1988→) |
| 7Y | 1961-06→ | (ZN, com CTD ~6,5–8a) |
| 10Y | 1971-08→ | ZN (1982→); TN (2016→) |
| 20Y | 1981-07→ | ZB (cesta 15–25a) |
| 30Y | 1985-11→ | UB (2010→) |

---

## 6. Construção dos retornos cash (Camada B)

### 6.1 Método primário: par bond de maturidade constante, renovação mensal

- **Fim do mês t:** com a função de desconto Svensson da GSW em t, calcula-se o cupom c tal que o título de maturidade exata m, com cupons semestrais, tenha preço sujo 100 (par bond).
- **Fim do mês t+1:** o mesmo título (cupom c, vencimento original) é reprecificado com a curva de t+1. O resultado é o preço sujo P_{t+1}, que inclui juros acumulados. Se houver cupom no meio do mês (não ocorre com renovação mensal de títulos novos), ele é somado.
- R_tot = P_{t+1}/100 − 1. Esse é o mesmo conceito de CFI (Coleman & Ibbotson, cap. 7), o que permite validar contra os números publicados.
- **Série diária** (para volatilidade, drawdown e stress): o título comprado no fim de t é reprecificado diariamente até t+1.
- **Convenções:** contagem de dias ACT/ACT para os cupons; a GSW fornece yields de composição contínua; o preço é calculado diretamente pelos fatores de desconto.

### 6.2 Variações (robustez)

| Código | Variação |
|---|---|
| B-REN-Q / S / A | Renovação trimestral, semestral e anual. O título é mantido e “envelhece” entre renovações; os cupons são reinvestidos no benchmark de caixa até a renovação |
| B-DUR | Duration constante: a maturidade é escolhida em t para que a duration modificada iguale um alvo fixo (alvos: 1,9; 4,5; 6,5; 8,0; 13; 18, próximos dos CTDs típicos e dos pontos da curva) |
| B-ZERO | Zero-coupon de maturidade constante |
| B-BH | Buy-and-hold até o vencimento: um par bond comprado em cada data de início anual, cupons reinvestidos no caixa 3M, depois de volta ao caixa. É descritivo, para mostrar a diferença entre “yield travado” e retorno de maturidade constante |
| B-OTR | On-the-run / índices investíveis: CRSP Fixed-Term ou índices ICE/Bloomberg, se licenciados |

**Por que métodos diferentes divergem** (será documentado no relatório): o par bond mensal captura o rolldown máximo e sempre detém título novo; a renovação menos frequente deixa a maturidade e a duration encolherem e acumula convexidade; o buy-and-hold converge ao yield inicial; a duration constante neutraliza a deriva de risco.

### 6.3 Custos de transação cash (pré-registrados)

O custo é aplicado como meio spread em yield × duration modificada, a cada transação:

| Período | Meio spread (yield) | Stress |
|---|---|---|
| até 1979 | 3,0 bp | ×2 |
| 1980–1999 | 1,0 bp | ×2 |
| 2000→ | 0,25 bp | ×2, ×4 |

São magnitudes conservadoras e redondas. Não foram calibradas no backtest.

---

## 7. Construção das séries de futuros (Camada C)

1. **Base:** contratos individuais. Proibido usar back-adjusted como série de retorno.
2. **P&L diário por contrato:** ΔSettlement × multiplicador × número de contratos.
   - Multiplicador: US$ 1.000 por ponto para ZF, ZN, TN, ZB e UB (face US$ 100 mil); US$ 2.000 por ponto para ZT e Z3N (face US$ 200 mil). **A confirmar no Rulebook.**
   - Cotação em pontos e frações de 32 avos, convertida para decimal antes de qualquer cálculo.
3. **Dia da rolagem:** o P&L da posição antiga é contabilizado até o preço de execução, e o da nova a partir desse preço. Nunca se contabiliza a diferença de nível entre os contratos. O teste automatizado A-ROLL verifica isso.
4. **Exposição alvo:** DV01 alvo por unidade de NAV (§9).
   - N = DV01_alvo × NAV / DV01_contrato.
   - DV01_contrato = DV01(CTD)/CF(CTD), usando o CTD identificado com dados até t−1.
   - Variante exploratória: DV01 ajustado pela opção de entrega.
5. **Rebalanceamento:** mensal (último dia útil) e em cada rolagem. Fora disso, não se ajusta a quantidade.
6. **Frações de contrato:** a pesquisa usa contratos fracionários. A robustez usa contratos inteiros para NAV de US$ 100 mi.
7. **Validação cruzada:**
   - (i) série reconstruída vs. CME Continuous (Front/Active);
   - (ii) vs. contínuos de provedores;
   - (iii) vs. a exposição cash equivalente por DV01 (o sintético GSW de mesmo cupom e vencimento do CTD).
   As divergências são reportadas e explicadas por: diferença de data de rolagem, back-adjustment, CTD, basis.

---

## 8. Rolagem dos futuros

### 8.1 Princípio

Manter a exposição estrutural sem timing. A regra preferida é escolhida pela ordem lexicográfica abaixo. **O retorno não é critério.**
1. Segurança operacional
2. Liquidez
3. Custo
4. Estabilidade da exposição
5. Simplicidade e previsibilidade
6. Robustez entre períodos

### 8.2 Âncora temporal — reformulação justificada

O mandato define as datas em relação ao *First Notice Day* (FND). Nos futuros de Treasury da CBOT, porém, o processo de entrega começa no **First Position Day (FPD)**: as posições compradas abertas no fim do FPD podem receber notificação de entrega no dia seguinte (First Intention Day), por ordem de antiguidade. Para um comprado, o evento de risco relevante é o FPD.

**Regra:** todas as datas de rolagem são definidas em **dias úteis antes do FPD**, conforme o calendário oficial CBOT de cada contrato (a confirmar no Rulebook). O FND é registrado em paralelo. Essa âncora é **igual ou mais conservadora** que a original.

**Data-limite obrigatória:** posição no contrato vincendo zerada até o fechamento de **FPD − 2 dias úteis**, qualquer que seja a regra. Isso deixa uma margem operacional de 2 dias.

### 8.3 Regras pré-especificadas (lista fechada)

| Código | Regra | Detalhe |
|---|---|---|
| **A2 (PRIMÁRIA)** | **Data fixa: 5 dias úteis antes do FPD** | Execução via calendar spread, ao settlement de cada perna (proxy de mid), + custo |
| A1 | Data fixa: 10 du antes do FPD | idem |
| A3 | Data fixa: 3 du antes do FPD | Respeita a data-limite (3 > 2) |
| B1 | Liquidez: no 1º dia em que Volume(próximo, t−1) > Volume(vincendo, t−1) | Janela de elegibilidade: de FPD−15 a FPD−3; se não disparar, rola em FPD−3 |
| B2 | Liquidez: no 1º dia em que OI(próximo, t−1) > OI(vincendo, t−1) | idem |
| C3 | Gradual, 3 dias | 1/3 em FPD−7, FPD−6 e FPD−5 |
| C5 | Gradual, 5 dias | 1/5 de FPD−9 a FPD−5 |
| D | Spread vs. pernas | Para A2: execução via calendar spread (1 custo de spread) vs. duas pernas isoladas (2 meios spreads de outright + risco de execução: choque adverso de ±0,5 tick em uma perna) |
| E | Referência de provedor | Data de troca da CME Continuous *Active*, se disponível; aplicada só para comparação |

**Por que A2 como primária (proposta para sua aprovação):**
- fica dentro da janela em que a maior parte do OI migra, segundo o *Pace of the Roll* da CME;
- mantém 3 dias úteis de folga além da data-limite;
- é simples e auditável.

**Argumentos contra sua preferência inicial (rolagem simples trimestral), e respostas:**
1. **“Trimestral” não é escolha.** Os contratos são trimestrais e os vencimentos seguintes são ilíquidos; o que se escolhe é a *data* dentro da janela.
2. **Data fixa é previsível.** Para um fundo grande, isso convida front-running (mecanismo de H7). Mitigação: regra gradual (C3 ou C5) se o tamanho do fundo superar o limite de capacidade (§8.5).
3. **Muito cedo (A1)** opera o próximo contrato com liquidez menor e incerteza de CTD. **Muito tarde (A3)** concentra a execução no pico de fluxo e reduz a margem para falhas operacionais.
4. **Regras por OI ou volume** reagem à liquidez real, mas dependem de dados de t−1 e de qualidade histórica, e são menos previsíveis para a operação.

Conclusão provisória: a sua preferência é razoável. O estudo verifica se alguma alternativa traz vantagem *material e robusta* (critério da §14.4).

### 8.4 Custos de futuros (pré-registrados, em ticks por contrato e por lado)

| Período | Outright (meio spread) | Calendar spread (por spread) | Comissão + taxas | Stress |
|---|---|---|---|---|
| até 1999 (viva-voz) | 1,0 tick | 1,0 tick | US$ 5 | ×2, ×3 |
| 2000–2009 | 0,5 tick | 0,5 tick | US$ 3 | ×2, ×3 |
| 2010→ | 0,5 tick | 0,25 tick do spread | US$ 2,5 | ×2, ×3 |

Os ticks seguem a especificação vigente na data (registrada em `configs/contract_specs.yaml`). **São hipóteses redondas e conservadoras, não calibradas no backtest.** Quando houver bid-ask histórico (Databento, 2010→), os custos serão substituídos pelo meio spread observado na janela de execução, e as duas versões serão reportadas.

### 8.5 Capacidade

Para NAV de referência de US$ 100 mi (definido pelo gestor em 2026-12-20), com DV01 alvo equivalente a 100% do NAV no 10Y, sinalizar:
- posição > 2% do OI do contrato; ou
- volume rolado > 5% do volume médio das duas pernas na janela de execução.

Acima desses limites, aplica-se custo extra de impacto de raiz quadrada, com coeficiente fixado aqui = 1 × meio spread × √(participação/5%).

### 8.6 Métricas da rolagem

- custo total por rolagem e por ano;
- dias de folga até o FPD;
- **número de eventos de risco de entrega (deve ser 0)**;
- variação do DV01 na rolagem (|ΔDV01|/DV01_alvo);
- variação de CTD entre contratos;
- calendar spread executado vs. valor justo de carry (quando houver dados);
- tracking error vs. exposição alvo;
- proporção do volume do novo contrato no dia da execução.

Tudo isso vai para `outputs/roll_logs/` (contratos, datas, quantidades, preços, DV01, custos).

### 8.7 Overlays de calendar spread

Qualquer regra que tente explorar preço relativo de spread (por exemplo, rolar quando o spread estiver “barato”) fica fora deste estudo. Se for investigada, aparece em seção **exploratória** separada, como potencial overlay, nunca como regra de rolagem operacional.

---

## 9. Normalização do risco

| Código | Normalização | Definição |
|---|---|---|
| N-A | Mesmo notional | Notional = 100% do NAV em cada maturidade |
| N-B | Mesmo capital (cash, sem alavancagem) | 100% do NAV no título; financiamento explícito = 0 |
| **N-C (primária 1)** | **Mesmo DV01** | DV01 alvo = 0,05% do NAV por bp (equivalente a duration modificada 5 por unidade de NAV) |
| **N-D (primária 2)** | **Mesma volatilidade ex ante** | Escala = 5% a.a. / σ̂_t, com σ̂_t estimada com dados até t−1. O alvo de 5% é **apenas referência comparativa** e não implica vol targeting no fundo |
| N-E | Orçamento de stress | Escala tal que a perda no cenário de stress S* (§12.4) seja 10% do NAV, com S* calculado point-in-time |

### 9.1 Estimador de volatilidade

- **Primário:** janela móvel de 5 anos de XR diários (≈ 1.260 observações), sem ponderação exponencial.
- **Robustez:** janelas de 1, 3, 10 e 20 anos; janela expanding com mínimo de 3 anos; estimador mensal de 10 anos.

### 9.2 Alavancagem e financiamento

Para as posições cash em N-C, N-D e N-E com alavancagem L > 1, o financiamento é o benchmark de caixa + spread de repo (base 0 bp; stress +25 bp e +100 bp). Para futuros, o financiamento está embutido no preço (§1.2).

**Limite de alavancagem** (apenas informativo nesta pesquisa): reportar notional/NAV, margem inicial/NAV e o pior caso histórico.

### 9.3 Frequência de rebalanceamento das exposições

Mensal (primária), trimestral e anual. Para cada frequência, reportar:
- retorno;
- turnover;
- alavancagem média e máxima;
- custos;
- drawdown;
- desvio da exposição em relação ao alvo;
- margem.

### 9.4 Exposição aos fatores da curva

Reportar key-rate durations (2, 5, 10, 20 e 30Y) e exposição aos 3 primeiros componentes principais das variações dos zero yields GSW. As cargas são estimadas **apenas no bloco de desenvolvimento** e depois congeladas.

**Aviso de interpretação:** superioridade de retorno ajustado por volatilidade **não** implica superioridade dentro da carteira diversificada. A contribuição marginal ao risco de uma carteira All Weather fica para estudo posterior.

---

## 10. Janelas, horizontes e subperíodos

### 10.1 Conceitos distintos (não confundir)

| Conceito | Valor primário | Alternativas |
|---|---|---|
| Comprimento total da base | Camada B: 1961-06→corte; A: 1926/1928/1870→; C: início de cada contrato→ | — |
| Janela de mensuração do desempenho | Período completo e subperíodos da §10.2 | Janelas móveis da §10.3 |
| Janela de estimação da volatilidade | 5 anos de dados diários | 1, 3, 10, 20 anos; expanding |
| Frequência das observações | Mensal (estatísticas principais) | Diária (vol, drawdown); anual (Camada A) |
| Deslocamento da janela móvel | Mensal | Anual; não sobreposto |
| Rebalanceamento da posição | Mensal | Trimestral; anual |
| Rolagem contratual | Trimestral, regra A2 | §8.3 |

### 10.2 Subperíodos (início sempre no 1º mês com dados completos)

- **Inícios:** 1900*, 1926*, 1961, 1982, 1990, 2000, 2010, 2015, 2020, todos até a data de corte. O asterisco indica uso apenas onde houver base: JST para 1900, CRSP/CFI ou Ken French para 1926.
- **Intervalos comuns**, para comparação entre bases e instrumentos:
  - I-1 = 1961-06→ (sintéticos ≤ 7Y);
  - I-2 = 1971-08→ (inclui 10Y);
  - I-3 = 1985-11→ (inclui 20Y e 30Y);
  - I-4 = início do ZT (1990, a confirmar)→ (ZT, ZF, ZN, ZB e sintéticos);
  - I-5 = 2010-06→ (inclui UB; início do Databento);
  - I-6 = 2016→ (inclui TN).
- **Cortes macro, como diagnóstico:**
  - pré-1982 (início→1981-12) vs. pós-1982 (1982-01→corte);
  - robustez com corte em 1981-10;
  - “excluindo o grande bull market de bonds” (1981-10→2020-07), **apenas como diagnóstico**, nunca como conclusão principal.
- **Janelas com yield inicial e final semelhantes:** **todas** as janelas de ≥ 10 anos (início mensal) em que |y10(fim) − y10(início)| ≤ 25 bp. A distribuição completa é reportada, sem escolher janelas específicas.

### 10.3 Janelas móveis

- Comprimentos: 1, 3, 5, 10, 20, 30, 40 e 50 anos (quando a base permitir).
- Para cada comprimento, três versões: deslocamento mensal, deslocamento anual e janelas não sobrepostas.
- **Gráficos de todas as janelas e comprimentos**, não apenas dos favoráveis.

---

## 11. Divisão cronológica (desenvolvimento / validação / teste reservado)

**Definida antes de qualquer resultado.** Ela se aplica às **escolhas** da pesquisa:
- regra de rolagem preferida;
- estimador de volatilidade (se algum for alterado);
- recomendação de segmento.

Os testes primários de H1–H5 são **sem parâmetros ajustáveis** e são reportados no período completo **e** em cada bloco.

| Camada | Desenvolvimento | Validação | Teste reservado |
|---|---|---|---|
| B (GSW) | 1961-06 → 1983-12 | 1984-01 → 2004-12 | 2005-01 → corte |
| C, se houver dados desde ~1990 | início (~1990) → 2001-12 | 2002-01 → 2013-12 | 2014-01 → corte |
| C, se só houver Databento (2010→) | 2010-06 → 2015-12 | 2016-01 → 2020-12 | 2021-01 → corte |

**Procedimento:**
1. Todas as métricas são calculadas no desenvolvimento. Qualquer escolha é feita só com esses dados e registrada em `protocol_amendments.md` antes de abrir a validação.
2. A escolha é aplicada sem alteração na validação.
3. O teste reservado é aberto **uma única vez**, ao final, para todas as estratégias registradas.

**Walk-forward:** a vol e as cargas dos PCs são estimadas apenas com dados passados (janelas móveis ou expanding). Não há reotimização.

**Limitação reconhecida:** o “fora da amostra” histórico é pseudo-OOS. Os eventos são conhecidos e as hipóteses foram formuladas sabendo deles (§2). Classificação: **validação histórica pseudo-fora-da-amostra**.

---

## 12. Regimes macro e stress tests

Todas as classificações de regime são **diagnósticas e ex post**. Nenhuma é usada como sinal de posição.

### 12.1 Episódios (datas fixadas aqui)

| Episódio | Início | Fim | Base disponível |
|---|---|---|---|
| Grande Depressão | 1929-08 | 1933-03 | A |
| II Guerra / repressão financeira (peg de yields) | 1942-04 | 1951-03 | A |
| Grande Inflação | 1965-01 | 1981-09 | A, B |
| Volcker | 1979-10 | 1982-08 | A, B |
| Choque de 1994 | 1994-02 | 1994-11 | A, B, C |
| 2000–2002 (bolha / recessão) | 2000-03 | 2002-10 | A, B, C |
| GFC | 2007-08 | 2009-03 | A, B, C |
| Taper tantrum | 2013-05 | 2013-09 | A, B, C |
| Covid / dash-for-cash | 2020-02 | 2020-04 | A, B, C |
| 2022 (choque inflacionário) | 2022-01 | 2022-10 | A, B, C |
| Persistência inflacionária / bear steepening | 2023-05 | 2023-10 | A, B, C |

### 12.2 Regimes (classificação mensal)

- **Inflação (nível):** CPI-U em 12 meses: alta > 5%, moderada 2–5%, baixa < 2%.
- **Juros:** sinal da variação do 10Y em 12 meses (ex post).
- **Política monetária:** variação do EFFR em 6 meses (> +50 bp restritiva, < −50 bp expansionista, senão neutra).
- **Curva:** sinal de 10Y − 3M no início do mês. É point-in-time, mas usado apenas como diagnóstico.
- **Recessão:** datas NBER.
- **Taxa real ex ante:** yield nominal − expectativa de inflação SPF (1981→). É diagnóstico e **não usa TIPS**.

### 12.3 Surpresas macro (conceito distinto de nível)

- **Surpresa de inflação:** CPI realizado − previsão mediana SPF feita antes da divulgação (trimestral; CPI desde 1981T3; deflator do PIB desde 1968T4).
- **Surpresa de crescimento:** PIB real realizado (primeira divulgação, da base *real-time* do Philadelphia Fed) − previsão mediana SPF.
- **Surpresas mensais de consenso** (Bloomberg ECO/MMS): somente se você puder exportar (pago). Caso contrário, não fazemos, e isso é declarado.
- **Nunca** substituir surpresa por nível.

### 12.4 Stress tests (magnitudes definidas aqui)

Os cenários são aplicados às posições N-C e N-D de cada maturidade e aos futuros.

| Cenário | Definição |
|---|---|
| Paralelo hipotético | ±100, ±200, +300 bp instantâneos |
| Paralelo histórico | Percentil 99 das variações de 3 e 12 meses do 10Y CMT (1962→, expanding, point-in-time) + maior variação observada em cada episódio da §12.1 |
| Bear steepening | 2Y +50, 10Y +125, 30Y +150 bp |
| Bear flattening | 2Y +200, 10Y +125, 30Y +75 bp |
| Bull steepening | 2Y −200, 10Y −100, 30Y −50 bp |
| Bull flattening | 2Y −50, 10Y −125, 30Y −150 bp |
| Mudança de CTD | Choque paralelo de ±100 bp: variação do DV01 do contrato pela troca de CTD |
| Financiamento | Repo / implied repo +100 bp (futuros: impacto na base); colateral rendendo 0 por 3 meses |
| Margem | Margem inicial ×2 e ×3: necessidade de caixa livre |
| Liquidez | Custos ×5; rolagem forçada em 1 dia na data-limite |
| Drawdown + vol | Trajetória 2022 replicada com vol dobrando: efeito pró-cíclico do dimensionamento N-D (desalavancagem após a perda) |

**Fundamentação.**
- As magnitudes de curva são números redondos na ordem de grandeza de 1994 e 2022 (bear) e de 2001 e 2008 (bull). Serão comparadas com as variações efetivamente observadas, e a comparação será reportada.
- Os cenários **não** foram calibrados para favorecer nenhuma maturidade.
- **S\*** (usado em N-E) = paralelo histórico, percentil 99, 12 meses.

---

## 13. Atribuição de retornos

### 13.1 Cash (convenção por reprecificação sequencial, exata e reconciliável)

Para um título comprado em t (curva C_t) e avaliado em t+1 (curva C_{t+1}):

1. **Accrual/carry:** preço em t+Δ com a curva C_t, mantendo o *yield do próprio título* constante. O **carry excedente** é esse accrual menos R_cash.
2. **Rolldown:** preço em t+Δ com a curva C_t, já com a maturidade remanescente m−Δ, menos o item 1.
3. **Movimento da curva:** preço em t+Δ com C_{t+1} menos o item 2. É decomposto sequencialmente em **nível, inclinação e curvatura** (choques nos 3 PCs, cargas congeladas do bloco de desenvolvimento) e **resíduo de curva**.
4. **Convexidade:** reprecificação completa menos a aproximação linear (−D·Δy) do item 3.
5. **Custos.**
6. **Resíduo total** = retorno total − soma dos componentes. É reportado e deve ser < 1 bp/mês em média absoluta; acima disso, investigar.

A ordem da decomposição sequencial fica fixada aqui. A robustez usa a ordem inversa.

### 13.2 Futuros (quando houver dados)

P&L_fut ≈ ΔP_CTD/CF − Δ(net basis)/CF − Δ(carry)/CF, mais o efeito da troca de CTD, mais o efeito das opções de entrega (net basis do CTD) e menos os custos. Reconciliação contra o P&L observado; resíduo reportado.

### 13.3 Diagnósticos obrigatórios

- Quanto do retorno veio da queda secular dos juros (1981→): comparar períodos completos, pré e pós-1982, a exclusão diagnóstica do bull market e as janelas com yields inicial e final semelhantes (§10.2).
- ACM e KW **apenas como estimativas de modelo**: comparar o TP médio com C (carry + rolldown) e com o XR realizado.

---

## 14. Métricas, testes e critérios de decisão

### 14.1 Métricas obrigatórias, por estratégia e por período

**Retorno:**
- E[XR] anualizado; CAGR nominal e real; ΔCAGR; GRR;
- frequência de XR > 0 (mensal e anual);
- retorno por unidade de DV01 (bp de XR por bp de DV01/NAV);
- maior período acumulado abaixo do caixa.

**Risco:**
- vol do XR; Sharpe; Sortino (alvo 0 em XR);
- MDD absoluto e relativo ao caixa; tempo de recuperação;
- ES 95% e 99% (mensal);
- piores retornos mensal e anual; skew; kurtosis.

**Exposição e implementação:**
- sensibilidade aos PCs e às key-rates; turnover; custos acumulados; alavancagem; margem.

**Janelas móveis:** média, mediana, mín., máx., P5, P25, P75, P95, frequência de prêmio positivo, frequência de Sharpe positivo, estabilidade (desvio-padrão da métrica entre janelas).

**Linguagem obrigatória:** frequência histórica de sucesso ≠ probabilidade futura. Qualquer estimativa de probabilidade futura vem de bootstrap e é rotulada como modelo.

### 14.2 Testes primários (confirmatórios), lista fechada

Todos na Camada B (sintéticos GSW, renovação mensal, custos base, benchmark primário), exceto onde indicado.

| ID | Hipótese | Teste | Período primário |
|---|---|---|---|
| P1 | H1a | E[XR] > 0 para o 5Y (unilateral) | 1961-06→corte |
| P2 | H1a | E[XR] > 0 para o 10Y (unilateral) | 1971-08→corte |
| P3 | H1b | Média de C (carry + rolldown) > 0 para o 5Y e o 10Y (conjunto: teste de Wald) | 1971-08→corte |
| P4 | H2 | Inclinação de E[XR]/D contra D < 0 (2, 5, 10, 20, 30Y) | I-3 (1985-11→) |
| P5 | H3 | Sharpe(5Y) − Sharpe(30Y) > 0 (Ledoit–Wolf, unilateral) | I-3 |
| P6 | H3 | Sharpe(5Y) − Sharpe(20Y) > 0 | 1981-07→ |
| P7 | H4 | Diferença de retorno médio por unidade de vol (N-D) entre 30Y e 5Y nos 10% piores meses de ações; H0: diferença = 0 (bilateral) | I-3 |
| P8 | H5 | Média de S > 0 no pós-1982, para o 10Y | 1982-01→corte |
| P9 | H5 | Média de S < 0 no pré-1982, para o 10Y | 1971-08→1981-12 |

**Multiplicidade:** Holm–Bonferroni na família P1–P9, α = 5%. H6 e H8 têm testes próprios (abaixo), fora da família. H7 é exploratória.

**H6 (família própria):** (i) Spearman do ranking por retorno bruto das 8 regras (A1–A3, B1–B2, C3, C5, E) entre desenvolvimento e validação; (ii) diferença líquida A2 vs. cada alternativa por bloco, com Holm sobre as comparações.

**H8:** média de (XR_fut − XR_cash-CTD-equivalente) < 0, com IC por bootstrap.

### 14.3 Inferência

- **Erros-padrão de médias:** HAC Newey–West, com lag automático (Newey–West 1994) e mínimo de 12 meses. Para horizontes sobrepostos de h meses, lag ≥ h−1 e, para regressões de longo horizonte, Hodrick (1992) 1B.
- **ICs:** *stationary bootstrap* (Politis–Romano 1994) com 10.000 réplicas. Bloco esperado escolhido por Politis–White (2004, com correção de 2009) sobre a série de XR do 10Y no desenvolvimento, e depois **fixado**. Robustez com blocos de 6, 12, 24 e 60 meses. **Limitação:** séries com quebras de regime violam a estacionariedade; os blocos longos mitigam parcialmente.
- **Diferença de Sharpe:** Ledoit & Wolf (2008), *studentized circular block bootstrap*, com o mesmo tamanho de bloco.
- **Janelas sobrepostas:** nunca tratadas como independentes. A inferência usa as janelas não sobrepostas ou o bootstrap de toda a série.
- **Sensibilidade a extremos:** os testes são repetidos excluindo os 1% piores e melhores meses (diagnóstico) e com winsorização a 1%.
- **Instabilidade estrutural:** teste de Andrews (sup-Wald) para quebra na média do XR, só como diagnóstico.
- **Deflated Sharpe Ratio:** aplicado sempre que houver *seleção* entre K estratégias (por exemplo, escolha de maturidade ou de regra), com K = número total de variantes testadas, registradas no log de testes (§15).

### 14.4 Critérios de classificação da evidência

**Forte:**
- teste primário rejeita H0 após Holm (α = 5%);
- efeito economicamente material (abaixo);
- mesmo sinal nos 3 blocos cronológicos;
- mesmo sinal em ≥ 80% das variantes de robustez (benchmark, custos, renovação, janela de vol);
- consistente com ≥ 1 base independente (CFI publicado, Damodaran, CRSP ou futuros).

**Moderada:**
- p < 10% sem Holm ou IC de 90% excluindo 0;
- mesmo sinal em ≥ 2 de 3 blocos;
- mesmo sinal em ≥ 60% das variantes;
- material.

**Fraca:** sinal correto no período completo, mas sem significância ou com sinal instável entre blocos.

**Inconclusiva:** IC contém valores economicamente relevantes dos dois lados, ou não há dados.

**Materialidade (pré-registrada):**
- prêmio: E[XR] ≥ 0,50% a.a. na normalização N-D (vol 5%);
- diferenças entre vencimentos: |ΔSharpe| ≥ 0,10 **ou** |ΔE[XR]| ≥ 0,25% a.a. em N-D;
- regras de rolagem: vantagem líquida ≥ 3 bp/ano por unidade de DV01 equivalente a 10Y **e** presente no desenvolvimento e na validação.

### 14.5 Critérios de decisão econômica (para a recomendação do universo)

1. **(Emenda E2)** Um segmento entra no universo inicial se: (a) o prêmio esperado for plausivelmente ≥ 0, isto é, H1 **não** for refutada (E[XR] realizado não significativamente negativo no período completo **e** H1b com carry + rolldown médio ≥ 0); **e** (b) houver valor de diversificação (correlação com ações ≤ 0 no período completo, ou retorno positivo nos episódios de crise de crescimento da §12.1). Além disso: ele for implementável via futuro líquido (OI e volume acima do limite de capacidade para o NAV de referência de US$ 100 mi); e o custo anual de implementação for < 10% do E[XR] estimado em N-D.
2. **Entre segmentos:** só se recomenda preferência por um segmento se a diferença for **material e com evidência ≥ moderada**. Caso contrário, o resultado é declarado **inconclusivo**. O default pré-registrado, **aceito antecipadamente pelo gestor (Emenda E1)**, é então: exposição de risco igual entre os contratos mais líquidos que cubram o intermediário e o longo (candidatos ZF, ZN e ZB/UB), sujeita à análise de carteira em estudo posterior.
3. **Complexidade:** uma solução mais complexa (rolagem sofisticada, mais contratos, dimensionamento dinâmico) só é recomendada se a vantagem sobre a simples for material **e** robusta (§14.4).

---

## 15. Contabilidade de graus de liberdade e prevenção de overfitting

- **Registro de todos os testes:** `outputs/tables/test_log.csv`, com uma linha por estratégia, variante e período (ID, hipótese, classe primário/robustez/exploratório, data de execução, commit). As variantes que falharem também entram.
- **Contagem estimada a priori:**
  - 9 testes primários;
  - na Camada B, ~8 maturidades × 5 normalizações × 3 frequências de rebalanceamento × 4 renovações × 6 benchmarks ≈ 2.900 combinações *descritivas* (não são testes de hipótese; reportadas como grade de robustez);
  - ~8 regras de rolagem × 7 contratos × 3 níveis de custo.
  A grade é **exaustiva e reportada inteira**, nunca filtrada.
- **Proibições** (do mandato, reproduzidas como regra):
  - não excluir períodos ruins;
  - não selecionar janelas, vencimentos ou datas de rolagem por desempenho;
  - não otimizar parâmetros;
  - não usar dados futuros para posição, CTD, volume ou rolagem;
  - não esconder resultados.
- **Fragilidade:** se uma variação pequena de parâmetro (vizinho imediato na grade) mudar a conclusão de uma hipótese, a evidência é rebaixada um nível.
- **Exploratório:** qualquer análise não listada aqui é exploratória, rotulada como tal no relatório e registrada em `protocol_amendments.md`.
- Não há alegação de eliminação total do overfitting.

### 15.1 Classificação dos testes

| Classe | Conteúdo |
|---|---|
| **1. Primários (confirmatórios)** | P1–P9 (§14.2); família H6; teste H8 |
| **2. Robustez** | Benchmarks alternativos; renovação Q/S/A; duration constante; zero-coupon; normalizações N-A, N-B, N-E; janelas de vol; frequências de rebalanceamento; custos em stress; blocos de bootstrap; exclusão de extremos; corte em 1981-10; contratos inteiros; Camada A (Damodaran, JST, CFI publicado); validação cruzada de futuros (contínuos CME e de provedores) |
| **3. Exploratórios** | H7; DV01 ajustado por opção de entrega; surpresas mensais de consenso; quebras estruturais; diagnóstico “excluindo bull market”; overlays de calendar spread; relação TFF–spread; qualquer análise pós-resultado |

---

## 16. Auditoria e testes automatizados (pytest)

| ID | Verificação |
|---|---|
| A-CAL | Calendários: dias úteis SIFMA/CME; FPD, FND e LTD de cada contrato vs. calendário oficial |
| A-TZ | Disponibilidade temporal: nenhuma decisão em t usa dado com timestamp > t−1 (testes de *look-ahead* com séries embaralhadas no futuro) |
| A-UNIT | Conversão de cotação em 32 avos e frações; multiplicadores; DV01 em US$ |
| A-PRICE | Precificação: par bond a 100 na data de compra; zero-coupon vs. fator de desconto; juros acumulados ACT/ACT em datas manuais |
| A-CF | Fator de conversão: fórmula CME vs. tabela oficial (≥ 30 títulos, erro < 1e-4) |
| A-CTD | CTD-modelo vs. CTD observado (se houver dados); registro das trocas |
| A-ROLL | P&L no dia da rolagem = P&L da perna antiga até a execução + P&L da nova desde a execução; **sem salto artificial** (teste com contratos sintéticos de níveis diferentes) |
| A-MTM | Soma dos P&L diários = variação total do valor; reconciliação diário → mensal → anual (tolerância 1e-10) |
| A-CASH | Escada de T-bills: retorno = accrual exato; costura com Ken French documentada |
| A-COST | Custos aplicados uma vez por transação; sinal correto |
| A-MARGIN | Margem nunca negativa; o colateral rende uma única vez |
| A-REPL | **Segunda implementação independente** dos pontos críticos: (i) precificação de títulos (via yield to maturity vs. via fatores de desconto); (ii) P&L de futuros (vetorizado vs. laço por evento) |
| A-VAL | Validação externa: retornos sintéticos do 10Y vs. Swinkels (2019); estatísticas de 1961→ vs. o publicado por CFI no intervalo comum (ordem de grandeza; divergências explicadas) |

**Casos manuais obrigatórios:** reproduzir à mão (planilha independente) ao menos 3 rolagens, 2 pagamentos de cupom, 2 trocas de CTD e 3 movimentos grandes de taxa (ex.: 1994-02, 2008-12, 2022-09).

---

## 17. Entregáveis e reprodutibilidade

- **Estrutura:** `research/001_treasury_duration/` (conforme o mandato).
- **Código:** `src/` (Python ≥ 3.11; pandas, numpy, scipy, statsmodels, matplotlib, pyarrow, pytest). As dependências ficam fixadas em `requirements.txt` com versões.
- **Parâmetros:** em `configs/` (YAML), separados do código.
- **Dados:** `data/raw` (ignorado pelo Git) e `data/processed` (Parquet). `data/manifest.csv` traz fonte, URL, data de download, SHA-256 e licença.
- **Saídas:** `outputs/tables` (CSV/Parquet + Excel consolidado), `outputs/charts` (PNG em 300 dpi + SVG), `outputs/roll_logs`.
- **Relatórios:** `reports/technical_report.md`, `reports/executive_summary_80_20.md`, `reports/hypothesis_register.md` (confirmadas, rejeitadas e inconclusivas).
- **Reprodução:** `README.md` com um comando por etapa (download → processamento → testes → resultados). Cada tabela final traz o hash do commit e do snapshot de dados.
- **Atualização:** pipeline idempotente; novas datas são acrescentadas sem alterar os resultados confirmatórios do snapshot congelado (resultados novos vão em seção de “atualização”).

---

## 18. Plano de execução após aprovação (ordem)

1. Confirmar as especificações contratuais (Rulebook) → `configs/contract_specs.yaml`.
2. Download + manifesto das fontes públicas (B1, B2, B3, B6, B7, B9, B11, B12, A1, A2, A3).
3. Implementar a precificação e os testes A-PRICE, A-CASH e A-REPL. Só depois gerar os retornos.
4. Camada B no **bloco de desenvolvimento** → escolhas registradas → validação → (no fim) teste.
5. Camada C: assim que você fornecer ou autorizar os dados.
6. Camada A: conforme as licenças.
7. Atribuição, regimes, stress.
8. Red team (§19) → relatório, sumário 80/20, registro de hipóteses.

## 19. Red team (pré-especificado)

Antes da conclusão, um capítulo escrito do ponto de vista de um CIO cético. Ele tenta refutar cada conclusão quanto a:
- dependência do bull market de 1981–2020;
- fragilidade estatística;
- erros de implementação;
- seleção de amostra;
- qualidade dos dados (GSW suavizada, CTD-modelo);
- retornos fictícios em séries contínuas;
- confiança excessiva em ACM e KW;
- custos subestimados;
- duration vs. alavancagem;
- extrapolação para regimes novos (dominância fiscal, inflação persistente).

Cada conclusão recebe a classificação forte, moderada, fraca ou inconclusiva (§14.4).

---

## 20. Decisões do gestor (2026-12-20)

Aprovado com as emendas E1–E5. Databento autorizada **apenas para orçamento** (nenhuma compra). NAV de referência: US$ 100 mi. Bloomberg: possivelmente no futuro.

### Texto original desta seção (histórico)

1. **Aprovação do protocolo**, com ou sem alterações.
2. **Regra de rolagem primária A2** (5 du antes do FPD, via calendar spread): confirmar.
3. **Dados de futuros:** você tem Bloomberg? Prefere Databento (pago, desde 2010)? DataMine? Sem nenhum deles, a Camada C, H7 e H8 ficam **não executáveis**.
4. **Camada A:** tem acesso a WRDS/CRSP, ao módulo DMS ou a alguma licença CFI/Ibbotson/SBBI? Sem eles, o estudo secular por maturidade fica limitado (ver `data_inventory.md` §2).
5. ~~Tamanhos de NAV~~ **Decidido (2026-12-20): NAV de referência único de US$ 100 mi.**
6. **Repositório:** os arquivos estão no repositório desta sessão (`rotinas-pessoais`), no caminho pedido. Se “Fundo Novo” for outro repositório, preciso que ele seja disponibilizado para eu replicar a estrutura lá.
