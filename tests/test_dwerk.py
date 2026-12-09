"""Comprueba la dinámica, las reglas v1.1.0 de escena, el texto y el vídeo exportado."""
import json
import subprocess

import numpy as np
import pytest

from modelo import A, KC, R, contacto, dinamica, pivote, simular
from render import (ALTO, ANCHO, BASE, DURACION, FPS, SALIDA_DEFECTO,
                    codigo_nucleo, fondo, fotograma, fuente, fuente_real, tarjeta)


@pytest.fixture(scope="module")
def recorrido():
    """Devuelve tiempos y estados SI en una malla de 10 ms."""
    t = np.linspace(0, 45, 4501)
    return t, simular(t)


def test_circulo(recorrido):
    """Mide el error radial de M en metros."""
    t, _ = recorrido
    radios = [np.linalg.norm(pivote(x)[0]) for x in t]
    assert np.max(np.abs(np.array(radios) - R)) < 1e-9


def test_balance(recorrido):
    """Contrasta la potencia y el trabajo acumulado en unidades SI."""
    t, z = recorrido
    diag = [dinamica(x, estado, True) for x, estado in zip(t, z)]
    e = np.array([componentes.sum() for componentes, _, _ in diag])
    neta = np.array([p - d for _, p, d in diag])
    derivada = (e[2:] - e[:-2]) / (t[2:] - t[:-2])
    assert np.max(abs(derivada - neta[1:-1])) < 0.05
    assert np.max(abs(e - e[0] - z[:, -1])) < 1e-5


def test_contacto():
    """Comprueba el umbral, la acción y reacción y el exponente de Hertz."""
    fuera, energia = contacto(np.array([[0., 0.], [2 * A, 0.]]))
    lejos, _ = contacto(np.array([[0., 0.], [3 * A, 0.]]))
    assert np.all(fuera == 0) and np.all(lejos == 0) and energia == 0
    fuerza, energia = contacto(np.array([[0., 0.], [1.5 * A, 0.]]))
    np.testing.assert_allclose(fuerza[:, 0], np.array([-1, 1]) * KC * (0.5 * A)**1.5)
    assert energia == pytest.approx(0.4 * KC * (0.5 * A)**2.5)


def test_oscilacion_y_contactos(recorrido):
    """Comprueba límites, excursiones y los 83 contactos en 45 segundos."""
    _, z = recorrido
    psi = np.rad2deg(z[:, 8])
    assert psi.min() == pytest.approx(-33.21, abs=0.02)
    assert psi.max() == pytest.approx(28.08, abs=0.02)
    d = np.linalg.norm(z[:, :2] - z[:, 2:4], axis=1)
    contactos = d < 2 * A
    assert np.count_nonzero(contactos[1:] & ~contactos[:-1]) == 83


def test_codigo_nucleo():
    """Verifica el fragmento fijo de 1–6 líneas reales de modelo.py sin recorte."""
    lineas = fuente_real()
    fragmento = codigo_nucleo(lineas)
    assert 1 <= len(fragmento) <= 6
    assert all(lineas[n - 1] == texto for n, texto in fragmento)
    assert any("**1.5" in texto for _, texto in fragmento)
    assert max(fuente(22, mono=True).getlength(texto) for _, texto in fragmento) <= 900


def test_esqueleto_maestro():
    """Comprueba movimiento desde t=0, ausencia de código inicial y tarjeta vino 42–45 s."""
    tiempos = np.array([0.0, 1.0 / FPS, 22.0, 39.0, 41.9, 42.0, 43.5])
    estado = simular(tiempos)
    alturas = np.c_[estado[:, 1], estado[:, 3], [pivote(t)[0][1] for t in tiempos]]
    componentes = np.array([dinamica(t, z, True)[0] for t, z in zip(tiempos, estado)])
    energias = np.c_[componentes, componentes.sum(axis=1)]
    base, codigo = fondo(), fuente_real()

    f0 = np.asarray(fotograma(base, 0, tiempos, estado, alturas, energias, codigo))
    f1 = np.asarray(fotograma(base, 1, tiempos, estado, alturas, energias, codigo))
    f22 = np.asarray(fotograma(base, 2, tiempos, estado, alturas, energias, codigo))
    f41 = np.asarray(fotograma(base, 4, tiempos, estado, alturas, energias, codigo))
    f42 = np.asarray(fotograma(base, 5, tiempos, estado, alturas, energias, codigo))
    f43 = np.asarray(fotograma(base, 6, tiempos, estado, alturas, energias, codigo))
    ref_tarjeta = np.asarray(tarjeta())

    assert f0.shape == (ALTO, ANCHO, 3)
    assert np.any(f0 != f1)
    # Logo v2 dorado presente en el interior de la insignia de cabecera desde el fotograma 0
    caja_logo = f0[60:112, 64:116]
    assert np.count_nonzero((caja_logo[:, :, 0] > 100) & (caja_logo[:, :, 1] > 70)) >= 150
    # Sin panel de código al inicio; el núcleo técnico aparece solo en 20–24 s
    assert tuple(f0[1310, 80]) == (26, 22, 28)
    assert tuple(f22[1310, 80]) == (30, 22, 30)
    # Fondo de escena carbón en t=0 y t=41.9 (sin tarjeta vino todavía)
    assert tuple(f0[10, 10]) == (19, 19, 21)
    assert tuple(f41[10, 10]) == (19, 19, 21)
    # Tarjeta vino #80001E a pantalla completa solo en los últimos 3 s
    assert tuple(f42[10, 10]) == (128, 0, 30)
    assert np.array_equal(f42, ref_tarjeta)
    assert np.array_equal(f43, ref_tarjeta)


def test_texto_publicacion_sin_credito():
    """Verifica cifras medidas y ausencia de leyenda de crédito o #cfd en el texto."""
    texto = (BASE / "dwerk-texto-publicacion.md").read_text(encoding="utf-8")
    for requerido in ("83", "−33.21°", "+28.08°", "CC0 1.0"):
        assert requerido in texto
    for prohibido in ("@pistoninmotion", "Inspirado en", "pistoninmotion", "#cfd"):
        assert prohibido not in texto


def test_video():
    """Lee el MP4 de entrega y comprueba duración, tamaño, fps, audio real y códecs."""
    archivo = SALIDA_DEFECTO
    assert archivo.is_file(), f"Falta {archivo}"
    info = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(archivo)
    ]))
    video = next(s for s in info["streams"] if s["codec_type"] == "video")
    audio = next(s for s in info["streams"] if s["codec_type"] == "audio")
    assert (video["width"], video["height"], video["codec_name"]) == (ANCHO, ALTO, "h264")
    assert video["avg_frame_rate"] == "30/1"
    assert int(video["nb_frames"]) == DURACION * FPS
    assert float(video["duration"]) == pytest.approx(DURACION, abs=0.05)
    assert float(info["format"]["duration"]) == pytest.approx(DURACION, abs=0.05)
    assert audio["codec_name"] == "aac"
    # Verifica que la pista de audio no sea silencio
    salida_vol = subprocess.check_output([
        "ffmpeg", "-hide_banner", "-i", str(archivo), "-af", "volumedetect", "-f", "null", "-"
    ], stderr=subprocess.STDOUT, text=True)
    assert "mean_volume:" in salida_vol
    assert "mean_volume: -91.0 dB" not in salida_vol
