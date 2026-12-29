#!/usr/bin/env python3
"""Genera la imagen Open Graph (1200x630) de exceso-mortalidad.html desde exceso.json.

Requiere Pillow. Uso: python pipeline/generar_og_exceso.py
"""
import json
import os
import sys
from datetime import date

from PIL import Image, ImageDraw

import generar_og_suicidios as og

DATOS = os.path.join(og.ROOT, "data", "processed", "exceso.json")
SALIDA = os.path.join(og.ROOT, "assets", "og-exceso.png")
W, H, M = og.W, og.H, og.MARGEN
GRIS = (201, 193, 180)
MES = "ene feb mar abr may jun jul ago sep oct nov dic".split()


def fecha(s):
    d = date.fromisoformat(s)
    return f"{d.day} {MES[d.month - 1]}"


def main():
    with open(DATOS, encoding="utf-8") as fh:
        D = json.load(fh)
    costa, sem = D["zonas"][0], D["semanas"][-17:]
    img = Image.new("RGB", (W, H), og.PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 12], fill=og.BRAND)
    og.espaciado(d, (M, 50), "OBSERVATORIO DE MORTALIDAD DEL PERÚ", og.font("sans_b", 21), og.BRAND)
    d.text((M - 2, 88), "Más muertes en la costa del Perú", font=og.font("serif_b", 60), fill=og.INK)
    d.text((M - 4, 225), f"{costa['pct']:+.0f} %", font=og.font("serif_b", 140), fill=og.BRAND)
    lineas = ("frente a las mismas fechas", f"de {D['meta']['anio_referencia']}, del {fecha(D['meta']['inicio'])}",
              f"al {fecha(D['meta']['corte'])}")
    for i, t in enumerate(lineas):
        d.text((M, 400 + i * 34), t, font=og.font("sans", 26), fill=og.INK_SOFT)

    x0, x1, base, alto = 580, W - M, 480, 235
    paso, tope = (x1 - x0) / len(sem), max(s["costa"] for s in sem)
    d.text((x0, 190), "Muertes por semana en ocho regiones", font=og.font("sans", 22), fill=og.INK_SOFT)
    for i, s in enumerate(sem):
        x, y = x0 + i * paso, base - alto * s["costa"] / tope
        d.rectangle([x, y, x + paso - 6, base], fill=og.BRAND if s["fin"] > D["meta"]["inicio"] else GRIS)
    f = og.font("sans", 20)
    d.text((x0, base + 10), fecha(sem[0]["fin"]), font=f, fill=og.INK_SOFT)
    t = fecha(sem[-1]["fin"])
    d.text((x1 - og.ancho(d, t, f), base + 10), t, font=f, fill=og.INK_SOFT)

    d.line([M, H - 70, W - M, H - 70], fill=og.LINE, width=2)
    d.text((M, H - 52), "Fuente: SINADEF (MINSA). Datos preliminares.", font=og.font("sans", 21), fill=og.INK_SOFT)
    url, fu = "unimauro.github.io/mortalidad-peru", og.font("sans_b", 21)
    d.text((W - M - og.ancho(d, url, fu), H - 52), url, font=fu, fill=og.BRAND)
    if any(p.startswith("Pillow") for p in og._usadas.values()):
        sys.exit("No se encontró ninguna tipografía TrueType; no se regenera og-exceso.png.")
    img.quantize(colors=128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(SALIDA, "PNG", optimize=True)
    print("og-exceso.png OK")


if __name__ == "__main__":
    main()
