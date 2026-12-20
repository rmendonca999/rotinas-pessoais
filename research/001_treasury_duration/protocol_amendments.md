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
