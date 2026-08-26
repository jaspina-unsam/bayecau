# Devolución — Cuestionario 0

**Estudiante:** SPINA, JAVIER AXEL
**Divergencia KL global:** ∞

---

### Moneda

- Divergencia KL: 0.001297

**Tu respuesta:** [0.5, 0.5, 0.0001]
> Justifique

Si la moneda es no sesgada entonces la probabilidad de que sea cara o sello es equivalente. Asigno una leve probabilidad a que salga de canto porque es posible en la práctica, aunque quizas le esté dando un valor alto aunque sea ínfimo.

**Respuesta de referencia:** [0.48, 0.52, 2e-07]
> Una moneda normal tiene dos caras, por lo que la probabilidad de que salga Anverso o Reverso es aproximadamente 0.5 cada una. Una vez cada 5 millones de tiradas queda en el borde.

### Cajas

- Divergencia KL: 1.585

**Tu respuesta:** [0.3333, 0.3333, 0.3333, 1e-09]
> Justifique
Estimo que la consigna es bastante literal, por lo tanto, mientras no haya descartado ninguna de las cajas, todas tienen la misma probabilidad. No tengo más información como para favorecer a una en particular. Dejo a todas con la misma probabilidad y dejo el resto para la opción de otro lugar.

**Respuesta de referencia:** [0, 0, 1, 0]
> En este caso, por casualidad, el regalo se encontraba en la tercera caja (índice 2).

### Mentir

- Divergencia KL: 4.322

**Tu respuesta:** [0.05, 0.05, 0.05, 0.8, 0.05]
> Justifique
Mamushka de principio de no mentir: en este caso me apoyé en Gemini para tener una primera respuesta porque me costó bastante pensar la respuesta por dos razones: desconocimiento del principio y la confusión que me generaron la similitud fonética de las respuestas. Según Gemini, la respuesta 3 es la correcta: "Este concepto proviene del Principio de Máxima Entropía (introducido por Edwin T. Jaynes en 1957)". Voy a repartir la creencia igualmente, pero dando mayor relevancia a esta respuesta.

**Respuesta de referencia:** [0, 0, 1, 0, 0]
> Maximizar incertidumbre (entropía) dada la información disponible (restricciones) garantiza no mentir: decir que sabemos cuando no sabemos y decir que no sabemos cuando sí sabemos.

### Universos

- Divergencia KL: ∞

**Tu respuesta:** [0, 0.25, 0.25, 0, 0, 0.25, 0, 0, 25]
> 0

**Respuesta de referencia:** [0, 0.1667, 0.1667, 0, 0, 0.3333, 0, 0.3333, 0]
> La realidad causal podría tener cualquier distribución que tenga 0 en los casos imposibles (Abren=1 es imposible porque la caja 1 está reservada; Regalo=1,Abren=1 y Regalo=2,Abren=2 y Regalo=3,Abren=3 son imposibles porque no se abre la caja con el regalo).
En este caso particular la referencia propone una realidad causal subyacente que tiene la misma distribución que la predicción de máxima incertidumbre (entropía) dada la información disponible (restricciones).

### Historia

- Divergencia KL: 1

**Tu respuesta:** [0.2, 0.15, 0.15, 0.5, 0, 0]
> Justifique
Tenía cierta noción de que la idea de inteligencia artificial es más vieja que los LLMs, que son los que tomaron de facto el nombre de IA para sí mismos en una avaricia marketinera. Voy a asumir que la idea de inteligencia artificial puede ser tan vieja como el mismo teorema de Bayes (1763-1744), tomando un poco de valores de cola para la posteridad de este avance.

**Respuesta de referencia:** [0, 0, 0, 1, 0, 0]
> Según nuestro conocimiento, el primer uso fue en el siglo 18, por el señor Bayes.

### Conjunta

- Divergencia KL: 0.152

**Tu respuesta:** [0.9, 0.05, 0.05]
> Justifique
Es la regla del producto de probabilidad y estadística, se cumple siempre. Como es la primera vez contestando multiple choice repartiendo creencias entre las respuestas, voy a ser prudente sólo por respetar un "juego" que no conozco.

