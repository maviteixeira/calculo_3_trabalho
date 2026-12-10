# 📐 VoluLab 3D — Modelagem e Volumetria Computacional

Aplicação web que calcula o volume de estruturas arquitetônicas de duas formas — pela **integral** (valor exato, Cálculo III) e pelo **método de Monte Carlo** (aproximação por pontos aleatórios) — e compara os dois resultados, com visualização 3D interativa.

![Tela do VoluLab 3D](docs/img/app_comodo.png)

## 🏫 Informações Institucionais

* **Instituição:** Fundação Universidade Federal de Rondônia (UNIR)
* **Curso:** Bacharelado em Ciência da Computação
* **Disciplina:** Cálculo III (DIN00018)
* **Professor:** Prof. Esp. Rodrigo Duarte de Oliveira Tolêdo
* **Período:** 2026.2
* **Atividade:** Aplicação do Cálculo como Ferramenta Computacional (AV2) — Mostra "Matemática em Código"

### 👥 Integrantes e frentes

| Integrante | Frente | GitHub |
|---|---|---|
| Gustavo Amaral Dias | Modelo matemático e integrais | [@pacmanmg](https://github.com/pacmanmg) |
| Marcelly Yasmim Portela Trindade | Volumetria (Monte Carlo) | [@EllyMarc](https://github.com/EllyMarc) |
| Rayssa Rabelo Feitosa | Modelagem e visualização 3D | [@rayrabelo007](https://github.com/rayrabelo007) |
| Maria Vitória Teixeira e Silva | Interface e coordenação | [@maviteixeira](https://github.com/maviteixeira) |
| Samuel Gomes Cunha Amádio | Testes e documentação | [@Samuel-Amadio](https://github.com/Samuel-Amadio) |

📄 Artigo técnico: link em [`docs/relatorio_link`](docs/relatorio_link).

---

## 🚀 Como executar

Requisitos: Python 3.10 ou superior.

```bash
# 1. Clonar o repositório
git clone https://github.com/maviteixeira/calculo_3_trabalho.git
cd calculo_3_trabalho

# 2. Criar e ativar o ambiente virtual
python -m venv venv
source venv/bin/activate        # Linux/macOS
venv\Scripts\activate           # Windows

# 3. Instalar as dependências
pip install -r requirements.txt

# 4. Abrir a aplicação no navegador
streamlit run src/main.py
```

O navegador abre em `http://localhost:8501`.

### Como usar a aplicação

1. Na barra lateral, escolha a **estrutura**: cômodo retangular ou teto inclinado.
2. Ajuste as **medidas** nos controles deslizantes.
3. Escolha o **número de amostras (N)** do Monte Carlo. Com a **semente fixa** marcada, o resultado é sempre o mesmo; desmarcada, cada execução sorteia pontos novos.
4. Compare os cartões: volume pela integral, volume estimado, erro padrão e erro percentual.
5. Gire e dê zoom no gráfico 3D: pontos **laranja** caíram dentro da estrutura, **cinza** ficaram fora.
6. Abra **"Como o volume exato é calculado"** para ver a integral com os valores atuais e **"Convergência"** para ver o erro diminuir quando N aumenta.

### Exemplo de uso sem interface

```bash
python exemplos/exemplo_uso.py
```

```python
from calculus import estimar_volume, calcular_erro_percentual
from model import TetoInclinado

galpao = TetoInclinado(largura=4, comprimento=5, altura_min=2, altura_max=4)
print(galpao.volume_analitico())                 # 60.0 m³ (integral)

r = estimar_volume(galpao, n_amostras=50_000, semente=42)
print(r.volume_estimado, r.erro_padrao)          # 60.16 m³ ± 0.155 m³
print(calcular_erro_percentual(r.volume_estimado, 60.0))   # 0.26 %
```

### Testes

```bash
pip install -r requirements-dev.txt
python -m pytest
```

---

## 📐 Conceitos de Cálculo aplicados

### Volume como integral (Cálculo III)

O volume de uma região sólida $E$ é a integral tripla $V = \iiint_E dV$. Quando o sólido fica entre o piso e uma superfície $z = f(x, y)$ sobre uma base $D$, ele é a integral dupla $V = \iint_D f(x,y)\,dA$ — a extensão para duas variáveis da integral definida de Cálculo I e II, vista como soma de fatias.

**Cômodo retangular** — região $E = [0, L] \times [0, C] \times [0, H]$. Como os limites são constantes, o Teorema de Fubini permite integrar uma variável por vez:

$$V = \int_0^H \int_0^C \int_0^L dx\,dy\,dz = L \cdot C \cdot H$$

Exemplo: $5 \times 8 \times 3 = 120\ \text{m}^3$.

**Teto inclinado (galpão monoágua)** — a altura do teto varia linearmente de $h_1$ (em $x = 0$) a $h_2$ (em $x = L$): $f(x,y) = h_1 + \frac{h_2 - h_1}{L}x$.

$$V = \int_0^C \int_0^L \left(h_1 + \frac{h_2 - h_1}{L}x\right)dx\,dy = L \cdot C \cdot \frac{h_1 + h_2}{2}$$

Exemplo: $L = 4$, $C = 5$, $h_1 = 2$, $h_2 = 4$ → $V = 60\ \text{m}^3$.

**Verificação simbólica:** `src/volume.py` monta e resolve a integral dupla do cômodo com SymPy e obtém a fórmula $a \cdot b \cdot h$. Os testes conferem que ela coincide com a fórmula usada pelo app. Para ver a integral no terminal: `python src/volume.py`.

### Método de Monte Carlo

1. Coloca-se o sólido dentro de uma **caixa delimitadora** de volume conhecido.
2. Sorteiam-se $N$ pontos uniformemente na caixa.
3. A **função de pertencimento** testa as desigualdades do modelo e diz quais pontos caíram dentro.
4. O volume é estimado pela proporção de acertos:

$$V \approx V_{\text{caixa}} \cdot \frac{N_{\text{dentro}}}{N}$$

Cada ponto é um ensaio de Bernoulli com probabilidade $p = V / V_{\text{caixa}}$, então o **erro padrão** da estimativa é

$$\sigma_V = V_{\text{caixa}} \sqrt{\frac{\hat p\,(1 - \hat p)}{N}}$$

que diminui na proporção de $1/\sqrt{N}$ (Lei dos Grandes Números). A comparação com o valor exato é feita pelo **erro percentual** $|V_{\text{est}} - V| / V \times 100$.

> **Caixa delimitadora do cômodo:** o cômodo retangular coincide com a sua menor caixa. Se ela fosse usada, 100% dos pontos cairiam dentro e o erro seria sempre zero, sem mostrar nada do método. Por isso a caixa do cômodo tem 20% de folga em cada dimensão. No teto inclinado, a menor caixa (altura até $h_2$) já deixa pontos de fora.

---

## 🗂️ Estrutura do repositório

```text
├── src/
│   ├── main.py            # Interface Streamlit (ponto de entrada)
│   ├── calculus.py        # Volumes analíticos, Monte Carlo, erro padrão e erro percentual
│   ├── model.py           # Contrato Solido, ComodoRetangular, TetoInclinado e catálogo ESTRUTURAS
│   ├── volume.py          # Integral do cômodo resolvida simbolicamente com SymPy
│   └── visualization.py   # Gráfico 3D (malha + pontos) com Plotly
├── tests/                 # Testes automatizados (pytest)
├── exemplos/
│   └── exemplo_uso.py     # Uso dos módulos sem a interface
├── docs/
│   ├── img/               # Capturas de tela
│   └── relatorio_link     # Link do artigo técnico
├── requirements.txt
└── requirements-dev.txt
```

**Como adicionar uma estrutura nova:** criar uma classe em `src/model.py` que herde de `Solido` (volume analítico, função de pertencimento, caixa delimitadora, malha e integral em LaTeX) e registrá-la em `ESTRUTURAS`. A interface, o Monte Carlo e o gráfico passam a funcionar com ela sem outras mudanças.

---

## 📈 Resultados

Semente fixa 42. Valores gerados por `python exemplos/exemplo_uso.py`.

**Teto inclinado** (4 × 5 m, altura de 2 a 4 m) — volume exato 60 m³, caixa delimitadora 80 m³:

| Amostras (N) | Volume estimado | Erro padrão | Erro percentual |
|---:|---:|---:|---:|
| 1.000 | 60,64 m³ | 1,084 m³ | 1,07% |
| 10.000 | 59,68 m³ | 0,348 m³ | 0,53% |
| 50.000 | 60,16 m³ | 0,155 m³ | 0,26% |
| 100.000 | 60,02 m³ | 0,110 m³ | 0,03% |

**Cômodo retangular** (5 × 8 × 3 m) — volume exato 120 m³, caixa delimitadora 207,36 m³:

| Amostras (N) | Volume estimado | Erro padrão | Erro percentual |
|---:|---:|---:|---:|
| 1.000 | 117,57 m³ | 3,249 m³ | 2,02% |
| 10.000 | 120,81 m³ | 1,023 m³ | 0,67% |
| 50.000 | 120,03 m³ | 0,458 m³ | 0,03% |
| 100.000 | 119,74 m³ | 0,324 m³ | 0,21% |

O erro padrão cai cerca de 10 vezes quando N aumenta 100 vezes, como prevê a taxa $1/\sqrt{N}$. O erro percentual de uma execução isolada oscila (é aleatório), mas fica sempre na faixa do erro padrão.

| Teto inclinado | Convergência |
|---|---|
| ![Modelo 3D do teto inclinado](docs/img/modelo3d_teto_inclinado.png) | ![Gráfico de convergência](docs/img/convergencia.png) |

---

## 🧪 Testes e validação

`python -m pytest` roda 27 testes, que verificam:

* as fórmulas analíticas (120 m³ e 60 m³ nos exemplos; teto com alturas iguais = paralelepípedo), incluindo a integral simbólica em SymPy;
* o Monte Carlo num dublê de teste (`MeiaCaixa`, cubo cortado ao meio, volume 0,5 m³) com erro abaixo de 2%;
* a reprodutibilidade com semente fixa;
* a função de pertencimento, incluindo pontos sobre paredes, piso e teto (fronteira fechada);
* a rejeição de medidas nulas ou negativas (`ValueError`);
* que o volume exato fica a menos de 4 erros padrão da estimativa, nas duas estruturas.

---

## 🛠️ Tecnologias

* **Python** · **SymPy** (integral simbólica) · **NumPy** (sorteio e testes vetorizados, sem laços `for`)
* **Plotly** (malha 3D e nuvem de pontos; no máximo 2.000 pontos desenhados para o navegador não travar)
* **Streamlit** (interface web)
* **pytest** (testes) · **Git e GitHub** (Issues, branches e Pull Requests)

---

## 💡 Limitações e próximos passos

* Hoje a aplicação tem duas estruturas: cômodo retangular e teto inclinado.
* Próximas etapas: domo semiesférico (coordenadas esféricas e Jacobiano, $dV = \rho^2 \sin\varphi\,d\rho\,d\varphi\,d\theta$), coberturas curvas (cilíndricas e parabólicas) e combinação de sólidos.

---

## 📚 Referências

* ANTON, H.; BIVENS, I.; DAVIS, S. *Cálculo*. 10. ed. Porto Alegre: Bookman, 2014. v. 2.
* GUIDORIZZI, H. L. *Um Curso de Cálculo*. Vol. 2 e 3. 5. ed. Rio de Janeiro: LTC, 2002.
* KROESE, D. P. et al. Why the Monte Carlo method is so important today. *WIREs Computational Statistics*, v. 6, n. 6, p. 386–392, 2014.
* STEWART, J. *Cálculo*. 8. ed. São Paulo: Cengage Learning, 2016. v. 2.
* THOMAS, G. B. *Cálculo*. Vol. 2. 10. ed. São Paulo: Addison-Wesley, 2002.
