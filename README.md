# Rastro Unidade

**Duas etiquetas mostram o mesmo endereço de rede. A equipe leu o mesmo aparelho duas vezes ou cadastrou dois aparelhos com o mesmo endereço?** O número de série identifica o aparelho. O MAC identifica sua conexão de rede. Neste exemplo, cada aparelho tem uma conexão. O programa acompanha esse par de códigos da montagem ao teste e aponta o que precisa de revisão.

[Abra o relatório de exemplo](dados/excecoes_exemplo.csv) e procure **E04** e **E05**. O mesmo MAC aparece em dois números de série, em lotes diferentes. Já o aparelho **SIM-0001** aparece três vezes nos [registros de produção](dados/leituras.csv): ele passou por três etapas com o mesmo par de códigos. As leituras são fictícias.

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

Nesta demonstração, letras maiúsculas e minúsculas contam como caracteres diferentes no número de série. O [programa em Python](rastrear.py) reconhece o mesmo MAC escrito com dois-pontos, hífens, pontos ou sem separador. Ele guarda tanto a leitura original quanto a escrita padronizada para que você possa conferir a etiqueta. O arquivo deve ter o cabeçalho do exemplo. Se dois registros tiverem o mesmo código de evento, a leitura para e indica o erro.

A [consulta ao banco de dados, escrita em SQL](sql/excecoes.sql), faz duas perguntas. O mesmo endereço aparece em mais de um aparelho? O mesmo aparelho aparece com mais de um endereço? Quando encontra um conflito, traz as leituras das etapas envolvidas. Uma leitura pode aparecer no relatório por dois motivos, mas conta apenas uma vez no total para revisão. Para comparar lotes de dias diferentes, inclua as leituras desses dias no arquivo de entrada.

A equipe usa a lista para decidir o que investigar. Um técnico pode, por exemplo, ter trocado a placa de rede com autorização. Nesse caso, é preciso conferir o histórico da troca antes de decidir se o aparelho pode ser liberado. Equipamentos com mais de uma conexão de rede precisam de uma regra própria.
