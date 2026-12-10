"""Testes das fórmulas analíticas e do método de Monte Carlo."""

import numpy as np
import pytest

from calculus import (
    calcular_erro_percentual,
    erro_padrao,
    monte_Carlo,
    volume_paralelepipedo,
    volume_teto_inclinado,
)


class MeiaCaixa:
    """Dublê de teste: cubo 1 × 1 × 1 cortado em z ≤ 0,5 (volume exato 0,5 m³)."""

    def contem(self, x, y, z):
        return z <= 0.5


def test_volume_paralelepipedo():
    assert volume_paralelepipedo(5, 8, 3) == pytest.approx(120.0)


def test_volume_teto_inclinado_exemplo_do_artigo():
    # Base 4 × 5 m, altura de 2 m a 4 m → V = 60 m³
    assert volume_teto_inclinado(4, 5, 2, 4) == pytest.approx(60.0)


def test_teto_inclinado_com_alturas_iguais_vira_paralelepipedo():
    assert volume_teto_inclinado(4, 5, 3, 3) == pytest.approx(volume_paralelepipedo(4, 5, 3))


def test_monte_carlo_meia_caixa_converge():
    v_est, *_ = monte_Carlo(MeiaCaixa().contem, (0, 1), (0, 1), (0, 1), 100_000, semente=42)
    assert calcular_erro_percentual(v_est, 0.5) < 2.0


def test_monte_carlo_reprodutivel_com_semente():
    a, *_ = monte_Carlo(MeiaCaixa().contem, (0, 1), (0, 1), (0, 1), 5_000, semente=7)
    b, *_ = monte_Carlo(MeiaCaixa().contem, (0, 1), (0, 1), (0, 1), 5_000, semente=7)
    assert a == b


def test_monte_carlo_devolve_pontos_e_mascara():
    v, x, y, z, dentro = monte_Carlo(MeiaCaixa().contem, (0, 1), (0, 1), (0, 1), 1_000, semente=1)
    assert len(x) == len(y) == len(z) == len(dentro) == 1_000
    assert dentro.dtype == bool
    assert np.all(z[dentro] <= 0.5)


def test_erro_padrao_diminui_com_n():
    # p = 0,5 nos dois casos; com 100× mais pontos o erro cai 10×
    e1 = erro_padrao(1.0, 500, 1_000)
    e2 = erro_padrao(1.0, 50_000, 100_000)
    assert e1 / e2 == pytest.approx(10.0)


def test_erro_percentual():
    assert calcular_erro_percentual(99.0, 100.0) == pytest.approx(1.0)
    assert calcular_erro_percentual(1.0, 0.0) == 0.0
