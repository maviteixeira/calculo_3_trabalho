"""Testes do modelo simbólico (SymPy) do Gustavo e da integração com o Monte Carlo."""

import numpy as np
import pytest
import sympy as sp

from calculus import calcular_erro_percentual, monte_Carlo, volume_paralelepipedo
from model import ComodoRetangular
from volume import (
    dentro_do_solido,
    funcao_pertence_retangular,
    modelo_matematico_retangular,
    volume_referencia,
)


def test_integral_simbolica_da_a_vezes_b_vezes_h():
    modelo = modelo_matematico_retangular()
    a, b, h = (modelo["variaveis"][k] for k in ("a", "b", "h"))
    assert sp.simplify(modelo["volume_formula"] - a * b * h) == 0


@pytest.mark.parametrize("medidas", [(5.0, 8.0, 3.0), (4.0, 5.0, 3.0), (2.5, 7.0, 2.8)])
def test_simbolico_bate_com_a_formula_usada_no_app(medidas):
    assert volume_referencia(*medidas) == pytest.approx(volume_paralelepipedo(*medidas))


def test_pertencimento_igual_ao_do_comodo():
    rng = np.random.default_rng(0)
    x, y, z = rng.uniform(-1, 9, (3, 5_000))
    regra = funcao_pertence_retangular(5.0, 8.0, 3.0)
    assert np.array_equal(regra(x, y, z), ComodoRetangular(5.0, 8.0, 3.0).contem(x, y, z))
    assert dentro_do_solido((2.0, 3.0, 1.0), 5.0, 8.0, 3.0)
    assert not dentro_do_solido((6.0, 3.0, 1.0), 5.0, 8.0, 3.0)


def test_integracao_gustavo_marcelly():
    # Volume de referência simbólico (Gustavo) × Monte Carlo (Marcelly),
    # com caixa delimitadora 20% maior que o cômodo.
    a, b, h = 5.0, 8.0, 3.0
    v_est, *_ = monte_Carlo(
        funcao_pertence_retangular(a, b, h),
        (0, 1.2 * a), (0, 1.2 * b), (0, 1.2 * h),
        n_amostras=200_000, semente=42,
    )
    assert calcular_erro_percentual(v_est, volume_referencia(a, b, h)) < 2.0
