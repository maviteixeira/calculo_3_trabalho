"""VoluLab 3D — interface Streamlit (frente da Maria Vitória).

Execução (a partir da raiz do repositório):
    streamlit run src/main.py

Este arquivo só monta a tela e chama os módulos:
- model.py: estruturas (cômodo retangular, teto inclinado);
- calculus.py: volume analítico e Monte Carlo;
- visualization.py: gráfico 3D.
"""

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from calculus import calcular_erro_percentual, estimar_volume
from model import ESTRUTURAS
from visualization import figura_monte_carlo

st.set_page_config(page_title="VoluLab 3D - Cálculo III", layout="wide")

st.title("VoluLab 3D: Modelagem e Volumetria Computacional")
st.markdown(
    "Aplicação da disciplina de **Cálculo III (UNIR)**: calcula o volume de uma "
    "estrutura pela **integral** (valor exato) e pelo **método de Monte Carlo** "
    "(aproximação) e compara os dois."
)

# --- Barra lateral: parâmetros -------------------------------------------------
st.sidebar.header("Estrutura")
nome_estrutura = st.sidebar.selectbox("Tipo de estrutura", list(ESTRUTURAS))
classe = ESTRUTURAS[nome_estrutura]

valores = {}
for campo in classe.campos:
    valores[campo.nome] = st.sidebar.slider(
        campo.rotulo, campo.minimo, campo.maximo, campo.padrao, campo.passo,
        key=f"{classe.__name__}.{campo.nome}",
    )

st.sidebar.header("Monte Carlo")
n_amostras = st.sidebar.selectbox(
    "Amostras (N)", [1000, 5000, 10000, 50000, 100000], index=2
)
usar_semente = st.sidebar.checkbox("Semente fixa (resultado reprodutível)", value=True)
semente = st.sidebar.number_input(
    "Semente", min_value=0, value=42, step=1, disabled=not usar_semente
)
semente = int(semente) if usar_semente else None

# --- Cálculos ------------------------------------------------------------------
try:
    solido = classe(**valores)
except ValueError as erro:
    st.error(str(erro))
    st.stop()

v_ref = solido.volume_analitico()
resultado = estimar_volume(solido, n_amostras, semente)
erro = calcular_erro_percentual(resultado.volume_estimado, v_ref)

# --- Métricas ------------------------------------------------------------------
col1, col2, col3, col4 = st.columns(4)
col1.metric("Volume de referência (integral)", f"{v_ref:.2f} m³")
col2.metric("Volume estimado (Monte Carlo)", f"{resultado.volume_estimado:.2f} m³")
col3.metric("Erro padrão", f"± {resultado.erro_padrao:.2f} m³")
col4.metric("Erro percentual", f"{erro:.3f}%")

st.caption(
    f"{resultado.n_dentro:,} de {resultado.n_amostras:,} pontos caíram dentro · "
    f"volume da caixa delimitadora = {resultado.volume_caixa:.2f} m³ · "
    f"V ≈ V_caixa × N_dentro / N"
)

with st.expander("Como o volume exato é calculado (integral)"):
    st.latex(solido.integral_latex())
    st.latex(r"V_{\text{MC}} \approx V_{\text{caixa}}\cdot\frac{N_{\text{dentro}}}{N}"
             r"\qquad \text{Erro}(\%) = \frac{|V_{\text{MC}} - V|}{V}\times 100")

st.markdown("---")

# --- Gráfico 3D ----------------------------------------------------------------
figura = figura_monte_carlo(
    solido, resultado.x, resultado.y, resultado.z, resultado.dentro
)
st.plotly_chart(figura, width="stretch")

# --- Convergência --------------------------------------------------------------
with st.expander("Convergência: o erro diminui quando N aumenta"):
    ns = [1000, 5000, 10000, 50000, 100000]
    linhas = []
    for n in ns:
        r = estimar_volume(solido, n, semente)
        linhas.append({
            "Amostras (N)": n,
            "Volume estimado (m³)": round(r.volume_estimado, 2),
            "Erro padrão (m³)": round(r.erro_padrao, 3),
            "Erro percentual (%)": round(calcular_erro_percentual(r.volume_estimado, v_ref), 3),
        })
    st.dataframe(linhas, hide_index=True, width="stretch")

    fig_conv = go.Figure(go.Scatter(
        x=ns, y=[l["Erro padrão (m³)"] for l in linhas],
        mode="lines+markers", name="Erro padrão",
    ))
    fig_conv.update_layout(
        xaxis_title="Amostras (N)", yaxis_title="Erro padrão (m³)",
        xaxis_type="log", height=320,
        xaxis=dict(tickvals=ns, ticktext=[f"{n:,}".replace(",", ".") for n in ns]), margin=dict(l=0, r=0, t=20, b=0),
    )
    st.plotly_chart(fig_conv, width="stretch")
    st.caption("O erro padrão cai na proporção de 1/√N (Lei dos Grandes Números).")
