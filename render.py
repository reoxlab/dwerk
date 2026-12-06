"""Genera el vídeo vertical y una portada a partir de la simulación."""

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
FPS, DURACION, APERTURA = 30, 45, 12
ANCHO, ALTO = 1080, 1920
FILAS = 18
CARBON, VINO, ORO = "#131315", "#80001E", "#CCA757"
CLARO, GRIS, LINEA = "#faf1e4", "#c7b9af", "#473840"
ROJO, ROSA = "#ef5363", "#ff9e9c"
COLORES = (ORO, ROJO, ROSA, "#db8f62", "#b8a8d8", CLARO)
ETIQUETAS = ("K", "Uₖ", "Uκ", "U_c", "Uɢ", "E")


def fuente_real():
    """Lee las líneas del módulo físico que se integra durante el render."""
    return (BASE / "modelo.py").read_text(encoding="utf-8").splitlines()


def ventana_codigo(lineas, indice):
    """Devuelve pares de número y texto fuente para el fotograma de apertura."""
    cuadros = APERTURA * FPS
    if not 0 <= indice < cuadros:
        return []
    ultimo = max(0, len(lineas) - FILAS)
    avance = np.clip((indice - 12) / (cuadros - 31), 0, 1)
    primera = int(ultimo * avance)
    return list(enumerate(lineas[primera:primera + FILAS], start=primera + 1))


@lru_cache
def fuente(tamano, peso=400, mono=False, matematica=False):
    """Carga una fuente en píxeles con peso Montserrat o DejaVu monoespaciada."""
    if matematica:
        return ImageFont.truetype("DejaVuSans.ttf", tamano)
    if mono:
        return ImageFont.truetype("DejaVuSansMono.ttf", tamano)
    ruta = Path.home() / ".fonts/Montserrat-Variable.ttf"
    if ruta.exists():
        tipografia = ImageFont.truetype(str(ruta), tamano)
        tipografia.set_variation_by_axes([peso])
        return tipografia
    return ImageFont.truetype("DejaVuSans.ttf", tamano)


def punto(p, escala, altura):
    """Proyecta un punto cartesiano en m al lienzo con origen vertical en altura."""
    return 540 + escala * p[0], altura - escala * p[1]


def disco(d, xy, radio, relleno, borde=None, ancho=1):
    """Traza un círculo en píxeles centrado en xy con borde opcional."""
    x, y = xy
    d.ellipse((x-radio, y-radio, x+radio, y+radio), fill=relleno,
              outline=borde, width=ancho)


def rodilla(cadera, pie, lado):
    """Resuelve la intersección de círculos de 0.92 y 1.02 m para el lado dado."""
    eje = pie - cadera
    distancia = np.linalg.norm(eje)
    u = eje / distancia
    avance = (0.92**2 - 1.02**2 + distancia**2) / (2*distancia)
    altura = np.sqrt(max(0, 0.92**2 - avance**2))
    return cadera + avance*u + lado*altura*np.array([-u[1], u[0]])


