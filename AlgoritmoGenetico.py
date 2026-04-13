import random

from Instancia import Instancia


class AlgoritmoGenetico:
    def __init__(
        self,
        instancia,
        tamanho_populacao=100,
        taxa_mutacao=0.05,
        taxa_cruzamento=0.8,
        geracoes=200,
        tamanho_torneio=3,
        semente=None,
        verbose=False,
    ):
        self.instancia = instancia
        self.tamanho_populacao = tamanho_populacao
        self.taxa_mutacao = taxa_mutacao
        self.taxa_cruzamento = taxa_cruzamento
        self.geracoes = geracoes
        self.tamanho_torneio = tamanho_torneio
        self.verbose = verbose
        self.random = random.Random(semente)

    def gerar_individuo(self):
        rota = list(range(self.instancia.dimension))
        self.random.shuffle(rota)
        return rota

    def inicializar_populacao(self):
        return [self.gerar_individuo() for _ in range(self.tamanho_populacao)]

    def mutacao(self, rota):
        if self.random.random() < self.taxa_mutacao:
            idx1, idx2 = self.random.sample(range(len(rota)), 2)
            rota[idx1], rota[idx2] = rota[idx2], rota[idx1]

        return rota

    def selecao_torneio(self, populacao, custos=None):
        tamanho_torneio = min(self.tamanho_torneio, len(populacao))
        gladiadores = self.random.sample(populacao, tamanho_torneio)

        melhor_gladiador = gladiadores[0]
        if custos is None:
            menor_custo = self.instancia.calcular_fitness(melhor_gladiador)
        else:
            menor_custo = custos[id(melhor_gladiador)]

        for lutador in gladiadores[1:]:
            if custos is None:
                custo = self.instancia.calcular_fitness(lutador)
            else:
                custo = custos[id(lutador)]

            if custo < menor_custo:
                menor_custo = custo
                melhor_gladiador = lutador

        return melhor_gladiador

    def cruzamento_ox(self, pai1, pai2):
        tamanho = len(pai1)
        ponto1, ponto2 = sorted(self.random.sample(range(tamanho), 2))

        filho = [-1] * tamanho

        for i in range(ponto1, ponto2):
            filho[i] = pai1[i]

        cidades_faltantes = [cidade for cidade in pai2 if cidade not in filho]

        j = 0
        for i in range(tamanho):
            if filho[i] == -1:
                filho[i] = cidades_faltantes[j]
                j += 1

        return filho

    def executar(self):
        populacao = self.inicializar_populacao()

        melhor_rota_global = None
        melhor_custo_global = float("inf")

        for geracao in range(self.geracoes):
            custos_populacao = {
                id(rota): self.instancia.calcular_fitness(rota) for rota in populacao
            }

            melhor_da_geracao = min(
                populacao,
                key=lambda rota: custos_populacao[id(rota)],
            )
            custo_melhor_geracao = custos_populacao[id(melhor_da_geracao)]

            if custo_melhor_geracao < melhor_custo_global:
                melhor_custo_global = custo_melhor_geracao
                melhor_rota_global = melhor_da_geracao.copy()

            # O elitismo simples evita perder a melhor rota da geracao anterior.
            nova_populacao = [melhor_da_geracao.copy()]

            while len(nova_populacao) < self.tamanho_populacao:
                pai1 = self.selecao_torneio(populacao, custos=custos_populacao)
                pai2 = self.selecao_torneio(populacao, custos=custos_populacao)

                if self.random.random() < self.taxa_cruzamento:
                    filho = self.cruzamento_ox(pai1, pai2)
                else:
                    filho = pai1.copy()

                nova_populacao.append(self.mutacao(filho))

            populacao = nova_populacao

            if self.verbose and geracao % 50 == 0:
                print(
                    f"Geracao {geracao} | Menor distancia encontrada: {melhor_custo_global}"
                )

        return melhor_rota_global, melhor_custo_global


if __name__ == "__main__":
    print("\n### PREPARANDO ###")

    problema = Instancia.importar_instancia("instances/eil51.tsp")
    print(f"\nInstancia {problema.nome} carregada com sucesso!")

    ag = AlgoritmoGenetico(
        instancia=problema,
        tamanho_populacao=100,
        taxa_mutacao=0.05,
        taxa_cruzamento=0.8,
        geracoes=300,
        semente=0,
        verbose=True,
    )

    print("\n### INICIANDO A EVOLUCAO ###")
    melhor_rota, melhor_custo = ag.executar()

    print("\n### RESULTADO FINAL ###")
    print(f"O custo minimo (fitness) alcancado foi: {melhor_custo}")
