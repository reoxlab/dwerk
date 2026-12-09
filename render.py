"""Genera el vídeo vertical 9:16 v1.1.0 y su portada a partir de la simulación."""

import argparse
from functools import lru_cache
from pathlib import Path
import subprocess
import tempfile
from wave import open as wave_open

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from modelo import A, L, dinamica, pivote, simular

BASE = Path(__file__).resolve().parent
SALIDA_DEFECTO = BASE / "entrega" / "dwerk-9x16-v110.mp4"
PORTADA_DEFECTO = BASE / "entrega" / "dwerk-v110-portada.png"
RUTAS_LOGO = (
    Path("/home/rixuko/logo-v2.png"),
    Path("/home/rixuko/logotipo-horizontal-v2-blanco.png"),
    BASE / "assets" / "logo-v2.png",
)

FPS, DURACION = 30, 45
ANCHO, ALTO = 1080, 1920
INICIO_NUCLEO, FIN_NUCLEO = 25, 30
TIEMPO_TARJETA = 42.0
ESCALA_MECANISMO = 440
ALTURA_MECANISMO = 490
SUELO_M = -1.72

CARBON, VINO, ORO = "#131315", "#80001E", "#CCA757"
CLARO, GRIS, LINEA = "#faf1e4", "#c7b9af", "#473840"
BLANCO, ORO_BRILLANTE = "#ffffff", "#f5d78c"
ROJO, ROSA = "#ef5363", "#ff9e9c"
COLORES = (ORO, ROJO, ROSA, "#db8f62", "#b8a8d8", CLARO)
ETIQUETAS = ("K", "Uₖ", "Uκ", "U_c", "Uɢ", "E")


def ruta_logo():
    """Devuelve la ruta existente al logotipo v2 de Reox Lab."""
    for ruta in RUTAS_LOGO:
        if ruta.is_file():
            return ruta
    raise FileNotFoundError("No se encontró logo-v2.png en las rutas configuradas")


def fuente_real():
    """Lee las líneas del módulo físico que se integra durante el render."""
    return (BASE / "modelo.py").read_text(encoding="utf-8").splitlines()


def codigo_nucleo(lineas=None):
    """Devuelve el fragmento fijo (líneas 25–30) del contacto hertziano real de modelo.py."""
    origen = fuente_real() if lineas is None else lineas
    return list(enumerate(origen[INICIO_NUCLEO - 1:FIN_NUCLEO], start=INICIO_NUCLEO))


@lru_cache
def fuente(tamano, peso=400, mono=False, matematica=False):
    """Carga una fuente en píxeles con peso Montserrat o DejaVu monoespaciada."""
    if matematica:
        nombre = "DejaVuSans-Bold.ttf" if peso >= 700 else "DejaVuSans.ttf"
        return ImageFont.truetype(nombre, tamano)
    if mono:
        nombre = "DejaVuSansMono-Bold.ttf" if peso >= 700 else "DejaVuSansMono.ttf"
        return ImageFont.truetype(nombre, tamano)
    ruta = Path.home() / ".fonts/Montserrat-Variable.ttf"
    if ruta.exists():
        tipografia = ImageFont.truetype(str(ruta), tamano)
        tipografia.set_variation_by_axes([peso])
        return tipografia
    nombre = "DejaVuSans-Bold.ttf" if peso >= 700 else "DejaVuSans.ttf"
    return ImageFont.truetype(nombre, tamano)


SIMBOLOS_MATE = set("ωψκ∝³⁄²Ė₁₂")


def _partes_texto(texto, tamano, peso=400, mono=False):
    """Divide texto en tramos compatibles con Montserrat y DejaVu para símbolos."""
    if mono:
        return [(texto, fuente(tamano, peso=peso, mono=True))]
    partes = []
    actual = []
    es_mate = None
    for ch in texto:
        requiere_mate = ch in SIMBOLOS_MATE
        if es_mate is None or requiere_mate == es_mate:
            actual.append(ch)
            es_mate = requiere_mate
        else:
            partes.append(("".join(actual), fuente(tamano, peso=peso, matematica=es_mate)))
            actual = [ch]
            es_mate = requiere_mate
    if actual:
        partes.append(("".join(actual), fuente(tamano, peso=peso, matematica=es_mate)))
    return partes


