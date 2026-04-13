[![Review Assignment Due Date](https://classroom.github.com/assets/deadline-readme-button-22041afd0340ce965d47ae6ef1cefeee28c7c493a6346c4f15d667ab976d596c.svg)](https://classroom.github.com/a/MwqD5syC)
# [TADS][IC] Projeto TSP + AG

Projeto da disciplina de Inteligencia Computacional com foco na resolucao do Problema do Caixeiro Viajante (TSP) por meio de um algoritmo genetico, usando instancias da TSPLIB.

## Visao geral

O projeto foi organizado em tres modulos principais:

- `Instancia.py`: leitura das instancias TSPLIB e calculo de distancias/fitness.
- `AlgoritmoGenetico.py`: implementacao do algoritmo genetico.
- `Experimentos.py`: rotina de experimentos, ajuste de parametros, execucoes repetidas e geracao de artefatos.

O repositorio ja contem:

- suporte a instancias por coordenadas e por matriz explicita;
- suporte aos formatos `EUC_2D`, `EUC2D` e `EXPLICIT`;
- suporte aos formatos `FULL_MATRIX`, `LOWER_DIAG_ROW`, `LOWER_ROW`, `UPPER_DIAG_ROW` e `UPPER_ROW`;
- algoritmo genetico funcional para o TSP;
- resultados da validacao inicial em `docs/teste`;
- resultados da bateria completa com 30 instancias em `docs/final`.

## Estrutura do repositorio

```text
.
|-- AlgoritmoGenetico.py
|-- Experimentos.py
|-- Instancia.py
|-- README.md
|-- docs/
|   |-- final/
|   `-- teste/
`-- instances/
    |-- solutions
    `-- *.tsp
```

## Modelagem do problema

Cada solucao do TSP e representada como uma permutacao das cidades. Exemplo:

```text
[3, 0, 4, 1, 2]
```

O fitness de uma rota corresponde ao custo total do ciclo fechado, incluindo o retorno da ultima cidade para a primeira.

Formula usada:

```text
erro = ((fitness - limite) / limite) * 100
```

Onde:

- `fitness` e o custo da rota encontrada;
- `limite` e a melhor solucao conhecida, obtida de `instances/solutions`.

## Leitura das instancias

O modulo `Instancia.py` suporta:

- instancias `EUC_2D` e `EUC2D`, com distancia euclidiana arredondada;
- instancias `EXPLICIT` com reconstrucoes de matriz simetrica;
- leitura dos limites conhecidos a partir do arquivo `instances/solutions`.

Checagens basicas usadas no projeto:

- `gr17.tsp`
- `brazil58.tsp`
- `swiss42.tsp`

Essas instancias foram usadas para validar rapidamente se a leitura dos formatos principais estava correta.

## Algoritmo genetico implementado

O modulo `AlgoritmoGenetico.py` usa:

- populacao inicial aleatoria;
- selecao por torneio;
- cruzamento OX;
- mutacao por troca de duas posicoes;
- elitismo simples;
- parada por numero fixo de geracoes.

### Parametros principais

- tamanho da populacao: `100`
- numero de geracoes: `200`
- tamanho do torneio: `3`

### Parametros avaliados

- taxa de mutacao: `0.05` e `0.10`
- taxa de cruzamento: `0.80` e `0.90`

## Metodologia experimental

O fluxo experimental foi dividido em duas partes:

### 1. Ajuste de parametros

O ajuste foi executado em 5 instancias:

- `gr17.tsp`
- `eil51.tsp`
- `st70.tsp`
- `rd100.tsp`
- `ch130.tsp`

Cada combinacao de parametros foi avaliada 30 vezes.

### 2. Execucao final

A configuracao campea do ajuste foi aplicada nas 30 instancias obrigatorias da disciplina, tambem com 30 repeticoes por instancia.

## Como executar

### Teste do carregamento

```powershell
.\.venv\Scripts\python.exe Instancia.py
```

### Exemplo isolado do algoritmo genetico

```powershell
.\.venv\Scripts\python.exe AlgoritmoGenetico.py
```

### Rotina de experimentos

```powershell
.\.venv\Scripts\python.exe Experimentos.py
```

## Dependencias

Para o algoritmo em si, foi usada apenas a biblioteca padrao do Python.

Para a geracao dos graficos, e necessario instalar `matplotlib`:

```powershell
pip install matplotlib
```

## Resultado do ajuste de parametros

Arquivo de referencia:

- `docs/final/fase4/resumo_por_config_global.csv`

Ranking final:

| Configuracao | Erro medio geral | Custo medio geral |
| --- | ---: | ---: |
| Mut:0.10-Cruz:0.90 | 104.569039 | 8817.466666 |
| Mut:0.10-Cruz:0.80 | 107.809497 | 9026.573333 |
| Mut:0.05-Cruz:0.90 | 115.425390 | 9329.740000 |
| Mut:0.05-Cruz:0.80 | 118.342283 | 9507.133333 |

Configuracao campea:

- `Mut:0.10-Cruz:0.90`

## Resultado final nas 30 instancias

Arquivo de referencia:

- `docs/final/fase5/tabela_final.csv`

Alguns resultados da rodada final:

| Instancia | Custo medio | Erro medio (%) |
| --- | ---: | ---: |
| gr17 | 2128.03 | 2.06 |
| gr21 | 3072.07 | 13.49 |
| gr24 | 1411.50 | 10.97 |
| eil51 | 632.73 | 48.53 |
| berlin52 | 10780.13 | 42.93 |
| st70 | 1319.20 | 95.44 |
| rd100 | 20934.93 | 164.66 |
| ch130 | 19072.43 | 212.15 |
| pr124 | 252827.57 | 328.30 |
| pr152 | 404209.13 | 448.59 |

A tabela completa com todas as instancias, minimos, maximos, medias e desvios padrao esta em:

- `docs/final/fase5/tabela_final.csv`

## Artefatos gerados

### Ajuste de parametros

- `docs/final/fase4/resultados_detalhados.csv`
- `docs/final/fase4/resumo_por_config_instancia.csv`
- `docs/final/fase4/resumo_por_config_global.csv`
- `docs/final/fase4/boxplots/`

### Execucao final

- `docs/final/fase5/resultados_detalhados.csv`
- `docs/final/fase5/tabela_final.csv`
- `docs/final/fase5/grafico_erro_medio.png`

### Validacao inicial preservada

- `docs/teste/fase4/`
- `docs/teste/fase5/`
