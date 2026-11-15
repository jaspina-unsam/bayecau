# Práctica 2.2 — Ejercicio 3: evaluación de tests diagnósticos sin gold standard.
#
# OJO: el profesor no subió simulate.py / simulate_scenarios.py / copula.py (lo reconoció
# en la clase del 13/11 y dijo que este ejercicio "claramente no se va a evaluar").
# Siguiendo lo que propuso en esa clase ("generen datos ustedes mismos"), los datos se
# simulan acá:
#   - 3 tests (secciones 3.4–3.5): 4 comunidades con prevalencias 0.2, 0.4, 0.6, 0.8 y
#     3000 pacientes cada una. Enfermos: diagnósticos con la distribución conjunta del
#     Cuadro 3 del PDF (s = 0.80, 0.75, 0.70; cov(1,2) = 0.12, el resto 0). Sanos: SUPUESTO
#     nuestro (el PDF no lo da): tests independientes con especificidades 0.95, 0.90, 0.85.
#   - 10 tests (sección 3.6.1): 5 comunidades (prevalencias 0.1 ... 0.9), 3000 personas c/u,
#     cópula gaussiana con escenarios "random" y "two groups".
#
# Modelos (PyMC):
#   1. Hui-Walter con 3 tests (tests condicionalmente independientes).
#   2. Dendukuri para los pares 1-2 (con covarianza) y 1-3 (sin covarianza).
#   3. Harmony (template_huiwalter de runjags) con 3 tests.
#   4. Dendukuri para todos los pares, escenarios random y two groups (T = 10).
#
# Tarda ~10 minutos en total. Figuras en ../figuras/ej3_*.png

from itertools import combinations
from pathlib import Path

import arviz as az
import numpy as np
import pymc as pm
import pytensor.tensor as pt
from matplotlib import pyplot as plt
from scipy.stats import multivariate_normal, norm

AQUI = Path(__file__).parent
FIG = AQUI / "../figuras"
FIG.mkdir(exist_ok=True)
rng = np.random.default_rng(2026)
SAMPLE = dict(draws=2000, tune=1500, chains=4, target_accept=0.95, progressbar=False, random_seed=1)


def chequeo(traza, nombre):
    div = int(traza.sample_stats["diverging"].values.sum()) if "diverging" in traza.sample_stats else 0
    rh = az.rhat(traza)
    rmax = max(float(rh[v].max()) for v in rh.data_vars)
    print(f"[{nombre}] divergencias: {div}   r_hat máximo: {rmax:.3f}")
    return div, rmax


def resumen(traza, var):
    x = traza.posterior[var].values.reshape(-1, *traza.posterior[var].shape[2:])
    return np.median(x, 0), np.percentile(x, 2.5, 0), np.percentile(x, 97.5, 0)


# =====================================================================================
# Datos simulados con 3 tests
# =====================================================================================
# Patrón k = 0..7: el bit t del índice es el resultado del test t+1 (como en el PDF).
# Cuadro 3: P(x, y, z) para ENFERMOS (x = test 1, y = test 2, z = test 3)
P3_enf = {(0, 0, 0): .045, (1, 0, 0): .03, (0, 1, 0): .015, (1, 1, 0): .21,
          (0, 0, 1): .125, (1, 0, 1): .05, (0, 1, 1): .015, (1, 1, 1): .51}
patrones = [tuple((k >> t) & 1 for t in range(3)) for k in range(8)]
p_enf = np.array([P3_enf[v] for v in patrones])
x_true3 = np.array([.95, .90, .85])  # especificidades (supuesto nuestro)
p_sano = np.array([np.prod([(1 - x_true3[t]) if v[t] else x_true3[t] for t in range(3)])
                   for v in patrones])
s_true3 = np.array([.80, .75, .70])
cov_s_true3 = {(0, 1): .12, (0, 2): 0., (1, 2): 0.}
prev3 = np.array([.2, .4, .6, .8])
N3 = 3000

conteos3 = np.zeros((4, 8), int)  # comunidad x patrón
for c, pc in enumerate(prev3):
    enfermo = rng.random(N3) < pc
    k_enf = rng.choice(8, enfermo.sum(), p=p_enf)
    k_sano = rng.choice(8, (~enfermo).sum(), p=p_sano)
    conteos3[c] = np.bincount(np.concatenate([k_enf, k_sano]), minlength=8)


def conteos_par(conteos, a, b, T):
    """De conteos de patrones completos a conteos del par (a, b): orden 00, 01, 10, 11
    (primer dígito = test a, segundo = test b)."""
    out = np.zeros((conteos.shape[0], 4), int)
    for k in range(2 ** T):
        va, vb = (k >> a) & 1, (k >> b) & 1
        out[:, 2 * va + vb] += conteos[:, k]
    return out