def _dibujar_texto(d, xy, texto, tamano, peso=400, fill=CLARO, anchor="la", mono=False):
    """Dibuja texto preservando Montserrat y sustituyendo símbolos griegos/matemáticos."""
    partes = _partes_texto(texto, tamano, peso=peso, mono=mono)
    if len(partes) == 1:
        d.text(xy, texto, font=partes[0][1], fill=fill, anchor=anchor)
        return
    x, y = xy
    total_w = sum(f.getlength(t) for t, f in partes)
    if anchor.startswith("m"):
        x -= total_w / 2
    elif anchor.startswith("r"):
        x -= total_w
    ascent, descent = partes[0][1].getmetrics()
    if anchor.endswith("m"):
        y_base = y + (ascent - descent) / 2
        anchor_seg = "ls"
    elif anchor.endswith("a"):
        y_base = y + ascent
        anchor_seg = "ls"
    else:
        y_base = y
        anchor_seg = "l" + anchor[1]
    cx = x
    for seg, fnt in partes:
        d.text((cx, y_base), seg, font=fnt, fill=fill, anchor=anchor_seg)
        cx += fnt.getlength(seg)


@lru_cache
def logo_v2(tamano):
    """Carga el logo v2 circuito dorado y recorta su fondo oscuro por canal verde."""
    imagen = Image.open(ruta_logo()).convert("RGB").crop((305, 275, 1325, 1325))
    imagen = imagen.resize((tamano, tamano), Image.Resampling.LANCZOS)
    datos = np.array(imagen)
    alfa = np.clip((datos[:, :, 1].astype(np.float32) - 26.0) / 38.0, 0.0, 1.0)
    rgba = np.dstack((datos, (alfa * 255).astype(np.uint8)))
    return Image.fromarray(rgba, mode="RGBA")


def punto(p, escala=ESCALA_MECANISMO, altura=ALTURA_MECANISMO):
    """Proyecta un punto cartesiano en m al lienzo con origen vertical en altura."""
    return 540 + escala * p[0], altura - escala * p[1]


def disco(d, xy, radio, relleno, borde=None, ancho=1):
    """Traza un círculo en píxeles centrado en xy con borde opcional."""
    x, y = xy
    d.ellipse((x - radio, y - radio, x + radio, y + radio),
              fill=relleno, outline=borde, width=ancho)


def rodilla(cadera, pie, lado):
    """Resuelve la intersección de círculos de 0.92 y 1.02 m para el lado dado."""
    eje = pie - cadera
    distancia = np.linalg.norm(eje)
    u = eje / distancia
    avance = (0.92**2 - 1.02**2 + distancia**2) / (2 * distancia)
    altura = np.sqrt(max(0, 0.92**2 - avance**2))
    return cadera + avance * u + lado * altura * np.array([-u[1], u[0]])


def _pastilla(d, caja, texto, tamano=22, peso=600, relleno="#201B22",
              borde=ORO, ancho=2, color_texto=CLARO, mono=False):
    """Dibuja una pastilla redondeada con texto centrado horizontal y verticalmente."""
    x0, y0, x1, y1 = caja
    radio = max(12, int((y1 - y0) / 2))
    d.rounded_rectangle(caja, radius=radio, fill=relleno, outline=borde, width=ancho)
    lineas = texto.splitlines()
    if len(lineas) == 1:
        _dibujar_texto(d, ((x0 + x1) / 2, (y0 + y1) / 2), texto,
                       tamano=tamano, peso=peso, fill=color_texto, anchor="mm", mono=mono)
    else:
        paso = tamano * 1.25
        y_ini = (y0 + y1) / 2 - paso * (len(lineas) - 1) / 2
        for k, linea in enumerate(lineas):
            _dibujar_texto(d, ((x0 + x1) / 2, y_ini + k * paso), linea,
                           tamano=tamano, peso=peso, fill=color_texto, anchor="mm", mono=mono)


def _flecha(d, inicio, fin, color=ORO, ancho=5, punta=14):
    """Dibuja una flecha desde inicio hasta fin con punta triangular."""
    x0, y0 = inicio
    x1, y1 = fin
    dx, dy = x1 - x0, y1 - y0
    norma = np.hypot(dx, dy)
    if norma < 1e-6:
        return
    ux, uy = dx / norma, dy / norma
    px, py = -uy, ux
    d.line((x0, y0, x1 - ux * punta * 0.65, y1 - uy * punta * 0.65), fill=color, width=ancho)
    bx, by = x1 - ux * punta, y1 - uy * punta
    d.polygon([
        (x1, y1),
        (bx + px * punta * 0.48, by + py * punta * 0.48),
        (bx - px * punta * 0.48, by - py * punta * 0.48),
    ], fill=color)


