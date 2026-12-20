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

## Aprovação

- [ ] Protocolo aprovado pelo gestor em: ____ (data), commit: ____
