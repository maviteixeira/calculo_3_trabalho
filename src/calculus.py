"""Cálculos do VoluLab 3D (frentes do Gustavo e da Marcelly).

Duas formas de obter o volume de uma estrutura:

1. Analítica (Cálculo III): fórmulas fechadas obtidas pela integral dupla/tripla.
2. Computacional: método de Monte Carlo, que estima o volume pela proporção de
   pontos aleatórios que caem dentro do sólido.

Unidades: comprimentos em metros (m) e volumes em metros cúbicos (m³).
"""

from dataclasses import dataclass

import numpy as np


# ---------------------------------------------------------------------------
# 1. Volumes analíticos (valores de referência)
# ---------------------------------------------------------------------------

def volume_paralelepipedo(largura: float, comprimento: float, altura: float) -> float:
    """Volume exato do cômodo retangular.

    Região: E = [0, L] × [0, C] × [0, H]. Pelo Teorema de Fubini:

        V = ∫₀ᴴ ∫₀ᶜ ∫₀ᴸ dx dy dz = L · C · H
    """
    return largura * comprimento * altura


def volume_teto_inclinado(
    largura: float, comprimento: float, altura_min: float, altura_max: float
) -> float:
    """Volume exato do galpão com teto inclinado (monoágua).

    O teto é o plano f(x, y) = h₁ + (h₂ − h₁)·x / L sobre a base
    D = [0, L] × [0, C]. O volume é a integral dupla da altura sobre a base:

        V = ∬_D f(x, y) dA = ∫₀ᶜ ∫₀ᴸ [h₁ + (h₂ − h₁)·x/L] dx dy
          = ∫₀ᶜ [h₁·L + (h₂ − h₁)·L/2] dy
          = L · C · (h₁ + h₂) / 2

    Exemplo: L = 4, C = 5, h₁ = 2, h₂ = 4  →  V = 60 m³.
    """
    return largura * comprimento * (altura_min + altura_max) / 2


# ---------------------------------------------------------------------------
# 2. Método de Monte Carlo
# ---------------------------------------------------------------------------

def monte_Carlo(funcao_pertence, x_lim, y_lim, z_lim, n_amostras=10000, semente=None):
    """Estima o volume de um sólido sorteando pontos numa caixa delimitadora.

    Parâmetros:
    - funcao_pertence: função (x, y, z) -> array booleano (True = ponto dentro).
    - x_lim, y_lim, z_lim: limites (mín, máx) da caixa delimitadora, em m.
    - n_amostras: quantidade de pontos sorteados (N).
    - semente: inteiro para resultado reprodutível; None = aleatório.

    Fórmula: V ≈ V_caixa · N_dentro / N_total

    Retorna (v_estimado, x, y, z, pontos_dentro).
    """
    rng = np.random.default_rng(semente)

    # Volume da caixa delimitadora
    dx = x_lim[1] - x_lim[0]
    dy = y_lim[1] - y_lim[0]
    dz = z_lim[1] - z_lim[0]
    v_caixa = dx * dy * dz

    # Sorteio uniforme e vetorizado (sem laço for)
    x = rng.uniform(x_lim[0], x_lim[1], n_amostras)
    y = rng.uniform(y_lim[0], y_lim[1], n_amostras)
    z = rng.uniform(z_lim[0], z_lim[1], n_amostras)

    # Função de pertencimento: vetor booleano, um valor por ponto
    pontos_dentro = funcao_pertence(x, y, z)
    n_dentro = np.sum(pontos_dentro)

    v_estimado = v_caixa * (n_dentro / n_amostras)
    return v_estimado, x, y, z, pontos_dentro


def erro_padrao(v_caixa: float, n_dentro: int, n_amostras: int) -> float:
    """Erro padrão (m³) da estimativa de Monte Carlo.

    Cada ponto é um ensaio de Bernoulli com probabilidade p = V_sólido / V_caixa,
    estimada por p̂ = N_dentro / N. Logo:

        σ_V = V_caixa · √( p̂ (1 − p̂) / N )

    O erro diminui na proporção de 1/√N.
    """
    p = n_dentro / n_amostras
    return v_caixa * float(np.sqrt(p * (1 - p) / n_amostras))


def calcular_erro_percentual(v_estimado, v_referencia):
    """Erro relativo percentual: |V_est − V_ref| / V_ref × 100."""
    if v_referencia == 0:
        return 0.0
    return (abs(v_estimado - v_referencia) / v_referencia) * 100.0


@dataclass
class ResultadoMonteCarlo:
    """Resultado completo de uma simulação, usado pela interface e pelo gráfico."""

    volume_estimado: float
    erro_padrao: float
    volume_caixa: float
    n_dentro: int
    n_amostras: int
    x: np.ndarray
    y: np.ndarray
    z: np.ndarray
    dentro: np.ndarray


def estimar_volume(solido, n_amostras: int = 10000, semente=None) -> ResultadoMonteCarlo:
    """Roda o Monte Carlo em qualquer estrutura que siga o contrato `Solido`."""
    x_lim, y_lim, z_lim = solido.caixa_delimitadora()
    v_est, x, y, z, dentro = monte_Carlo(
        solido.contem, x_lim, y_lim, z_lim, n_amostras=n_amostras, semente=semente
    )
    v_caixa = solido.volume_caixa()
    n_dentro = int(np.sum(dentro))
    return ResultadoMonteCarlo(
        volume_estimado=float(v_est),
        erro_padrao=erro_padrao(v_caixa, n_dentro, n_amostras),
        volume_caixa=v_caixa,
        n_dentro=n_dentro,
        n_amostras=n_amostras,
        x=x,
        y=y,
        z=z,
        dentro=dentro,
    )