def mecanismo(d, i, tiempos, estados):
    """Dibuja el mecanismo y las 16 posiciones recientes de cada esfera en píxeles."""
    t, z = tiempos[i], estados[i]
    p, _, _ = pivote(t)
    escala = 342 + 92 * np.clip((t-12) / 1.1, 0, 1)
    altura = 343
    suelo = -1.72

    d.line((64, 1188, 1016, 1188), fill=LINEA, width=2)
    y_suelo = punto((0, suelo), escala, altura)[1]
    d.line((68, y_suelo, 1012, y_suelo), fill=ORO, width=3)
    for x in range(72, 1000, 30):
        d.line((x, y_suelo+13, x+11, y_suelo+2), fill=LINEA, width=2)

    px, py = punto(p, escala, altura)
    d.line((px-0.84*escala, py, px+0.84*escala, py), fill=ORO, width=12)
    for lado in (-1, 1):
        centro = punto((lado*0.84, 0), escala, altura)
        x, y = centro
        radio = 0.206*escala
        d.polygon([(x-14,y+18), (x+14,y+18), (x+38,y+101), (x-38,y+101)], fill="#45333a")
        disco(d, centro, radio, "#251e24", "#73545e", 5)
        for a in np.arange(0, 2*np.pi, np.pi/3) - 6*t:
            d.line((x, y, x+0.87*radio*np.cos(a), y+0.87*radio*np.sin(a)),
                   fill="#73545e", width=4)
        pin = punto(p + (lado*0.84, 0), escala, altura)
        d.line((*centro, *pin), fill=ORO, width=7)
        disco(d, pin, 12, ORO)
        cadera = p + (lado*0.39, 0)
        pie = np.array([lado*0.53 + 0.32*np.sin(z[8]), suelo+0.065])
        k = rodilla(cadera, pie, lado)
        articulaciones = [punto(q, escala, altura) for q in (cadera,k,pie)]
        d.line(articulaciones, fill="#7c5b62", width=19, joint="curve")
        d.line(articulaciones, fill="#dfc09f", width=5, joint="curve")
        disco(d, articulaciones[1], 16, CARBON, ORO, 3)
        disco(d, articulaciones[2], 0.065*escala, "#2d2227", ORO, 4)

    pendulo = punto(p + L*np.array([np.sin(z[8]), -np.cos(z[8])]), escala, altura)
    d.line((px, py, *pendulo), fill="#ba847c", width=5)
    disco(d, pendulo, 0.105*escala, "#33252c", ORO, 4)
    centros = [punto(q, escala, altura) for q in z[:4].reshape(2,2)]
    for j, (x,y) in enumerate(centros):
        dx, dy = x-px, y-py
        norma = np.hypot(dx,dy)
        muelle = [(px + dx*a - s*dy/norma, py + dy*a + s*dx/norma)
                  for a,s in zip(np.linspace(0.07,0.84,25), [0]+[(-1)**k*12 for k in range(23)]+[0])]
        d.line(muelle, fill="#c5a090", width=4)
        historial = [punto(q, escala, altura) for q in estados[max(0,i-30):i+1:2,2*j:2*j+2]]
        for k, xy in enumerate(historial):
            rojo = int(55+65*k/max(1,len(historial)-1))
            disco(d, xy, A*escala*(0.29+0.42*k/max(1,len(historial)-1)), (rojo,29,43))
    for x,y in centros:
        radio = A*escala
        disco(d, (x,y), radio, VINO, ROJO, 4)
        disco(d, (x-0.16*radio,y-0.18*radio), 0.77*radio, "#a91435")
        disco(d, (x-0.34*radio,y-0.36*radio), 0.39*radio, "#c8304c")
        disco(d, (x-0.43*radio,y-0.45*radio), 0.15*radio, "#e56573")
    disco(d, (px,py), 12, ORO)
    d.text((px+23,py-26), "M", font=fuente(25, 700), fill=CLARO)
    d.line((950, 472, 950, 570), fill=ORO, width=4)
    d.polygon([(941,557),(959,557),(950,574)], fill=ORO)
    d.text((950, 445), "g", font=fuente(27, 700), fill=ORO, anchor="mm")


def graficas(d, i, tiempos, alturas, energias, y):
    """Dibuja alturas durante los últimos ocho segundos y energías en J."""
    d.text((72,y), "Altura · m", font=fuente(27, 700), fill=CLARO)
    d.text((583,y), "Energía · J", font=fuente(27, 700), fill=CLARO)
    for k, (etiqueta,color) in enumerate(zip(("y₁","y₂","yM"), (ROJO,ROSA,ORO))):
        d.text((294+k*65,y+5), etiqueta, font=fuente(21,mono=True), fill=color)
    t = tiempos[i]
    inicio = max(0, i-8*FPS)
    ymin, ymax = -1.43, 0.21
    for valor in (-1.4,-0.7,0):
        p = y+190-(valor-ymin)/(ymax-ymin)*139
        d.line((130,p,515,p),fill=LINEA,width=2)
        d.text((72,p), f"{valor:+.1f}", font=fuente(17,mono=True), fill=GRIS, anchor="lm")
    xs = 130 + (tiempos[inicio:i+1]-tiempos[inicio])*385/8
    for valores,color in zip(alturas[inicio:i+1].T, (ROJO,ROSA,ORO)):
        ys = y+190-(valores-ymin)/(ymax-ymin)*139
        if len(xs) > 1:
            d.line(list(zip(xs,ys)), fill=color, width=3)
        disco(d,(xs[-1],ys[-1]),4,color)
    d.text((130,y+203), f"{tiempos[inicio]:.1f}", font=fuente(17,mono=True), fill=GRIS)
    d.text((515,y+203), f"{t:.1f} s", font=fuente(17,mono=True), fill=GRIS, anchor="ra")
    maximo = 35
    for k,(eti,color,energia) in enumerate(zip(ETIQUETAS,COLORES,energias[i])):
        yy = y+49+27*k
        d.text((583,yy),eti,fill=color,font=fuente(19,mono=True))
        d.rounded_rectangle((628,yy+5,917,yy+17),6,fill=LINEA)
        ancho = 289*max(0,energia)/maximo
        if ancho >= 1:
            d.rounded_rectangle((628,yy+5,628+ancho,yy+17),min(6,ancho/2),fill=color)
        d.text((1008,yy),f"{energia:4.1f}",fill=CLARO,font=fuente(18,mono=True),anchor="ra")


