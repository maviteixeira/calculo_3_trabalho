"""Estruturas arquitetônicas do VoluLab 3D (frentes do Gustavo e da Rayssa).

Toda estrutura herda de `Solido` e implementa os mesmos métodos. Assim o
Monte Carlo, o gráfico 3D e a interface funcionam com qualquer estrutura sem
precisar saber qual ela é. Para adicionar uma estrutura nova, basta criar a
classe e registrá-la em `ESTRUTURAS` (no fim deste arquivo).

Convenção de eixos: origem no canto do piso,
    x ∈ [0, largura], y ∈ [0, comprimento], z = altura   (metros)
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass

import numpy as np

from calculus import volume_paralelepipedo, volume_teto_inclinado

Intervalo = tuple[float, float]
Caixa = tuple[Intervalo, Intervalo, Intervalo]


@dataclass(frozen=True)
class Campo:
    """Descrição de um parâmetro, usada pela interface para montar os controles."""

    nome: str
    rotulo: str
    minimo: float
    maximo: float
    padrao: float
    passo: float = 0.5


@dataclass
class Malha:
    """Malha triangular no formato do `plotly.graph_objects.Mesh3d`.

    x, y, z: coordenadas dos vértices. i, j, k: vértices de cada triângulo.
    """

    x: list
    y: list
    z: list
    i: list
    j: list
    k: list
    #: Pares de vértices ligados por uma aresta (para desenhar o contorno).
    arestas: tuple = ()


# Faces de um hexaedro de 8 vértices (piso 0-1-2-3, topo 4-5-6-7):
# 6 faces × 2 triângulos = 12 triângulos.
_I = [7, 0, 0, 0, 4, 4, 6, 6, 4, 0, 3, 2]
_J = [3, 4, 1, 2, 5, 6, 5, 2, 0, 1, 7, 6]
_K = [0, 7, 5, 6, 6, 2, 1, 5, 7, 3, 4, 5]
# 12 arestas do hexaedro: piso, topo e as 4 verticais.
_ARESTAS = (
    (0, 1), (1, 2), (2, 3), (3, 0),
    (4, 5), (5, 6), (6, 7), (7, 4),
    (0, 4), (1, 5), (2, 6), (3, 7),
)


def _validar_positivos(**valores: float) -> None:
    """Programação defensiva: medidas nulas ou negativas geram ValueError."""
    for rotulo, valor in valores.items():
        if valor <= 0:
            raise ValueError(f"{rotulo} deve ser maior que zero (recebido: {valor})")


class Solido(ABC):
    """Contrato comum a todas as estruturas."""

    nome: str = ""
    campos: tuple[Campo, ...] = ()

    @abstractmethod
    def volume_analitico(self) -> float:
        """Volume exato (m³), obtido pela integral."""

    @abstractmethod
    def contem(self, x: np.ndarray, y: np.ndarray, z: np.ndarray) -> np.ndarray:
        """Função de pertencimento vetorizada: True onde (x, y, z) está dentro.

        Fronteira fechada: pontos sobre paredes, piso ou teto contam como dentro.
        A fronteira tem volume zero, então isso não altera o resultado.
        """

    @abstractmethod
    def caixa_delimitadora(self) -> Caixa:
        """Caixa ((xmin, xmax), (ymin, ymax), (zmin, zmax)) onde o Monte Carlo sorteia."""

    @abstractmethod
    def malha(self) -> Malha:
        """Malha triangular da superfície, para o gráfico 3D."""

    @abstractmethod
    def integral_latex(self) -> str:
        """Integral do volume em LaTeX, exibida na interface."""

    def volume_caixa(self) -> float:
        (xmin, xmax), (ymin, ymax), (zmin, zmax) = self.caixa_delimitadora()
        return (xmax - xmin) * (ymax - ymin) * (zmax - zmin)


class ComodoRetangular(Solido):
    """Nível 1 (MVP): cômodo em forma de paralelepípedo reto."""

    nome = "Cômodo retangular"
    campos = (
        Campo("largura", "Largura (X)", 1.0, 10.0, 5.0),
        Campo("comprimento", "Comprimento (Y)", 1.0, 10.0, 8.0),
        Campo("altura", "Altura (Z)", 1.0, 5.0, 3.0),
    )

    #: Folga da caixa delimitadora. O cômodo coincide com a sua menor caixa;
    #: sem folga, 100% dos pontos cairiam dentro e o erro seria sempre zero.
    FOLGA = 1.2

    def __init__(self, largura: float, comprimento: float, altura: float):
        _validar_positivos(largura=largura, comprimento=comprimento, altura=altura)
        self.largura = float(largura)
        self.comprimento = float(comprimento)
        self.altura = float(altura)

    def volume_analitico(self) -> float:
        return volume_paralelepipedo(self.largura, self.comprimento, self.altura)

    def contem(self, x, y, z):
        return (
            (x >= 0) & (x <= self.largura)
            & (y >= 0) & (y <= self.comprimento)
            & (z >= 0) & (z <= self.altura)
        )

    def caixa_delimitadora(self) -> Caixa:
        f = self.FOLGA
        return ((0.0, f * self.largura), (0.0, f * self.comprimento), (0.0, f * self.altura))

    def malha(self) -> Malha:
        L, C, H = self.largura, self.comprimento, self.altura
        return Malha(
            x=[0, L, L, 0, 0, L, L, 0],
            y=[0, 0, C, C, 0, 0, C, C],
            z=[0, 0, 0, 0, H, H, H, H],
            i=_I, j=_J, k=_K, arestas=_ARESTAS,
        )

    def integral_latex(self) -> str:
        L, C, H = self.largura, self.comprimento, self.altura
        return (
            rf"V = \int_0^{{{H:g}}}\int_0^{{{C:g}}}\int_0^{{{L:g}}} dx\,dy\,dz"
            rf" = {L:g}\cdot{C:g}\cdot{H:g} = {self.volume_analitico():.2f}\ \text{{m}}^3"
        )


class TetoInclinado(Solido):
    """Nível 2: galpão com base retangular e teto plano inclinado (monoágua).

    A altura do teto varia linearmente ao longo da largura:
        f(x, y) = h₁ + (h₂ − h₁) · x / L
    """

    nome = "Teto inclinado (galpão monoágua)"
    campos = (
        Campo("largura", "Largura (X)", 1.0, 10.0, 4.0),
        Campo("comprimento", "Comprimento (Y)", 1.0, 10.0, 5.0),
        Campo("altura_min", "Altura menor h₁ (em x = 0)", 0.5, 5.0, 2.0),
        Campo("altura_max", "Altura maior h₂ (em x = L)", 0.5, 6.0, 4.0),
    )

    def __init__(self, largura: float, comprimento: float, altura_min: float, altura_max: float):
        _validar_positivos(
            largura=largura, comprimento=comprimento,
            altura_min=altura_min, altura_max=altura_max,
        )
        self.largura = float(largura)
        self.comprimento = float(comprimento)
        self.altura_min = float(altura_min)
        self.altura_max = float(altura_max)

    def altura_teto(self, x):
        return self.altura_min + (self.altura_max - self.altura_min) * x / self.largura

    def volume_analitico(self) -> float:
        return volume_teto_inclinado(
            self.largura, self.comprimento, self.altura_min, self.altura_max
        )

    def contem(self, x, y, z):
        return (
            (x >= 0) & (x <= self.largura)
            & (y >= 0) & (y <= self.comprimento)
            & (z >= 0) & (z <= self.altura_teto(x))
        )

    def caixa_delimitadora(self) -> Caixa:
        # Menor caixa que contém o galpão: a altura vai até o ponto mais alto do teto.
        return (
            (0.0, self.largura),
            (0.0, self.comprimento),
            (0.0, max(self.altura_min, self.altura_max)),
        )

    def malha(self) -> Malha:
        L, C, h1, h2 = self.largura, self.comprimento, self.altura_min, self.altura_max
        # Mesma topologia do paralelepípedo; só o topo acompanha a inclinação.
        return Malha(
            x=[0, L, L, 0, 0, L, L, 0],
            y=[0, 0, C, C, 0, 0, C, C],
            z=[0, 0, 0, 0, h1, h2, h2, h1],
            i=_I, j=_J, k=_K, arestas=_ARESTAS,
        )

    def integral_latex(self) -> str:
        L, C, h1, h2 = self.largura, self.comprimento, self.altura_min, self.altura_max
        return (
            rf"V = \int_0^{{{C:g}}}\int_0^{{{L:g}}}"
            rf"\left({h1:g} + \frac{{{h2 - h1:g}}}{{{L:g}}}\,x\right)dx\,dy"
            rf" = {L:g}\cdot{C:g}\cdot\frac{{{h1:g}+{h2:g}}}{{2}}"
            rf" = {self.volume_analitico():.2f}\ \text{{m}}^3"
        )


#: Catálogo exibido no menu da interface: nome -> classe.
ESTRUTURAS: dict[str, type[Solido]] = {
    ComodoRetangular.nome: ComodoRetangular,
    TetoInclinado.nome: TetoInclinado,
}
