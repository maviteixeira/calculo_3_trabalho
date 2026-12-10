"""Testes das estruturas (contrato Solido) e da estimativa de volume."""

import numpy as np
import pytest

from calculus import calcular_erro_percentual, estimar_volume
from model import ESTRUTURAS, ComodoRetangular, TetoInclinado


@pytest.mark.parametrize("medidas", [(0, 5, 3), (8, -5, 3), (8, 5, 0)])
def test_comodo_rejeita_medidas_invalidas(medidas):
    with pytest.raises(ValueError):
        ComodoRetangular(*medidas)


@pytest.mark.parametrize("medidas", [(0, 5, 2, 4), (4, 5, -2, 4), (4, 5, 2, 0)])
def test_teto_inclinado_rejeita_medidas_invalidas(medidas):
    with pytest.raises(ValueError):
        TetoInclinado(*medidas)


def test_comodo_contem_fronteira_fechada():
    c = ComodoRetangular(5, 8, 3)
    x = np.array([2.5, 6.0, 5.0, 0.0])
    y = np.array([4.0, 4.0, 8.0, 0.0])
    z = np.array([1.5, 1.0, 3.0, 0.0])
    assert c.contem(x, y, z).tolist() == [True, False, True, True]


def test_teto_inclinado_contem():
    t = TetoInclinado(4, 5, 2, 4)
    # Em x = 0 o teto está a 2 m; em x = 4, a 4 m.
    x = np.array([0.0, 0.0, 4.0, 4.0, 2.0])
    y = np.array([1.0, 1.0, 1.0, 1.0, 1.0])
    z = np.array([1.9, 2.1, 3.9, 4.1, 3.0])
    assert t.contem(x, y, z).tolist() == [True, False, True, False, True]


def test_caixa_do_comodo_tem_folga():
    # Sem folga, todos os pontos cairiam dentro e o erro seria sempre zero.
    c = ComodoRetangular(5, 8, 3)
    assert c.volume_caixa() > c.volume_analitico()


def test_malhas_tem_8_vertices_e_12_triangulos():
    for solido in (ComodoRetangular(5, 8, 3), TetoInclinado(4, 5, 2, 4)):
        m = solido.malha()
        assert len(m.x) == len(m.y) == len(m.z) == 8
        assert len(m.i) == len(m.j) == len(m.k) == 12


def test_catalogo_tem_as_duas_estruturas():
    assert set(ESTRUTURAS.values()) == {ComodoRetangular, TetoInclinado}


@pytest.mark.parametrize(
    "solido",
    [ComodoRetangular(5, 8, 3), TetoInclinado(4, 5, 2, 4)],
    ids=["comodo", "teto_inclinado"],
)
def test_monte_carlo_bate_com_a_integral(solido):
    r = estimar_volume(solido, 100_000, semente=42)
    assert 0 < r.n_dentro < r.n_amostras  # caso não trivial
    assert calcular_erro_percentual(r.volume_estimado, solido.volume_analitico()) < 2.0
    # o valor exato fica a menos de 4 erros padrão da estimativa
    assert abs(r.volume_estimado - solido.volume_analitico()) < 4 * r.erro_padrao
