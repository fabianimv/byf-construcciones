#!/usr/bin/env python3
"""Estampa el sello de ByF Construcciones en las fotos de obras.

Qué hace con cada foto maestra (.jpg / .jpeg) de assets/images/obras/ y
assets/images/projects/ que todavía no tiene sello:

1. Corrige la orientación (fotos de celular) y la deja en máx. 1600 px.
2. Agrega un sello visible abajo a la derecha (logo, nombre, teléfono y sitio)
   y el dominio en semitransparencia en el medio, para que recortar la esquina
   no baste para quitarlo.
3. Guarda metadatos de autoría (Artist, Copyright) dentro del archivo.
4. Regenera las variantes .webp (mismo tamaño) y -800.webp (lado mayor 800 px).

Las fotos ya selladas se saltan, así que se puede correr cuantas veces se
quiera sin duplicar el sello.

Uso:
    pip install Pillow
    python3 scripts/marca_agua.py              # sella las fotos nuevas
    python3 scripts/marca_agua.py ruta/foto.jpg  # sella solo esa foto
"""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

RAIZ = Path(__file__).resolve().parent.parent
CARPETAS = [RAIZ / "assets/images/obras", RAIZ / "assets/images/projects"]
LOGO = RAIZ / "assets/images/icon-256.png"

NOMBRE = "ByF Construcciones"
CONTACTO = "+56 9 7987 3473 · byfconstrucciones.cl"
DOMINIO = "byfconstrucciones.cl"

MARCA = "byf-sello-v1"  # se guarda en ImageDescription para no sellar dos veces
# EXIF solo admite ASCII: sin tildes ni símbolos especiales
AUTOR = "Fabian Munoz Andaur - ByF Construcciones"
COPYRIGHT = "(c) ByF Construcciones. Prohibido su uso sin autorizacion. byfconstrucciones.cl +56979873473"

ALTURA_CENTRO = 0.36  # posición vertical del dominio semitransparente (0 = arriba)
LADO_MAX = 1600
LADO_800 = 800
CALIDAD_JPG = 78
CALIDAD_WEBP = 78

# Etiquetas EXIF
TAG_DESCRIPCION = 0x010E
TAG_ARTISTA = 0x013B
TAG_COPYRIGHT = 0x8298

FUENTES_BOLD = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
]
FUENTES_NORMAL = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/Library/Fonts/Arial.ttf",
    "C:/Windows/Fonts/arial.ttf",
]


def fuente(candidatas: list[str], tam: int) -> ImageFont.FreeTypeFont:
    for ruta in candidatas:
        if Path(ruta).exists():
            return ImageFont.truetype(ruta, tam)
    return ImageFont.load_default(size=tam)


def logo_blanco(alto: int) -> Image.Image:
    """Logo de ByF en blanco, conservando su transparencia."""
    logo = Image.open(LOGO).convert("RGBA")
    alfa = logo.getchannel("A")
    blanco = Image.new("RGBA", logo.size, (255, 255, 255, 255))
    blanco.putalpha(alfa)
    ancho = round(logo.width * alto / logo.height)
    return blanco.resize((ancho, alto), Image.LANCZOS)


def ya_sellada(img: Image.Image) -> bool:
    return MARCA in str(img.getexif().get(TAG_DESCRIPCION, ""))


def exif_sello() -> Image.Exif:
    exif = Image.Exif()
    exif[TAG_DESCRIPCION] = f"{MARCA} {NOMBRE} +56979873473 {DOMINIO}"
    exif[TAG_ARTISTA] = AUTOR
    exif[TAG_COPYRIGHT] = COPYRIGHT
    return exif


