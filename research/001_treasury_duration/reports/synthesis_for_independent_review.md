# Research 001 — Prêmio de duration em Treasuries nominais dos EUA
## Síntese autossuficiente para avaliação crítica independente

**Data:** 2026-12-20 · **Branch:** `claude/cool-cray-58bsil` (repositório `rotinas-pessoais`, pasta `research/001_treasury_duration/`)
**Status:** execução parcial.
- **Camada B** (sintéticos de cash, 1961–2026): concluída.
- **Camada C** (futuros CME via Databento, 2010-06→2026-11): concluída para implementação (rolagem, custos, capacidade, H6).
- **H8** (arrasto futuro × cash com CTD): adiada; só há uma comparação exploratória (§4.8).
- **Pendentes:** stress tests da §12.4 e parte da grade de robustez (lista na §8).

**Pedido ao revisor:** o objetivo **não** é confirmar a tese do gestor. É descobrir se ela é verdadeira. Este documento separa o que foi **registrado antes** de qualquer resultado (§3) do que foi **interpretado depois** (§7). Desconfie especialmente da §7. As perguntas que mais nos interessam estão na §10.

---

## 1. Pergunta e tese em julgamento

**Contexto.** Fundo multimercado no estilo *All Weather*, com NAV de referência de US$ 100 mi:
- alocação por risco (ERC/HRP), rebalanceamento estrutural mensal, sem vol-target rígido;
- alavancagem limitada por stress tests;
- sem exposição estrutural a câmbio.

**Tese do gestor (implícita no mandato).** Uma exposição estrutural e comprada em Treasuries nominais é (i) fonte de prêmio de risco economicamente fundamentado, (ii) robusta, (iii) implementável via futuros e (iv) diversificadora do risco de ações. O mandato pergunta também (v) **quais** vencimentos merecem entrar.

**Escopo.** Só Treasuries nominais. Sem crédito, TIPS ou câmbio.

---

## 2. Linha do tempo e integridade do pré-registro (verificável no git)

| Commit | Hora (UTC) | Conteúdo |
|---|---|---|
| `9412738` | 02:56 | Revisão de literatura, diagnóstico de dados e **protocolo v1.0-draft** (hipóteses, testes, custos e regras de rolagem). Nenhum dado baixado |
| `4943ed8` | 03:10 | NAV único de US$ 100 mi |
| `3058360` | 04:20 | **Protocolo v1.0 aprovado**, com emendas E1–E5 (pré-resultado) |
| (manifesto) | 04:22 | Primeiro download de dados (`data/manifest.csv`, SHA-256) |
| `00afd9a` | 04:29 | Primeiros resultados (testes primários) |
| `459e3ad` e seguintes | 14:48→ | Diversificação, correções de bugs e auditoria de vieses |

**Contaminação declarada (importante).** O protocolo **não** foi escrito às cegas. O autor (um modelo de linguagem) conhecia de antemão a literatura e números publicados:
- retornos de Treasuries por década e o fato de que o retorno realizado foi negativo antes de 1981 e positivo depois (Coleman & Ibbotson, cap. 7 de *Exponential Wealth*, 2026, lido antes do protocolo);
- a inversão da correlação ação–bond por volta de 2000.

As **expectativas** registradas (item "f" de cada hipótese) refletem esse conhecimento. Portanto, "o resultado bateu com o esperado" **não** é evidência independente. O pré-registro protege contra escolhas de construção, testes e períodos feitas *depois* de ver os dados. Ele não protege contra o conhecimento prévio do autor.

**Emendas aprovadas antes dos resultados:**

| Emenda | Conteúdo |
|---|---|
| E1 | Se os vencimentos não se diferenciarem, o default é risco igual entre ZF, ZN e ZB/UB |
| E2 | Critério de entrada no universo: prêmio plausivelmente ≥ 0 **e** valor de diversificação |
| E3 | Sem compra de dados históricos pagos |
| E4 | Futuros só para implementação; H8 adiada |
| E5 | H7 (timing de rolagem) removida |

---

## 3. O que foi registrado ANTES dos resultados

### 3.1 Dados
- **Curva:** GSW (Gürkaynak–Sack–Wright, Fed, `feds200628`), parâmetros Svensson diários. Cobertura:
  - 1961-06 para maturidades ≤ 7Y;
  - 10Y a partir de 1971-08;
  - 20Y a partir de 1981-07;
  - 30Y a partir de 1985-11.
