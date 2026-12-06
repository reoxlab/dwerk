"""Dinámica del mecanismo en el plano, con y positiva hacia arriba."""

import numpy as np
from scipy.integrate import solve_ivp

R, W, G = 0.085, 6.0, 9.81
M, A, L0 = 1.0, 0.24, 0.77
K, KT, C, KC = 72.0, 4.0, 0.85, 420.0
MS, MT, L, CP = 0.4, 0.20, 0.95, 1.36
I = (MS / 3 + MT) * L**2
H = (MS / 2 + MT) * L
PHI0 = np.array([-0.38, 0.38])


def pivote(t):
    """Devuelve posición, velocidad y aceleración de M para t en segundos."""
    fase = W * t
    r = R * np.array([np.cos(fase), -np.sin(fase)])
    v = -R * W * np.array([np.sin(fase), np.cos(fase)])
    return r, v, -W**2 * r


def contacto(r):
    """Devuelve fuerzas opuestas en N y energía en J para dos centros r en m."""
    d = r[1] - r[0]
    distancia = np.linalg.norm(d)
    compresion = max(0.0, 2 * A - distancia)
    n = d / distancia if distancia else np.array([1.0, 0.0])
    f = KC * compresion**1.5 * n
    return np.array([-f, f]), (2 / 5) * KC * compresion**2.5


def dinamica(t, z, diagnostico=False):
    """Evalúa la EDO SI en t y estado z. Con diagnostico devuelve energías y potencias."""
    p, dp, ddp = pivote(t)
    r, v = z[:4].reshape(2, 2), z[4:8].reshape(2, 2)
    psi, dpsi = z[8:10]
    q, dq = r - p, v - dp
    longitud = np.linalg.norm(q, axis=1)
    u = q / longitud[:, None]
    e = np.stack([-u[:, 1], u[:, 0]], axis=1)
    angulo = np.arctan2(q[:, 0], -q[:, 1]) - PHI0
    angulo = (angulo + np.pi) % (2 * np.pi) - np.pi
    dl = longitud - L0
    f = -K * dl[:, None] * u - KT * (angulo / longitud)[:, None] * e - C * dq
    fc, uc = contacto(r)
    gravedad = np.array([0.0, -G])
    a = (f + fc) / M + gravedad
    s, co = np.sin(psi), np.cos(psi)
    tangente = np.array([co, s])
    radial = np.array([s, -co])
    ddpsi = -H / I * np.dot(ddp - gravedad, tangente) - CP * dpsi
    masa = MS + MT
    reaccion = masa * (ddp - gravedad) + H * (ddpsi * tangente - dpsi**2 * radial)
    potencia = np.dot(reaccion + f.sum(axis=0), dp)
    disipacion = C * np.sum(dq**2) + CP * I * dpsi**2
    if diagnostico:
        cin = (M * np.sum(v**2) + masa * np.dot(dp, dp) + I * dpsi**2) / 2
        cin += H * dpsi * np.dot(dp, tangente)
        ug = G * (M * r[:, 1].sum() + masa * p[1] - H * co + 4)
        return np.array([cin, K * np.sum(dl**2) / 2,
                         KT * np.sum(angulo**2) / 2, uc, ug]), potencia, disipacion
    return np.r_[v.ravel(), a.ravel(), dpsi, ddpsi, potencia - disipacion]


def simular(tiempos):
    """Integra desde t=0 y devuelve un estado por tiempo solicitado, en SI."""
    p, dp, _ = pivote(0.0)
    r = p + 0.90 * np.stack([np.sin(PHI0), -np.cos(PHI0)], axis=1)
    z = np.r_[r.ravel(), np.tile(dp, 2), 0.49, -0.25, 0.0]
    return solve_ivp(dinamica, (0, tiempos[-1]), z, t_eval=tiempos,
                     method="DOP853", rtol=1e-10, atol=1e-12, max_step=0.01).y.T
