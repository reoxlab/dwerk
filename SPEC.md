# SPEC — dwerk v1.0.0

## Tu trabajo — CONSTRUIR, no verificar

Eres el programador de este proyecto: implementa TODO lo de la
sección Entregables AHORA MISMO (código, tests, render, commit
y push). Esto NO es una tarea de verificación, preparación ni
revisión: el código lo escribes TÚ. La publicación en las redes
la agenda el agente principal DESPUÉS de que el vídeo esté
terminado y verificado; no es tu trabajo ni una condición para
empezar a construir.

## Origen (verificado por navegador 2026-12-06 14:55 CST)

Reel de Piston In Motion (@pistoninmotion), Instagram
DfO8RDpPKtR, 2 nov 2026, ~20 s en bucle, 108.129 me gusta,
1.320 comentarios. Pie: «dwerk?? 🥀 #physics #physicssimulation
#simulation». Sin narración; música «What You Is» (CON LICENCIA,
NO usarla — la nuestra es sintetizada, CC0 1.0).

El chiste: «dwerk» = dinámica + twerk. Dos masas rojas rebotan
y se balancean como si el mecanismo estuviera perreando.

## Mecanismo

- Dos ruedas grandes (radio r) que giran con ω, montadas sobre
  soportes fijos; sus centros están unidos por una barra
  horizontal M. El punto impulsor M describe un círculo impuesto:
  r_M = r₀ + r (cos ωt, −sin ωt).
- De M cuelgan dos esferas grandes rojas, masa m, unidas entre
  sí por un resorte lineal k y un resorte torsional κ; debajo de
  ellas una esfera pequeña oscura m_t.
- Debajo de M, dos piernas articuladas: tramo superior ℓ₁ y
  tramo inferior ℓ₂, con rodilla y pie circular que apoya sobre
  el suelo. El ángulo ψ de las piernas sigue una dinámica tipo
  péndulo. En el reel ψ va de +29° a −35° (la mayoría de los
  valores entre −1° y −24°); las esferas se juntan en el centro
  y se separan repetidamente.

## Ecuaciones del modelo (transcritas del reel)

- r_M = r₀ + r (cos ωt, −sin ωt), |r_K − r_{M,F}| = ℓ_{1,2}
- m r̈_i = −k (|r_i − r_M| − ℓ₀) û_i − κ (φ_i − φ_i⁰) ê_i /
  |r_i − r_M| − c (ṙ_i − ṙ_M) + m g + F_{c,i}
- F_c = k_c (2a − |r₂ − r₁|)_+^{3/2} n̂ (contacto hertziano
  entre las masas, exponente 3/2),
  μ = (½ m_s + m_t) / ((⅓ m_s + m_t) L)
- ψ̈ = −μ [(g + ÿ_M) sin ψ + ẍ_M cos ψ] − c_ψ ψ̇
- E = K + U_k + U_κ + U_c + U_g
- Ė = P_M − c Σ_i |ṙ_i − ṙ_M|² − c_ψ I ψ̇²

## Lo que NO da el reel (elegirlo con honestidad)