- **Caixa:** escada de T-bills 3M (1/3 comprado a cada mês, taxa de desconto do H.15).
- **Ações:** Ken French, Mkt-RF.
- **Validação:** CFI/Ibbotson publicado e Damodaran.
- **Modelos de term premium (só como modelo):** ACM e Kim-Wright.
- **Inflação e ciclo:** CPI-U (BLS) e recessões NBER, adicionadas na fase de diversificação.
- **Futuros (Camada C):** Databento GLBX.MDP3, contratos individuais ZT, ZF, ZN, TN (2016→), ZB e UB, de 2010-06 a 2026-11. Usamos settlement, open interest, volume, definições e bid-ask por minuto (bbo-1m) só nas janelas de rolagem. Custo de US$ 25, pago com crédito gratuito. **Licença proíbe redistribuição:** os dados brutos não estão no repositório; só os agregados estão. Não há preços de títulos cash nem repo (Bloomberg indisponível).

### 3.2 Construção das séries (§6.1)
- **Par bond de maturidade constante, renovação mensal.** No fim do mês t, compra-se o título com cupom semestral que vale 100 na curva GSW de t. No fim de t+1, o mesmo título é reprecificado pela curva de t+1. É o mesmo conceito dos índices CFI.
- **XR** = retorno total − caixa.
- **Atribuição:** C (carry + rolldown) = retorno sob a curva de t mantida constante, menos o caixa. S (surpresa) = XR − C.
- **Custos cash (§6.3):** meio spread em yield × duration, **a cada transação**:

  | Período | Meio spread |
  |---|---|
  | até 1979 | 3,0 bp |
  | 1980–1999 | 1,0 bp |
  | 2000→ | 0,25 bp |

  Com renovação mensal, isso significa vender e comprar todo mês, ≈ 2 × D × meio spread por mês.
- **Normalizações:**
  - N-C: DV01 fixo;
  - N-D: vol-alvo de 5% com vol diária de 5 anos, **conhecida no fim do mês anterior**.
- **Rolagem de futuros (pré-registrada, não executada):**
  - âncora no First Position Day; saída obrigatória até FPD−2;
  - regra primária A2: 5 dias úteis antes do FPD, via calendar spread;
  - custos em ticks pré-fixados.

### 3.3 Inferência
- Médias com HAC Newey–West (lag automático, mínimo de 12).
- ICs por *stationary bootstrap* com 10.000 réplicas; bloco por Politis–White no XR do 10Y do bloco de desenvolvimento, depois fixado.
- Diferença de Sharpe por Ledoit–Wolf (2008).
- **Holm–Bonferroni na família P1–P9, α = 5%.**
- Blocos cronológicos:

  | Bloco | Período |
  |---|---|
  | dev | 1961-06→1983-12 |
  | val | 1984→2004 |
  | test | 2005→2026-11 |

- Materialidade pré-registrada:
  - prêmio ≥ 0,50% a.a. com vol de 5%;
  - ΔSharpe ≥ 0,10.

### 3.4 Hipóteses, expectativas e condições de refutação (resumo fiel do protocolo)

| H | Enunciado | Esperado (registrado) | Refutada se (registrado) |
|---|---|---|---|
| H1a | E[XR] > 0 de 2Y a 10Y no período completo | > 0, com subperíodos pré-1982 negativos | E[XR] ≤ 0 em **todas** as maturidades 2–10Y no período completo e na média dos blocos |
| H1b | Medidas ex ante positivas | Carry + rolldown > 0; ACM médio > 0, com trechos negativos | C ≤ 0 **e** ACM ≤ 0 |
| H2 | Prêmio por unidade de duration cai com a maturidade | Inclinação < 0, possivelmente frágil | IC da inclinação contém 0 com ponto ≥ 0, ou inclinação crescente em ≥ 2/3 dos blocos |
| H3 | Sharpe(5Y) > Sharpe(30Y) | Diferença de 0,1–0,3, possivelmente não significativa | Sharpe(30Y) ≥ Sharpe(5Y) com IC excluindo diferenças positivas relevantes, ou inversão em ≥ 2/3 dos blocos |
| H4 | Não se deve presumir proteção macro superior do longo | Diferenças pequenas e instáveis | Longo melhor por unidade de vol nas crises de crescimento, com IC 90% excluindo 0 e sinal igual em ≥ 2/3 dos episódios |
| H5 | Parte relevante do XR vem de surpresas | S > 0 em 1982–2020, < 0 antes, ≈ 0 no total | S ≈ 0 em ambos os subperíodos (IC contém 0 e \|S\| < 1/3 \|XR\|) |
| H6 | Rolagem por liquidez é robusta | Diferenças pequenas | **Não testada** (sem futuros) |
| H8 | Futuros têm arrasto vs. cash | 0 a 30 bp/ano | **Adiada** (E4) |

**Testes primários (lista fechada):**

| Teste | Hipótese | Conteúdo | Período |
|---|---|---|---|
| P1 | H1a | E[XR] 5Y > 0 | 1961→ |
| P2 | H1a | E[XR] 10Y > 0 | 1971→ |
| P3 | H1b | Média de C para 5Y e 10Y > 0 (Wald) | — |
| P4 | H2 | Inclinação de XR/D contra D < 0 | 1985→ |
| P5 | H3 | Sharpe 5Y − 30Y > 0 | — |
| P6 | H3 | Sharpe 5Y − 20Y > 0 | — |
| P7 | H4 | 30Y vs. 5Y em N-D, nos 10% piores meses de ações (bilateral) | — |
| P8 | H5 | S 10Y > 0 | pós-1982 |
| P9 | H5 | S 10Y < 0 | 1971–1981 |

