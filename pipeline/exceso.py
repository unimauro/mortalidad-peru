#!/usr/bin/env python3
"""Compara las defunciones recientes con las mismas fechas del año anterior.

Entrada:  data/raw/SINADEF_DATOS_ABIERTOS.csv (pipeline/descargar.py)
Salida:   data/processed/exceso.json (solo conteos agregados)

«Diferencia» = defunciones desde INICIO hasta el corte, menos las de las mismas fechas
del año anterior. No es un modelo estadístico de exceso de mortalidad ni prueba causas.

Uso: python pipeline/exceso.py
"""
import csv
import json
import os
import re
import sys
from collections import Counter
from datetime import date, datetime, timedelta, timezone

from procesar import (C_CIE, C_DEP, C_EDAD, C_TEDAD, OUT, RAW, causa_basica,
                      edad_en_anios, normaliza_departamento)

INICIO = date(2026, 11, 16)      # lunes en que la costa se separa de su nivel de septiembre y octubre
SERIE = date(2026, 8, 31)        # primer lunes de la serie semanal
CIVIL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config", "registro_civil.json")
SALIDA = os.path.join(OUT, "exceso.json")
COSTA = {"TUMBES", "PIURA", "LAMBAYEQUE", "LA LIBERTAD", "ANCASH", "LIMA", "CALLAO", "ICA"}
C_TXT = ["DEBIDO_CAUSA_" + c for c in "ABCDEF"]
DENGUE = re.compile(r"A9[01]|A97")
EDADES = [(1, "Menos de 1 año"), (15, "1 a 14"), (30, "15 a 29"), (45, "30 a 44"),
          (60, "45 a 59"), (70, "60 a 69"), (80, "70 a 79"), (200, "80 a más")]


def sin_tildes(s):
    return (s or "").upper().translate(str.maketrans("ÁÉÍÓÚ", "AEIOU"))


def grupo(edad):
    return "Sin dato" if edad is None else next(n for tope, n in EDADES if edad < tope)


def hace_un_anio(d):
    return d.replace(year=d.year - 1, day=28) if (d.month, d.day) == (2, 29) else d.replace(year=d.year - 1)


def comparar(ahora, antes, orden=None):
    claves = orden or sorted(set(ahora) | set(antes), key=lambda k: (antes[k] - ahora[k], k))
    return [{"nombre": k, "antes": antes[k], "ahora": ahora[k], "dif": ahora[k] - antes[k],
             "pct": round(100 * (ahora[k] / antes[k] - 1), 2) if antes[k] else None} for k in claves]


