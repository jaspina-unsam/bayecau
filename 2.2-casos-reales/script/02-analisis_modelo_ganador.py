# Práctica 2.2 — Ejercicio 2, punto 3 del objetivo opcional: análisis del modelo de mayor
# evidencia ("Concentracion", ver 02-comparacion_modelos.py y 02-evidencia_smc.py).
#   (a) P(operador i trabajó mal | Datos)
#   (b) posterior marginal del desempeño del test en cada contexto (baja y alta)
#   (c) P(p_i > p_j | Datos) entre cepas en concentración baja, con muestras CONJUNTAS
#
# Como pide el PDF, el selector sirve para comparar modelos pero no para estudiar sus
# posteriors: acá se ajusta el modelo ganador solo. Para comparar, se ajusta también el
# modelo Operadores del profesor y se muestran los dos.

from pathlib import Path

import arviz as az
import numpy as np
import pandas as pd
import pymc as pm
import pytensor.tensor as pt
from matplotlib import pyplot as plt

AQUI = Path(__file__).parent
FIG = AQUI / "../figuras"
data = pd.read_csv(AQUI / "../datos/02-positivos_por_cepas_verdaderos.csv")
contextos = ["20par-DTU1", "20par-DTU2", "20par-DTU6", "50par-DTU1", "50par-DTU2", "50par-DTU6"]
cepas = ["DTU1", "DTU2", "DTU6"]
labs = data["Laboratorio"].to_numpy()
N = 3
n = np.round(data[contextos].to_numpy() / 100 * N).astype(int)


def log_binom(p_mat):
    return pm.logp(pm.Binomial.dist(n=N, p=p_mat), n).sum(axis=1)


def ajustar(nombre):
    with pm.Model():
        if nombre == "Concentracion":
            p_baja = pm.Beta("p_baja", alpha=2, beta=2, shape=3)
            g = pm.Beta("g", alpha=1, beta=1, shape=3)      # fracción "rescatada" en alta
            p_alta = p_baja + (1 - p_baja) * g
        else:  # Operadores (profesor): los 6 desempeños independientes
            p_todo = pm.Beta("p_todo", alpha=2, beta=2, shape=6)
            p_baja, p_alta = p_todo[:3], p_todo[3:]
        p = pm.Deterministic("p", pt.concatenate([p_baja, p_alta]))
        q = pm.Beta("q", alpha=1, beta=9)
        r = pm.Beta("r", alpha=1, beta=1)
        log_bien = pt.log(1 - q) + log_binom(p)
        log_mal = pt.log(q) + log_binom(p * r)
        pm.Potential("verosimilitud", pt.logaddexp(log_bien, log_mal).sum())
        # ec. 9 del PDF: P(C_i = 1 | n_i, p, q, r), una por muestra del posterior
        pm.Deterministic("prob_mal", pm.math.sigmoid(log_mal - log_bien))
        traza = pm.sample(2000, tune=2000, chains=4, target_accept=0.95,
                          progressbar=False, random_seed=7)
    res = az.summary(traza, var_names=["p", "q", "r"])
    print(f"\n[{nombre}] {int(traza.sample_stats['diverging'].values.sum())} divergencias, "
          f"r_hat máximo {res['r_hat'].max():.3f}")
    print(res[["mean", "sd", "hdi_3%", "hdi_97%", "r_hat"]].round(3) if "hdi_3%" in res else res.round(3))
    return traza


trazas = {m: ajustar(m) for m in ["Concentracion", "Operadores"]}


def muestras(traza, var):
    v = traza.posterior[var].values
    return v.reshape(-1, *v.shape[2:])


# (a) P(C_i = 1 | Datos) ---------------------------------------------------------------
print("\n(a) P(operador trabajó mal | Datos)")
print(f"{'Lab':6s} {'Concentracion':>14s} {'Operadores':>11s}   datos (baja | alta)")
pm_c = muestras(trazas["Concentracion"], "prob_mal").mean(0)
pm_o = muestras(trazas["Operadores"], "prob_mal").mean(0)
for i, lab in enumerate(labs):
    print(f"{lab:6s} {pm_c[i]:14.3f} {pm_o[i]:11.3f}   {n[i, :3]} | {n[i, 3:]}")