def _linea_punteada(d, inicio, fin, color=GRIS, ancho=3, trazo=10, hueco=8):
    """Dibuja un segmento discontinuo entre dos puntos en píxeles."""
    x0, y0 = inicio
    x1, y1 = fin
    dx, dy = x1 - x0, y1 - y0
    total = np.hypot(dx, dy)
    if total < 1:
        return
    ux, uy = dx / total, dy / total
    paso = trazo + hueco
    pos = 0.0
    while pos < total:
        fin_seg = min(pos + trazo, total)
        d.line((x0 + ux * pos, y0 + uy * pos, x0 + ux * fin_seg, y0 + uy * fin_seg),
               fill=color, width=ancho)
        pos += paso


def _dibujar_cabecera(im, d, t, psi_deg):
    """Dibuja las capas fijas superiores: logo v2 + REOX LAB, pastilla Python y telemetría."""
    d.rounded_rectangle((56, 52, 124, 120), radius=16, fill="#240812", outline=ORO, width=2)
    marca = logo_v2(54)
    im.paste(marca, (63, 59), marca)
    d.text((140, 86), "REOX LAB", font=fuente(34, 750), fill=ORO, anchor="lm")
    d.text((1024, 86), "Audio sintetizado · CC0 1.0",
           font=fuente(21, 500), fill=GRIS, anchor="rm")
    _pastilla(d, (56, 136, 404, 186), "Simulado con Python",
              tamano=22, peso=600, relleno="#201B22", borde=ORO, color_texto=CLARO)
    _pastilla(d, (592, 136, 1024, 186),
              f"t = {t:05.2f} s  ·  ψ = {psi_deg:+05.1f}°",
              tamano=22, peso=700, relleno="#201B22", borde=LINEA,
              color_texto=ORO, mono=True)
    d.line((56, 200, 1024, 200), fill=LINEA, width=2)


def _dibujar_encabezado_escena(d, titulo, subtitulo=None, tamano_titulo=42, color_titulo=CLARO):
    """Dibuja el título de escena de 1 línea y un subtítulo opcional bajo la cabecera."""
    if subtitulo is None:
        _dibujar_texto(d, (540, 260), titulo, tamano=tamano_titulo, peso=800,
                       fill=color_titulo, anchor="mm")
    else:
        _dibujar_texto(d, (540, 238), titulo, tamano=tamano_titulo, peso=800,
                       fill=color_titulo, anchor="mm")
        _dibujar_texto(d, (540, 286), subtitulo, tamano=24, peso=500,
                       fill=GRIS, anchor="mm")


def mecanismo(d, i, tiempos, estados):
    """Dibuja el mecanismo completo y las 16 posiciones recientes de cada esfera."""
    t, z = tiempos[i], estados[i]
    p, _, _ = pivote(t)
    escala = ESCALA_MECANISMO
    altura = ALTURA_MECANISMO

    y_suelo = punto((0, SUELO_M), escala, altura)[1]
    d.line((68, y_suelo, 1012, y_suelo), fill=ORO, width=3)
    for x in range(72, 1000, 30):
        d.line((x, y_suelo + 13, x + 11, y_suelo + 2), fill=LINEA, width=2)

    px, py = punto(p, escala, altura)
    d.line((px - 0.84 * escala, py, px + 0.84 * escala, py), fill=ORO, width=12)
    for lado in (-1, 1):
        centro = punto((lado * 0.84, 0), escala, altura)
        x, y = centro
        radio = 0.206 * escala
        d.polygon([(x - 14, y + 18), (x + 14, y + 18),
                   (x + 38, y + 101), (x - 38, y + 101)], fill="#45333a")
        disco(d, centro, radio, "#251e24", "#73545e", 5)
        for a in np.arange(0, 2 * np.pi, np.pi / 3) - 6 * t:
            d.line((x, y, x + 0.87 * radio * np.cos(a), y + 0.87 * radio * np.sin(a)),
                   fill="#73545e", width=4)
        pin = punto(p + (lado * 0.84, 0), escala, altura)
        d.line((*centro, *pin), fill=ORO, width=7)
        disco(d, pin, 12, ORO)
        cadera = p + (lado * 0.39, 0)
        pie = np.array([lado * 0.53 + 0.32 * np.sin(z[8]), SUELO_M + 0.065])
        k = rodilla(cadera, pie, lado)
        articulaciones = [punto(q, escala, altura) for q in (cadera, k, pie)]
        d.line(articulaciones, fill="#7c5b62", width=19, joint="curve")
        d.line(articulaciones, fill="#dfc09f", width=5, joint="curve")
        disco(d, articulaciones[1], 16, CARBON, ORO, 3)
        disco(d, articulaciones[2], 0.065 * escala, "#2d2227", ORO, 4)

    pendulo = punto(p + L * np.array([np.sin(z[8]), -np.cos(z[8])]), escala, altura)
    d.line((px, py, *pendulo), fill="#ba847c", width=5)
    disco(d, pendulo, 0.105 * escala, "#33252c", ORO, 4)

    centros = [punto(q, escala, altura) for q in z[:4].reshape(2, 2)]
    for j, (x, y) in enumerate(centros):
        dx, dy = x - px, y - py
        norma = np.hypot(dx, dy)
        muelle = [
            (px + dx * a - s * dy / norma, py + dy * a + s * dx / norma)
            for a, s in zip(np.linspace(0.07, 0.84, 25),
                            [0] + [(-1)**k * 12 for k in range(23)] + [0])
        ]
        d.line(muelle, fill="#c5a090", width=4)
        historial = [punto(q, escala, altura)
                     for q in estados[max(0, i - 30):i + 1:2, 2 * j:2 * j + 2]]
        for k, xy in enumerate(historial):
            rojo = int(55 + 65 * k / max(1, len(historial) - 1))
            disco(d, xy, A * escala * (0.29 + 0.42 * k / max(1, len(historial) - 1)),
                  (rojo, 29, 43))

    for x, y in centros:
        radio = A * escala
        disco(d, (x, y), radio, VINO, ROJO, 4)
        disco(d, (x - 0.16 * radio, y - 0.18 * radio), 0.77 * radio, "#a91435")
        disco(d, (x - 0.34 * radio, y - 0.36 * radio), 0.39 * radio, "#c8304c")
        disco(d, (x - 0.43 * radio, y - 0.45 * radio), 0.15 * radio, "#e56573")

    disco(d, (px, py), 12, ORO)
    d.text((px + 22, py - 26), "M", font=fuente(25, 700), fill=CLARO)
    d.line((970, 665, 970, 755), fill=ORO, width=4)
    d.polygon([(961, 742), (979, 742), (970, 759)], fill=ORO)
    d.text((970, 640), "g", font=fuente(27, 700), fill=ORO, anchor="mm")