**Critério de entrada (E2):** H1 não refutada **e** (correlação com ações ≤ 0 no período completo **ou** retorno positivo nos episódios de crise de crescimento).

---

## 4. Resultados

### 4.1 Validação da construção (auditoria A-VAL)

**Comparação com CFI publicado (CAGR 1981–2025):**

| Vencimento | Sintético | CFI publicado |
|---|---|---|
| 1Y | 4,82% | 4,84% |
| 2Y | 5,37% | 5,34% |
| 3Y | 5,85% | 5,87% |
| 5Y | 6,58% | 6,60% |
| 7Y | 7,07% | 6,92% |
| 10Y | 7,47% | 7,56% |

As bases são diferentes: CFI usa CRSP e todos os títulos; nós usamos GSW, que exclui *on-the-runs* e bills.

**Outras validações:**
- **10Y anual vs. Damodaran (1972–2025):** correlação de 0,985. Diferença média de +0,87 p.p./ano, atribuível ao *rolldown* mensal, que Damodaran não captura.
- **Caixa vs. KF RF 1M:** correlação de 0,988 e +0,21 p.p./ano. O 3M rende mais que o 1M, o que é esperado.

Há 18 testes automatizados (pytest), entre eles:
- a curva Svensson reproduz o SVENY publicado;
- par = 100;
- duration vs. diferença finita;
- composição diária → mensal;
- **ausência de look-ahead**: perturbar dados futuros não altera séries passadas nem a escala N-D.

### 4.2 Testes primários

O oficial é o líquido com renovação mensal. O bruto é só descritivo.

| Teste | p líquido | p Holm | Rejeita? | p bruto | Leitura |
|---|---|---|---|---|---|
| P1 E[XR] 5Y > 0 | 0,457 | 0,66 | não | 0,021 | Líquido ≈ 0 (+0,08% a.a.); bruto +1,39% a.a. |
| P2 E[XR] 10Y > 0 | 0,289 | 0,66 | não | 0,022 | Líquido +0,67%; bruto +2,30% a.a. |
| P3 C 5Y e 10Y > 0 | 7e-13 | 6e-12 | **sim** | idem | C 5Y ≈ 1,38%, 10Y ≈ 1,90% a.a. |
| P4 inclinação de XR/D < 0 | 0,042 | 0,21 | não | 0,042 | XR por ano de duration: 2Y 0,39%, 5Y 0,37%, 10Y 0,31%, 20Y 0,23%, 30Y 0,21% |
| P5 Sharpe 5Y − 30Y > 0 | 0,022 | 0,13 | não | 0,025 | ΔSharpe ≈ +0,19 |
| P6 Sharpe 5Y − 20Y > 0 | 0,011 | 0,086 | não | 0,015 | ΔSharpe ≈ +0,17 |
| P7 30Y vs. 5Y nos meses ruins | 0,22 | 0,66 | não | 0,23 | Ponto: 5Y **melhor** (−0,29%/mês para o 30Y) |
| P8 S 10Y > 0 pós-1982 | 0,10 | 0,41 | não | 0,10 | +1,5% a.a. |
| P9 S 10Y < 0 em 1971–81 | 0,015 | 0,11 | não | 0,015 | −4,3% a.a. |

**Só P3 sobrevive a Holm.** O resultado oficial diz que "o carry ex ante é positivo" é a única afirmação confirmatória.

### 4.3 Por que líquido e bruto divergem: o custo da renovação mensal

O custo pré-registrado consome 1,3–1,7% a.a. nos vencimentos de 5 a 30 anos, quase todo antes de 1980 (3 bp × 2 × D por mês). A robustez pré-registrada B-REN mostra o que acontece com renovações menos frequentes:

| | Bruto | Líquido mensal | Líquido trimestral | Líquido semestral | Líquido anual |
|---|---|---|---|---|---|
| 5Y E[XR] a.a. | 1,39% | 0,09% | 0,93% | 1,12% | 1,22% |
| 5Y p unilateral | 0,02 | 0,45 | 0,09 | 0,05 | 0,03 |
| 10Y E[XR] a.a. | 2,30% | 0,68% | 1,71% | 1,93% | 2,06% |
| 10Y p unilateral | 0,02 | 0,29 | 0,07 | 0,04 | 0,03 |

O prêmio bruto **não** depende da frequência de renovação. Em futuros, a implementação real rola trimestralmente, com custo de frações de tick. **Decisão do gestor (D1, depois dos resultados):** o oficial fica como registrado. A classificação usa a grade de robustez (§14.4), e a decisão de implementação usa o custo de futuros (ainda não estimado).