fig, ax = plt.subplots(figsize=(10, 4))
xx = np.arange(len(labs))
ax.bar(xx - .2, pm_c, .4, label="Concentración (ganador)")
ax.bar(xx + .2, pm_o, .4, label="Operadores (profesor)", alpha=.7)
ax.set_xticks(xx, labs, rotation=45)
ax.set_ylabel("P(trabajó mal | Datos)")
ax.set_title("(a) Probabilidad de que cada operador haya trabajado mal")
ax.legend()
plt.tight_layout()
plt.savefig(FIG / "ej2_a_operadores.png", dpi=150)
plt.close()

# (b) Marginales de p_c --------------------------------------------------------------------
P = muestras(trazas["Concentracion"], "p")   # (muestras, 6) -- conjuntas
Po = muestras(trazas["Operadores"], "p")
print("\n(b) Desempeño por contexto: media [IC 95 %]")
for c, ctx in enumerate(contextos):
    lo, hi = np.percentile(P[:, c], [2.5, 97.5])
    lo2, hi2 = np.percentile(Po[:, c], [2.5, 97.5])
    print(f"  {ctx:11s} Concentración {P[:, c].mean():.3f} [{lo:.3f}, {hi:.3f}]   "
          f"Operadores {Po[:, c].mean():.3f} [{lo2:.3f}, {hi2:.3f}]")

fig, axes = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
bins = np.linspace(0, 1, 101)
for ax, cols, titulo in [(axes[0], [0, 1, 2], "Concentración baja (20 par.Eq/ml)"),
                         (axes[1], [3, 4, 5], "Concentración alta (50 par.Eq/ml)")]:
    for k, c in enumerate(cols):
        ax.hist(P[:, c], bins=bins, density=True, alpha=.5, color=f"C{k}", label=cepas[k])
    ax.set_title(titulo)
    ax.set_xlabel("Desempeño p (prob. de positivo en muestra con parásito)")
    ax.set_xlim(.3, 1)
    ax.legend()
axes[0].set_ylabel("Densidad posterior")
fig.suptitle("(b) Posterior marginal del desempeño del test — modelo Concentración")
plt.tight_layout()
plt.savefig(FIG / "ej2_b_desempenos.png", dpi=150)
plt.close()

# (c) P(p_i > p_j | Datos) en baja, con muestras conjuntas ----------------------------------
# Cada fila de P es un "universo" del posterior conjunto: comparar dentro de la misma fila.
# Barajando una columna se rompe la correlación (= producto de marginales), para comparar.
rng = np.random.default_rng(0)
print("\n(c) P(p_fila > p_columna | Datos), concentración baja")
for nombre, M in [("Concentración", P), ("Operadores", Po)]:
    print(f"  {nombre}: conjuntas  [producto de marginales]")
    print("          " + "  ".join(f"{c:>15s}" for c in cepas))
    for i in range(3):
        fila = []
        for j in range(3):
            if i == j:
                fila.append(f"{'-':>15s}")
                continue
            conj = np.mean(M[:, i] > M[:, j])
            marg = np.mean(M[:, i] > rng.permutation(M[:, j]))
            fila.append(f"{conj:6.3f} [{marg:5.3f}]")
        print(f"   {cepas[i]:6s} " + "  ".join(fila))
corr = np.corrcoef(P[:, :3].T)
print(f"  Correlación posterior entre los p de baja (Concentración):\n{np.round(corr, 3)}")

q_s, r_s = muestras(trazas["Concentracion"], "q"), muestras(trazas["Concentracion"], "r")
print(f"\nq (prob. de operador malo) = {q_s.mean():.3f};  r (factor de reducción) = {r_s.mean():.3f}")
print(f"Figuras en {FIG.resolve()}")