def _anotar_referencia(d, t, z):
    """Escena 2 (3–10 s): señala la barra M con ω, las esferas con resortes y el ángulo ψ."""
    p, _, _ = pivote(t)
    px, py = punto(p)
    c1, c2 = punto(z[:2]), punto(z[2:4])

    # 1) Barra M y giro angular ω en rueda izquierda
    _pastilla(d, (395, 326, 685, 372), "Barra M · gira con ω",
              tamano=22, peso=700, relleno="#240812", borde=ORO, color_texto=ORO)
    d.line((540, 372, px, py - 14), fill=ORO, width=3)
    disco(d, (px, py), 15, None, ORO_BRILLANTE, 3)

    cx, cy = punto((-0.84, 0))
    r_arc = 0.255 * ESCALA_MECANISMO
    d.arc((cx - r_arc, cy - r_arc, cx + r_arc, cy + r_arc),
          start=200, end=315, fill=ORO_BRILLANTE, width=4)
    _flecha(d, (cx + r_arc * np.cos(np.deg2rad(305)), cy + r_arc * np.sin(np.deg2rad(305))),
            (cx + r_arc * np.cos(np.deg2rad(322)), cy + r_arc * np.sin(np.deg2rad(322))),
            color=ORO_BRILLANTE, ancho=4, punta=12)
    _dibujar_texto(d, (cx - r_arc - 22, cy - r_arc * 0.7), "ω", tamano=30, peso=800,
                   fill=ORO_BRILLANTE, anchor="mm")

    # 2) Esferas rojas + resortes (etiqueta en zona despejada bajo el eje izquierdo)
    _pastilla(d, (56, 616, 236, 696), "Esferas y\nresortes",
              tamano=20, peso=700, relleno="#201B22", borde=ROJO, color_texto=CLARO)
    mitad_muelle = ((px + c1[0]) * 0.52, (py + c1[1]) * 0.52)
    d.line((236, 650, *mitad_muelle), fill=ROJO, width=3)
    disco(d, mitad_muelle, 6, ROJO)
    d.line((236, 678, c1[0] - A * ESCALA_MECANISMO * 0.70, c1[1] - 18), fill=ROJO, width=3)

    # 3) Ángulo ψ de las piernas con arco desde la vertical
    psi = z[8]
    l_ref = 0.72 * ESCALA_MECANISMO
    _linea_punteada(d, (px, py), (px, py + l_ref), color=ORO, ancho=3, trazo=10, hueco=8)
    r_psi = 0.44 * ESCALA_MECANISMO
    ang_pend = 90.0 - np.rad2deg(psi)
    a0, a1 = min(90.0, ang_pend), max(90.0, ang_pend)
    if a1 - a0 > 1.5:
        d.arc((px - r_psi, py - r_psi, px + r_psi, py + r_psi),
              start=a0, end=a1, fill=ORO_BRILLANTE, width=4)
    ang_med = np.deg2rad((a0 + a1) / 2)
    _dibujar_texto(d, (px + (r_psi + 26) * np.cos(ang_med), py + (r_psi + 26) * np.sin(ang_med)),
                   "ψ", tamano=28, peso=800, fill=ORO_BRILLANTE, anchor="mm")

    pie_der = punto(np.array([0.53 + 0.32 * np.sin(psi), SUELO_M + 0.065]))
    _pastilla(d, (790, 990, 1028, 1072), "Ángulo ψ\n(piernas)",
              tamano=21, peso=700, relleno="#240812", borde=ORO, color_texto=ORO)
    d.line((790, 1042, pie_der[0] + 18, pie_der[1] - 60), fill=ORO, width=3)
    disco(d, (pie_der[0] + 18, pie_der[1] - 60), 6, ORO)