def panel_codigo(d, lineas, indice):
    """Muestra una ventana del código real con numeración del archivo."""
    ventana = ventana_codigo(lineas, indice)
    if ventana:
        d.rounded_rectangle((64, 947, 1016, 1428), 17, fill="#241b23", outline="#604050", width=2)
        d.text((86,963), "modelo.py", font=fuente(21, 700), fill=ORO)
        d.text((994,966), f"{ventana[0][0]:02d}–{ventana[-1][0]:02d} / {len(lineas)}",
               anchor="ra", font=fuente(17,mono=True), fill=GRIS)
        for fila,(n,linea) in enumerate(ventana):
            yy = 996+22.7*fila
            d.text((86,yy), f"{n:02d}", font=fuente(17,mono=True), fill="#b9949d")
            color = "#edc878" if linea.startswith(("def ","import ","from ")) else CLARO
            d.text((133,yy), linea, font=fuente(16,mono=True), fill=color)


def fondo():
    """Prepara el lienzo vertical con trama tenue y elementos de marca."""
    im = Image.new("RGB", (ANCHO,ALTO), CARBON)
    d = ImageDraw.Draw(im)
    for x in range(73, 1015, 30):
        for y in range(268, 1190, 30):
            disco(d, (x,y), 1, "#403039")
    d.text((66,62), "REOX LAB", font=fuente(24, 700), fill=ORO)
    d.text((62,101), "El mecanismo que baila", font=fuente(67, 800), fill=CLARO)
    d.text((66,186), "FÍSICA DEL TWERK", font=fuente(25, 650), fill=ORO)
    d.line((66,231,1014,231), fill=LINEA, width=2)
    return im


def tarjeta():
    """Dibuja la tarjeta final con la onda v6 de tres ciclos y el crédito musical."""
    im = Image.new("RGB", (ANCHO,ALTO), CARBON)
    d = ImageDraw.Draw(im)
    d.rectangle((0,0,ANCHO,14),fill=VINO)
    onda = [(290+u,744+23*np.sin(6*np.pi*u/500)) for u in range(501)]
    d.line(onda,fill=ORO,width=5)
    for y,frase,tamano,peso,color in (
        (850,"@reoxlab",108,800,CLARO),
        (965,"Ciencia y tecnología sin humo",33,500,GRIS),
        (1150,"¡Suscríbete!",69,750,ORO),
        (1770,"Música sintetizada · CC0 1.0",23,450,GRIS),
    ):
        d.text((540,y),frase,fill=color,anchor="mm",font=fuente(tamano,peso))
    return im


