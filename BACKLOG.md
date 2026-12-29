# Backlog — Observatorio de Mortalidad del Perú

## Exceso de mortalidad (`exceso-mortalidad.html`, 28-dic-2026)

Hecho:
- `pipeline/exceso.py` compara las muertes desde el 16-nov-2026 con las mismas fechas del año
  anterior y escribe `data/processed/exceso.json`. No sobrescribe si el corte llega atrasado o dañado.
- `.github/workflows/exceso-diario.yml` lo ejecuta cada día a las 13:30 (Perú).
- Aviso en la portada de que SINADEF quedó incompleto en 2023 (comparado con el Registro Civil).

Pendiente:
- [ ] Actualizar a mano `pipeline/config/registro_civil.json` cuando INEI o RENIEC publiquen cifras nuevas.
- [ ] Desde el 16-nov-2027 el año de referencia ya incluye este aumento: cambiar la comparación.
- [ ] Modelo estadístico de exceso (varios años de base, estacionalidad), con revisión de un epidemiólogo.
- [ ] `ANIO_MAX` en `pipeline/procesar.py` está fijo en 2026: ampliarlo cuando empiece 2027.

## Homicidios: tendencia mensual + contexto INEI + preservación (9-dic-2026)

Hecho:
- Curva mensual de homicidios por casilla SINADEF (piso/proxy) con promedio móvil de 12 meses
  y marca de meses incompletos. Fuente: `data/processed/homicidios_mensual.json` (117 meses,
  2017-01 → 2026-09; últimos 3 provisionales). Generada por `pipeline/procesar.py` (automático).
- Recuadro sobre la remoción del jefe del INEI (Gaspar Morán, 8-dic-2026) y la disputa de la
  tasa 2025 (10.7 vs ~7); cifra oficial marcada como estimación (E/). Serie anual CEIC ya en 10.7.
- Archivo de preservación `data/snapshots/`: microdata SINADEF congelada (corte 23-sep-2026,
  71 MB .gz) + informe CEIC-INEI (PDF) con SHA-256 y MANIFIESTO.json.
- Resumen en audio por página con voz Emilia (IA): `assets/audio/resumen-portada.mp3` (90 s) y
  `resumen-suicidios-homicidios.mp3` (121 s). Guiones en scratchpad de la sesión.

- (28-dic-2026) `homicidios.html`: imagen propia para compartir (`pipeline/generar_og_homicidios.py`),
  leyenda correcta en el pronóstico y cifras completas en celular. Las tres páginas se abrieron en
  Chromium a 360 y 1280 px: sin errores ni desborde y con los tres audios cargando.

Pendiente:
- [ ] Espejo externo del snapshot (VPS Hostinger y/o Internet Archive): el .gz de 71 MB bloatea
      el repo de Pages; evaluar Git LFS o sacarlo a almacenamiento aparte.
- [ ] Congelar los libros históricos del INEI (Lib1532, Lib1731, Lib1869) listados en el manifiesto.
- [ ] Transcribir la tabla trimestral 2024-2025 del informe CEIC (hoy es imagen, fuente SIDPOL).
- [ ] Probar los reproductores de audio y el gráfico mensual en teléfono real.

## Verificación suicidios / homicidios (`suicidios-homicidios.html`)

Hecho (20-nov-2026): página publicada; contraste con OMS (GHE 2021 vs GHE 2023), Banco Mundial,
SINADEF, CEIC-INEI, notas del MINSA y literatura; versión por años; OG propia.

Hecho (20-nov, tarde): sección «Cómo se registra» (circuito peruano con la Directiva 353-MINSA/OGTI-2024,
dos definiciones oficiales, tabla comparativa de 11 países con calidad OMS).

Pendiente:
- [ ] Verificar si se aprobó el documento normativo de prevención del suicidio que ordena el DS 011-2025-SA
      (podría asignar la estadística a alguna institución).
- [ ] Confirmar si el protocolo de necropsia del IML registra el tipo de muerte y qué base remite el Perú a la OMS.
- [ ] La tabla por país está transcrita a mano en el HTML: pasarla al JSON con sus URLs por celda.
- [ ] Solicitudes de acceso a la información: Ministerio Público/IML (necropsias por tipo de muerte,
      año y distrito fiscal) y PNP (ocurrencias de suicidio en SIDPOL). Es la única vía para un conteo
      independiente del certificado.
- [ ] Cifra del GBD/IHME específica para el Perú (autolesión y violencia interpersonal): requiere
      cuenta en vizhub.healthdata.org/gbd-results.
- [ ] Origen de la tasa 2023 del MINSA (2.8 por 100 mil ≈ 944 muertes) y de la serie 976/949/1,097
      citada en prensa: no identificado.
- [ ] Revisar el tablero REUNIS «Defunciones registradas» (Tableau) por si desagrega suicidio.
- [ ] Volver a bajar la microdata SINADEF (el contraste usa el corte del 23-sep-2026).
- [ ] Cuando el Banco Mundial incorpore GHE 2023, la «edición anterior» dejará de salir de su API:
      congelar una copia de la serie GHE 2021 en el repo.
- [ ] Probar en teléfono real (tooltips y toques); la franja de sombra del drawer en `index.html`.
- [ ] Tipografías Fraunces/Inter en `assets/fonts/` para que las imágenes OG usen las de la web.
- [ ] Cruce con depresión: falta ubicar el repo/fuente.
