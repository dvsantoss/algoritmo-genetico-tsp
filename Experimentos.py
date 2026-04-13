import csv
import importlib
import os
import statistics
import time

from AlgoritmoGenetico import AlgoritmoGenetico
from Instancia import Instancia


NUM_REPETICOES = 30
TAMANHO_POPULACAO = 100
GERACOES = 200
TAMANHO_TORNEIO = 3
PASTA_SAIDA = "docs/final"

INSTANCIAS_AJUSTE = [
    "gr17.tsp",
    "eil51.tsp",
    "st70.tsp",
    "rd100.tsp",
    "ch130.tsp",
]

INSTANCIAS_FINAIS = [
    "gr17.tsp",
    "gr21.tsp",
    "gr24.tsp",
    "fri26.tsp",
    "dantzig42.tsp",
    "swiss42.tsp",
    "gr48.tsp",
    "hk48.tsp",
    "eil51.tsp",
    "berlin52.tsp",
    "brazil58.tsp",
    "st70.tsp",
    "eil76.tsp",
    "pr76.tsp",
    "rat99.tsp",
    "kroA100.tsp",
    "rd100.tsp",
    "eil101.tsp",
    "lin105.tsp",
    "pr107.tsp",
    "gr120.tsp",
    "pr124.tsp",
    "bier127.tsp",
    "ch130.tsp",
    "pr136.tsp",
    "pr144.tsp",
    "ch150.tsp",
    "kroA150.tsp",
    "kroB150.tsp",
    "pr152.tsp",
]
TAXAS_MUTACAO = [0.05, 0.10]
TAXAS_CRUZAMENTO = [0.80, 0.90]
LIMITES = Instancia.carregar_limites()


def importar_matplotlib():
    try:
        return importlib.import_module("matplotlib.pyplot")
    except ModuleNotFoundError as erro:
        raise ModuleNotFoundError(
            "matplotlib nao esta instalado. Rode 'pip install matplotlib'."
        ) from erro


def media(valores):
    return sum(valores) / len(valores)


def desvio_padrao(valores):
    if len(valores) < 2:
        return 0.0
    return statistics.stdev(valores)


