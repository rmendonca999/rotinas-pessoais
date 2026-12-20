# Fundo Novo — Research 001: US Treasury Duration Risk Premium

**Status (2026-12-20):** protocolo v1.0 aprovado (emendas E1–E5). Camada B (sintéticos GSW 1961–2026) executada: testes primários, robustez de renovação, diversificação (E2) e auditoria de vieses. Camada C (futuros Databento 2010–2026) executada para implementação; H8 adiada. **Comece pela [síntese para revisão independente](reports/synthesis_for_independent_review.md).**

## Objetivo

Identificar quais exposições estruturais a Treasuries nominais dos EUA são fontes de prêmio de risco que reúnem três condições:
- economicamente fundamentadas;
- robustas;
- implementáveis com futuros CME.

O fundo de destino é multimercado, de filosofia All Weather e com alocação por risco.

**Não** é objetivo encontrar o melhor backtest.

## Documentos

| Arquivo | Conteúdo |
|---|---|
| [`research_protocol.md`](research_protocol.md) | Protocolo pré-registrado: hipóteses H1–H8, testes primários, regras de rolagem, normalizações, divisão cronológica e critérios de decisão |
| [`literature_review.md`](literature_review.md) | Revisão da literatura, com referências verificadas (DOI conferido via Crossref) |
| [`data_inventory.md`](data_inventory.md) | Diagnóstico de disponibilidade de dados por camada e especificação de exportação Bloomberg/Databento |
| [`protocol_amendments.md`](protocol_amendments.md) | Emendas, correções de implementação (X1–X6) e decisões do gestor |
| [`reports/synthesis_for_independent_review.md`](reports/synthesis_for_independent_review.md) | Síntese autossuficiente: metodologia, pré-registro vs. interpretações posteriores, resultados, vieses, limitações |
| [`configs/protocol_v1.yaml`](configs/protocol_v1.yaml) | Parâmetros pré-registrados, separados do código |

## Estrutura

```
research/001_treasury_duration/
    research_protocol.md     literature_review.md   data_inventory.md
    protocol_amendments.md   README.md
    configs/                 # parâmetros (YAML); contract_specs.yaml virá após conferência do Rulebook
    data/raw/                # fora do Git (licenças); apenas manifesto com hashes é versionado
    data/processed/          # fora do Git
    src/  tests/  notebooks/
    outputs/{tables,charts,roll_logs}/
    reports/
```

## Próximas fases (somente após aprovação)

Sequência na §18 do protocolo:
1. Especificações contratuais.
2. Download das fontes públicas, com manifesto e hashes.
3. Motor de precificação e testes de auditoria.
4. Camada B (desenvolvimento → validação → teste).
5. Camada C (depende dos dados de futuros).
6. Camada A (depende das licenças).
7. Atribuição, regimes e stress.
8. Red team e relatórios.

## Reprodução

Ainda não há código. Instruções completas serão adicionadas na fase de execução (`requirements.txt` e um comando por etapa).

## Política de dados

Ver `data_inventory.md` §7. Dados licenciados nunca são publicados no GitHub. Não há credenciais no repositório.
