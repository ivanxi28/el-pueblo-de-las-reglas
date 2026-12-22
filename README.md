# El Pueblo de las Reglas

Serie de animación 3D para TikTok y Reels (formato vertical 1080×1920) generada **entera con código**: personajes, escenarios, cámaras, luces y render salen de scripts de Python sobre la API de Blender (`bpy`). No hay nada modelado a mano.

Cada episodio cuenta una regla prohibida de Valdeoscuro, un pueblo pesquero de estilo "de bloques": *Prohibido patinar cuando el lago canta*, *Prohibido silbar de noche*, *Prohibido tocar el mar cuando brilla*, *Prohibido mover las piedras que caminan*…

![Reparto de personajes](docs/reparto.png)

## Qué hace

- **Personajes procedurales.** Más de 18 vecinos (Teo, Lola, la abuela, el alcalde, el pescador y 14 más en `cast2.py`) construidos con primitivas, con un rig común, poses (`pose()`) y expresiones (`face()`).
- **Escenarios reutilizables.** El pueblo (`town.py`), el lago, la escuela y el resto de sets (`sets.py`), con iluminación de amanecer, día o noche según el episodio.
- **Del guion al plano, automático.** `gen_blocks.py` parte el guion de cada episodio (`guiones.py`) en bloques de voz en off de unos 10 s, decide la escena de cada bloque por palabras clave y diseña 5 planos por bloque (general, medio, primer plano, subjetivo…). El resultado se guarda en `epN/blocks_epN.json`.
- **Render por lotes.** `episode.py` lee esos bloques, monta cada set una sola vez, coloca al reparto y encuadra cada plano. `render_all.py` lanza todos los planos, se puede reanudar si se corta y une los clips con ffmpeg en `parte1.mp4`, `parte2.mp4` y `episodio_completo.mp4`.
- **Modo vista previa** (`PREVIEW=1`) a 540×960 con pocas muestras para revisar planos rápido en un PC lento, y render final en EEVEE a calidad completa.

## Tecnologías

Python 3 · API de Blender (`bpy`, `bmesh`, `mathutils`) · Blender 5.3 con EEVEE · ffmpeg · PowerShell y batch para automatizar el render en Windows

## Estructura

```
blender/
  common.py       utilidades: materiales, primitivas, humanoide, cámara, render
  look.py         acabado visual: texturas, AgX, bloom
  town.py         pueblo de Valdeoscuro
  sets.py         resto de escenarios
  teo.py, lola.py, abuela.py, alcalde.py, fisherman.py, cast2.py   personajes
  guiones.py      guiones de voz en off de cada episodio
  gen_blocks.py   guion -> bloques de ~10 s y diseño de planos (JSON)
  episode.py      renderizador genérico de episodios
  shots_ep1.py    planos del episodio 1
  shots_ep2-5.py  episodios 2 a 5 (usan episode.py)
  render_all.py   cola de render, reanudable, y montaje con ffmpeg
epN/blocks_epN.json   bloques y planos generados para cada episodio
```

## Cómo se usa

Requisitos: Blender 5.3 y ffmpeg en el PATH.

```bat
cd blender
python gen_blocks.py                       :: genera los bloques de cada episodio
set PREVIEW=1
blender -b --factory-startup -P shots_ep1.py   :: fotos de prueba rápidas
set PREVIEW=
render_all.bat --ep ep1 --part 1           :: render final de la parte 1
render_all.bat                             :: todos los episodios
```

Los archivos `.blend`, los fotogramas y los vídeos renderizados no están en el repositorio porque ocupan cientos de MB; se generan con los scripts.

## Vigilante de virales

La carpeta [`vigilante-virales/`](vigilante-virales/) contiene el agente de IA que analiza cada día los vídeos virales para elegir mejores ganchos y formatos.

## Autor

Iván Jiménez Ruiz · [LinkedIn](https://www.linkedin.com/in/iv%C3%A1n-jim%C3%A9nez-ruiz-a1771226a)
