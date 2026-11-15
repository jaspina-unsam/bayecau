# Práctica 2.2 — Ejercicio 1: significancia estadística de los experimentos causales.
#
# Pasaje de mensajes con conteos (ecuaciones 4, 5 y 6 del PDF), una pasada forward y
# una backward, para la cadena de control p_t y la de tratamiento q_t.
#
# Base: el código que el profesor escribió en vivo en la clase 14 (16/10) y subió como
# soluciones/Ejercicio1.py ("Falta significancia estadística y optimización del Lambda").
# Diferencias con ese archivo:
#   - el prior (1, 20) entra en t = 0 en las dos cadenas (en el original tratamiento
#     arrancaba sin prior y control usaba `t` antes de definirla);
#   - el posterior se calcula cuando cada mes ya recibió los tres mensajes;
#   - una función en vez del mismo bloque copiado dos veces.
#
# Lo que agrega (los 4 objetivos de la sección 1 del PDF actualizado el 05/11):
#   1. pasaje de mensajes forward-backward para p_t y q_t;
#   2. elegir lambda maximizando la log-evidencia, por separado para cada cadena,
#      y graficar log-evidencia vs lambda;
#   3. graficar mes a mes el posterior de p_t y q_t con el lambda elegido;
#   4. P(q_t > p_t | Datos) mes a mes, comparada con el modelo base (cada mes solo).
#
# Correr desde cualquier carpeta:  python script/01-pasaje_de_mensajes.py
# Necesita numpy, pandas, scipy y matplotlib (no necesita PyMC).

from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib import pyplot as plt
from scipy.stats import beta, betabinom

AQUI = Path(__file__).parent
FIGURAS = AQUI / "../figuras"
FIGURAS.mkdir(exist_ok=True)

# ---------------------------------------------------------------------------------
# Datos
# ---------------------------------------------------------------------------------
data = pd.read_csv(AQUI / "../datos/01-Incrementalidad.csv", encoding="utf-8-sig")


def serie(tipo):
    return data[data["Tipo"] == tipo]["online_schedules"].to_numpy()


meses = data["Mes"].unique()
T = len(meses)
n_C, N_C = serie("Eventos CG"), serie("Usuarios CG")                    # control
n_T, N_T = serie("Eventos Tratamiento"), serie("Usuarios Tratamiento")  # tratamiento
etiquetas = [f"{str(m)[:4]}-{str(m)[4:]}" for m in meses]

# ---------------------------------------------------------------------------------
# 1. Pasaje de mensajes
# ---------------------------------------------------------------------------------
# Cada mensaje es un par de conteos (alfa, beta) = los parámetros de una Beta.
#   multiplicar dos mensajes Beta  ->  sumar sus conteos
#   "olvidar" parte de un mensaje   ->  multiplicar sus conteos por lambda (0 < lambda <= 1)
PRIOR = np.array([1.0, 20.0])  # Beta(1, 20): prior de p_0 (y de q_0)


def pasaje_de_mensajes(n, N, lam, prior=PRIOR):
    """Devuelve posterior, withinPrior (T x 2) y la log-evidencia de cada mes (ec. 6)."""
    T = len(n)
    likelihood = np.column_stack([n, N - n]).astype(float)  # (n_t, N_t - n_t)
    forwardPrior = np.zeros((T, 2))
    backwardPrior = np.zeros((T, 2))  # el último mes no recibe nada de adelante: (0, 0)

    # forward: el prior entra UNA sola vez, por el primer mes
    forwardPrior[0] = prior
    for t in range(T - 1):
        forwardPosterior = forwardPrior[t] + likelihood[t]   # lo que p_t sabe sin el futuro
        forwardPrior[t + 1] = lam * forwardPosterior         # se lo manda a p_{t+1}, descontado

    # backward: lo que p_t le manda a p_{t-1} NO incluye lo que vino de p_{t-1}
    for t in range(T - 1, 0, -1):
        backwardPosterior = backwardPrior[t] + likelihood[t]
        backwardPrior[t - 1] = lam * backwardPosterior

    withinPrior = forwardPrior + backwardPrior   # todo menos los datos del mes t
    posterior = withinPrior + likelihood         # ec. 4

    # ec. 6: predecir n_t con el withinPrior (leave-one-out). Beta-Binomial porque
    # integramos la incertidumbre sobre p_t.
    log_ev = betabinom.logpmf(n, N, withinPrior[:, 0], withinPrior[:, 1])
    return posterior, withinPrior, log_ev