Ningún valor numérico de parámetros en pantalla: k, κ, c, ω,
masas, longitudes y condiciones iniciales son solo símbolos.
Elegir valores físicamente sensatos y DOCUMENTARLOS en
`docs/modelo.md` y en el README (qué se eligió y por qué), de
modo que el vídeo reproduzca lo que se ve: ψ oscilando
aproximadamente entre +30° y −35°, las esferas juntándose en
el centro y separándose varias veces en 45 s, y el balance de
energía cerrando (Ė = P_M − disipación, con tolerancia medida
y declarada). El estilo del reel es líneas negras sobre blanco;
la versión Reox Lab usa la marca (vino #80001E, dorado
#CCA757, carbón #131315, Montserrat) y un diseño MUCHO mejor.

## Vídeo (45,0 s, 1080×1920, 30 fps, h264 + AAC)

Estructura como el original, pero con la simulación llenando
el cuadro 9:16 (regla 2026-12-05) y las masas y el mecanismo
GRANDES en pantalla (regla 2026-12-06 para geometrías/objetos):
- Arriba: el mecanismo (ruedas, barra M, masas rojas con
  estelas, piernas con pies en el suelo, flecha «g»), con
  t = … s y ψ = …° siempre visibles.
- Código COMPLETO visible (regla de Francisco 2026-12-06
  15:08 CST: en la flor y el tornado v1.0.1 solo se ven unas
  líneas; en el dwerk debe verse TODO el código): al inicio,
  el panel de código muestra el archivo fuente REAL completo,
  con desplazamiento línea por línea (como los reels
  originales: el código se desplaza mientras la simulación
  ya corre detrás o debajo), a velocidad legible, de la
  primera a la última línea, durante los primeros ~12 s;
  después el panel se reduce o se desvanece y el mecanismo
  toma el cuadro completo. El código que se muestra debe ser
  el fuente real del repo (leer el archivo al renderizar, no
  pegar el texto a mano).
- Abajo a la izquierda: gráfica y₁, y₂, y_M contra t, que se
  va trazando en vivo.
- Abajo a la derecha: barras de energía K, U_k, U_κ, U_c,
  U_g y E en vivo.
- Franja inferior: las ecuaciones del modelo, legibles.
- Crédito en pantalla: «Simulado con Python» (y Numba si se
  usa). Música sintetizada CC0 1.0. Tarjeta de suscripción
  SOLO al final: onda v6 dibujada por código, @reoxlab, lema
  «Ciencia y tecnología sin humo», «¡Suscríbete!».
- Título propuesto: «El mecanismo que baila: física del twerk».

## Verificación (tests con pytest)

- La barra M describe un círculo exacto (r_M con radio r
  constante, error < 1e-9).
- El balance de energía cierra: Ė medida = P_M − disipación
  dentro de la tolerancia declarada en `docs/modelo.md`.
- El contacto hertziano solo actúa cuando las masas se solapan
  (|r₂ − r₁| < 2a) y es cero fuera.
- ψ permanece acotado en el rango medido del reel
  (aprox. +30° a −35°) durante los 45 s.
- Test nuevo: el panel de código recorre el archivo fuente
  completo (de la primera a la última línea) durante la
  apertura; el texto del panel coincide con líneas reales
  del fuente.
- El vídeo dura 45,0 s y es 1080×1920, 30 fps.
- El render se verifica con fotogramas leídos (t ≈ 2/10/20/30/
  40/44): el mecanismo GRANDE, las masas rojas con estelas,
  las gráficas y las barras visibles, la tarjeta solo al final.

## Entregables

- Repo `fpena/dwerk`, rama dev, en Magi. Commits en dev,
  push a origin/dev.
- Vídeo `dwerk-v010-9x16.mp4` (45,0 s). Texto de publicación
  en `~/workspace/reoxlab/dwerk-texto-publicacion.md` y portada
  (fotograma representativo) en `~/workspace/reoxlab/`.
- Nota Obsidian y Graphify en Magi.
- Copia del vídeo a `~/workspace/reoxlab/` de esta VM por scp.
- Toda función comentada en español.

## Restricciones

- Trabajo en Magi como rixuko. Solo por túnel SSH de
  Cloudflare, nunca NetBird.
- Modelos: NO Argon; solo Neon, Carbon, Hydrogen. Codex Plus
  (gabbellence) para programar.
- Turno y carga: la cola está libre (los parches v1.0.1 de la
  flor y el tornado ya terminaron y el reintento del PPO del
  chat principal está parado). Lanza el trabajo AHORA; la
  puerta de carga < 4 del guion ya se cumplió (carga ~0).
- La PUBLICACIÓN en las 4 redes (primer hueco libre, 19:00
  CST) la agenda el agente principal DESPUÉS de que el vídeo
  esté terminado y verificado; no es parte de este trabajo.