### 4.4 Descritivas (bruto)

| | 1Y | 2Y | 3Y | 5Y | 7Y | 10Y | 20Y | 30Y |
|---|---|---|---|---|---|---|---|---|
| Sharpe, período próprio | 0,36 | 0,31 | 0,30 | 0,28 | 0,26 | 0,28 | 0,38 | 0,30 |
| Sharpe, intervalo comum 1985-12→ | 0,72 | 0,57 | 0,53 | 0,49 | 0,46 | 0,42 | 0,34 | 0,30 |
| MDD relativo ao caixa | −9% | −17% | −23% | −31% | −39% | −41% | −48% | −55% |

**Atenção:** o 20Y e o 30Y só existem a partir de 1981 e 1985. O período próprio deles é quase todo o bull market, o que infla seu E[XR] e seu Sharpe "full" em relação às maturidades com histórico desde 1961.

### 4.5 Diversificação (critério E2)

**Correlação com ações:**
- período completo: de +0,06 a +0,13 até o 20Y; 30Y −0,04;
- por década: **+0,2 a +0,3 nos anos 1960–90**, **−0,3 a −0,5 nos anos 2000–2010**, **+0,14 a +0,29 desde 2020**;
- com CPI acima de 5% a/a (dado conhecido na época): correlação de +0,27 a +0,37 e E[XR] negativo (10Y −1,9% a.a., 30Y −4,5% a.a.).

**Episódios, XR acumulado com vol de 5% (N-D):**

| Episódio | Classe* | 2Y | 5Y | 10Y | 30Y | Ações |
|---|---|---|---|---|---|---|
| 2000–2002 | G | +42% | +29% | +19% | +10% | −43% |
| GFC 2007-08→2009-03 | G | +25% | +21% | +15% | +12% | −44% |
| Covid 2020-02→04 | G | +11% | +7% | +7% | +6% | −10% |
| Volcker 1979-10→1982-08 | I | −16% | −19% | −21% | n/d | −8% |
| 1994 | I | −11% | −11% | −10% | −9% | −7% |
| 2022 | I | −24% | −18% | −15% | −13% | −19% |

\* Classe G (crise de crescimento) ou I (choque de inflação/juros): rótulo **atribuído depois do protocolo** (registro X5), pela origem macro do choque.

**Outros resultados:**
- **Recessões NBER (média anualizada, N-D):** 2Y +10,8%, 5Y +6,2%, 30Y +3,9%, contra cerca de +1% nos meses de expansão.
- **Nos 10% piores meses de ações:** o XR médio dos bonds com vol de 5% é ≈ 0 em quase todos os vencimentos (30Y +0,6%/mês, p = 0,11). A proteção aparece em recessões prolongadas, não em quedas de um mês.
- **Veredito E2(b):** todos os vencimentos passam, pela via "retorno positivo nos 3 episódios G". Nenhum passa pela correlação no período completo, exceto o 30Y.

### 4.6 Auditoria de vieses e dependência de regime

| Teste | Resultado |
|---|---|
| **Janelas com yield inicial ≈ final** (todas as janelas ≥ 10 anos com \|Δy10\| ≤ 25 bp; 3.731 janelas, 236 inícios distintos, 1971–2026; fortemente sobrepostas) | XR **bruto** positivo em 100% das janelas: 5Y mediana +1,6% a.a. (mín. +0,8%); 10Y +2,1% (mín. +1,4%). **Líquido mensal:** 5Y positivo em 86%, 10Y em 51% |
| **Quebra estrutural na média** (Andrews sup-Wald, 15% de trimming, p por bootstrap) | Quebra estimada em **1981-10** nos dois vencimentos. 5Y: −1,6% → +2,7% a.a. (p = 0,04). 10Y: −4,7% → +3,9% (p = 0,06) |
| **Diagnóstico excluindo o bull market** 1981-10→2020-07 (exploratório) | Bruto: 5Y −1,9% a.a.; 10Y −4,9% a.a. |
| **Subperíodos recentes** (bruto, a.a.) | 2015→: 5Y −0,4%, 10Y −0,7%, 30Y −1,7%. 2020→: 5Y −1,7%, 10Y −2,8%, 30Y −6,0% |
| **Janelas móveis, líquido** (% de janelas com XR > 0) | 1 ano ≈ 50%; 10 anos: 5Y 63%, 10Y 76%, 30Y 89%; 20+ anos: 74–100%. Em janelas não sobrepostas, o n é minúsculo (de 1 a 6 janelas de 10+ anos) |
| **Extremos** (sem 1% de cada cauda; winsorização) | P1/P2 praticamente inalterados |
| **Blocos do bootstrap** (6, 12, 24, 60) | P5 p = 0,022–0,028; P6 p = 0,011–0,014. IC 90% do E[XR] líquido contém 0 em todos os blocos |
| **ACM 10Y** (modelo) | Média +1,42% 1961→; +0,18% 2010→; 0,63% em 2026-11 |
| **Carry C por bloco** (5Y) | dev +0,76%, val +2,05%, test +1,37% a.a. (positivo nos 3) |

