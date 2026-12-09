# Archivo de preservación de datos oficiales

Copias fechadas y con checksum de las fuentes que alimentan el Observatorio de Mortalidad
del Perú. Se crean para **resguardar la data oficial de homicidios y mortalidad ante el
riesgo de alteración o retiro**.

**Contexto (8-dic-2026):** el jefe del INEI, Gaspar Morán, fue removido y denunció presiones
de la PCM y de la PNP para rebajar la tasa de homicidios 2025 (10.7 por 100 mil) hacia una
cifra cercana a 7. Mientras la cifra oficial esté en disputa, conviene tener congeladas las
versiones tal como se publicaron.

## Contenido

| Archivo | Qué es |
|---|---|
| `MANIFIESTO.json` | Inventario de fuentes, URLs, fechas de corte y checksums SHA-256. |
| `SINADEF_corte-2026-09-23_congelado-2026-12-09.csv.gz` | Microdata SINADEF completa (1.58 M certificados), comprimida. |
| `SINADEF_2026-09-23.sha256` | Checksums del CSV original y del `.gz`. |
| `pdf/CEIC-INEI_homicidios-2022-2025_informe-tecnico.pdf` | Informe oficial con la tasa 10.7 (2025) en disputa. |
| `pdf/homicidios_fuentes.sha256` | Checksum del PDF. |

## Verificar integridad

```bash
cd data/snapshots
shasum -a 256 -c SINADEF_2026-09-23.sha256
shasum -a 256 -c pdf/homicidios_fuentes.sha256
```

## Restaurar la microdata

```bash
gunzip -k SINADEF_corte-2026-09-23_congelado-2026-12-09.csv.gz
# genera SINADEF_corte-...csv (~617 MB)
```

## Pendiente
- Congelar los libros históricos del INEI (Lib1532, Lib1731, Lib1869) listados en el manifiesto.
- Espejo externo (VPS / Internet Archive) además de la copia en GitHub.