def _anotar_contacto(d, z, mostrar_fuerza=False):
    """Señala contacto (d < 2a) o separación entre esferas; opcionalmente vectores F_c."""
    r1, r2 = z[:2], z[2:4]
    vec = r2 - r1
    dist = float(np.linalg.norm(vec))
    en_contacto = dist < 2 * A
    c1, c2 = punto(r1), punto(r2)
    mx, my = (c1[0] + c2[0]) / 2, (c1[1] + c2[1]) / 2

    if en_contacto:
        disco(d, (mx, my), 34, None, ORO_BRILLANTE, 4)
        disco(d, (mx, my), 18, None, CLARO, 3)
        if dist > 1e-6:
            ux, uy = (c2[0] - c1[0]) / np.hypot(c2[0] - c1[0], c2[1] - c1[1]), \
                     (c2[1] - c1[1]) / np.hypot(c2[0] - c1[0], c2[1] - c1[1])
            _flecha(d, (mx - 12 * ux, my - 12 * uy), (mx - 118 * ux, my - 118 * uy),
                    color=ORO_BRILLANTE, ancho=6, punta=16)
            _flecha(d, (mx + 12 * ux, my + 12 * uy), (mx + 118 * ux, my + 118 * uy),
                    color=ORO_BRILLANTE, ancho=6, punta=16)
        if mostrar_fuerza:
            _pastilla(d, (345, 1140, 735, 1192), "F_c empuja · U_c > 0",
                      tamano=24, peso=800, relleno="#3B0816", borde=ORO_BRILLANTE,
                      color_texto=ORO_BRILLANTE)
            d.line((540, 1140, mx, my + 38), fill=ORO_BRILLANTE, width=3)
        else:
            _pastilla(d, (335, 326, 745, 376), "¡CONTACTO! Las esferas se tocan",
                      tamano=22, peso=800, relleno="#3B0816", borde=ORO_BRILLANTE,
                      color_texto=ORO_BRILLANTE)
    else:
        if dist > 1e-6:
            ux, uy = (c2[0] - c1[0]) / np.hypot(c2[0] - c1[0], c2[1] - c1[1]), \
                     (c2[1] - c1[1]) / np.hypot(c2[0] - c1[0], c2[1] - c1[1])
            radio_px = A * ESCALA_MECANISMO
            borde1 = (c1[0] + ux * radio_px, c1[1] + uy * radio_px)
            borde2 = (c2[0] - ux * radio_px, c2[1] - uy * radio_px)
            _linea_punteada(d, borde1, borde2, color=CLARO, ancho=3, trazo=8, hueco=6)
        if mostrar_fuerza:
            _pastilla(d, (380, 1140, 700, 1192), "Sin contacto · F_c = 0",
                      tamano=23, peso=700, relleno="#201B22", borde=GRIS, color_texto=CLARO)
        else:
            _pastilla(d, (375, 326, 705, 376), "Separadas · sin contacto",
                      tamano=22, peso=650, relleno="#201B22", borde=LINEA, color_texto=GRIS)