# =====================================================================================
# Modelo 1: Hui-Walter (3 tests, independencia condicional)
# =====================================================================================
with pm.Model():
    prev = pm.Beta("prev", 1, 1, shape=4)
    s = pm.Beta("s", 2, 1, shape=3)
    x = pm.Beta("x", 2, 1, shape=3)
    V = np.array(patrones)  # (8, 3)
    P_enf = pt.prod(pt.where(V == 1, s, 1 - s), axis=1)    # (8,)
    P_sano = pt.prod(pt.where(V == 1, 1 - x, x), axis=1)   # (8,)
    q = prev[:, None] * P_enf + (1 - prev[:, None]) * P_sano
    pm.Potential("lik", (conteos3 * pt.log(q)).sum())
    traza_hw = pm.sample(**SAMPLE)
chequeo(traza_hw, "Hui-Walter")

# =====================================================================================
# Modelo 2 y 4: Dendukuri (para un par, o para todos los pares en un único modelo)
# =====================================================================================


def dendukuri(pair_counts, pares, T, C):
    """pair_counts: (pares, comunidades, 4) en orden 00, 01, 10, 11.
    Variables: prevalencia por comunidad, s_t y x_t por test, cs y cx por par."""
    prev = pm.Beta("prev", 1, 1, shape=C)
    s = pm.Beta("s", 2, 1, shape=T)
    x = pm.Beta("x", 2, 1, shape=T)
    a = np.array([i for i, _ in pares])
    b = np.array([j for _, j in pares])
    sa, sb, xa, xb = s[a], s[b], x[a], x[b]

    # Covarianzas dentro de los límites que dejan todas las celdas >= 0 (sección 3.4):
    #   max(-(1-sa)(1-sb), -sa sb) <= cs <= min(sa (1-sb), (1-sa) sb)   (idem con x)
    def acotada(nombre, ua, ub):
        lo = pt.maximum(-(1 - ua) * (1 - ub), -ua * ub)
        hi = pt.minimum(ua * (1 - ub), (1 - ua) * ub)
        w = pm.Beta(f"w_{nombre}", 1, 1, shape=len(pares))
        return pm.Deterministic(nombre, lo + (hi - lo) * w)

    cs = acotada("cs", sa, sb)
    cx = acotada("cx", xa, xb)
    # Enfermos (P de positivo = s):  00, 01, 10, 11
    e = pt.stack([(1 - sa) * (1 - sb) + cs, (1 - sa) * sb - cs, sa * (1 - sb) - cs, sa * sb + cs], -1)
    # Sanos (P de negativo = x):
    h = pt.stack([xa * xb + cx, xa * (1 - xb) - cx, (1 - xa) * xb - cx, (1 - xa) * (1 - xb) + cx], -1)
    q = prev[None, :, None] * e[:, None, :] + (1 - prev[None, :, None]) * h[:, None, :]
    q = pt.clip(q, 1e-12, 1)
    pm.Potential("lik", (pair_counts * pt.log(q)).sum())


trazas_dk = {}
for par in [(0, 1), (0, 2)]:
    pc = conteos_par(conteos3, par[0], par[1], 3)[None]  # (1 par, 4 comunidades, 4)
    with pm.Model():
        dendukuri(pc, [(0, 1)], 2, 4)
        trazas_dk[par] = pm.sample(**SAMPLE)
    chequeo(trazas_dk[par], f"Dendukuri par {par[0] + 1}-{par[1] + 1}")

# =====================================================================================
# Modelo 3: "Harmony" (template_huiwalter de runjags, con covarianzas)
# =====================================================================================
# P(v1, v2, v3 | enfermo) = prod_t P(test t = v_t) + sum_{a<b} (+1 si v_a = v_b, -1 si no) cov_ab
# (ec. 11 del PDF). Puede dar probabilidades negativas: esas zonas se descartan.
pares3 = list(combinations(range(3), 2))
with pm.Model():
    prev = pm.Beta("prev", 1, 1, shape=4)
    s = pm.Beta("s", 2, 1, shape=3)
    x = pm.Beta("x", 2, 1, shape=3)
    cs = pm.Uniform("cs", -.2, .2, shape=3)
    cx = pm.Uniform("cx", -.2, .2, shape=3)
    V = np.array(patrones)
    signo = np.array([[1 if v[a] == v[b] else -1 for (a, b) in pares3] for v in patrones])  # (8, 3)
    P_enf = pt.prod(pt.where(V == 1, s, 1 - s), axis=1) + pt.dot(signo, cs)
    P_sano = pt.prod(pt.where(V == 1, 1 - x, x), axis=1) + pt.dot(signo, cx)
    q = prev[:, None] * P_enf + (1 - prev[:, None]) * P_sano
    valido = pt.all(P_enf > 0) & pt.all(P_sano > 0)
    pm.Potential("lik", pt.switch(valido, (conteos3 * pt.log(pt.clip(q, 1e-12, 1))).sum(), -np.inf))
    # El modelo tiene "paredes" (zonas con probabilidades < 0, log-verosimilitud = -inf).
    # NUTS se choca contra ellas (miles de divergencias), así que usamos un slice sampler,
    # que es lo que usa JAGS (el lenguaje que genera runjags) y tolera esas paredes.
    # Arranca en un punto válido: con covarianzas 0 todas las probabilidades son positivas.
    ini = {"prev": prev3, "s": np.full(3, .8), "x": np.full(3, .9), "cs": np.zeros(3), "cx": np.zeros(3)}
    traza_har = pm.sample(draws=20000, tune=5000, chains=4, step=pm.Slice(), initvals=ini,
                          progressbar=False, random_seed=3)