**Respuesta de referencia:** [1, 0, 0]
> Por la regla de la cadena de la probabilidad, cualquier distribución conjunta siempre puede factorizarse de manera exacta como el producto de una marginal y la condicional del resto de variables dadas las anteriores. Es una identidad algebraica universal.

### Independencia

- Divergencia KL: 0.152

**Tu respuesta:** [0.9, 0.05, 0.05]
> Justifique
Asumo la independencia de B respecto de A también (de nuevo, cautela de mi parte). Dada la independencia de ambas variables entonces por definición de independencia ambas partes de la igualdad son iguales a P(A <intersección> B).

**Respuesta de referencia:** [1, 0, 0]
> Si A es independiente de B, se cumple también que P(B|A) = P(B) y por lo tanto siempre se cumple la igualdad dada en el enunciado.

### Descomposiciones

- Divergencia KL: 0.1216

**Tu respuesta:** [0.01, 0.01, 0.01, 0.01, 0.01, 0.01, 0.91, 0.01, 0.01]
> Justifique
Para este punto también me apoyé en Gemini, me costó entenderlo. Según Gemini: "La respuesta correcta es la opción 6. N!. Por la regla de la cadena de probabilidades, cualquier distribución conjunta de $N$ variables $P(X_1, X_2, \dots, X_N)$ se puede factorizar eligiendo un orden secuencial arbitrario de las variables. $$P(X_1, \dots, X_N) = P(X_{\pi(1)}) \cdot P(X_{\pi(2)} \mid X_{\pi(1)}) \cdot P(X_{\pi(3)} \mid X_{\pi(1)}, X_{\pi(2)}) \cdots P(X_{\pi(N)} \mid X_{\pi(1)}, \dots, X_{\pi(N-1)})$$. Donde $\pi$ es una permutación del conjunto de $N$ variables. El número de descomposiciones posibles equivale al número total de ordenamientos únicos"

**Respuesta de referencia:** [0, 0, 0, 0, 0, 0, 1, 0, 0]
> Cada permutación produce una factorización única utilizando la regla de la cadena, por lo que existen N! descomposiciones posibles.

### Teorema de Bayes

- Divergencia KL: 0.152

**Tu respuesta:** [0.9, 0.05, 0.05]
> Justifique
Si el conjunto de datos no cambia, la respuesta es que el denominador siempre es el mismo.

**Respuesta de referencia:** [1, 0, 0]
> El denominador del Teorema de Bayes es la verosimilitud marginal, P(Datos), calculada integrando todo el espacio de hipótesis.
Debido a que la hipótesis no es un parámetro de esa función, siempre es constante para las diferentes hipótesis.

### Predicciones

- Divergencia KL: 0.152

**Tu respuesta:** [0.05, 0.05, 0.9]
> Justifique
Acá también usé Gemini. Estoy un poco oxidado con la teoría más "dura"/matemática de Probabilidad y estadística. Según Gemini: Ambas factorizaciones producen exactamente el mismo resultado numérico para la verosimilitud conjunta $P(	ext{Datos} \mid H)$. Por lo tanto, nunca es imprescindible o restrictivo respetar el orden temporal en que ocurrieron los datos en la realidad para que el cálculo matemático sea correcto.

**Respuesta de referencia:** [0, 0, 1]
> Todas las descomposiciones generadas por la regla de la cadena son equivalentes y por lo tanto el orden temporal no juega ningún rol en el cálculo de la predicción conjunta.

### Valor de verdad

- Divergencia KL: 0.074

**Tu respuesta:** [0.95, 0.025, 0.025]
> Justifique
Si, siempre se va a hacer falsa porque juega la regla de la cadena.

**Respuesta de referencia:** [1, 0, 0]
> Si una hipótesis asigna probabilidad nula a un dato que ha sido efectivamente observado, P(D|H)=0, por la regla de la cadena la predicción conjunta va a ser 0 siempre, P(Datos|H)=0, esa hipótesis se hace falsa para siempre, la creencia a posterior de esa hipótesis va a ser 0.

### Teorías causales

