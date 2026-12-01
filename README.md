# ByF Construcciones

Sitio web estático de ByF Construcciones, empresa de remodelaciones, construcción residencial y comercial en Chile.

Sitio: https://byfconstrucciones.cl

## Estructura

```
byf-construcciones/
├── index.html                  # Página principal
├── assets/
│   ├── css/styles.css          # Estilos
│   ├── js/script.js            # Interacciones
│   └── images/
│       └── obras/              # Fotos de obras, una carpeta por categoría
│           ├── cocinas/
│           ├── revestimientos/
│           ├── techumbres/
│           ├── cercos-portones/
│           ├── pisos/
│           ├── interiores/
│           ├── electricidad/
│           ├── fachadas/
│           └── comercial/
├── scripts/marca_agua.py       # Sello de agua para las fotos
├── docs/PLAN-MEJORAS.md        # Plan de mejoras por fases
└── .github/workflows/deploy.yml # Despliegue automático
```

## Cómo agregar una foto de obra

1. Guarda la foto original (JPEG, sin sello) en la carpeta de su categoría dentro de `assets/images/obras/`.
2. Ejecuta `python3 scripts/marca_agua.py` (requiere `pip install Pillow`). El script:
   - corrige la orientación y la deja en máx. 1600 px;
   - agrega el sello de ByF (logo, teléfono y sitio) y los metadatos de autoría;
   - genera las versiones `.webp` y `-800.webp`.
   Las fotos que ya tienen sello se saltan, así que se puede correr varias veces.
3. En `index.html`, copia una tarjeta `.project-card` existente y ajusta:
   - `src`: ruta de la nueva foto.
   - `alt`: descripción breve de la obra.
   - Título de la obra.
   - `data-category`: `remodeling`, `construction`, `interior` o `commercial`.
4. Haz commit y push a `main`.

## Despliegue

Cada push a `main` despliega el sitio en GitHub Pages mediante GitHub Actions (`.github/workflows/deploy.yml`).

En `index.html`, el CSS y el JS se cargan con `?v=dev`; al desplegar, el workflow lo reemplaza por el commit para que los navegadores no usen una copia vieja guardada en caché.

Para configurarlo por primera vez: en el repositorio, ve a Settings > Pages y elige "GitHub Actions" como fuente.
