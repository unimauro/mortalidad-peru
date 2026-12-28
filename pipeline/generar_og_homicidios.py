#!/usr/bin/env python3
"""Genera la imagen Open Graph (1200x630) de la página homicidios.html.

Las cifras se leen de data/processed/homicidios_pronostico.json (serie histórica del
CEIC-INEI). Comparte tipografías y paleta con generar_og_suicidios.py.

Requiere Pillow. Uso: python pipeline/generar_og_homicidios.py
"""
import json
import os
import sys

from PIL import Image, ImageDraw

import generar_og_suicidios as og

DATOS = os.path.join(og.ROOT, "data", "processed", "homicidios_pronostico.json")
SALIDA = os.path.join(og.ROOT, "assets", "og-homicidios.png")
W, H, M = og.W, og.H, og.MARGEN
GRIS = (201, 193, 180)


def main():
    with open(DATOS, encoding="utf-8") as fh:
        hist = json.load(fh)["historico"]
    anios, tasas = hist["anios"], hist["tasa"]
    if not anios or len(anios) != len(tasas) or None in tasas:
        sys.exit(f"Serie histórica incompleta en {DATOS}")

    img = Image.new("RGB", (W, H), og.PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 12], fill=og.BRAND)
    og.espaciado(d, (M, 50), "OBSERVATORIO DE MORTALIDAD DEL PERÚ", og.font("sans_b", 21), og.BRAND)
    d.text((M - 2, 88), "Homicidios en el Perú", font=og.font("serif_b", 64), fill=og.INK)

    # Cifra del último año
    d.text((M - 6, 205), og.num(tasas[-1]), font=og.font("serif_b", 190), fill=og.BRAND)
    for i, linea in enumerate(("por cada 100 mil habitantes", f"en {anios[-1]}, cifra oficial preliminar")):
        d.text((M, 432 + i * 34), linea, font=og.font("sans", 26), fill=og.INK_SOFT)

    # Serie anual
    x0, x1, base, alto = 580, W - M, 480, 250
    paso = (x1 - x0) / len(anios)
    f_v, f_a = og.font("sans_b", 21), og.font("sans", 20)
    for i, (anio, tasa) in enumerate(zip(anios, tasas)):
        ultimo = i == len(anios) - 1
        x, ancho = x0 + i * paso, paso - 12
        y = base - alto * tasa / max(tasas)
        d.rectangle([x, y, x + ancho, base], fill=og.BRAND if ultimo else GRIS)
        t = og.num(tasa)
        d.text((x + (ancho - og.ancho(d, t, f_v)) / 2, y - 30), t, font=f_v,
               fill=og.BRAND if ultimo else og.INK_SOFT)
        a = str(anio)
        d.text((x + (ancho - og.ancho(d, a, f_a)) / 2, base + 10), a, font=f_a, fill=og.INK_SOFT)

    d.line([M, H - 70, W - M, H - 70], fill=og.LINE, width=2)
    d.text((M, H - 52), "Fuente: CEIC-INEI. La serie cambió en 2019.", font=og.font("sans", 21),
           fill=og.INK_SOFT)
    url, f_url = "unimauro.github.io/mortalidad-peru", og.font("sans_b", 21)
    d.text((W - M - og.ancho(d, url, f_url), H - 52), url, font=f_url, fill=og.BRAND)

    if any(p.startswith("Pillow") for p in og._usadas.values()):
        sys.exit("No se encontró ninguna tipografía TrueType; no se regenera og-homicidios.png.")
    img.quantize(colors=128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE) \
       .save(SALIDA, "PNG", optimize=True)
    print(f"og-homicidios.png OK · {anios[0]}–{anios[-1]} · último {og.num(tasas[-1])}")


if __name__ == "__main__":
    main()