chequeo(traza_har, "Harmony")

# Por qué falla (ec. 12): sumando P(x=1, y=1, z) sobre z, Harmony da Px Py + 2 Cxy en vez de
# Px Py + Cxy. Lo verificamos numéricamente con los valores verdaderos:
Ps, C12 = s_true3, .12
harm = lambda v: np.prod([Ps[t] if v[t] else 1 - Ps[t] for t in range(3)]) + \
    sum((1 if v[a] == v[b] else -1) * (C12 if (a, b) == (0, 1) else 0) for a, b in pares3)
print(f"\nEc. 12 — P(x=1,y=1) verdadera = {Ps[0] * Ps[1] + C12:.3f};  "
      f"según Harmony = {harm((1, 1, 0)) + harm((1, 1, 1)):.3f}  (= Px Py + 2 Cxy)")

# ----------------------------- Figura: 3 tests ---------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
ax = axes[0]
etiquetas, xs = [], 0
for nombre, traza, idx in [("Hui-Walter", traza_hw, [0, 1, 2]),
                           ("Dendukuri 1-2", trazas_dk[(0, 1)], [0, 1]),
                           ("Dendukuri 1-3", trazas_dk[(0, 2)], [0, 2]),
                           ("Harmony", traza_har, [0, 1, 2])]:
    med, lo, hi = resumen(traza, "s")
    for k, t in enumerate(idx):
        ax.errorbar(xs, med[k], [[med[k] - lo[k]], [hi[k] - med[k]]], fmt="o", color=f"C{t}", capsize=3)
        ax.plot(xs, s_true3[t], "kx", ms=9)
        etiquetas.append(f"{nombre}\ns{t + 1}")
        xs += 1
    xs += .5
ax.set_xticks([i + .5 * (i >= 3) + .5 * (i >= 5) + .5 * (i >= 7) for i in range(len(etiquetas))],
              etiquetas, fontsize=7, rotation=60)
ax.set_ylabel("Sensibilidad")
ax.set_title("Sensibilidades: IC 95 % (color) vs verdadero (x)")
ax = axes[1]
items = [("Dendukuri 1-2\ncov12", trazas_dk[(0, 1)], 0, .12),
         ("Dendukuri 1-3\ncov13", trazas_dk[(0, 2)], 0, 0.),
         ("Harmony\ncov12", traza_har, 0, .12), ("Harmony\ncov13", traza_har, 1, 0.),
         ("Harmony\ncov23", traza_har, 2, 0.)]
for i, (lab, traza, k, verdad) in enumerate(items):
    med, lo, hi = resumen(traza, "cs")
    ax.errorbar(i, med[k], [[med[k] - lo[k]], [hi[k] - med[k]]], fmt="o", color="C3", capsize=3)
    ax.plot(i, verdad, "kx", ms=9)
ax.axhline(0, color="gray", lw=.5)
ax.set_xticks(range(len(items)), [i[0] for i in items], fontsize=8)
ax.set_ylabel("Covarianza de sensibilidad")
ax.set_title("Covarianzas: IC 95 % vs verdadero (x)")
plt.tight_layout()
plt.savefig(FIG / "ej3_tres_tests.png", dpi=150)
plt.close()

print("\nSensibilidades (mediana [IC95]) — verdaderas", s_true3)
for nombre, traza in [("Hui-Walter", traza_hw), ("Harmony", traza_har)]:
    med, lo, hi = resumen(traza, "s")
    print(f"  {nombre:11s}", "  ".join(f"{m:.3f} [{l:.3f},{h:.3f}]" for m, l, h in zip(med, lo, hi)))
for par, traza in trazas_dk.items():
    med, lo, hi = resumen(traza, "s")
    mc, lc, hc = resumen(traza, "cs")
    print(f"  Dendukuri {par[0] + 1}-{par[1] + 1}: s = " +
          "  ".join(f"{m:.3f} [{l:.3f},{h:.3f}]" for m, l, h in zip(med, lo, hi)) +
          f"   cov = {mc[0]:.3f} [{lc[0]:.3f},{hc[0]:.3f}]")
