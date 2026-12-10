"""Visualização 3D do VoluLab (frente da Rayssa).

- figura_solido: malha translúcida da estrutura.
- figura_monte_carlo: a mesma malha com a nuvem de pontos sorteados
  (laranja = dentro, cinza = fora).
"""

import numpy as np
import plotly.graph_objects as go


def figura_solido(solido):
    """Cria a figura Plotly 3D com a malha da estrutura."""
    m = solido.malha()
    fig = go.Figure(data=[
        go.Mesh3d(
            x=m.x, y=m.y, z=m.z,
            i=m.i, j=m.j, k=m.k,
            color="rgb(100, 150, 250)",
            opacity=0.25,
            flatshading=True,
            name=solido.nome,
            showlegend=True,
        )
    ])

    # Contorno das paredes, para a forma da estrutura ficar legível.
    ex, ey, ez = [], [], []
    for a, b in m.arestas:
        ex += [m.x[a], m.x[b], None]
        ey += [m.y[a], m.y[b], None]
        ez += [m.z[a], m.z[b], None]
    if ex:
        fig.add_trace(go.Scatter3d(
            x=ex, y=ey, z=ez, mode="lines",
            line=dict(color="rgb(30, 60, 140)", width=5),
            name="Arestas", showlegend=False,
        ))

    (xmin, xmax), (ymin, ymax), (zmin, zmax) = solido.caixa_delimitadora()
    fig.update_layout(
        title=f"{solido.nome} — volume de referência: {solido.volume_analitico():.2f} m³",
        scene=dict(
            xaxis_title="Largura (X)",
            yaxis_title="Comprimento (Y)",
            zaxis_title="Altura (Z)",
            xaxis=dict(range=[xmin, xmax]),
            yaxis=dict(range=[ymin, ymax]),
            zaxis=dict(range=[zmin, zmax]),
            # Proporção real: um cômodo 5 × 8 × 3 não vira um cubo na tela.
            aspectmode="data",
        ),
        scene_camera=dict(eye=dict(x=1.6, y=-1.6, z=1.1)),
        legend=dict(orientation="h", y=0),
        height=620,
        margin=dict(l=0, r=0, b=0, t=40),
    )
    return fig


def figura_monte_carlo(solido, x, y, z, dentro, max_pontos=2000, semente=0):
    """Adiciona os pontos do Monte Carlo à figura da estrutura.

    Para o navegador não travar, desenha no máximo `max_pontos` pontos,
    escolhidos ao acaso (sem reposição) entre todos os sorteados.
    """
    fig = figura_solido(solido)
    n_total = len(x)
    rng = np.random.default_rng(semente)
    idx = rng.choice(n_total, min(max_pontos, n_total), replace=False)

    for mascara, cor, rotulo in (
        (dentro[idx], "orange", "Pontos dentro"),
        (~dentro[idx], "lightgray", "Pontos fora"),
    ):
        sel = idx[mascara]
        fig.add_trace(go.Scatter3d(
            x=x[sel], y=y[sel], z=z[sel],
            mode="markers",
            marker=dict(size=2, color=cor, opacity=0.7),
            name=rotulo,
        ))
    return fig