def salvar_csv(caminho, colunas, linhas):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)

    with open(caminho, "w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=colunas)
        escritor.writeheader()
        escritor.writerows(linhas)


def validar_carregamento_basico():
    checagens = [
        ("gr17.tsp", 1, 0, 633),
        ("brazil58.tsp", 0, 1, 2635),
        ("swiss42.tsp", 0, 1, 15),
    ]

    for arquivo, i, j, valor_esperado in checagens:
        instancia = Instancia.importar_instancia(f"instances/{arquivo}")
        valor_lido = instancia.calcular_distancia(i, j)

        if valor_lido != valor_esperado:
            raise ValueError(
                f"Falha na leitura de {arquivo}: esperado {valor_esperado} e obtive {valor_lido}."
            )

    print("Validacao basica de carregamento concluida.")


def executar_repeticoes(problema, limite, taxa_mutacao, taxa_cruzamento):
    resultados = []

    for repeticao in range(NUM_REPETICOES):
        inicio = time.perf_counter()

        ag = AlgoritmoGenetico(
            instancia=problema,
            tamanho_populacao=TAMANHO_POPULACAO,
            taxa_mutacao=taxa_mutacao,
            taxa_cruzamento=taxa_cruzamento,
            geracoes=GERACOES,
            tamanho_torneio=TAMANHO_TORNEIO,
            semente=repeticao,
        )

        _, custo = ag.executar()
        erro = ((custo - limite) / limite) * 100
        duracao = time.perf_counter() - inicio

        resultados.append(
            {
                "Repeticao": repeticao,
                "Custo": custo,
                "Erro Percentual": round(erro, 6),
                "Tempo Segundos": round(duracao, 6),
            }
        )

    return resultados


def ajustar_parametros():
    resultados_detalhados = []
    resumo_por_instancia = []

    print("\n### FASE 4: AJUSTE DE PARAMETROS ###")

    for arquivo in INSTANCIAS_AJUSTE:
        problema = Instancia.importar_instancia(f"instances/{arquivo}")
        limite = LIMITES[problema.nome]
        print(f"\nInstancia: {arquivo} (dim={problema.dimension})")

        for taxa_mutacao in TAXAS_MUTACAO:
            for taxa_cruzamento in TAXAS_CRUZAMENTO:
                config_nome = f"Mut:{taxa_mutacao:.2f}-Cruz:{taxa_cruzamento:.2f}"
                rodadas = executar_repeticoes(
                    problema,
                    limite,
                    taxa_mutacao,
                    taxa_cruzamento,
                )

                custos = [linha["Custo"] for linha in rodadas]
                erros = [linha["Erro Percentual"] for linha in rodadas]
                tempos = [linha["Tempo Segundos"] for linha in rodadas]

                for linha in rodadas:
                    resultados_detalhados.append(
                        {
                            "Instancia": arquivo,
                            "Configuracao": config_nome,
                            **linha,
                        }
                    )

                resumo = {
                    "Instancia": arquivo,
                    "Configuracao": config_nome,
                    "Custo Medio": round(media(custos), 6),
                    "Erro Medio": round(media(erros), 6),
                    "Erro Minimo": round(min(erros), 6),
                    "Erro Maximo": round(max(erros), 6),
                    "Desvio Padrao Erro": round(desvio_padrao(erros), 6),
                    "Tempo Medio Segundos": round(media(tempos), 6),
                }
                resumo_por_instancia.append(resumo)
                print(
                    f"  {config_nome}: erro medio={resumo['Erro Medio']:.2f}% "
                    f"| custo medio={resumo['Custo Medio']:.2f}"
                )

    resumo_global = []
    for taxa_mutacao in TAXAS_MUTACAO:
        for taxa_cruzamento in TAXAS_CRUZAMENTO:
            config_nome = f"Mut:{taxa_mutacao:.2f}-Cruz:{taxa_cruzamento:.2f}"
            linhas = [
                linha for linha in resumo_por_instancia if linha["Configuracao"] == config_nome
            ]
            resumo_global.append(
                {
                    "Configuracao": config_nome,
                    "Erro Medio Geral": round(media([linha["Erro Medio"] for linha in linhas]), 6),
                    "Custo Medio Geral": round(media([linha["Custo Medio"] for linha in linhas]), 6),
                }
            )

    configuracao_campea = min(
        resumo_global,
        key=lambda linha: (linha["Erro Medio Geral"], linha["Custo Medio Geral"]),
    )

    print(
        "\nConfiguracao campea:",
        configuracao_campea["Configuracao"],
        f"| erro medio geral={configuracao_campea['Erro Medio Geral']:.2f}%",
    )

    return resultados_detalhados, resumo_por_instancia, resumo_global, configuracao_campea


def gerar_boxplots(resultados_detalhados):
    plt = importar_matplotlib()
    pasta_boxplots = os.path.join(PASTA_SAIDA, "fase4", "boxplots")
    os.makedirs(pasta_boxplots, exist_ok=True)

    configuracoes = [
        f"Mut:{taxa_mutacao:.2f}-Cruz:{taxa_cruzamento:.2f}"
        for taxa_mutacao in TAXAS_MUTACAO
        for taxa_cruzamento in TAXAS_CRUZAMENTO
    ]

    for arquivo in INSTANCIAS_AJUSTE:
        dados = []

        for configuracao in configuracoes:
            erros = [
                linha["Erro Percentual"]
                for linha in resultados_detalhados
                if linha["Instancia"] == arquivo and linha["Configuracao"] == configuracao
            ]
            dados.append(erros)

        plt.figure(figsize=(12, 6))
        plt.boxplot(dados, tick_labels=configuracoes, showfliers=True)
        plt.title(f"Box-plot do erro relativo - {arquivo}")
        plt.xlabel("Configuracoes")
        plt.ylabel("Erro relativo (%)")
        plt.xticks(rotation=45, ha="right")
        plt.tight_layout()
        plt.savefig(
            os.path.join(pasta_boxplots, f"boxplot_{arquivo.replace('.tsp', '')}.png"),
            dpi=200,
        )
        plt.close()


def executar_fase_final(configuracao_campea):
    resultados_detalhados = []
    tabela_final = []

    partes = configuracao_campea["Configuracao"].split("-")
    taxa_mutacao = float(partes[0].split(":")[1])
    taxa_cruzamento = float(partes[1].split(":")[1])

    print("\n### FASE 5: EXECUCAO FINAL ###")

    for arquivo in INSTANCIAS_FINAIS:
        problema = Instancia.importar_instancia(f"instances/{arquivo}")
        limite = LIMITES[problema.nome]
        rodadas = executar_repeticoes(
            problema,
            limite,
            taxa_mutacao,
            taxa_cruzamento,
        )

        custos = [linha["Custo"] for linha in rodadas]
        erros = [linha["Erro Percentual"] for linha in rodadas]

        for linha in rodadas:
            resultados_detalhados.append(
                {
                    "Instancia": arquivo,
                    **linha,
                }
            )

        tabela = {
            "Nome da Instancia": arquivo,
            "Custo Minimo": min(custos),
            "Custo Maximo": max(custos),
            "Custo Medio": round(media(custos), 6),
            "Erro Percentual Minimo": round(min(erros), 6),
            "Erro Percentual Maximo": round(max(erros), 6),
            "Erro Percentual Medio": round(media(erros), 6),
            "Desvio Padrao Erro": round(desvio_padrao(erros), 6),
        }
        tabela_final.append(tabela)
        print(f"{arquivo}: erro medio={tabela['Erro Percentual Medio']:.2f}%")

    return resultados_detalhados, tabela_final


def gerar_grafico_erro_medio(tabela_final):
    plt = importar_matplotlib()
    pasta_fase5 = os.path.join(PASTA_SAIDA, "fase5")
    os.makedirs(pasta_fase5, exist_ok=True)

    nomes = [linha["Nome da Instancia"].replace(".tsp", "") for linha in tabela_final]
    erros = [linha["Erro Percentual Medio"] for linha in tabela_final]

    plt.figure(figsize=(12, 6))
    plt.bar(nomes, erros)
    plt.title("Erro relativo medio na execucao final")
    plt.xlabel("Instancias")
    plt.ylabel("Erro relativo medio (%)")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(os.path.join(pasta_fase5, "grafico_erro_medio.png"), dpi=200)
    plt.close()


def main():
    print("\n### PREPARANDO OS EXPERIMENTOS ###")
    print(f"Repeticoes por configuracao: {NUM_REPETICOES}")

    validar_carregamento_basico()

    (
        resultados_fase4,
        resumo_fase4,
        resumo_global,
        configuracao_campea,
    ) = ajustar_parametros()

    salvar_csv(
        os.path.join(PASTA_SAIDA, "fase4", "resultados_detalhados.csv"),
        ["Instancia", "Configuracao", "Repeticao", "Custo", "Erro Percentual", "Tempo Segundos"],
        resultados_fase4,
    )
    salvar_csv(
        os.path.join(PASTA_SAIDA, "fase4", "resumo_por_config_instancia.csv"),
        [
            "Instancia",
            "Configuracao",
            "Custo Medio",
            "Erro Medio",
            "Erro Minimo",
            "Erro Maximo",
            "Desvio Padrao Erro",
            "Tempo Medio Segundos",
        ],
        resumo_fase4,
    )
    salvar_csv(
        os.path.join(PASTA_SAIDA, "fase4", "resumo_por_config_global.csv"),
        ["Configuracao", "Erro Medio Geral", "Custo Medio Geral"],
        resumo_global,
    )
    gerar_boxplots(resultados_fase4)

    resultados_fase5, tabela_final = executar_fase_final(configuracao_campea)

    salvar_csv(
        os.path.join(PASTA_SAIDA, "fase5", "resultados_detalhados.csv"),
        ["Instancia", "Repeticao", "Custo", "Erro Percentual", "Tempo Segundos"],
        resultados_fase5,
    )
    salvar_csv(
        os.path.join(PASTA_SAIDA, "fase5", "tabela_final.csv"),
        [
            "Nome da Instancia",
            "Custo Minimo",
            "Custo Maximo",
            "Custo Medio",
            "Erro Percentual Minimo",
            "Erro Percentual Maximo",
            "Erro Percentual Medio",
            "Desvio Padrao Erro",
        ],
        tabela_final,
    )
    gerar_grafico_erro_medio(tabela_final)

    print(f"\nArquivos gerados em: {PASTA_SAIDA}")
    print("Experimentos concluidos.")


if __name__ == "__main__":
    main()