- Divergencia KL: 0.737

**Tu respuesta:** [0.1, 0.1, 0.6, 0.1, 0.1]
> Justifique
Por corazonada voy con mayor probabilidad para 2.

**Respuesta de referencia:** [0, 0, 1, 0, 0]
> La predicción que el modelo hace de los datos, P(Datos|Modelo), en escala logarítmica y en tiempo infinito (ensamble o repeticiones del proceso) es precisamente el negativo de la entropía cruzada entre el proceso generativo de los datos P(Datos|Realidad) y las predicciones P(Datos|Modelo).
Sabemos que la entropía cruzada se minimiza cuando P(Datos|Modelo) = P(Datos|Realidad).

### Predicción e información

- Divergencia KL: 0.3219

**Tu respuesta:** [0.1, 0.1, 0.8]
> Justifique
Usé Gemini porque estoy haciendo esto sin haber visto los videos para la clase del viernes 7 ni releer apuntes ni nada. No me acuerdo que era la teoría de información de Shannon. Según Gemini: "la relación entre la calidad de la predicción y la información de Shannon obtenida al observar el resultado es estrictamente inversa: cuanto mejor se predice un evento, menos información de Shannon aporta su observación."

**Respuesta de referencia:** [0, 0, 1]
> Una predicción perfecta agrega nula información.
Cuanto mejor se predice, menos información se obtiene.
Siempre.
Nunca ocurre lo contrario.

### Modelos e información

- Divergencia KL: 0.737

**Tu respuesta:** [0.2, 0.2, 0.6]
> Justifique
Por intuición de la respuesta anterior.

**Respuesta de referencia:** [0, 0, 1]
> Queremos el modelo causal que predice perfectamente, que no recibe ningún tipo de información de Shannon.

### Evaluación de modelos

- Divergencia KL: 1.322

**Tu respuesta:** [0.3, 0.4, 0.3]
> Justifique
Dando una respuesta un poco mejor que el azar.

**Respuesta de referencia:** [0, 1, 0]
> Es posible que dos modelos causales alternativos tengan la misma distribución conjunta.
En esos casos no podemos distinguir cuál es el modelo correcto, porque ambos hacen las mismas predicciones.

### Contrafactuales

- Divergencia KL: 2.322

**Tu respuesta:** [0.2, 0.6, 0.2]
> Justifique
Apoyado en Gemini:
Para calcular un resultado contrafactual (Nivel 3 en la Jerarquía Causal de Pearl) no alcanza únicamente con conocer los mecanismos causales probabilísticos o distribuciones intervencionales P(V_i | Pa_i). Se requiere conocer el Modelo Causal Estructural (SCM) completo —incluyendo las funciones deterministas y la distribución de variables exógenas no observadas (U)— o contar con supuestos específicos de identificabilidad. Por lo tanto, con información puramente probabilística solo es posible calcularlos 'a veces'.

**Respuesta de referencia:** [1, 0, 0]
> Los contrafactuales siguen una lógica causal que puede incluirse en el modelo causal usando los mecanismos causales probabilísticos.
Ese modelo extendido contiene variables factuales y contrafactuales, y permite predecir cuál hubiera sido un resultado contrafactual dada la información factual.

### Diversificación

- Divergencia KL: 0.152

**Tu respuesta:** [0.01, 0.01, 0.01, 0.01, 0.01, 0.9, 0.01, 0.01, 0.01, 0.01, 0.01]
> Justifique
Voy por la opción más conservadora que me da más seguridad, sin perder la cautela.

**Respuesta de referencia:** [0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0]
> El proceso de actualización de los recursos tiene una estructura multiplicativa.
La variable libre es la proporción de recursos que asignamos a Cara y Sello.
Los pagos que ofrece la casa de apuestas, en cambio, no cambian.
Al comparar el cociente entre dos riquezas generadas mediante dos estrategias de diversificación alternativas, los pagos de la casa de apuestas se cancelan.
La ecuación a optimizar es la media geométrica de la diversificación dada la probabilidad de la moneda.
En escala logarítmica tiene la estructura de la entropía cruzada, con el signo invertido.
Y eso se maximiza cuando la diversificación es igual a la probabilidad de la moneda.

