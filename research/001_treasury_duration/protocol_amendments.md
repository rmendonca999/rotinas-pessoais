# Registro de alterações do protocolo — Research 001

Regras:
- Toda alteração do `research_protocol.md` ou de `configs/protocol_v1.yaml` **após a aprovação** é registrada aqui.
- Cada registro traz: data, versão, motivo, e se foi feita **antes** ou **depois** de observar resultados.
- Alterações feitas depois de observar resultados são sempre classificadas como **EXPLORATÓRIAS**.
- Nenhuma alteração é silenciosa.

| # | Data | Versão | Seção | Alteração | Motivo | Antes/depois de resultados | Classificação | Commit |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-20 | 1.0-draft | — | Criação do protocolo | — | Antes (nenhum backtest executado) | — | (este commit) |

## Reformulações já embutidas na versão 1.0-draft (feitas antes de qualquer resultado)

1. **H1 dividida em H1a (realizado) e H1b (ex ante).** O prêmio esperado não é observável.
2. **H2 e H3 separadas** em “por DV01” e “por volatilidade”. A volatilidade dos yields varia com a maturidade.
3. **H8 adicionada** (arrasto futuros vs. cash). Mecanismo do basis trade (Barth & Kahn 2021); responde à pergunta (g) do mandato.
4. **Âncora da rolagem: First Position Day** em vez do First Notice Day. O processo de entrega da CBOT atribui notificações aos comprados a partir do dia seguinte ao FPD.
5. **H7 classificada como exploratória**, com mecanismo explícito (posicionamento TFF × desvio do spread calendário em relação ao carry).

## Emendas de aprovação — 2026-12-20, ANTES de qualquer resultado (não são exploratórias)

| # | Emenda | Seções afetadas |
|---|---|---|
| E1 | O gestor aceita de antemão o default de risco igual entre os futuros líquidos intermediários e longos (ZF, ZN, ZB/UB) caso os vencimentos não se diferenciem. Consequência: o esforço vai para existência do prêmio, diversificação e implementação, e não para uma disputa fina entre vencimentos. Os testes P4–P6 são mantidos (baratos), mas não decidem a alocação sozinhos | §14.5(2) |
| E2 | Critério de entrada no universo deixa de ser “prêmio provado (evidência ≥ moderada)” e passa a ser “prêmio esperado plausivelmente ≥ 0 (H1 não refutada) **e** valor de diversificação” | §14.5(1) |
| E3 | Sem compra de dados para a Camada A (CRSP, DMS, CFI/SBBI). Usar fontes gratuitas e os números publicados de CFI como validação | §5.1, `data_inventory.md` §2 |
| E4 | Futuros: Databento (desde 2010) apenas para implementação (rolagem, custos, aderência ao cash), **não** para estimar prêmio. Orçamento autorizado; compra não autorizada. H8 adiada até haver Bloomberg | §§3 (H8), 5, 7 |
| E5 | H7 (prêmio de timing de rolagem) removida do escopo. Regra de rolagem primária A2 confirmada | §3 (H7), §8 |

Outras decisões: NAV de referência único de US$ 100 mi.

## Aprovação

- [x] Protocolo aprovado pelo gestor em 2026-12-20, com as emendas E1–E5. Commit: ver o commit “Research 001: protocolo v1.0 aprovado” no histórico do branch.

## Registro de execução (correções de código, sem mudança de protocolo)

