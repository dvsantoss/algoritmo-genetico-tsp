import math


class Instancia:
    def __init__(
        self,
        nome,
        type_,
        dimension,
        edge_weight_type,
        coordenadas=None,
        matriz=None,
        edge_weight_format="",
    ):
        self.nome = nome
        self.type = type_
        self.dimension = dimension
        self.edge_weight_type = edge_weight_type
        self.edge_weight_format = edge_weight_format
        self.coordenadas = coordenadas or []
        self.matriz = matriz or []
        self._distancias = self._precalcular_distancias()

    def _precalcular_distancias(self):
        if self.edge_weight_type in {"EUC_2D", "EUC2D"}:
            return self._precalcular_euc_2d()

        if self.edge_weight_type == "EXPLICIT":
            return self._construir_matriz_explicita()

        raise ValueError(
            f"EDGE_WEIGHT_TYPE '{self.edge_weight_type}' ainda nao suportado."
        )

    def _precalcular_euc_2d(self):
        distancias = [[0] * self.dimension for _ in range(self.dimension)]

        for i in range(self.dimension):
            for j in range(i + 1, self.dimension):
                x1, y1 = self.coordenadas[i]
                x2, y2 = self.coordenadas[j]
                distancia = int(math.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2) + 0.5)
                distancias[i][j] = distancia
                distancias[j][i] = distancia

        return distancias

    def _construir_matriz_explicita(self):
        formato = self.edge_weight_format.strip().upper()

        if formato == "FULL_MATRIX":
            return self._construir_full_matrix()
        if formato == "LOWER_DIAG_ROW":
            return self._construir_triangular(com_diagonal=True, superior=False)
        if formato == "LOWER_ROW":
            return self._construir_triangular(com_diagonal=False, superior=False)
        if formato == "UPPER_DIAG_ROW":
            return self._construir_triangular(com_diagonal=True, superior=True)
        if formato == "UPPER_ROW":
            return self._construir_triangular(com_diagonal=False, superior=True)

        raise ValueError(f"EDGE_WEIGHT_FORMAT '{self.edge_weight_format}' nao suportado.")

    def _construir_full_matrix(self):
        total_esperado = self.dimension * self.dimension
        if len(self.matriz) != total_esperado:
            raise ValueError(
                f"Matriz FULL_MATRIX invalida em {self.nome}: "
                f"esperado {total_esperado} valores e recebi {len(self.matriz)}."
            )

        distancias = [[0] * self.dimension for _ in range(self.dimension)]
        indice = 0

        for i in range(self.dimension):
            for j in range(self.dimension):
                distancias[i][j] = int(self.matriz[indice])
                indice += 1

        return distancias

    def _construir_triangular(self, com_diagonal, superior):
        distancias = [[0] * self.dimension for _ in range(self.dimension)]
        indice = 0

        for i in range(self.dimension):
            inicio = i if com_diagonal else i + 1
            if superior:
                for j in range(inicio, self.dimension):
                    valor = int(self.matriz[indice])
                    distancias[i][j] = valor
                    distancias[j][i] = valor
                    indice += 1
            else:
                limite = i + 1 if com_diagonal else i
                for j in range(limite):
                    valor = int(self.matriz[indice])
                    distancias[i][j] = valor
                    distancias[j][i] = valor
                    indice += 1

        if indice != len(self.matriz):
            raise ValueError(
                f"Matriz triangular invalida em {self.nome}: "
                f"consumidos {indice} valores e recebi {len(self.matriz)}."
            )

        return distancias

    @classmethod
    def importar_instancia(cls, caminho):
        nome = ""
        type_ = ""
        dimension = 0
        edge_weight_type = ""
        edge_weight_format = ""
        coordenadas = []
        matriz = []

        with open(caminho, "r", encoding="utf-8") as arquivo:
            linhas = arquivo.readlines()

        lendo_coords = False
        lendo_matriz = False

        for linha in linhas:
            linha = linha.strip()
            if not linha or linha == "EOF":
                continue

            if ":" in linha:
                chave, valor = [parte.strip() for parte in linha.split(":", maxsplit=1)]

                if chave == "NAME":
                    nome = valor
                elif chave == "TYPE":
                    type_ = valor
                elif chave == "DIMENSION":
                    dimension = int(valor)
                elif chave == "EDGE_WEIGHT_TYPE":
                    edge_weight_type = valor
                elif chave == "EDGE_WEIGHT_FORMAT":
                    edge_weight_format = valor
                continue

            if linha == "NODE_COORD_SECTION":
                lendo_coords = True
                lendo_matriz = False
                continue

            if linha == "EDGE_WEIGHT_SECTION":
                lendo_matriz = True
                lendo_coords = False
                continue

            if linha.endswith("_SECTION"):
                lendo_coords = False
                lendo_matriz = False
                continue

            if lendo_coords:
                partes = linha.split()
                if len(partes) >= 3:
                    coordenadas.append((float(partes[1]), float(partes[2])))
                continue

            if lendo_matriz:
                matriz.extend(float(numero) for numero in linha.split())

        return cls(
            nome,
            type_,
            dimension,
            edge_weight_type,
            coordenadas=coordenadas,
            matriz=matriz,
            edge_weight_format=edge_weight_format,
        )

    @staticmethod
    def carregar_limites(caminho="instances/solutions"):
        limites = {}

        with open(caminho, "r", encoding="utf-8") as arquivo:
            for linha in arquivo:
                linha = linha.strip()
                if not linha or ":" not in linha:
                    continue

                nome, valor = [parte.strip() for parte in linha.split(":", maxsplit=1)]
                valor_limpo = valor.split()[0]
                limites[nome] = int(valor_limpo)

        return limites

    def __str__(self):
        return (
            f"Instancia: {self.nome} | Dimensao: {self.dimension} | "
            f"Tipo: {self.edge_weight_type} | Formato: {self.edge_weight_format or '-'} | "
            f"Coordenadas: {len(self.coordenadas)} | Matriz (itens lidos): {len(self.matriz)}"
        )

    def calcular_distancia(self, i, j):
        return self._distancias[i][j]

    def calcular_fitness(self, rota):
        distancia_total = 0
        tamanho = len(rota)

        for i in range(tamanho):
            cidade_atual = rota[i]
            cidade_seguinte = rota[(i + 1) % tamanho]
            distancia_total += self.calcular_distancia(cidade_atual, cidade_seguinte)

        return distancia_total


if __name__ == "__main__":
    try:
        print("\n### FASE 1: INICIALIZACAO ###")

        inst_euc = Instancia.importar_instancia("instances/eil51.tsp")
        print(inst_euc)

        inst_matriz = Instancia.importar_instancia("instances/gr17.tsp")
        print(inst_matriz)

        rota_teste = list(range(inst_euc.dimension))
        fitness_teste = inst_euc.calcular_fitness(rota_teste)
        print("\n### FASE 2: FITNESS ###")
        print(f"Custo da rota sequencial na eil51: {fitness_teste}")

    except FileNotFoundError as erro:
        print(
            "Erro: arquivo nao encontrado. Verifique a pasta 'instances'. "
            f"Detalhes: {erro}"
        )