def sellar(img: Image.Image) -> Image.Image:
    """Devuelve una copia de la imagen con el sello visible."""
    w, h = img.size
    base = (w * h) ** 0.5  # escala según el área para fotos verticales y horizontales
    capa = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dibujo = ImageDraw.Draw(capa)

    # 1. Dominio semitransparente en el medio (difícil de recortar sin arruinar la foto).
    #    Va un poco más arriba del centro para no quedar detrás del título de las
    #    tarjetas de la galería, que va centrado sobre la miniatura.
    tam_centro = max(12, round(base * 0.055))
    f_centro = fuente(FUENTES_BOLD, tam_centro)
    caja = dibujo.textbbox((0, 0), DOMINIO, font=f_centro)
    tw, th = caja[2] - caja[0], caja[3] - caja[1]
    if tw > w * 0.8:  # que no se salga en fotos angostas
        tam_centro = round(tam_centro * w * 0.8 / tw)
        f_centro = fuente(FUENTES_BOLD, tam_centro)
        caja = dibujo.textbbox((0, 0), DOMINIO, font=f_centro)
        tw, th = caja[2] - caja[0], caja[3] - caja[1]
    x = (w - tw) / 2 - caja[0]
    y = h * ALTURA_CENTRO - th / 2 - caja[1]
    dibujo.text(
        (x, y), DOMINIO, font=f_centro, fill=(255, 255, 255, 70),
        stroke_width=max(1, round(tam_centro * 0.03)), stroke_fill=(0, 0, 0, 40),
    )

    # 2. Sello abajo a la derecha: logo + nombre + contacto sobre fondo oscuro
    tam_nombre = max(10, round(base * 0.026))
    tam_contacto = max(9, round(base * 0.019))
    f_nombre = fuente(FUENTES_BOLD, tam_nombre)
    f_contacto = fuente(FUENTES_NORMAL, tam_contacto)
    b1 = dibujo.textbbox((0, 0), NOMBRE, font=f_nombre)
    b2 = dibujo.textbbox((0, 0), CONTACTO, font=f_contacto)
    espacio = round(tam_contacto * 0.45)
    alto_texto = (b1[3] - b1[1]) + espacio + (b2[3] - b2[1])
    ancho_texto = max(b1[2] - b1[0], b2[2] - b2[0])

    logo = logo_blanco(round(alto_texto * 1.15))
    pad = round(tam_contacto * 0.8)
    sep = round(tam_contacto * 0.7)
    ancho_caja = pad + logo.width + sep + ancho_texto + pad
    alto_caja = pad + max(logo.height, alto_texto) + pad
    margen = round(base * 0.018)
    x0 = w - margen - ancho_caja
    y0 = h - margen - alto_caja
    dibujo.rounded_rectangle(
        (x0, y0, x0 + ancho_caja, y0 + alto_caja),
        radius=round(pad * 0.8), fill=(20, 30, 40, 175),
    )
    capa.alpha_composite(logo, (x0 + pad, y0 + (alto_caja - logo.height) // 2))
    tx = x0 + pad + logo.width + sep
    ty = y0 + (alto_caja - alto_texto) // 2
    dibujo.text((tx - b1[0], ty - b1[1]), NOMBRE, font=f_nombre, fill=(255, 255, 255, 255))
    ty += (b1[3] - b1[1]) + espacio
    dibujo.text((tx - b2[0], ty - b2[1]), CONTACTO, font=f_contacto, fill=(235, 235, 235, 255))

    return Image.alpha_composite(img.convert("RGBA"), capa).convert("RGB")


def escalar(img: Image.Image, lado: int) -> Image.Image:
    if max(img.size) <= lado:
        return img.copy()
    r = lado / max(img.size)
    return img.resize((round(img.width * r), round(img.height * r)), Image.LANCZOS)


def procesar(maestra: Path) -> bool:
    with Image.open(maestra) as abierta:
        if ya_sellada(abierta):
            return False
        img = ImageOps.exif_transpose(abierta).convert("RGB")

    img = escalar(img, LADO_MAX)
    exif = exif_sello()
    base = maestra.with_suffix("")

    sellar(img).save(maestra, "JPEG", quality=CALIDAD_JPG, optimize=True, progressive=True, exif=exif)
    sellar(img).save(f"{base}.webp", "WEBP", quality=CALIDAD_WEBP, method=6, exif=exif)
    # La versión chica se sella a su propio tamaño para que el texto quede nítido
    sellar(escalar(img, LADO_800)).save(f"{base}-800.webp", "WEBP", quality=CALIDAD_WEBP, method=6, exif=exif)
    return True


def maestras() -> list[Path]:
    fotos = []
    for carpeta in CARPETAS:
        fotos += [p for p in carpeta.rglob("*") if p.suffix.lower() in (".jpg", ".jpeg")]
    return sorted(fotos)


def main() -> None:
    fotos = [Path(a).resolve() for a in sys.argv[1:]] or maestras()
    selladas = 0
    for foto in fotos:
        if procesar(foto):
            selladas += 1
            print(f"sellada  {foto.relative_to(RAIZ)}")
        else:
            print(f"saltada  {foto.relative_to(RAIZ)} (ya tenía sello)")
    print(f"\n{selladas} foto(s) selladas de {len(fotos)}.")


if __name__ == "__main__":
    main()