def fotograma(base, i, tiempos, estado, alturas, energias, codigo):
    """Compone un cuadro de simulación con ecuaciones, diagnósticos y fuente."""
    im = base.copy()
    d = ImageDraw.Draw(im)
    d.text((270,247),f"t = {tiempos[i]:05.2f} s",fill=CLARO,font=fuente(25,mono=True))
    d.text((810,247),f"ψ = {np.rad2deg(estado[i,8]):+05.1f}°",
           fill=ORO,font=fuente(25,mono=True),anchor="ra")
    mecanismo(d,i,tiempos,estado)
    panel_codigo(d,codigo,i)
    y = 1451 - int(166*np.clip((tiempos[i]-12)/1.0,0,1))
    graficas(d,i,tiempos,alturas,energias,y)
    y += 248
    d.line((66,y-17,1014,y-17),fill=LINEA,width=2)
    ecuaciones = (
        "rᴍ = r₀ + r(cos ωt, −sin ωt)     |rₖ − rᴍ,F| = ℓ₁,₂",
        "m r̈ᵢ = −k(ℓᵢ−ℓ₀)ûᵢ − κ(φᵢ−φᵢ⁰)êᵢ/ℓᵢ − cΔvᵢ + mg + F_c,ᵢ",
        "F_c = k_c(2a − |r₂−r₁|)₊³⁄² n̂     μ = (½mₛ+mₜ)/[(⅓mₛ+mₜ)L]",
        "ψ̈ = −μ[(g + ÿᴍ) sin ψ + ẍᴍ cos ψ] − cψ ψ̇",
        "E = K + Uₖ + Uκ + U_c + Uɢ     Ė = Pᴍ − c Σ|Δvᵢ|² − cψ I ψ̇²",
    )
    for j,ecuacion in enumerate(ecuaciones):
        d.text((68,y+31*j),ecuacion,fill=CLARO,font=fuente(25,matematica=True))
    d.text((68,1865),"Simulado con Python",fill=GRIS,font=fuente(23,600))
    d.text((1013,1865),"Audio sintetizado · CC0 1.0",fill=GRIS,font=fuente(23),anchor="ra")
    return im


def musica(ruta):
    """Escribe 45 s de audio PCM a 48 kHz con percusión y bajo sintetizados."""
    fs = 48000
    t = np.arange(fs*DURACION)/fs
    pulso = 0.5
    fase = t % pulso
    golpe = 0.42*np.sin(2*np.pi*(48*fase+1.8*(1-np.exp(-38*fase))))*np.exp(-17*fase)
    aleatorio = np.random.default_rng(701).standard_normal(len(t))
    hi = np.diff(aleatorio,prepend=0)
    hat = 0.035*hi*np.exp(-55*(t % (pulso/2)))
    caja = 0.085*hi*np.exp(-22*((t-pulso) % (2*pulso)))
    notas = np.array([43.65,43.65,51.91,38.89,43.65,58.27,51.91,38.89])
    f = notas[(t/(2*pulso)).astype(int) % len(notas)]
    angulo = 2*np.pi*np.cumsum(f)/fs
    bajo = (0.16*np.sin(angulo)+0.045*np.sin(2*angulo))*np.exp(-4*fase)
    envolvente = np.minimum(1,t*10)*np.clip((DURACION-t)/1.3,0,1)
    audio = (golpe+hat+caja+bajo)*envolvente
    with wave_open(str(ruta),"wb") as salida:
        salida.setparams((1,2,fs,0,"NONE","not compressed"))
        salida.writeframes(np.round(audio*32767).astype("<i2").tobytes())


def renderizar(salida, portada):
    """Integra el modelo, exporta la portada PNG y codifica H.264/AAC."""
    tiempos = np.arange(DURACION*FPS)/FPS
    estado = simular(tiempos)
    alturas = np.c_[estado[:,1], estado[:,3], [pivote(t)[0][1] for t in tiempos]]
    componentes = np.array([dinamica(t,z,True)[0] for t,z in zip(tiempos,estado)])
    energias = np.c_[componentes, componentes.sum(axis=1)]
    base, final, codigo = fondo(), tarjeta(), fuente_real()
    fotograma(base, 20*FPS, tiempos, estado, alturas, energias, codigo).save(portada)
    with tempfile.TemporaryDirectory() as tmp:
        audio = Path(tmp)/"banda.wav"
        musica(audio)
        cmd = ["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo",
               "-pix_fmt","rgb24","-s",f"{ANCHO}x{ALTO}","-r",str(FPS),"-i","pipe:0",
               "-i",str(audio),"-c:v","libx264","-preset","fast","-crf","18",
               "-threads","4","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k",
               "-movflags","+faststart",str(salida)]
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proceso:
            for i in range(len(tiempos)):
                im = (fotograma(base,i,tiempos,estado,alturas,energias,codigo)
                      if i < 42*FPS else final)
                proceso.stdin.write(im.tobytes())
            proceso.stdin.close()
            if proceso.wait():
                raise RuntimeError("FFmpeg no completó el vídeo")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida",type=Path,default=Path("dwerk-v010-9x16.mp4"))
    parser.add_argument("--portada",type=Path,default=Path("dwerk-v010-portada.png"))
    opciones = parser.parse_args()
    renderizar(opciones.salida, opciones.portada)
