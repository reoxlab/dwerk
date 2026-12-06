# dwerk v1.0.0

Dos esferas accionadas por una barra circular, con suspensión elástica, contacto hertziano y un péndulo compuesto. Se toman como referencia las ecuaciones y el movimiento descritos para el reel de Piston In Motion DfO8RDpPKtR.

Se eligieron un radio impulsor de 0.085 m y una frecuencia angular de 6 rad/s para sostener el movimiento. Se usan esferas de 1 kg y 0.24 m de radio, resortes de 72 N/m y 4 N·m/rad, amortiguamiento de 0.85 N·s/m y una rigidez de contacto de 420 N/m³⁄². Para el péndulo se eligieron 0.95 m, masas de 0.40 y 0.20 kg y amortiguamiento angular de 1.36 s⁻¹. Se obtuvo un intervalo de −33.21° a +28.08° y 83 entradas en contacto en 45 s. El [modelo](docs/modelo.md) documenta el ajuste, las condiciones iniciales y el balance de energía.

## Render y pruebas

Se requieren Python, FFmpeg con libx264 y ffprobe. Se carga Montserrat desde ~/.fonts/Montserrat-Variable.ttf y se usa DejaVu para el código y las ecuaciones. En ausencia de Montserrat se usa DejaVu Sans también para los títulos.

    python3 -m pip install -r requirements.txt
    python3 render.py
    python3 -m pytest -q

Se generan dwerk-v010-9x16.mp4 y dwerk-v010-portada.png. El vídeo dura 45 s a 1080×1920 y 30 fps. Durante los primeros 12 s se muestra todo modelo.py. La tarjeta de suscripción ocupa los últimos tres segundos.

La música se sintetiza en render.py y se libera bajo [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
