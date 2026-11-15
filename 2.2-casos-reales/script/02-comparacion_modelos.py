# Práctica 2.2 — Ejercicio 2: experimento con datos escasos y corrompidos.
#
# Es el archivo del profesor (script/02-comparacion_modelos.py del repo de la materia) con:
#   - la ruta a los datos armada desde la ubicación del script;
#   - TRES modelos alternativos agregados al diccionario `modelos` (ver abajo);
#   - diagnóstico de convergencia (divergencias y r_hat) y conteo de visitas del selector
#     en cada intento, que es lo que pide el punto 2 del objetivo opcional.
#
# Cada modelo es una función que recibe el vector p (desempeño de los 6 contextos,
# p_c ~ Beta(2,2), compartido por todos) y devuelve log P(Datos | parámetros, M).
# Los nombres de los parámetros propios de cada modelo tienen que ser únicos.
#
# Tarda varios minutos (el selector corre 4 cadenas x 10.000 muestras por intento).

from pathlib import Path

import arviz as az
import numpy as np
import pandas as pd
import pymc as pm
import pytensor.tensor as pt

AQUI = Path(__file__).parent

# Datos: cantidad de positivos (0 a 3) de cada operador (fila) en cada contexto (columna)
data = pd.read_csv(AQUI / "../datos/02-positivos_por_cepas_verdaderos.csv")
contextos = ["20par-DTU1", "20par-DTU2", "20par-DTU6", "50par-DTU1", "50par-DTU2", "50par-DTU6"]
N = 3
n = np.round(data[contextos].to_numpy() / 100 * N).astype(int)  # (14 operadores, 6 contextos)
I = n.shape[0]


def log_binom(p_mat):
    """log Binomial(n_ci | 3, p_ci) sumado sobre los contextos de cada operador -> (14,)"""
    return pm.logp(pm.Binomial.dist(n=N, p=p_mat), n).sum(axis=1)


# =================================================================================
# Modelos del profesor
# =================================================================================

def base(p):
    # n_ci ~ Binomial(3, p_c): todos los operadores trabajan igual
    return pm.logp(pm.Binomial.dist(n=N, p=p), n).sum()


def operadores(p):
    # q ~ Beta(1,9): probabilidad de que un operador trabaje mal
    # r ~ Beta(1,1): factor que reduce el desempeño cuando el operador trabaja mal
    # C_i ~ Bernoulli(q), sumado sobre sus dos valores:
    #   P(n_i) = (1-q) prod_c Binomial(n_ci | 3, p_c) + q prod_c Binomial(n_ci | 3, p_c r)
    q = pm.Beta("q", alpha=1, beta=9)
    r = pm.Beta("r", alpha=1, beta=1)
    log_bien = pt.log(1 - q) + log_binom(p)
    log_mal = pt.log(q) + log_binom(p * r)
    return pt.logaddexp(log_bien, log_mal).sum()


# =================================================================================
# Modelos alternativos propuestos
# =================================================================================

def no_hacen_el_test(p):
    # HIPÓTESIS: el operador que trabaja mal NO HACE el test; reporta un resultado que no
    # depende ni de la cepa ni de la concentración de la muestra.
    #   q_az ~ Beta(1,9)          probabilidad de ser un operador que no hace el test
    #   u    ~ Beta(1,1)          prob. de reportar "positivo" cuando no se hizo el test
    #   C_i = 0:  n_ci ~ Binomial(3, p_c)      (hace el test: depende del contexto c)
    #   C_i = 1:  n_ci ~ Binomial(3, u)        (no lo hace: el contexto no importa)
    # Diferencia con "operadores": allí el mal operador sigue "viendo" el contexto (p_c r).
    q_az = pm.Beta("q_az", alpha=1, beta=9)
    u = pm.Beta("u", alpha=1, beta=1)
    log_bien = pt.log(1 - q_az) + log_binom(p)
    log_mal = pt.log(q_az) + pm.logp(pm.Binomial.dist(n=N, p=u), n).sum(axis=1)
    return pt.logaddexp(log_bien, log_mal).sum()


def operadores_r_individual(p):
    # HIPÓTESIS (pregunta guía 1): no todos los que trabajan mal lo hacen en la misma medida.
    # Cada operador tiene su propio factor r_i, pero los r_i se parecen entre sí
    # (modelo jerárquico: aprenden unos de otros).
    #   logit(r_i) = mu_r + sigma_r * z_i,   z_i ~ Normal(0,1)
    #   mu_r ~ Normal(0, 1.5),  sigma_r ~ HalfNormal(1)
    # Parametrización "no centrada" (McElreath §13.4) para evitar el embudo que genera
    # divergencias en la versión r_i ~ Beta(r_medio k, (1 - r_medio) k).
    q_ri = pm.Beta("q_ri", alpha=1, beta=9)
    mu_r = pm.Normal("mu_r", 0, 1.5)
    sigma_r = pm.HalfNormal("sigma_r", 1)
    z_r = pm.Normal("z_r", 0, 1, shape=I)
    r_i = pm.math.sigmoid(mu_r + sigma_r * z_r)
    log_bien = pt.log(1 - q_ri) + log_binom(p)
    log_mal = pt.log(q_ri) + log_binom(p * r_i[:, None])
    return pt.logaddexp(log_bien, log_mal).sum()


