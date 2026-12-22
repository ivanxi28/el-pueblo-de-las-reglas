# Vigilante de virales

Agente de IA que cada día mira qué se está haciendo viral en TikTok y YouTube, anota el nicho, el gancho y el formato, y aprende de sus propios errores: hace predicciones con fecha, comprueba si acertó y convierte cada fallo en una lección para la siguiente ronda.

## Archivos

- `metodo.md`: instrucciones que sigue el agente en cada ronda (Juez, Rastreador, Analista, Estratega y Ronda).
- `recolector.py`: recoge cifras públicas de TikTok, YouTube, Google Trends y kworb. Solo lee, no inicia sesión.
- `panel.html`: página que muestra tendencias, predicciones y lecciones.

## Cómo se usa el recolector

Requisitos: Python 3 y `curl`. Sin dependencias que instalar.

```bash
python3 recolector.py salida.json
python3 recolector.py salida.json https://www.tiktok.com/@usuario/video/123   # mide también esos vídeos
```

Los perfiles y nichos vigilados se cambian en las listas `PERFILES` y `NICHOS`, al principio del script.

## Qué no incluye

- El razonamiento lo hace un modelo de IA (Claude) que sigue `metodo.md` en una tarea programada diaria. El script por sí solo únicamente recoge datos.
- `panel.html` lee la base de datos de los artefactos de Claude. Abierto fuera de Claude no muestra datos.
- Los datos recogidos no están en el repositorio.
