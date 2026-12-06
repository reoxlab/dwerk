# Modelo físico

Se impone el movimiento circular horario de M con el eje vertical positivo hacia arriba. Dos manivelas sincronizadas sostienen la barra horizontal. Se integran las coordenadas cartesianas de las esferas y el ángulo del péndulo compuesto.

| Magnitud | Valor | Motivo |
| --- | --- | --- |
| Centro de la trayectoria r₀ | (0, 0) m | Se toma como origen. |
| Radio r, frecuencia angular ω | 0.085 m, 6 rad/s | Se obtiene aproximadamente un giro por segundo. |
| Gravedad g | 9.81 m/s² | Se usa la gravedad terrestre. |
| Masa m, radio a | 1.00 kg, 0.24 m por esfera | Se distingue la aproximación y separación. |
| Longitud natural ℓ₀ | 0.77 m | Se deja espacio entre las masas en reposo angular. |
| Rigideces k, κ | 72 N/m, 4 N·m/rad | Se obtienen oscilaciones axiales y angulares visibles. |
| Amortiguamiento c | 0.85 N·s/m | Se atenúan los transitorios mientras continúa el giro impuesto. |
| Rigidez hertziana k_c | 420 N/m³⁄² | Se representa un contacto blando con compresión visible. |
| Masa distribuida mₛ, terminal mₜ, longitud L | 0.40 kg, 0.20 kg, 0.95 m | Se representa una barra uniforme con una masa en el extremo. |
| Amortiguamiento angular cψ | 1.36 s⁻¹ | Se ajusta la excursión de ψ a la referencia. |
| Ángulos preferidos φ₁⁰, φ₂⁰ | −0.38, +0.38 rad | Se fijan direcciones simétricas alrededor de la vertical. |
| Tramos ℓ₁, ℓ₂ | 0.92 m, 1.02 m | Se fija la rodilla con dos círculos y el pie sobre el suelo. |

Se inicia cada esfera a 0.90 m de M en su dirección preferida y con la velocidad inicial de la barra. Se usa ψ(0) = 0.49 rad y ψ̇(0) = −0.25 rad/s para obtener una excursión positiva seguida por la caída. Se eligieron estos valores para reproducir las amplitudes descritas en la especificación.

Se aplica cada término elástico con respecto a M, según la ecuación transcrita. El contacto usa fuerzas opuestas sobre la línea entre centros. Las piernas se dibujan mediante cinemática inversa con longitudes fijas, desplazamiento horizontal dependiente de ψ y apoyos a la altura del suelo. El péndulo compuesto aporta la energía y la disipación angular. La ecuación integrada prescinde de las reacciones en los pies.

## Balance de energía

Se calcula la energía cinética del péndulo en el marco inercial con términos de traslación, rotación y acoplamiento entre la velocidad de M y la velocidad angular. Se añade un desplazamiento de referencia constante de 4 kg·m multiplicado por g a la energía gravitatoria.

Se calcula la potencia en M como el producto escalar de la velocidad de la barra por la fuerza que debe ejercer el accionamiento sobre el conjunto. La disipación combina la velocidad de las esferas relativa a M y la velocidad angular. Se integra la potencia neta junto con el estado para contrastar el trabajo acumulado con la variación de energía.

Se integra con DOP853, tolerancia relativa de 10⁻¹⁰, absoluta de 10⁻¹² y paso máximo de 0.01 s. En la malla de 0.01 s entre 0 y 45 s, se mide un error máximo de 0.03005 W entre la derivada centrada de E y la potencia neta, con tolerancia de 0.05 W. El error máximo del balance integral es 2.69 × 10⁻⁷ J, con tolerancia de 10⁻⁵ J. Se obtienen ángulos de −33.21° a +28.08°, 83 entradas en contacto y distancias entre centros de 0.3664 a 0.6677 m.