| # | Data | O quê | Efeito | Classificação |
|---|---|---|---|---|
| X1 | 2026-12-20 | Bug: na versão líquida, o custo de transação entrava em S (= XR líquido − C). Corrigido: S é sempre bruto (XR bruto − C); o custo é uma linha separada da atribuição | P8/P9 líquidos passam a ser iguais aos brutos. P9 líquido ia de p = 8,7e-9 (artefato) para p = 0,015; deixa de rejeitar após Holm | Correção de implementação; o protocolo não muda |
| X2 | 2026-12-20 | Robustez B-REN-Q/S/A (§6.2, pré-registrada) executada para 2, 5, 10, 20 e 30Y, bruto e líquido | Ver `outputs/tables/robust_renewal.csv`. O custo da renovação mensal (§6.3 aplicado a cada mês) consome 1,3–1,7% a.a. no 5–30Y e domina o resultado líquido dos testes P1/P2 | Robustez pré-registrada (não exploratória) |
| X3 | 2026-12-20 | Bug: a série mensal da Camada B era rotulada pelo último dia com curva GSW. Em 238 de 785 meses, esse dia não é o fim do mês civil, e o merge com Ken French descartava esses meses | P7 passou de n = 300 para n = 431 meses; validação de caixa vs. KF passou de 547 para 784 meses. Correção: rótulo = fim do mês civil; datas de apreciação mantidas para a série diária | Correção de implementação |
| X4 | 2026-12-20 | Bug: no caixa diário, a diferença de datas misturava µs e ns (pandas 3). Isso distorcia a vol diária e a escala N-D (escala ≈ igual para todas as maturidades). Novo teste `test_daily_xr_compounds_to_monthly_xr` | P7 oficial (líquido): antes 30Y > 5Y em meses ruins (p = 0,07); depois **5Y > 30Y**, diferença −0,29%/mês, p = 0,22. Não rejeita, antes nem depois | Correção de implementação |
| X5 | 2026-12-20 | Fase E2(b): os episódios da §12.1 foram classificados em G (crise de crescimento/financeira: 2000–02, GFC, Covid) ou I (choque de inflação/juros), pela origem macro do choque. O protocolo não trazia essa classificação. Ela foi feita nesta fase, depois dos testes primários e antes de olhar o retorno dos títulos por episódio. Complemento mecânico: recessões NBER | `div_episodes.csv`, `div_recessions.csv` | Decisão de execução declarada (rótulos pós-protocolo) |
| X6 | 2026-12-20 | Datas NBER codificadas à mão: nber.org e FRED estão bloqueados (403); conferidas na lista da Wikipedia (oldid 1388445947). CPI-U via API do BLS; out/2025 não foi publicado e o valor anterior é carregado (ffill) | `td/diversification.py` | Pendência: conferir NBER na fonte primária |
| D1 | 2026-12-20 | Decisão do gestor (pós-resultado): manter o resultado oficial como registrado (líquido, renovação mensal: P1/P2 não significativos). A classificação da evidência usa a grade de robustez (§14.4) e a decisão de implementação usa o custo de futuros | Nenhuma mudança no protocolo | Registro de decisão |
| X7 | 2026-12-20 | Camada C executada com Databento (GLBX.MDP3, 2010-06→2026-11). O gestor autorizou o uso do crédito gratuito: núcleo ≈ US$ 1,85 + bbo-1m nas janelas de rolagem US$ 22,83. Os três blocos (dev 2010–15, val 2016–20, test 2021→) foram abertos de uma vez. Não houve escolha a fazer no dev: a regra A2 já estava fixada (E5), e as 7 regras pré-registradas foram calculadas e reportadas inteiras | `fut_*.csv`, `h6_*.csv`, `roll_*.csv` | Execução pré-registrada |
| X8 | 2026-12-20 | Ajustes de implementação na Camada C: (i) TN de 2010–12 (meses G/K/Q/X) é outro produto e foi excluído; o Ultra 10Y começa em TNH6; (ii) chave do contrato = instrument_id, porque o raw_symbol se repete a cada década; (iii) listagens duplicadas sem volume foram descartadas; (iv) dias úteis = dias com settlement de ZN; FPD/FND pela regra CBOT (Rulebook não conferido; site da CME bloqueado); (v) a regra E (contínuo CME) não foi feita, por falta de dados | `td/futures_data.py` | Correções/limitações declaradas |
| X9 | 2026-12-20 | Achado H6: B1/B2 **nunca dispararam** na janela FPD−15…FPD−3. O OI e o volume só migram 1–2 dias antes do FPD, então B1 = B2 = A3. Ranking das regras persistente (Spearman dev→val 0,65–1,0 em 4 de 5 contratos; H6(ii) esperava ≤ 0,5). Rolar mais cedo rendeu mais: A1 > A2 > A3. O ZF atende magnitude ≥ 3 bp/ano e sinal estável nos 3 blocos (A1 vs. A2), mas não há mecanismo verificado (H7 foi removida pela E5), então H6(g) não se completa. **A2 mantida.** Qualquer mudança para A1 seria exploratória | `h6_rules.csv` | Interpretação pós-resultado (exploratória) |
| X10 | 2026-12-20 | Aderência futuro × sintético GSW de mesma duration (exploratório; **não é H8**). O futuro rendeu menos em 16 de 17 pares contrato–vencimento sintético, mas a magnitude depende do vencimento usado na comparação (ex.: ZF de −3 a −46 bp/ano; UB de −170 a −190). H8 continua adiada: exige CTD e preços cash (E4) | `fut_vs_synthetic*.csv` | Exploratório |