mc, lc, hc = resumen(traza_har, "cs")
print("  Harmony cov12, cov13, cov23:", "  ".join(f"{m:.3f} [{l:.3f},{h:.3f}]" for m, l, h in zip(mc, lc, hc)))

# =====================================================================================
# Modelo 4: Dendukuri para todos los pares, T = 10 (escenarios random y two groups)
# =====================================================================================
T10, prev10, N10 = 10, np.array([.1, .3, .5, .7, .9]), 3000
s_true10 = np.linspace(.80, .92, T10)
x_true10 = np.linspace(.86, .95, T10)[::-1]


def correlacion(escenario):
    R = np.eye(T10)
    if escenario == "random":           # correlación aleatoria válida entre los primeros 7
        L = rng.normal(0, 1, (7, 2)) * .55
        S = L @ L.T + np.diag(np.ones(7))
        d = np.sqrt(np.diag(S))
        R[:7, :7] = S / np.outer(d, d)
    else:                               # two groups: 0.5 dentro de cada grupo de 5
        for g in (range(5), range(5, 10)):
            for i in g:
                for j in g:
                    R[i, j] = 1 if i == j else .5
    return R


def cov_binaria(u, R):
    """cov de dos binarias que valen 1 cuando Z_a < Phi^-1(u_a) (cópula gaussiana)."""
    out = {}
    for a, b in combinations(range(T10), 2):
        p11 = multivariate_normal.cdf([norm.ppf(u[a]), norm.ppf(u[b])], cov=[[1, R[a, b]], [R[a, b], 1]])
        out[(a, b)] = p11 - u[a] * u[b]
    return out


resultados10 = {}
for escenario in ["random", "two groups"]:
    R = correlacion(escenario)
    pares = list(combinations(range(T10), 2))
    pc = np.zeros((len(pares), len(prev10), 4), int)
    for c, pr in enumerate(prev10):
        enfermo = rng.random(N10) < pr
        Z = rng.multivariate_normal(np.zeros(T10), R, N10)
        umbral = np.where(enfermo[:, None], norm.ppf(s_true10), norm.ppf(1 - x_true10))
        D = (Z < umbral).astype(int)  # 1 = positivo
        for k, (a, b) in enumerate(pares):
            pc[k, c] = np.bincount(2 * D[:, a] + D[:, b], minlength=4)
    # Verdaderos: cov de "positivo" en enfermos; para sanos la cov de "negativo" es la misma
    # que la de "positivo" (cov(1-A, 1-B) = cov(A, B)).
    cs_true = np.array(list(cov_binaria(s_true10, R).values()))
    cx_true = np.array(list(cov_binaria(1 - x_true10, R).values()))
    with pm.Model():
        dendukuri(pc, pares, T10, len(prev10))
        traza = pm.sample(**{**SAMPLE, "draws": 3000, "tune": 3000})
    div, rmax = chequeo(traza, f"Dendukuri todos los pares — {escenario}")
    resultados10[escenario] = (traza, cs_true, cx_true)

    fig, axes = plt.subplots(2, 2, figsize=(10, 9))
    for ax, var, verdad, tit in [(axes[0, 0], "s", s_true10, "Sensibilidad (s)"),
                                 (axes[0, 1], "x", x_true10, "Especificidad (x)"),
                                 (axes[1, 0], "cs", cs_true, f"Covarianza de sensibilidad ({len(pares)} pares)"),
                                 (axes[1, 1], "cx", cx_true, f"Covarianza de especificidad ({len(pares)} pares)")]:
        med, lo, hi = resumen(traza, var)
        dentro = (lo <= verdad) & (verdad <= hi)
        ax.errorbar(verdad, med, [med - lo, hi - med], fmt="o", ms=3, alpha=.7, capsize=2)
        m, M = min(verdad.min(), lo.min()), max(verdad.max(), hi.max())
        ax.plot([m, M], [m, M], "k--", lw=.8)
        ax.set_xlabel("valor verdadero")
        ax.set_ylabel("mediana del posterior (IC 95 %)")
        ax.set_title(f"{tit} — cobertura {dentro.mean():.0%}", fontsize=10)
        print(f"   {var}: el IC 95 % contiene al verdadero en {dentro.mean():.0%}")
    fig.suptitle(f"Dendukuri para todos los pares, T=10 — escenario {escenario}")
    plt.tight_layout()
    plt.savefig(FIG / f"ej3_dendukuri_todos_{escenario.replace(' ', '_')}.png", dpi=150)
    plt.close()

print(f"\nFiguras en {FIG.resolve()}")