### 4.7 Classificação da evidência (critérios do §14.4 aplicados como escritos)

| H | Oficial (líquido, mensal) | Grade de robustez | Comentário |
|---|---|---|---|
| H1a | **Fraca** (sinal correto, sem significância, bloco dev negativo) | **Moderada** (bruto/Q/S/A: p < 10% sem Holm, 2/3 blocos, material) | **Não refutada**. Não chega a "forte" por Holm e pelo bloco dev negativo |
| H1b | **Forte** (P3 após Holm, 3/3 blocos, material) | idem | Ressalva: C supõe curva constante (passeio aleatório dos yields) |
| H2 | **Moderada** (p = 0,04 sem Holm, inclinação < 0 em val e test) | idem | Inclinação no test ≈ 0 (−0,0000025) |
| H3 | **Moderada** (p = 0,02 sem Holm; Δ ≈ 0,18, material) | Estável nos blocos do bootstrap | |
| H4 | Condição de refutação **não** atingida: o longo não foi melhor; nos pontos, foi pior | — | Compatível com H4 |
| H5 | **Moderada** (P9 p = 0,015; P8 p = 0,10; padrão de sinais esperado) | — | |
| H6 | (i) diferenças entre regras de 0–9 bp/ano: algumas acima do limiar de 3 bp; (ii) **refutada em 4 de 5 contratos** (ranking persistente, Spearman 0,65–1,0); (iii) **confirmada**: A2 não é dominada por nenhuma regra em todos os blocos com mecanismo verificado | — | Ver §4.8 |
| H8 | **Adiada** (exige CTD e preços cash) | Comparação exploratória: futuro abaixo do sintético em 16 de 17 pares | Magnitude depende do vencimento usado na comparação |

### 4.8 Camada C — futuros (2010-06→2026-11)

**Construção**
- Contratos individuais, sem série *back-adjusted*.
- Retorno diário = Δsettlement / settlement anterior do contrato em carteira. Na rolagem, o P&L do contrato antigo vai até o settlement e o do novo parte dele, sem salto de nível (teste A-ROLL).
- FPD/FND calculados pela regra CBOT sobre o calendário efetivo de pregões. O Rulebook não foi conferido (site da CME bloqueado).
- Blocos pré-registrados para a Camada C: dev 2010–15, val 2016–20, test 2021→. Foram abertos de uma vez, porque não havia escolha a fazer (a regra A2 já estava fixada).

**Retorno dos futuros (A2, líquido de custos, excesso sobre o caixa, % a.a.)**

| | ZT | ZF | ZN | TN | ZB | UB |
|---|---|---|---|---|---|---|
| total | −0,33 | +0,07 | +0,52 | −1,43 (2016→) | +1,11 | +0,60 |
| 2010–15 | +0,58 | +2,35 | +3,71 | — | +5,62 | +7,16 |
| 2016–20 | +0,44 | +1,56 | +2,60 | +3,11 | +5,18 | +6,49 |
| 2021→ | −1,84 | −3,35 | −4,24 | −5,26 | −6,58 | −10,56 |
| Sharpe total | −0,25 | 0,02 | 0,10 | −0,21 | 0,11 | 0,05 |

- **Duration efetiva** (regressão semanal no yield GSW): ZT 1,9; ZF 4,1; ZN 6,2; TN 8,2; ZB 12,1; UB 16,0.
- **Riscos operacionais:** zero eventos de risco de entrega em 7 regras × 6 contratos; nenhum settlement faltante.

**Custos de rolagem observados (bid-ask por minuto, 14–19h UTC, no dia A2)**
- Meio spread do calendar spread: 0,125 a 0,5 tick de outright, dependendo do contrato.
- Custo por ano, incluindo taxas: **2,0–3,0 bp do nocional**. O pré-registrado era 1,6–3,7 bp.
- Rolar pelas duas pernas separadas custa 0,3–2,3 bp a mais por rolagem. Confirma a execução via spread (regra D).

**Capacidade (US$ 100 mi, DV01 equivalente a 100% do NAV no 10Y, por contrato)**
- Mediana: 0,03–0,12% do OI e 0,2–1,4% do volume médio das duas pernas na janela.
- 1 alerta em 368 rolagens: o TN em 2016, recém-lançado, chegou a 5,4% do volume.

**Critério E2 de implementação** (custo anual < 10% do E[XR] em N-D)
- Com o E[XR] de longo prazo da Camada B, o custo de rolagem em N-D fica entre 0,9 bp (UB) e 7,7 bp (ZT), ou seja, **0,6–4,9% do E[XR]**. **Passa.**