def _dibujar_contraste_banner(d, en_contacto):
    """Escena 5 (24–36 s): muestra dos pastillas comparando contacto vs. separación."""
    if en_contacto:
        _pastilla(d, (56, 322, 524, 374), "EN CONTACTO · U_c > 0",
                  tamano=22, peso=800, relleno="#3B0816", borde=ORO_BRILLANTE,
                  ancho=3, color_texto=ORO_BRILLANTE)
        _pastilla(d, (556, 322, 1024, 374), "SEPARADAS · F_c = 0",
                  tamano=22, peso=600, relleno="#19181C", borde=LINEA,
                  ancho=2, color_texto="#7e757a")
    else:
        _pastilla(d, (56, 322, 524, 374), "EN CONTACTO · U_c > 0",
                  tamano=22, peso=600, relleno="#19181C", borde=LINEA,
                  ancho=2, color_texto="#7e757a")
        _pastilla(d, (556, 322, 1024, 374), "SEPARADAS · F_c = 0",
                  tamano=22, peso=800, relleno="#25222B", borde=CLARO,
                  ancho=3, color_texto=CLARO)


def graficas(d, i, tiempos, alturas, energias, y=1305, en_contacto=False):
    """Dibuja alturas durante los últimos ocho segundos y energías en J."""
    d.rounded_rectangle((56, y - 16, 1024, y + 244), radius=22,
                        fill="#1A161C", outline=LINEA, width=2)
    d.text((80, y + 4), "Altura · m", font=fuente(27, 700), fill=CLARO)
    d.text((578, y + 4), "Energía · J", font=fuente(27, 700), fill=CLARO)
    for k, (etiqueta, color) in enumerate(zip(("y₁", "y₂", "yM"), (ROJO, ROSA, ORO))):
        d.text((290 + k * 64, y + 9), etiqueta, font=fuente(21, mono=True), fill=color)

    t = tiempos[i]
    inicio = max(0, i - 8 * FPS)
    ymin, ymax = -1.43, 0.21
    for valor in (-1.4, -0.7, 0):
        p = y + 190 - (valor - ymin) / (ymax - ymin) * 135
        d.line((138, p, 515, p), fill=LINEA, width=2)
        d.text((80, p), f"{valor:+.1f}", font=fuente(17, mono=True), fill=GRIS, anchor="lm")

    xs = 138 + (tiempos[inicio:i + 1] - tiempos[inicio]) * 377 / 8
    for valores, color in zip(alturas[inicio:i + 1].T, (ROJO, ROSA, ORO)):
        ys = y + 190 - (valores - ymin) / (ymax - ymin) * 135
        if len(xs) > 1:
            d.line(list(zip(xs, ys)), fill=color, width=3)
        disco(d, (xs[-1], ys[-1]), 4, color)
    d.text((138, y + 204), f"{tiempos[inicio]:.1f}", font=fuente(17, mono=True), fill=GRIS)
    d.text((515, y + 204), f"{t:.1f} s", font=fuente(17, mono=True), fill=GRIS, anchor="ra")

    maximo = 26.0
    for k, (eti, color, energia) in enumerate(zip(ETIQUETAS, COLORES, energias[i])):
        yy = y + 50 + 28 * k
        destaca_uc = en_contacto and eti == "U_c"
        color_eti = ORO_BRILLANTE if destaca_uc else color
        d.text((578, yy), eti, fill=color_eti,
               font=fuente(19, peso=700 if destaca_uc else 400, mono=True))
        d.rounded_rectangle((628, yy + 5, 916, yy + 17), 6, fill=LINEA)
        ancho = 288 * max(0.0, energia) / maximo
        if ancho >= 1:
            d.rounded_rectangle((628, yy + 5, 628 + ancho, yy + 17),
                                min(6, ancho / 2), fill=color_eti)
        d.text((1002, yy), f"{energia:4.1f}", fill=ORO_BRILLANTE if destaca_uc else CLARO,
               font=fuente(18, peso=700 if destaca_uc else 400, mono=True), anchor="ra")


def panel_codigo_nucleo(d, lineas):
    """Escena 4 (20–24 s): muestra el fragmento fijo de 6 líneas reales de modelo.py."""
    fragmento = codigo_nucleo(lineas)
    x0, y0, x1, y1 = 56, 1286, 1024, 1612
    d.rounded_rectangle((x0, y0, x1, y1), radius=22,
                        fill="#1E161E", outline=ORO, width=3)
    _dibujar_texto(d, (84, y0 + 24), "modelo.py · contacto hertziano (F_c ∝ compresión³⁄²)",
                   tamano=22, peso=700, fill=ORO)
    d.text((x1 - 28, y0 + 26), f"líneas {INICIO_NUCLEO}–{FIN_NUCLEO} / {len(lineas)}",
           anchor="ra", font=fuente(18, mono=True), fill=GRIS)
    d.line((x0 + 24, y0 + 62, x1 - 24, y0 + 62), fill=LINEA, width=2)

    fuente_cod = fuente(22, mono=True)
    fuente_num = fuente(19, mono=True)
    for idx, (num, linea) in enumerate(fragmento):
        yy = y0 + 82 + 37 * idx
        if "**1.5" in linea:
            d.rounded_rectangle((x0 + 18, yy - 5, x1 - 18, yy + 28), radius=8,
                                fill="#3B1422", outline=ORO, width=1)
        d.text((x0 + 28, yy + 2), f"{num:02d}", font=fuente_num, fill="#b9949d")
        color = ORO_BRILLANTE if "**1.5" in linea else CLARO
        if linea.lstrip().startswith("return "):
            color = "#edc878"
        d.text((x0 + 76, yy), linea, font=fuente_cod, fill=color)


