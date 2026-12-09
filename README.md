# dwerk v1.1.0

Dos esferas accionadas por una barra circular, con suspensión elástica, contacto hertziano y un péndulo compuesto. Se toman como referencia las ecuaciones y el movimiento descritos para el reel de Piston In Motion DfO8RDpPKtR.

Se eligieron un radio impulsor de 0.085 m y una frecuencia angular de 6 rad/s para sostener el movimiento. Se usan esferas de 1 kg y 0.24 m de radio, resortes de 72 N/m y 4 N·m/rad, amortiguamiento de 0.85 N·s/m y una rigidez de contacto de 420 N/m³⁄². Para el péndulo se eligieron 0.95 m, masas de 0.40 y 0.20 kg y amortiguamiento angular de 1.36 s⁻¹. Se obtuvo un intervalo de −33.21° a +28.08° y 83 entradas en contacto en 45 s. El [modelo](docs/modelo.md) documenta el ajuste, las condiciones iniciales y el balance de energía.

## Estructura v1.1.0 (esqueleto maestro 45 s)

- **Capas fijas:** logotipo circuito dorado v2 (`/home/rixuko/logo-v2.png`) junto a `REOX LAB`, pastilla «Simulado con Python» bajo la cabecera y telemetría continua `t` y `ψ`.
- **0–3 s (Gancho):** mecanismo en movimiento desde el fotograma 0 con la pregunta «¿Por qué baila este mecanismo?».
- **3–10 s (Referencia):** señalamiento de la barra `M` (con `ω`), las esferas rojas con resortes y el ángulo `ψ`.
- **10–20 s (Cambio):** aproximación, contacto y rebote con señalización en vivo del instante de contacto.
- **20–24 s (Núcleo técnico):** fragmento fijo de 6 líneas reales de `modelo.py` (líneas 25–30, contacto hertziano con exponente `3/2`).
- **24–36 s (Contraste):** comparación a igual escala entre compresión (`U_c > 0`, fuerza `F_c`) y separación (`F_c = 0`), con gráficas en vivo de altura y energía.
- **36–42 s (Veredicto):** respuesta física y cifras medidas (`83 contactos en 45 s`, `ψ` de `−33,21°` a `+28,08°`).
- **42–45 s (Tarjeta final):** fondo vino `#80001E` a pantalla completa con logo v2, onda v6, «¡Suscríbete!», «Ciencia y tecnología sin humo» y `@reoxlab`.

## Render y pruebas

Se requieren Python, FFmpeg con `libx264` y `ffprobe`. Se carga Montserrat desde `~/.fonts/Montserrat-Variable.ttf` y se usa DejaVu para código y símbolos matemáticos.

    /home/rixuko/venvs/reoxlab-render/bin/python render.py
    /home/rixuko/venvs/reoxlab-render/bin/python -m pytest -q

Se generan `entrega/dwerk-9x16-v110.mp4` (45,0 s, 1080×1920, 30 fps, H.264 + AAC) y `entrega/dwerk-v110-portada.png`. La música se sintetiza en `render.py` y se libera bajo [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
