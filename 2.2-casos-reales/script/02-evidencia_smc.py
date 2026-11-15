# Práctica 2.2 — Ejercicio 2: CHEQUEO INDEPENDIENTE de la comparación de modelos.
#
# El selector de 02-comparacion_modelos.py estima la evidencia contando visitas de M.
# Con muchos modelos de evidencias muy distintas eso es delicado (hay que reajustar el
# prior de M y las cadenas pueden no mezclar bien). Acá calculamos la evidencia de cada
# modelo POR SEPARADO con Sequential Monte Carlo (pm.sample_smc), que va "templando"
# la verosimilitud desde el prior hasta el posterior y en el camino estima
#     log P(Datos | M) = log ∫ P(Datos | θ, M) P(θ | M) dθ.
# Si los dos métodos coinciden, la comparación es confiable.

import importlib.util
from pathlib import Path

import numpy as np
import pymc as pm

AQUI = Path(__file__).parent
# Reusamos las funciones de los modelos sin correr el selector
src = (AQUI / "02-comparacion_modelos.py").read_text()
src = src.split("# Selector de modelos")[0]
mod = {"__file__": str(AQUI / "02-comparacion_modelos.py")}
exec(compile(src, "modelos", "exec"), mod)
modelos, contextos = mod["modelos"], mod["contextos"]

resultados = {}
for nombre, f in modelos.items():
    corridas = []
    for semilla in range(3):  # 3 corridas para ver la variabilidad del estimador
        with pm.Model():
            p = pm.Beta("p", alpha=2, beta=2, shape=len(contextos))
            pm.Potential("verosimilitud", f(p))
            tr = pm.sample_smc(draws=4000, chains=4, progressbar=False, random_seed=semilla)
        lml = tr.sample_stats["log_marginal_likelihood"].values
        # una estimación por cadena; promediamos en escala de probabilidad
        lml = np.array([np.asarray(c, dtype=float).ravel()[-1] for c in lml])
        corridas.append(np.log(np.mean(np.exp(lml - lml.max()))) + lml.max())
    resultados[nombre] = np.array(corridas)
    print(f"{nombre:14s} log P(Datos|M) = {np.mean(corridas):8.2f}  (corridas: {np.round(corridas, 2)})",
          flush=True)

mejor = max(np.mean(v) for v in resultados.values())
print("\nlog evidencia relativa al mejor modelo (nats) y P(M | Datos) con prior uniforme:")
le = np.array([np.mean(v) - mejor for v in resultados.values()])
post = np.exp(le) / np.exp(le).sum()
for (nombre, _), l, pp in zip(resultados.items(), le, post):
    print(f"  {nombre:14s} {l:8.2f}   {pp:.4f}")