def _dibujar_veredicto(d):
    """Escena 6 (36–42 s): tarjeta con la respuesta física y cifras medidas."""
    x0, y0, x1, y1 = 56, 1286, 1024, 1612
    d.rounded_rectangle((x0, y0, x1, y1), radius=26,
                        fill="#240812", outline=ORO, width=3)
    _dibujar_texto(d, (540, y0 + 46), "RESULTADO MEDIDO DE LA SIMULACIÓN",
                   tamano=22, peso=700, fill=ORO, anchor="mm")
    _dibujar_texto(d, (540, y0 + 118), "83 contactos en 45 s",
                   tamano=60, peso=800, fill=ORO_BRILLANTE, anchor="mm")
    _dibujar_texto(d, (540, y0 + 190), "Ángulo ψ de −33,21° a +28,08°",
                   tamano=33, peso=700, fill=CLARO, anchor="mm")
    _dibujar_texto(d, (540, y0 + 256), "Potencia en M − disipación  ·  fuerza Hertz (exponente 3/2)",
                   tamano=23, peso=500, fill=GRIS, anchor="mm")


def fondo():
    """Prepara el lienzo base carbón 9:16 con trama sutil en la zona de simulación."""
    im = Image.new("RGB", (ANCHO, ALTO), CARBON)
    d = ImageDraw.Draw(im)
    for x in range(73, 1015, 30):
        for y in range(230, 1245, 30):
            disco(d, (x, y), 1, "#3a2c34")
    return im