**H6 (regras de rolagem)**
- B1 e B2 (gatilhos de liquidez) **nunca dispararam** na janela FPD−15…FPD−3. O OI e o volume só migram 1–2 dias antes do FPD, então elas viram A3.
- **Ordem sistemática: rolar mais cedo rendeu mais.**
  - A3 ficou abaixo de A2 em 2,6–9,4 bp/ano por DV01 equivalente a 10Y. Significativo após Holm em ZF, ZN e UB.
  - A1 ficou acima de A2 em ZF (3,5 / 7,4 / 5,8 bp nos três blocos) e em UB (2,0 / 2,9 / 3,3).
- O ranking das regras persistiu entre blocos, contra o esperado em H6(ii).
- A condição de invalidação H6(g) (≥ 3 bp em todos os blocos **e** mecanismo identificado) só tem a parte de magnitude atendida, e só no ZF. **A2 mantida**; o achado é exploratório (X9).
- Mecanismos candidatos, não verificados: pressão do fluxo de rolagem concentrado perto do FPD; variação do valor da opção de entrega; trocas de CTD.

**Futuro × sintético GSW de mesma duration (EXPLORATÓRIO; não substitui o H8)**
- O XR mensal do futuro ficou abaixo do sintético escalado pela duration efetiva em **16 de 17** pares contrato–vencimento.
- A magnitude é instável e depende do vencimento usado:

  | Contrato | Faixa (bp/ano) |
  |---|---|
  | ZT | −16 a −39 |
  | ZF | −3 a −46 |
  | ZN | −29 a −52 |
  | TN | −66 a −76 |
  | ZB | −4 a −54 |
  | UB | −170 a −190 |

- O financiamento não explica: EFFR − escada de T-bills dá ≈ +3 bp/ano.
- Explicações candidatas: futuro "caro" (basis trade, Barth & Kahn 2021); opção de entrega; descasamento entre o CTD e o ponto GSW; suavização da GSW.
- **Se um arrasto de dezenas de bp se confirmar com CTD**, ele sozinho reprovaria o critério de custo da E2 em vários contratos. Em N-D, o ZN ficaria em ~30–50 bp contra um E[XR] de ~130 bp.

---

## 5. Riscos metodológicos investigados

**Overfitting**
- Nenhum parâmetro foi otimizado. Maturidades, janelas, custos, normalizações, testes e α foram fixados antes dos dados.
- Os 72 testes e variantes executados estão em `outputs/tables/test_log.csv`, incluindo os desfavoráveis.
- Nenhuma estratégia foi *selecionada* entre variantes. Por isso o Deflated Sharpe não foi aplicado. Ele será obrigatório se, na fase de implementação, escolhermos entre vencimentos ou regras.
- **Risco residual:** a escolha do conjunto de testes e das expectativas foi feita por um autor que conhecia o padrão histórico (§2).

**Look-ahead**
- A curva GSW de t usa só preços de t.
- A escala N-D usa vol até t e é aplicada em t+1 (testado).
- O CPI é defasado 2 meses.
- A escada de caixa usa taxas da data de compra.
- **Não são point-in-time, mas são usados só como diagnóstico e nunca para posição:**
  - as datas NBER (anunciadas com meses de atraso);
  - os rótulos de episódio;
  - a classificação G/I.
- **Look-ahead de desenho:** a metodologia GSW (Svensson, filtros de títulos) foi definida em 2006 com conhecimento do histórico. Afeta a forma da curva, não o sinal dos retornos.

**Seleção de períodos**
- Início em 1961: limite de dados da GSW, não escolha. Na Camada A, não há dados gratuitos de 1926–1960 utilizáveis (E3).
- Reportamos subperíodos fixos, todas as janelas móveis, todas as janelas de yield constante e o diagnóstico sem o bull market. **O sinal do resultado depende do período**: negativo antes de 1981-10 e desde 2015; positivo em 1981–2014.
- O 20Y e o 30Y têm amostra só pós-1981, o que é um viés de amostra contra o curto nas comparações de nível.

**Dependência de regime**
- É o risco dominante.
- Há uma quebra estimada em 1981-10, que coincide com o pico dos juros.
- A correlação ação–bond muda de sinal com o regime de inflação.
- Choques de inflação (1979–82, 1994, 2022) produzem perdas simultâneas de bonds e ações.
- A amostra contém **um** ciclo secular completo de alta e queda de juros. O número efetivo de observações independentes sobre o prêmio de longo prazo é pequeno (≈ 5–6 décadas).

**Correções feitas depois de ver resultados**

Todas foram bugs de implementação, cobertas por teste e registradas em `protocol_amendments.md`:

| Registro | Bug | Efeito no resultado |
|---|---|---|
| X1 | Custo dentro da surpresa | Tirou a rejeição espúria de P9 (**desfavorável** à tese) |
| X3 | Datas desalinhadas com KF (238 meses perdidos) | Ver X4 |
| X4 | Unidade de tempo na escala N-D | Inverteu o ponto estimado de P7 (**desfavorável** ao longo como hedge) |

As correções não tiveram direção sistemática a favor da tese.

---

## 6. O que os dados dizem (resumo factual, sem interpretação)

1. O carry + rolldown dos Treasuries 2–30Y foi positivo em média e nos três blocos. É a única hipótese confirmada após a correção por múltiplos testes.
2. O retorno excedente bruto foi ≈ +1,4% (5Y) e +2,3% (10Y) ao ano no período completo. Ele não é estatisticamente distinguível de zero após Holm. Com o custo de transação pré-registrado (renovação mensal), cai para ≈ 0.
3. O retorno realizado tem uma quebra em 1981 (negativo antes, positivo depois) e foi negativo de 2015 a 2026.
4. Em janelas de ≥ 10 anos em que o yield de 10 anos terminou onde começou, o retorno bruto foi positivo em todas.
5. Por unidade de risco, maturidades mais curtas tiveram Sharpe maior (não significativo após Holm).
6. Os Treasuries subiram nas três crises de crescimento do período e caíram junto com ações nos choques de inflação. Com vol de 5%, o curto teve mais ganho nas crises e mais perda nos choques de inflação.

---

## 7. Interpretações POSTERIORES (formuladas depois de ver os resultados; não foram pré-registradas)

- **I-1.** O prêmio bruto parece ser majoritariamente carry (C ≈ XR no período completo; S ≈ 0). Isso sugere que o "prêmio estrutural", se existe, é o carry ex ante, e que o resultado realizado de cada década é dominado por surpresas de inflação e política.
  - *Contra:* a média de C é tautologicamente positiva quando a curva é positivamente inclinada. Ela só vira prêmio se os yields não subirem, em média, o suficiente para anulá-la, e foi exatamente o que aconteceu antes de 1981.
- **I-2.** O resultado de janelas com yield constante é a melhor evidência disponível contra a crítica de que "é só a queda secular dos juros".
  - *Contra:* as janelas são sobrepostas e cobrem praticamente o mesmo ciclo; não são 3.731 observações independentes.
- **I-3.** Os Treasuries nominais são hedge de choques de **crescimento**, não de choques de **inflação**. Para um fundo *All Weather*, isso implica que a perna de inflação tem de vir de outro ativo, e que a alavancagem deve ser dimensionada supondo correlação positiva com ações (stress tipo 2022).
- **I-4.** O curto (2Y) protege mais por unidade de risco em crises de crescimento porque reage diretamente a cortes do Fed. Mas exige mais alavancagem (≈ 2,7× nocional para 5% de vol), perde mais em ciclos de alta e depende de espaço para cortes (limite inferior zero).
  - **Decisão do gestor:** manter o default da E1 (ZF/ZN/ZB-UB) e testar ZT só como variante **exploratória**.
- **I-5.** A classificação G/I dos episódios foi feita depois do protocolo. Um crítico pode argumentar que ela foi desenhada para que o critério E2 passe.
  - *Mitigação:* o complemento mecânico (todas as 8 recessões NBER cobertas) dá XR bruto do 5Y positivo em 7 de 8. A exceção é 1973–75, um choque de inflação dentro de recessão. Com vol de 5% (N-D), são 6 de 8 (1980 ≈ 0).

---

## 8. Limitações

1. **Os sintéticos não são negociáveis.** A GSW suaviza a curva e exclui *on-the-runs*. Não há bid-ask histórico de cash. Os custos são hipóteses redondas.
2. **Futuros só desde 2010.** O período tem dois regimes (2010–2020 favorável; 2021→ desfavorável). A amostra é curta demais para estimar prêmio, e por isso (E4) os futuros servem só para avaliar a implementação. **H8 (arrasto com CTD) está em aberto** e é a maior incerteza para a implementação 100% via futuros.
3. **Amostra curta para um prêmio de longo prazo**, com um único ciclo secular. O 30Y só tem 1985→.
4. **Viés de sobrevivência do país.** Os EUA são o mercado de bonds que "deu certo" (Dimson–Marsh–Staunton). Não há comparação internacional.
5. **Inferência:** HAC e bootstrap supõem estacionariedade, que a quebra em 1981 viola. Os blocos longos (60 meses) só mitigam parcialmente.
6. **Datas NBER** obtidas de fonte secundária (o site primário foi bloqueado); verificação pendente.
7. **Contaminação por conhecimento prévio** do autor (§2).
8. **Pendências:**
   - grade de robustez restante: benchmarks KF/EFFR/SOFR, B-DUR, B-ZERO, N-A/N-B/N-E, frequências de rebalanceamento, corte em 1981-10 como robustez formal;
   - stress tests da §12.4;
   - Camada A (JST);
   - H8 com CTD (Bloomberg ou cesta entregável + GSW, conforme o protocolo).