def operadores_concentracion(p):
    # HIPÓTESIS (pregunta guía 2): hay una relación causal entre concentración baja y alta.
    # Más parásitos en la muestra no pueden hacer que el test detecte MENOS. Para cada cepa k,
    #   p_alta,k = p_baja,k + (1 - p_baja,k) g_k,    g_k ~ Beta(1,1)
    # es decir, la concentración alta "rescata" una fracción g_k de los casos que la baja
    # no detecta. Los p_baja,k son los p del selector (columnas 20par); los p de 50par no se
    # usan. Se mantiene el mecanismo de operadores del profesor (q, r compartidos).
    g = pm.Beta("g_conc", alpha=1, beta=1, shape=3)
    p_baja = p[:3]
    p_alta = p_baja + (1 - p_baja) * g
    p6 = pt.concatenate([p_baja, p_alta])
    q_c = pm.Beta("q_conc", alpha=1, beta=9)
    r_c = pm.Beta("r_conc", alpha=1, beta=1)
    log_bien = pt.log(1 - q_c) + log_binom(p6)
    log_mal = pt.log(q_c) + log_binom(p6 * r_c)
    return pt.logaddexp(log_bien, log_mal).sum()


def concentracion_no_hacen_test(p):
    # COMBINACIÓN de las dos hipótesis anteriores que mejor funcionan por separado:
    # (a) la concentración alta detecta al menos lo que detecta la baja, y
    # (b) el operador que trabaja mal no hace el test (su resultado no depende del contexto).
    g = pm.Beta("g_cnh", alpha=1, beta=1, shape=3)
    p_baja = p[:3]
    p6 = pt.concatenate([p_baja, p_baja + (1 - p_baja) * g])
    q_cnh = pm.Beta("q_cnh", alpha=1, beta=9)
    u_cnh = pm.Beta("u_cnh", alpha=1, beta=1)
    log_bien = pt.log(1 - q_cnh) + log_binom(p6)
    log_mal = pt.log(q_cnh) + pm.logp(pm.Binomial.dist(n=N, p=u_cnh), n).sum(axis=1)
    return pt.logaddexp(log_bien, log_mal).sum()


modelos = {
    "Base": base,
    "Operadores": operadores,
    "NoHacenTest": no_hacen_el_test,
    "R_individual": operadores_r_individual,
    "Concentracion": operadores_concentracion,
    "Conc+NoHacen": concentracion_no_hacen_test,
}


# =================================================================================
# Selector de modelos
# =================================================================================
# M es una variable que elige qué modelo genera los datos. Por la regla de Bayes,
#   P(M | Datos) ∝ P(Datos | M) P(M)
# así que la evidencia de cada modelo es, salvo una constante, P(M | Datos) / P(M).

def selector(prior_M, muestras=10000):
    with pm.Model():
        p = pm.Beta("p", alpha=2, beta=2, shape=len(contextos))
        log_verosimilitudes = pt.stack([modelo(p) for modelo in modelos.values()])
        M = pm.Categorical("M", p=prior_M)
        pm.Potential("verosimilitud", log_verosimilitudes[M])
        traza = pm.sample(muestras, tune=2000, chains=4, target_accept=0.95,
                          progressbar=False, random_seed=2026)
    # Convergencia
    divergencias = int(traza.sample_stats["diverging"].values.sum())
    rhat = az.rhat(traza)
    rhat_max = max(float(rhat[v].max()) for v in rhat.data_vars)
    M = traza.posterior["M"].values.ravel()
    visitas = np.array([np.sum(M == k) for k in range(len(modelos))])
    return visitas / len(M), visitas, divergencias, rhat_max


# Si un modelo es mucho mejor que los demás, el selector casi nunca visita a los otros.
# Entonces repetimos dándole más prior a los modelos poco visitados ("pseudo-priors"),
# hasta que los visite a todos; la división por el prior corrige ese favoritismo.
prior_M = np.ones(len(modelos)) / len(modelos)
for intento in range(5):
    posterior_M, visitas, div, rhat_max = selector(prior_M)
    log_evidencia = np.log(np.maximum(posterior_M, 1e-5)) - np.log(prior_M)  # salvo constante
    print(f"\nIntento {intento + 1}")
    print(f"  Prior de M:     {np.round(prior_M, 4)}")
    print(f"  Posterior de M: {np.round(posterior_M, 4)}")
    print(f"  Visitas:        {visitas}  (de {visitas.sum()} muestras)")
    print(f"  Divergencias: {div}   r_hat máximo: {rhat_max:.3f}")
    if posterior_M.min() > 0.05:
        break
    prior_M = np.exp(-log_evidencia) / np.exp(-log_evidencia).sum()


# =================================================================================
# Resultados
# =================================================================================
log_evidencia -= log_evidencia.max()
print("\nlog evidencia relativa al mejor modelo (nats):")
for nombre, le in zip(modelos, log_evidencia):
    print(f"  {nombre:14s} {le:8.2f}")
print("\nP(Modelo | Datos) con prior uniforme entre modelos:")
for nombre, pm_ in zip(modelos, np.exp(log_evidencia) / np.exp(log_evidencia).sum()):
    print(f"  {nombre:14s} {pm_:.4f}")