def tarjeta():
    """Escena 7 (42–45 s): tarjeta final única sobre fondo vino #80001E a pantalla completa."""
    im = Image.new("RGB", (ANCHO, ALTO), VINO)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((52, 220, 1028, 1680), radius=44,
                        fill=VINO, outline=ORO, width=4)
    marca = logo_v2(190)
    im.paste(marca, ((ANCHO - marca.width) // 2, 310), marca)
    onda = [(290 + u, 575 + 22 * np.sin(6 * np.pi * u / 500)) for u in range(501)]
    d.line(onda, fill=ORO, width=5)
    for y, frase, tamano, peso, color in (
        (745, "¡Suscríbete!", 76, 800, ORO),
        (930, "Ciencia y tecnología", 56, 700, BLANCO),
        (1008, "sin humo", 62, 700, BLANCO),
        (1220, "@reoxlab", 92, 800, ORO),
        (1560, "Música sintetizada · CC0 1.0", 24, 500, "#f2dce1"),
    ):
        d.text((540, y), frase, fill=color, anchor="mm", font=fuente(tamano, peso))
    return im


def fotograma(base, i, tiempos, estado, alturas, energias, codigo):
    """Compone el fotograma i según el esqueleto maestro de siete escenas (45 s)."""
    t = tiempos[i]
    if t >= TIEMPO_TARJETA:
        return tarjeta()

    im = base.copy()
    d = ImageDraw.Draw(im)
    psi_deg = float(np.rad2deg(estado[i, 8]))
    _dibujar_cabecera(im, d, t, psi_deg)

    dist = float(np.linalg.norm(estado[i, :2] - estado[i, 2:4]))
    en_contacto = dist < 2 * A

    if t < 3.0:
        _dibujar_encabezado_escena(d, "¿Por qué baila este mecanismo?", tamano_titulo=46)
    elif t < 10.0:
        _dibujar_encabezado_escena(
            d, "Componentes del mecanismo",
            "Barra M (ω), esferas rojas con resortes y ángulo ψ",
            tamano_titulo=42,
        )
    elif t < 20.0:
        _dibujar_encabezado_escena(
            d, "Acercamiento, contacto y rebote",
            "Las esferas se acercan, se tocan y se separan",
            tamano_titulo=42,
        )
    elif t < 24.0:
        _dibujar_encabezado_escena(
            d, "Núcleo: contacto hertziano",
            "Fuerza F_c proporcional a la compresión a la 3/2",
            tamano_titulo=42,
        )
    elif t < 36.0:
        _dibujar_encabezado_escena(
            d, "Contraste con la misma escala",
            tamano_titulo=42,
        )
        _dibujar_contraste_banner(d, en_contacto)
    else:
        _dibujar_encabezado_escena(
            d, "Por eso baila el mecanismo",
            "M bombea energía y el contacto Hertz devuelve el empujón",
            tamano_titulo=44, color_titulo=ORO_BRILLANTE,
        )

    mecanismo(d, i, tiempos, estado)

    if 3.0 <= t < 10.0:
        _anotar_referencia(d, t, estado[i])
    elif 10.0 <= t < 20.0:
        _anotar_contacto(d, estado[i], mostrar_fuerza=False)
    elif 24.0 <= t < 36.0:
        _anotar_contacto(d, estado[i], mostrar_fuerza=True)

    if 20.0 <= t < 24.0:
        panel_codigo_nucleo(d, codigo)
    elif t >= 36.0:
        _dibujar_veredicto(d)
    else:
        graficas(d, i, tiempos, alturas, energias, y=1305,
                 en_contacto=en_contacto and t >= 24.0)

    return im


def musica(ruta):
    """Escribe 45 s de audio PCM a 48 kHz con percusión y bajo sintetizados (CC0 1.0)."""
    fs = 48000
    t = np.arange(fs * DURACION) / fs
    pulso = 0.5
    fase = t % pulso
    golpe = 0.42 * np.sin(2 * np.pi * (48 * fase + 1.8 * (1 - np.exp(-38 * fase)))) * np.exp(-17 * fase)
    aleatorio = np.random.default_rng(701).standard_normal(len(t))
    hi = np.diff(aleatorio, prepend=0)
    hat = 0.035 * hi * np.exp(-55 * (t % (pulso / 2)))
    caja = 0.085 * hi * np.exp(-22 * ((t - pulso) % (2 * pulso)))
    notas = np.array([43.65, 43.65, 51.91, 38.89, 43.65, 58.27, 51.91, 38.89])
    f = notas[(t / (2 * pulso)).astype(int) % len(notas)]
    angulo = 2 * np.pi * np.cumsum(f) / fs
    bajo = (0.16 * np.sin(angulo) + 0.045 * np.sin(2 * angulo)) * np.exp(-4 * fase)
    envolvente = np.minimum(1, t * 10) * np.clip((DURACION - t) / 1.3, 0, 1)
    audio = (golpe + hat + caja + bajo) * envolvente
    with wave_open(str(ruta), "wb") as salida:
        salida.setparams((1, 2, fs, 0, "NONE", "not compressed"))
        salida.writeframes(np.round(audio * 32767).astype("<i2").tobytes())


def renderizar(salida, portada):
    """Integra el modelo, exporta la portada PNG y codifica H.264/AAC."""
    salida.parent.mkdir(parents=True, exist_ok=True)
    portada.parent.mkdir(parents=True, exist_ok=True)
    tiempos = np.arange(DURACION * FPS) / FPS
    estado = simular(tiempos)
    alturas = np.c_[estado[:, 1], estado[:, 3], [pivote(t)[0][1] for t in tiempos]]
    componentes = np.array([dinamica(t, z, True)[0] for t, z in zip(tiempos, estado)])
    energias = np.c_[componentes, componentes.sum(axis=1)]
    base, final, codigo = fondo(), tarjeta(), fuente_real()
    fotograma(base, 0, tiempos, estado, alturas, energias, codigo).save(portada)
    with tempfile.TemporaryDirectory() as tmp:
        audio = Path(tmp) / "banda.wav"
        musica(audio)
        cmd = [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{ANCHO}x{ALTO}",
            "-r", str(FPS), "-i", "pipe:0", "-i", str(audio),
            "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-threads", "4",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
            "-movflags", "+faststart", str(salida),
        ]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proceso:
            for i in range(len(tiempos)):
                im = (fotograma(base, i, tiempos, estado, alturas, energias, codigo)
                      if i < int(TIEMPO_TARJETA * FPS) else final)
                proceso.stdin.write(im.tobytes())
            proceso.stdin.close()
            if proceso.wait():
                raise RuntimeError("FFmpeg no completó el vídeo")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, default=SALIDA_DEFECTO)
    parser.add_argument("--portada", type=Path, default=PORTADA_DEFECTO)
    opciones = parser.parse_args()
    renderizar(opciones.salida, opciones.portada)