---

## 9. Conclusões provisórias (com grau de confiança)

| Afirmação | Confiança | Base |
|---|---|---|
| A curva de Treasuries oferece carry + rolldown positivo em média | Alta | P3, 3 blocos, 1961–2026 |
| Esse carry se converteu em retorno excedente positivo no longo prazo | **Média-baixa** | Bruto p ≈ 0,02 sem Holm; não sobrevive a Holm; depende de 1981–2014; negativo antes e depois |
| A tese "prêmio estrutural robusto" está demonstrada | **Não** | O resultado oficial é Fraca; a robustez é Moderada |
| A tese foi refutada | **Não** | A condição de refutação de H1a não foi atingida; janelas com yield constante foram positivas |
| Os Treasuries diversificam ações | **Depende do regime** | Sim em crises de crescimento (3/3); não em choques de inflação; correlação positiva desde 2022 |
| O extremo longo merece sobrepeso | **Não há evidência** | P5, P6 e P7 apontam o contrário, sem significância |
| Implementável via futuros com custo de transação baixo e capacidade folgada | **Alta** | Rolagem de 2–3 bp/ano observada; < 2% do OI; 0 eventos de entrega |
| O futuro entrega o mesmo XR que o cash de mesmo risco | **Dúvida relevante** | Exploratório: futuro abaixo em 16 de 17 pares, magnitude instável; H8 pendente |
| A regra de rolagem pré-registrada (A2) é adequada | **Média-alta** | Não dominada; rolar tarde custa; rolar mais cedo (A1) pode render 3–7 bp em ZF/UB (exploratório) |

**O que refutaria a tese daqui para frente (critérios para o futuro):**
- arrasto de futuros vs. cash maior que o prêmio esperado líquido (H8);
- persistência de correlação positiva com ações por um regime inflacionário prolongado, como nos anos 1970 (sem valor de diversificação **e** prêmio realizado negativo);
- term premium de modelo (ACM/KW) persistentemente ≤ 0.

---

## 10. Perguntas para o revisor independente

1. O custo de renovação mensal (§6.3) é um erro de desenho do protocolo ou um teste legítimo? Manter o oficial "líquido mensal" é conservadorismo correto ou rigidez que esconde a resposta relevante (custo via futuros)?
2. As janelas com yield inicial ≈ final são um teste válido contra a crítica do "bull market secular"? Como tratar a sobreposição para obter uma inferência honesta?
3. A quebra em 1981-10 invalida a ideia de um prêmio estacionário? Faz sentido falar em prêmio "estrutural" com um único ciclo secular na amostra?
4. A classificação G/I dos episódios é defensável ou está contaminada? Que regra mecânica você usaria?
5. Há algum vazamento de informação futura que não identificamos (por exemplo, na metodologia GSW, na escada de caixa ou na escala N-D)?
6. A conclusão "hedge de crescimento, não de inflação" é robusta ou é efeito de uma amostra com poucos episódios (3 G e 4–5 I)?
7. O arrasto exploratório futuro × sintético (§4.8) é real, ou é artefato de comparar o CTD com um ponto da curva GSW? Que desenho você usaria para isolá-lo sem dados de repo e de CTD?
8. O padrão "rolar mais cedo rende mais" (H6) é plausível como prêmio de pressão de fluxo, ou é ruído com poucas rolagens (65 por contrato)?
9. Dado tudo isso, uma alocação estrutural em Treasuries nominais num fundo *All Weather* se justifica pelo prêmio, pela diversificação ou por nenhum dos dois?

---

## 11. Reprodução

```bash
cd research/001_treasury_duration/src
pip install -r ../requirements.txt
python -m td.download && python -m td.download_extra   # dados públicos, manifesto SHA-256
python -m td.build_layer_b
python -m td.validate
python -m td.run_primary && python -m td.run_primary gross
python -m td.robust_renewal
python -m td.diversification && python -m td.chart_div
python -m td.bias_audit
# Camada C (exige uma API key própria da Databento; ~US$ 25 em dados; os dados não podem ser redistribuídos)
python -m td.futures_data && python -m td.futures_bbo download
python -m td.futures_series && python -m td.futures_analysis && python -m td.futures_costs
cd .. && python -m pytest tests
```

**Documentos:**
- `research_protocol.md` (protocolo completo);
- `protocol_amendments.md` (todas as emendas, correções e decisões);
- `literature_review.md` (referências com DOI verificado);
- `data_inventory.md`.

**Tabelas** em `outputs/tables/`: `primary_tests_*`, `robust_renewal`, `div_*`, `audit_*`, `fut_*`, `h6_*`, `roll_*`, `test_log`. Só agregados; os dados brutos licenciados da Databento não estão no repositório.