# ---------------------------------------------------------------------------------
# 2. Elegir lambda: grilla en escala logarítmica, por separado para cada cadena
# ---------------------------------------------------------------------------------
# Escala log porque el óptimo está muy cerca de 0 (lambda descuenta CONTEOS, y en
# tratamiento los conteos son de cientos de miles).
grilla = np.logspace(-4, 0, 801)


def log_evidencia(n, N, lam):
    return pasaje_de_mensajes(n, N, lam)[2].sum()


le_C = np.array([log_evidencia(n_C, N_C, l) for l in grilla])
le_T = np.array([log_evidencia(n_T, N_T, l) for l in grilla])
le_un_lambda = le_C + le_T  # modelo alternativo: un único lambda para las dos cadenas

lam_C, lam_T = grilla[le_C.argmax()], grilla[le_T.argmax()]
lam_uno = grilla[le_un_lambda.argmax()]

print("== Elección de lambda (log-evidencia leave-one-out, en nats) ==")
print(f"control:      lambda* = {lam_C:.4f}   log-evidencia = {le_C.max():9.2f}")
print(f"tratamiento:  lambda* = {lam_T:.4f}   log-evidencia = {le_T.max():9.2f}")
print(f"dos lambdas (suma):                    log-evidencia = {le_C.max() + le_T.max():9.2f}")
print(f"un lambda:    lambda* = {lam_uno:.4f}   log-evidencia = {le_un_lambda.max():9.2f}")
print(f"lambda = 0.5 (el de la clase):         log-evidencia = "
      f"{log_evidencia(n_C, N_C, .5) + log_evidencia(n_T, N_T, .5):9.2f}")
print(f"lambda -> 0 (meses independientes):    log-evidencia = "
      f"{log_evidencia(n_C, N_C, 1e-12) + log_evidencia(n_T, N_T, 1e-12):9.2f}")
dif = le_C.max() + le_T.max() - le_un_lambda.max()
print(f"Dos lambdas vs uno: {dif:.2f} nats = {np.exp(dif):.0f} veces más probable\n")


def intervalo(le, masa=0.95):
    """Intervalo de lambda que concentra `masa` del 'posterior' (prior uniforme en log lambda)."""
    w = np.exp(le - le.max())
    w /= w.sum()
    acum = np.cumsum(w)
    return grilla[np.searchsorted(acum, (1 - masa) / 2)], grilla[np.searchsorted(acum, 1 - (1 - masa) / 2)]


for nombre, le in [("control", le_C), ("tratamiento", le_T)]:
    a, b = intervalo(le)
    print(f"IC 95 % de lambda ({nombre}, prior uniforme en log10 lambda): [{a:.4f}, {b:.4f}]")

fig, axes = plt.subplots(1, 2, figsize=(11, 4))
for ax, (nombre, le, lam, c) in zip(axes, [("Control $p_t$", le_C, lam_C, "C0"),
                                           ("Tratamiento $q_t$", le_T, lam_T, "C1")]):
    ax.plot(grilla, le, color=c)
    ax.axvline(lam, color=c, ls="--", lw=1)
    ax.set_xscale("log")
    ax.set_ylim(le.max() - 40, le.max() + 3)
    ax.set_xlabel(r"$\lambda$ (escala log)")
    ax.set_ylabel(r"log P(Datos | $\lambda$)  [nats]")
    ax.set_title(f"{nombre}: $\\lambda^*$ = {lam:.3f}")
plt.tight_layout()
plt.savefig(FIGURAS / "ej1_log_evidencia_lambda.png", dpi=150)
plt.close()

# ---------------------------------------------------------------------------------
# 3. Posteriors mes a mes con el lambda elegido (uno por cadena)
# ---------------------------------------------------------------------------------
post_C, within_C, _ = pasaje_de_mensajes(n_C, N_C, lam_C)
post_T, within_T, _ = pasaje_de_mensajes(n_T, N_T, lam_T)

print("\nMes      posterior control (a, b)         posterior tratamiento (a, b)")
for t, m in enumerate(etiquetas):
    print(f"{m}  ({post_C[t, 0]:8.1f}, {post_C[t, 1]:10.1f})   ({post_T[t, 0]:9.1f}, {post_T[t, 1]:11.1f})")