def main():
    hoy = (datetime.now(timezone.utc) - timedelta(hours=5)).date()
    anual, filas = Counter(), []
    with open(RAW, encoding="utf-8", errors="replace", newline="") as fh:
        for r in csv.DictReader(fh):
            try:
                f = date.fromisoformat((r.get("FECHA") or "")[:10])
            except ValueError:
                continue
            if f > hoy:
                continue
            anual[f.year] += 1
            if f < hace_un_anio(SERIE) - timedelta(days=7):
                continue
            dengue = (any("DENGUE" in (r.get(c) or "").upper() for c in C_TXT)
                      or any(DENGUE.match((r.get(c) or "").strip().upper()) for c in C_CIE))
            filas.append((f, sin_tildes(normaliza_departamento(r.get(C_DEP))),
                          grupo(edad_en_anios(r.get(C_EDAD), r.get(C_TEDAD))),
                          causa_basica(r)["etiqueta"], (r.get("TIPO_LUGAR") or "").strip().upper(), dengue))
    if not filas:
        sys.exit("Sin filas recientes; no se sobrescribe exceso.json")
    corte = max(x[0] for x in filas)
    dias = (corte - INICIO).days + 1

    ventana = lambda a, b: [x for x in filas if a <= x[0] <= b]
    ahora, antes = ventana(INICIO, corte), ventana(hace_un_anio(INICIO), hace_un_anio(corte))
    zona = lambda x: "Costa" if x[1] in COSTA else "Resto del país"
    cuenta = lambda xs, k: Counter(k(x) for x in xs)
    par = lambda k, orden=None: comparar(cuenta(ahora, k), cuenta(antes, k), orden)

    # Semanas completas (lunes a domingo); la referencia es la misma semana, 52 semanas antes
    porsem = Counter((x[0] - timedelta(days=x[0].weekday()), zona(x)) for x in filas)
    semanas, s = [], SERIE
    while s + timedelta(days=6) <= corte:
        p = s - timedelta(days=364)
        semanas.append({"fin": (s + timedelta(days=6)).isoformat(),
                        "costa": porsem[s, "Costa"], "resto": porsem[s, "Resto del país"],
                        "costa_antes": porsem[p, "Costa"], "resto_antes": porsem[p, "Resto del país"]})
        s += timedelta(days=7)

    u7 = ventana(corte - timedelta(days=6), corte)
    a7 = ventana(hace_un_anio(corte - timedelta(days=6)), hace_un_anio(corte))
    d28, desde28 = ventana(corte - timedelta(days=27), corte), corte - timedelta(days=27)
    a28 = ventana(hace_un_anio(desde28), hace_un_anio(corte))
    dep = [f for f in comparar(cuenta(d28, lambda x: x[1]), cuenta(a28, lambda x: x[1]))
           if f["nombre"] not in ("SIN REGISTRO", "EXTRANJERO", "EXTRANJERO/NO DETERMINADO", "NO ESPECIFICADO")]
    for f in dep:
        f["costa"] = f["nombre"] in COSTA
    total = par(lambda x: "Todo el país")[0]
    dg = [sum(x[5] for x in xs) for xs in (ahora, antes)]

    with open(CIVIL, encoding="utf-8") as fh:
        civil = json.load(fh)
    salida = {
        "meta": {"generado": hoy.isoformat(), "corte": corte.isoformat(), "inicio": INICIO.isoformat(),
                 "dias": dias, "anio_referencia": INICIO.year - 1, "desde_28": desde28.isoformat(),
                 "costa": sorted(COSTA), "fuente": "SINADEF (MINSA), datos abiertos"},
        "total": total,
        "zonas": par(zona, ["Costa", "Resto del país"]),
        "diario": {"ultimos7": round(len(u7) / 7), "antes": round(len(a7) / 7)},
        "dengue": {"ahora": dg[0], "antes": dg[1],
                   "pct_de_la_diferencia": round(100 * (dg[0] - dg[1]) / total["dif"], 1) if total["dif"] > 0 else None},
        "edades": par(lambda x: x[2], [n for _, n in EDADES]),
        "lugares": par(lambda x: x[4]),
        "causas": par(lambda x: x[3]),
        "departamentos": dep,
        "semanas": semanas,
        "registro": {"sinadef": {str(a): anual[a] for a in sorted(anual) if 2018 <= a <= max(map(int, civil["serie"]))},
                     "civil": civil["serie"], "nota": civil["nota"], "fuentes": civil["fuentes"]},
    }

    # No publicar un corte dañado: ni más viejo, ni con días casi vacíos, ni con menos muertes que antes
    if (hoy - corte).days > 5:
        sys.exit(f"El último dato es del {corte}: fuente atrasada; no se sobrescribe")
    pordia = Counter(x[0] for x in filas)
    flojos = [str(corte - timedelta(days=i)) for i in range(2, 9) if pordia[corte - timedelta(days=i)] < 300]
    if flojos:
        sys.exit(f"Días con muy pocos registros: {flojos}; no se sobrescribe")
    if os.path.exists(SALIDA):
        with open(SALIDA, encoding="utf-8") as fh:
            v = json.load(fh)
        if corte.isoformat() < v["meta"]["corte"] or (v["meta"]["inicio"] == INICIO.isoformat()
                                                      and total["ahora"] < 0.98 * v["total"]["ahora"]):
            sys.exit("El corte nuevo tiene menos datos que el publicado; no se sobrescribe")
    with open(SALIDA, "w", encoding="utf-8") as fh:
        json.dump(salida, fh, ensure_ascii=False, indent=1)
    print(f"exceso.json OK · corte {corte} · {total['ahora']} frente a {total['antes']} ({total['pct']:+} %)")


if __name__ == "__main__":
    main()
