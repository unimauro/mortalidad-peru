#!/usr/bin/env python3
"""Genera data/processed/homicidios_pronostico.json con DOS métodos:
   1) Proyección lineal de la tasa/conteo oficial CEIC-INEI 2021-2025.
   2) Nowcast de año corrido: ratio SINADEF (meses completos) 2026 vs 2025,
      aplicado a la cifra oficial 2025.
   Ninguno es pronóstico oficial; se marcan los supuestos."""
import os, json, datetime
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "processed")


def fit(xs, ys):
    xs, ys = np.array(xs, float), np.array(ys, float)
    m, b = np.polyfit(xs, ys, 1)
    se = float(np.sqrt(((ys - (m * xs + b)) ** 2).sum() / max(1, len(xs) - 2)))
    return m, b, se


def main():
    H = json.load(open(os.path.join(OUT, "datos.json"), encoding="utf-8"))["fuentes_oficiales"]["homicidios"]
    yrs = [int(y) for y in H["serie"]]
    conteo = [H["serie"][str(y)] for y in yrs]
    tasa = [H["tasa_100k"][str(y)] for y in yrs]
    acum = [int(a) for a in np.cumsum(conteo)]
    base_c, base_t = conteo[yrs.index(2025)], tasa[yrs.index(2025)]

    # --- método 1: tendencia lineal 2021-2025 ---
    x5 = [y for y in yrs if y >= 2021]
    t5 = [tasa[yrs.index(y)] for y in x5]
    c5 = [conteo[yrs.index(y)] for y in x5]
    mt, bt, set_ = fit(x5, t5)
    mc, bc, _ = fit(x5, c5)
    tend, ac = {}, acum[-1]
    for y in (2026, 2027):
        tt, cc = mt * y + bt, mc * y + bc
        ac += cc
        tend[str(y)] = {"tasa": round(tt, 1), "tasa_lo": round(tt - set_, 1), "tasa_hi": round(tt + set_, 1),
                        "conteo": int(round(cc)), "acumulado": int(round(ac))}

    # --- método 2: nowcast año corrido (SINADEF, solo meses completos) ---
    nowcast = None
    mp = os.path.join(OUT, "homicidios_mensual.json")
    if os.path.exists(mp):
        M = json.load(open(mp, encoding="utf-8"))
        prov = set(M.get("meta", {}).get("provisionales", []))
        lab, hom = M["labels"], M["homicidio"]
        meses26 = [int(l[5:]) for l, v in zip(lab, hom) if l[:4] == "2026" and l not in prov]
        if meses26:
            upto = max(meses26)
            cum = lambda yr: sum(v for l, v in zip(lab, hom) if l[:4] == str(yr) and int(l[5:]) <= upto)
            c25, c26 = cum(2025), cum(2026)
            if c25:
                r = c26 / c25
                nowcast = {
                    "mes_corte": upto, "ratio": round(r, 3),
                    "sinadef_2025_ytd": c25, "sinadef_2026_ytd": c26,
                    "tasa": round(base_t * r, 1), "conteo": int(round(base_c * r)),
                    "acumulado": int(round(acum[-1] + base_c * r)),
                    "nota": f"Año corrido enero-mes {upto}: SINADEF 2026 va a {r:.2f} del nivel de 2025 "
                            f"(solo meses completos). Aplicado a la cifra oficial 2025.",
                }

    out = {
        "meta": {
            "generado": datetime.date.today().isoformat(),
            "fuente_base": "CEIC-INEI (tasa y conteo oficial) + SINADEF (año corrido)",
            "metodo_tendencia": "Proyección lineal de la tasa/conteo CEIC-INEI 2021-2025. Banda = ±1 EE.",
            "metodo_nowcast": "Ratio SINADEF de año corrido (meses completos) 2026 vs 2025, aplicado a la cifra oficial 2025.",
            "advertencia": "Ninguno es pronóstico oficial; suponen que lo observado se mantiene.",
            "pendiente_tasa_anual": round(mt, 2),
        },
        "historico": {"anios": yrs, "tasa": tasa, "conteo": conteo, "acumulado": acum},
        "proyeccion": tend,
        "nowcast": nowcast,
        "acumulado_2017_2025": acum[-1],
    }
    json.dump(out, open(os.path.join(OUT, "homicidios_pronostico.json"), "w"), ensure_ascii=False, indent=1)
    print("OK homicidios_pronostico.json")
    print("  tendencia 2026:", tend["2026"]["tasa"], "| 2027:", tend["2027"]["tasa"])
    if nowcast:
        print(f"  nowcast (ene-{nowcast['mes_corte']:02d}): tasa {nowcast['tasa']} ratio {nowcast['ratio']}")


if __name__ == "__main__":
    main()