x = np.arange(T)
fig, ax = plt.subplots(figsize=(9, 4.5))
for c, (nombre, post, n, N) in enumerate([("Control", post_C, n_C, N_C),
                                          ("Tratamiento", post_T, n_T, N_T)]):
    a, b = post[:, 0], post[:, 1]
    ax.plot(x, beta.mean(a, b), color=f"C{c}", lw=2, label=f"{nombre}: media posterior")
    ax.fill_between(x, beta.ppf(.025, a, b), beta.ppf(.975, a, b), color=f"C{c}", alpha=.25,
                    label=f"{nombre}: IC 95 %")
    ax.plot(x, n / N, "o", color=f"C{c}", ms=5, label=f"{nombre}: frecuencia observada n/N")
ax.set_xticks(x, etiquetas, rotation=45)
ax.set_ylabel("Desempeño (prob. de conversión)")
ax.set_title(f"Posterior mes a mes  ($\\lambda_p$ = {lam_C:.3f}, $\\lambda_q$ = {lam_T:.3f})")
ax.legend(fontsize=8, ncol=2)
plt.tight_layout()
plt.savefig(FIGURAS / "ej1_posteriors.png", dpi=150)
plt.close()

# ---------------------------------------------------------------------------------
# 4. Significancia: P(q_t > p_t | Datos)
# ---------------------------------------------------------------------------------
# Con lambda fijo las dos cadenas no comparten nada, así que el posterior conjunto de
# (p_t, q_t) es el producto de las marginales y
#     P(q > p) = ∫ f_q(x) · F_p(x) dx     (densidad de q por la acumulada de p)
# que integramos numéricamente en una grilla fina.


def prob_q_mayor_p(ap, bp, aq, bq, puntos=200_001):
    lo = min(beta.ppf(1e-9, ap, bp), beta.ppf(1e-9, aq, bq))
    hi = max(beta.ppf(1 - 1e-9, ap, bp), beta.ppf(1 - 1e-9, aq, bq))
    xs = np.linspace(lo, hi, puntos)
    return np.trapezoid(beta.pdf(xs, aq, bq) * beta.cdf(xs, ap, bp), xs)


# Modelo base: cada mes por separado, Beta(1 + n, 20 + N - n)
base_C = np.column_stack([PRIOR[0] + n_C, PRIOR[1] + N_C - n_C])
base_T = np.column_stack([PRIOR[0] + n_T, PRIOR[1] + N_T - n_T])
p_base = np.array([prob_q_mayor_p(*base_C[t], *base_T[t]) for t in range(T)])
p_msj = np.array([prob_q_mayor_p(*post_C[t], *post_T[t]) for t in range(T)])

# Chequeo Monte Carlo (debe coincidir con la integral a ~3 decimales)
rng = np.random.default_rng(0)
p_mc = np.array([(rng.beta(*post_T[t], 400_000) > rng.beta(*post_C[t], 400_000)).mean()
                 for t in range(T)])

print("\n== P(q_t > p_t | Datos) ==")
print("Mes      mes por separado   pasaje de mensajes   (chequeo Monte Carlo)")
for t, m in enumerate(etiquetas):
    print(f"{m}   {p_base[t]:15.3f}   {p_msj[t]:18.3f}   ({p_mc[t]:.3f})")
print(f"Meses con P > 0.95: base {int((p_base > .95).sum())}/{T}, mensajes {int((p_msj > .95).sum())}/{T}")

fig, ax = plt.subplots(figsize=(9, 4))
ax.plot(x, p_msj, "k-o", label="Modelo temporal (pasaje de mensajes)")
ax.plot(x, p_base, "o--", color="gray", label="Cada mes por separado (modelo base)")
ax.axhline(.95, color="k", ls=":", lw=1)
ax.text(T - 1, .955, "0.95", ha="right", va="bottom", fontsize=8)
ax.set_xticks(x, etiquetas, rotation=45)
ax.set_ylim(.5, 1.01)
ax.set_ylabel(r"P($q_t > p_t$ | Datos)")
ax.set_title("¿La campaña mejora la conversión? Significancia mes a mes")
ax.legend(fontsize=8, loc="lower right")
plt.tight_layout()
plt.savefig(FIGURAS / "ej1_significancia.png", dpi=150)
plt.close()

# Diferencia q_t - p_t (el efecto causal de la campaña), por si lo preguntan
print("\nEfecto q_t - p_t (media posterior, en puntos por mil):")
print("  " + "  ".join(f"{1000 * (beta.mean(*post_T[t]) - beta.mean(*post_C[t])):.2f}" for t in range(T)))
print(f"\nFiguras guardadas en {FIGURAS.resolve()}")
