# Notas do Lote 02

Esta é a implementação Python de referência. O contrato será refinado no lote de equivalência com Java. A importação aceita os cabeçalhos do workbook didático. O dataset de demonstração é sintético e não contém dados pessoais reais.

## Decisões
- SQLite simplifica a primeira execução.
- PostgreSQL permanece como banco de referência para orquestração.
- Recomendação publicada exige ao menos uma evidência.
- O scorecard rejeita pesos diferentes de 100%.
- A API não escolhe automaticamente um fornecedor ou cenário: calcula e organiza evidências para decisão humana.
