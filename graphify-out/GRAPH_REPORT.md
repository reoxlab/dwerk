# Graph Report - dwerk  (2026-12-06)

## Corpus Check
- 9 files · ~4,447 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 1 file(s) not represented in the graph (top: (none) 1)

## Summary
- 91 nodes · 158 edges · 10 communities (7 shown, 3 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- numpy
- test_dwerk.py
- SPEC — dwerk v1.0.0
- dwerk-obsidian.md
- fuente
- renderizar
- mecanismo
- disco
- run-codex-gated.sh

## God Nodes (most connected - your core abstractions)
1. `renderizar()` - 13 edges
2. `pivote()` - 10 edges
3. `dinamica()` - 10 edges
4. `fuente()` - 10 edges
5. `SPEC — dwerk v1.0.0` - 10 edges
6. `simular()` - 9 edges
7. `mecanismo()` - 9 edges
8. `fotograma()` - 8 edges
9. `contacto()` - 6 edges
10. `ventana_codigo()` - 6 edges

## Surprising Connections (you probably didn't know these)
- `test_contacto()` --calls--> `contacto()`  [EXTRACTED]
  tests/test_dwerk.py → modelo.py
- `test_codigo_completo()` --calls--> `fuente()`  [EXTRACTED]
  tests/test_dwerk.py → render.py
- `test_circulo()` --calls--> `pivote()`  [EXTRACTED]
  tests/test_dwerk.py → modelo.py
- `test_balance()` --calls--> `dinamica()`  [EXTRACTED]
  tests/test_dwerk.py → modelo.py
- `recorrido()` --calls--> `simular()`  [EXTRACTED]
  tests/test_dwerk.py → modelo.py

## Import Cycles
- None detected.

## Communities (10 total, 3 thin omitted)

### Community 0 - "numpy"
Cohesion: 0.15
Nodes (8): contacto(), dinamica(), pivote(), simular(), recorrido(), test_balance(), test_circulo(), test_oscilacion_y_contactos()

### Community 1 - "test_dwerk.py"
Cohesion: 0.18
Nodes (5): fuente_real(), ventana_codigo(), test_codigo_completo(), test_contacto(), test_video()

### Community 2 - "SPEC — dwerk v1.0.0"
Cohesion: 0.18
Nodes (10): Ecuaciones del modelo (transcritas del reel), Entregables, Lo que NO da el reel (elegirlo con honestidad), Mecanismo, Origen (verificado por navegador 2026-12-06 14:55 CST), Restricciones, SPEC — dwerk v1.0.0, Tu trabajo — CONSTRUIR, no verificar (+2 more)

### Community 3 - "dwerk-obsidian.md"
Cohesion: 0.22
Nodes (6): dwerk v1.0.0, Balance de energía, Modelo físico, El mecanismo que baila: física del twerk, dwerk v1.0.0, Render y pruebas

### Community 4 - "fuente"
Cohesion: 0.32
Nodes (4): fotograma(), fuente(), graficas(), panel_codigo()

### Community 6 - "renderizar"
Cohesion: 0.29
Nodes (3): musica(), renderizar(), tarjeta()

### Community 7 - "mecanismo"
Cohesion: 0.33
Nodes (3): mecanismo(), punto(), rodilla()

## Knowledge Gaps
- **3 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fuente()` connect `fuente` to `test_dwerk.py`, `render.py`, `renderizar`, `mecanismo`, `disco`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **Should `numpy` be split into smaller, more focused modules?**
  _Cohesion score 0.14761904761904762 - nodes in this community are weakly interconnected._
- **Why does `renderizar()` connect `renderizar` to `numpy`, `test_dwerk.py`, `fuente`, `render.py`, `disco`?**
  _High betweenness centrality (0.035) - this node is a cross-community bridge._
- **Why does `recorrido()` connect `numpy` to `test_dwerk.py`?**
  _High betweenness centrality (0.033) - this node is a cross-community bridge._