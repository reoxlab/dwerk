# SPEC — dwerk v1.1.0 (RE-RENDER, esqueleto maestro)

## Contexto

Re-render de `dwerk` v1.0.0 a v1.1.0. La v1.0.0 NO cumple el
esqueleto maestro (guía de marca §2.3), verificado por el
coordinador en fotogramas leídos de `dwerk-v010-9x16.mp4`
(md5 a9152de530a82a41396fd86fce4fa550):

- t=0: título estático grande («El mecanismo que baila /
  FÍSICA DEL TWERK») + panel de código `modelo.py` líneas
  01–18/72 desde el inicio (el código completo desplazándose
  ~12 s). Sin pregunta-gancho, sin fenómeno en movimiento
  como gancho.
- t=22: mecanismo grande y en contacto, gráficas y barras en
  vivo, pero SIN fragmento de código 20–24 s (hay franja de
  ecuaciones, no código) y «Simulado con Python» en el pie
  (y≈1870, bajo la UI de las apps).
- t=39: sin veredicto — sigue la simulación con el título
  persistente; no responde ninguna pregunta inicial y no
  aparecen las cifras medidas (83 contactos, ψ −33,21°…
  +28,08°).
- t=43,5: tarjeta final sobre fondo NEGRO/carbón (solo una
  franja vino arriba), no fondo vino `#80001E` a pantalla
  completa. El contenido (onda v6, @reoxlab, lema,
  «¡Suscríbete!») es correcto; el fondo no.
- En todo el vídeo: cabecera solo con el texto «REOX LAB»,
  SIN el gráfico del logo v2 circuito dorado.
- Sin leyenda de crédito al autor original en fotogramas ni
  en el texto de publicación (correcto; mantenerlo así).
- Música sintetizada CC0 1.0 confirmada en pantalla
  («Audio sintetizado · CC0 1.0») y en el texto.

Los números medidos y el modelo NO cambian. El texto de
publicación se conserva tal cual.
**Agendado lun 18 ene 2027 19:00 CST en las 5 redes
(primer vídeo con X).**

Repo: `/home/rixuko/dwerk` (rama `dev`, remoto `origin` Gitea
`fpena/dwerk`). Entorno Skynet: venv
`/home/rixuko/venvs/reoxlab-render`. Música CC0: la
sintetizada que YA está en el repo (reutilizarla; verificar
que es la misma pista CC0 de la v1.0.0, no música con
licencia). Logo v2: `/home/rixuko/logotipo-horizontal-v2-blanco.png`.

## Origen (solo contexto interno; NUNCA en el vídeo ni en el texto)

Reel de Piston InMotion (@pistoninmotion), Instagram
DfO8RDpPKtR, 2 nov 2026. El chiste: «dwerk» = dinámica +
twerk. Dos masas rojas rebotan y se balancean como si el
mecanismo estuviera perreando. Sin leyenda de crédito.

## PROHIBIDO cambiar el modelo o los números

El modelo (`modelo.py`, 72 líneas) y sus parámetros YA
existen y reproducen lo medido. **NO se re-entrena, NO se
cambian parámetros ni condiciones iniciales.** El re-render
es SOLO un re-corte del vídeo al esqueleto maestro, con la
misma simulación.

## Entrega

- Vídeo: `entrega/dwerk-9x16-v110.mp4`, **45,0 s exactos**,
  1080×1920, 30 fps, h264, **con pista de audio real**
  (música sintetizada CC0 del repo, sin voz genérica, sin
  narración).
- Español en pantalla, **una cifra por plano**.
- Sin leyenda de crédito al autor original en el vídeo.
- Toda función nueva o tocada lleva comentario/docstring en español.
- Tests en verde (pytest del proyecto).
- Commit en `dev` + push a `origin/dev`. Informe con HEAD, tests,
  md5 del vídeo y números medidos.

## Esqueleto maestro (45 s, guía §2.3)

Capas fijas: logo v2 (gráfico circuito dorado, no solo texto)
en cabecera desde el fotograma 0 junto a `REOX LAB`; pastilla
«Simulado con Python» bajo la cabecera (y ≈ 130–200, NUNCA en
el pie); simulación a cuadro completo 9:16, mecanismo y esferas
GRANDES; música CC0; zonas seguras libres.

