# Rastro Unidade

**O teste final leu um MAC já visto na montagem. É a mesma unidade ou uma etiqueta vinculada a dois produtos?** Esta demonstração de rastreabilidade cruza os eventos de produção, preserva a leitura original e entrega uma fila de exceções com lote, linha e etapa. Os identificadores são fictícios.

## Experimente

Na raiz do projeto, com Python 3.10 ou superior:

```bash
python -B rastrear.py
python -B -m unittest discover -s testes -v
```

O primeiro comando lê [11 eventos de exemplo](dados/leituras.csv) e gera `excecoes.csv`. **Sete eventos exigem revisão**. A versão de referência permite [conferir as exceções sem instalar Python](dados/excecoes_exemplo.csv). Para processar outro lote, use `--entrada caminho.csv --saida relatorio.csv`.

| Caso | Decisão e evidência |
| --- | --- |
| E01–E03, mesma unidade em três etapas | Os três formatos de MAC convergem para o mesmo endereço e o mesmo serial. O histórico preserva as três leituras. |
| E04 e E05, lotes L-01 e L-02 | Um MAC aparece em dois seriais. As duas pontas do conflito entram no relatório, inclusive a leitura mais antiga. |
| E06 e E07, serial SIM-0004 | O mesmo serial aparece com dois endereços. A revisão pode localizar as etapas de montagem e teste. |
| E08, E09 e E11 | MAC malformado, serial ausente e MAC ausente recebem motivos próprios. |

## Regras e interpretação

O contrato considera uma interface por unidade e seriais sensíveis a maiúsculas. O [leitor Python](rastrear.py) aceita MAC com seis octetos separados por dois-pontos ou hífens, três grupos de quatro dígitos separados por pontos ou 12 hexadecimais contínuos. Guarda os campos originais ao lado dos normalizados. O arquivo deve ter o cabeçalho do exemplo. Um identificador de evento duplicado interrompe a carga.

O [SQL](sql/excecoes.sql) identifica pares distintos antes de agrupar por MAC ou serial. Em seguida volta às leituras para recuperar a evidência de cada etapa. Um evento pode ter vários motivos. O total para revisão conta cada evento uma vez. A análise cobre os lotes presentes no CSV de entrada. Para investigar conflitos entre dias, inclua o histórico correspondente.

A fila orienta a investigação: uma troca de placa autorizada ou um equipamento com múltiplas interfaces exige uma regra de negócio própria. A decisão de liberar a unidade cabe à equipe de qualidade.
