"""Comprueba la dinámica y el archivo exportado."""
import json
import subprocess

import numpy as np
import pytest

from modelo import A, KC, R, contacto, dinamica, pivote, simular
from render import APERTURA, BASE, DURACION, FPS, fuente, fuente_real, ventana_codigo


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
    neta = np.array([p-d for _, p, d in diag])
    derivada = (e[2:]-e[:-2])/(t[2:]-t[:-2])
    assert np.max(abs(derivada-neta[1:-1])) < 0.05
    assert np.max(abs(e-e[0]-z[:,-1])) < 1e-5


def test_contacto():
    """Comprueba el umbral, la acción y reacción y el exponente de Hertz."""
    fuera, energia = contacto(np.array([[0.,0.],[2*A,0.]]))
    lejos, _ = contacto(np.array([[0.,0.],[3*A,0.]]))
    assert np.all(fuera == 0) and np.all(lejos == 0) and energia == 0
    fuerza, energia = contacto(np.array([[0.,0.],[1.5*A,0.]]))
    np.testing.assert_allclose(fuerza[:,0], np.array([-1,1])*KC*(0.5*A)**1.5)
    assert energia == pytest.approx(0.4*KC*(0.5*A)**2.5)


def test_oscilacion_y_contactos(recorrido):
    """Comprueba límites, excursiones y repetición del contacto en 45 segundos."""
    _, z = recorrido
    psi = np.rad2deg(z[:,8])
    assert -35 <= psi.min() <= -30
    assert 25 <= psi.max() <= 30
    d = np.linalg.norm(z[:,:2]-z[:,2:4],axis=1)
    contactos = d < 2*A
    assert np.count_nonzero(contactos[1:] & ~contactos[:-1]) >= 10


def test_codigo_completo():
    """Comprueba el desplazamiento por línea y la coincidencia literal con el fuente."""
    lineas = fuente_real()
    cuadros = APERTURA*FPS
    ventanas = [ventana_codigo(lineas, i) for i in range(cuadros)]
    assert ventanas[0][0] == (1,lineas[0])
    assert ventanas[-1][-1] == (len(lineas),lineas[-1])
    assert all(b[0][0]-a[0][0] in (0,1) for a,b in zip(ventanas,ventanas[1:]))
    assert dict(par for ventana in ventanas for par in ventana) == dict(enumerate(lineas,1))
    assert not ventana_codigo(lineas,cuadros)
    assert max(fuente(16,mono=True).getlength(linea) for linea in lineas) <= 880


def test_video():
    """Lee el MP4 y comprueba duración, tamaño, velocidad y códecs."""
    archivo = BASE/"dwerk-v010-9x16.mp4"
    info = json.loads(subprocess.check_output([
        "ffprobe","-v","error","-show_streams","-show_format","-of","json",str(archivo)
    ]))
    video = next(s for s in info["streams"] if s["codec_type"] == "video")
    audio = next(s for s in info["streams"] if s["codec_type"] == "audio")
    assert (video["width"],video["height"],video["codec_name"]) == (1080,1920,"h264")
    assert video["avg_frame_rate"] == "30/1"
    assert int(video["nb_frames"]) == DURACION*FPS
    assert float(info["format"]["duration"]) == DURACION
    assert audio["codec_name"] == "aac"