1. **0–3 s — Gancho:** el mecanismo YA en movimiento desde el
   fotograma 0 (la barra M girando, las esferas rojas
   balanceándose y acercándose), con la pregunta en grande
   encima (1 línea): «¿Por qué baila este mecanismo?».
   Cero código. Nada de título estático ni de panel de código
   al inicio.
2. **3–10 s — Referencia:** se señalan la barra M que gira con
   ω, las dos esferas rojas suspendidas con resortes y el
   ángulo ψ de las piernas (visible en vivo, t y ψ siempre).
3. **10–20 s — Cambio:** las esferas se acercan, entran en
   contacto y se separan; se señala el instante de contacto
   (las esferas se tocan).
4. **20–24 s — Núcleo técnico:** sobre la simulación, fragmento
   FIJO de 1–6 líneas clave del código real de `modelo.py`,
   letra grande, sin recortar: la fuerza de contacto hertziano
   (líneas reales donde se calcula `F_c` con el exponente
   3/2). El archivo completo queda en el repo y enlazado en
   la descripción.
5. **24–36 s — Contraste:** se alternan los dos casos con la
   misma escala: esferas en contacto (compresión, U_c > 0,
   la fuerza Hertz empuja) frente a esferas separadas
   (sin contacto, F_c = 0); se señala dónde actúa la fuerza.
   Las barras de energía (K, U_k, U_κ, U_c, U_g, E) y la
   gráfica de alturas y₁, y₂, y_M siguen en vivo.
6. **36–42 s — Veredicto:** se responde la pregunta inicial
   sobre el resultado visible: la barra M bombea energía y
   el contacto Hertz devuelve el empujón, por eso el
   mecanismo «baila». Cifra principal: **83 contactos en
   45 s**; contexto: ψ de **−33,21° a +28,08°**.
7. **42–45 s — Tarjeta final (3 s, diseño único):** fondo vino
   `#80001E` A PANTALLA COMPLETA, «¡Suscríbete!» en dorado,
   lema «Ciencia y tecnología sin humo» en blanco, `@reoxlab`
   en dorado. Solo al final.

## Números (NO cambian; medidos en la v1.0.0)

- 83 entradas en contacto en 45 s.
- ψ de −33,21° a +28,08°.
- Contacto hertziano: F_c crece como la compresión elevada
  a 3/2 (exponente 3/2), solo cuando las esferas se solapan.
- Energía: el mecanismo recibe potencia P_M y el
  amortiguamiento disipa parte (Ė = P_M − disipación).
- Herramienta: Python. Música sintetizada, CC0 1.0.
- NO es vídeo de fluidos: sin #cfd.

## Qué quitar respecto a v1.0.0

- El título estático inicial («El mecanismo que baila /
  FÍSICA DEL TWERK» ocupando el tercio superior en t=0).
- El panel de código completo desplazándose al inicio
  (~12 s de código pasivo).
- «Simulado con Python» en el pie (ahora en la pastilla bajo
  la cabecera).
- La franja larga de ecuaciones en la parte inferior (las
  fórmulas completas van a la ficha del sitio, no al vídeo;
  en el vídeo solo la línea clave de Hertz en el núcleo
  20–24 s).
- La tarjeta final sobre fondo negro (ahora fondo vino único
  a pantalla completa, 3 s).

## Render

Reutilizar `modelo.py` y el render de la v1.0.0 adaptando
duraciones y escenas al esqueleto de arriba (la simulación
no cambia). Añadir/actualizar tests: duración 45,0 s;
1080×1920; 30 fps; pista de audio presente; primer fotograma
con el mecanismo en movimiento y sin panel de código;
tarjeta final solo en los últimos 3 s y con fondo vino.

## Verificación antes de entregar

- `ffprobe`: 1080×1920, 30 fps, 45,0 s, pista de audio presente.
- Fotogramas leídos: t≈0 (gancho en movimiento, pregunta),
  t≈22 (núcleo técnico, fragmento de código), t≈39
  (veredicto, 83 contactos), t≈43,5 (tarjeta vino).
- `md5sum` del vídeo anotado en el informe.
- `git log --oneline -3` y `git status` limpio tras el push;
  HEAD = origin/dev.
- Crons (los actualiza el coordinador tras verificar): IG/Threads
  `publish-dwerk-ig-threads` a v1.1.0; FB/YT
  `schedule-dwerk-fb-yt-dec21` dispara lun 21 dic 19:00 y
  programará la v1.0.0 si no se actualiza antes — avisar al
  coordinador en cuanto el re-render esté verificado.