### Apuesta individual

- Divergencia KL: 0.3219

**Tu respuesta:** [0.8, 0.2]
> Justifique
Personalmente no me parece un buen negocio. Dependeríamos mucho de la "buena suerte" para ganar mucho en ese escenario.

**Respuesta de referencia:** [1, 0]
> Aunque la esperanza aritmética es positiva, lo que importa individualmente es la tasa de crecimiento geométrica: (1.5)^0.5 * (0.6)^0.5 = sqrt(1.5 * 0.6) = sqrt(0.9) ≈ 0.9487 < 1.
La riqueza típica decrece ~5.1% por jugada.

### Teoría de Utilidad Esperada

- Divergencia KL: 3.322

**Tu respuesta:** [0.1, 0.8, 0.1]
> Justifique
Apoyado en Gemini:
Bajo la Teoría de la Utilidad Esperada, la decisión de aceptar un juego depende de la función de utilidad U(w) del agente y no únicamente del valor esperado monetario positivo (E[X] = +5%). Un agente neutral al riesgo (U(w) = w) aceptará la apuesta porque E[U] > 0. Sin embargo, un agente adverso al riesgo (por ejemplo, con utilidad logarítmica U(w) = ln(w)) obtendrá una utilidad esperada negativa por paso (0.5 * ln(1.5) + 0.5 * ln(0.6) = 0.5 * ln(0.9) < 0) y rechazará la apuesta. Por ende, la conveniencia depende de la función de utilidad del individuo.

**Respuesta de referencia:** [0, 0, 1]
> A pesar de que la esperanza de los recursos es positiva, la tasa de crecimiento de la riqueza a largo plazo es negativa.
Esto se puede ver en dos pasos, con un Sello y una Cara.
Cuando sale Sello pasamos de 100 a 60, y luego cuando sale Cara pasamos de 60 a 90.
Y como la moneda es normal, a largo plazo vamos a tener la misma cantidad de Caras y Sellos, y la riqueza decrece siempre.

### Fondo común

- Divergencia KL: 0.3219

**Tu respuesta:** [0.1, 0.1, 0.8]
> Justifique
Apoyado en Gemini:
Al agrupar y promediar los recursos con otros jugadores independientes al final de cada paso, se aprovecha el promedio del ensamble (transformación ergódica). Esto reduce la varianza individual y desplaza la tasa de crecimiento geométrico efectiva del grupo hacia el valor esperado aritmético por paso (E[R] = 1.05 > 1). Por lo tanto, el fondo común transforma una trayectoria temporal individualmente perdedora en una estrategia de crecimiento exponencial colectivo positivo.

**Respuesta de referencia:** [0, 0, 1]
> Al poner los recursos en un fondo común y dividirlo en partes iguales, la tasa de crecimiento aumenta para todos los participantes.
A medida que el grupo es más grande, la tasa de crecimiento se parece más a la media aritmética, que es positiva, por lo que Sí conviene participar.

### Impuestos

- Divergencia KL: 3.322

**Tu respuesta:** [0.1, 0.1, 0.8]
> Justifique
Apoyado en Gemini:
Este escenario representa el comportamiento de un 'polizón' (free-rider). Al dejar de aportar el rendimiento de los recursos propios al pozo común pero continuar recibiendo la parte proporcional del fondo generado por los otros 99 participantes, la riqueza individual crece acumulando la renta propia completa MÁS la transferencia neta del colectivo, aumentando estrictamente su tasa de crecimiento individual.

**Respuesta de referencia:** [1, 0, 0]
> Cuando dejamos de aportar al fondo común se reduce la tasa de crecimiento del grupo del cual dependemos y con ella cae nuestra tasa de crecimiento.
Esto se observa matemática y numéricamente.

## Resumen

- **Divergencia KL global:** ∞
- **Preguntas con divergencia KL infinita** (asignaste 0 a una opción con probabilidad de referencia positiva): 1 de 21
- **Preguntas sin distribución de creencias válida** (reemplazadas por máxima incertidumbre): 0 de 21