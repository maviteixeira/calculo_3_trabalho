"""Exemplo de uso dos módulos do VoluLab 3D sem a interface.

Execução (a partir da raiz do repositório):
    python exemplos/exemplo_uso.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from calculus import calcular_erro_percentual, estimar_volume  # noqa: E402
from model import ComodoRetangular, TetoInclinado  # noqa: E402

estruturas = [ComodoRetangular(5, 8, 3), TetoInclinado(4, 5, 2, 4)]

for solido in estruturas:
    v_ref = solido.volume_analitico()
    print(f"\n{solido.nome} — volume pela integral: {v_ref:.2f} m³")
    print(f"{'N':>8} | {'V estimado':>10} | {'erro padrão':>11} | {'erro %':>7}")
    for n in (1_000, 10_000, 50_000, 100_000):
        r = estimar_volume(solido, n, semente=42)
        erro = calcular_erro_percentual(r.volume_estimado, v_ref)
        print(f"{n:>8} | {r.volume_estimado:>10.2f} | {r.erro_padrao:>11.3f} | {erro:>6.2f}%")
