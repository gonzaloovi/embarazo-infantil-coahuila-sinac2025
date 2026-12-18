# Embarazo infantil en Coahuila — SINAC 2025

Extracción y análisis del indicador de **embarazo infantil** (madres menores
de 15 años) en Coahuila, a partir de los microdatos de nacimientos ocurridos
del **SINAC 2025** (Sistema de Información de Nacimientos), publicados como
Datos Abiertos por la Dirección General de Información en Salud (DGIS),
Secretaría de Salud de México.

- **Fuente:** SINAC 2025, versión definitiva, corte 01/abr/2026.
- **Universo nacional procesado:** 1,347,810 registros de nacimiento.
- **Entidad analizada:** Coahuila de Zaragoza (clave de entidad 05).

## Contenido del repositorio

```
data/
  coahuila_residencia_full.csv                         # microdato completo, 64 columnas (ver más abajo)
  coahuila_ocurrencia_full.csv                          # microdato completo, 64 columnas (ver más abajo)
  coahuila_embarazo_infantil_resumen_total.csv         # total de madres <15 años (residencia/ocurrencia)
  coahuila_embarazo_infantil_edad_simple.csv           # desglose por edad simple (10-14 años)
  coahuila_embarazo_infantil_municipio_residencia.csv  # distribución por municipio de residencia
  coahuila_embarazo_infantil_municipio_ocurrencia.csv  # distribución por municipio de ocurrencia del parto
  coahuila_embarazo_infantil_cruce_edad_padre.csv      # cruce edad madre x edad padre, caso por caso
  coahuila_embarazo_infantil_cruce_edad_padre_resumen.csv # % padre adulto y brecha etaria promedio
  coahuila_top10_brecha_edad.csv                       # los 10 casos con mayor brecha etaria padre-madre
scripts/
  extract_coahuila.py   # reproduce todas las tablas de este repo a partir del CSV fuente
  build_xlsx.py          # arma un libro de Excel formateado a partir de los extractos completos (opcional)
```

El archivo fuente (`Nacimientos_2025.csv`, 300+ MB) **no se incluye** en este
repositorio por su tamaño; está disponible en el portal de Datos Abiertos de
la DGIS.

## Microdato completo (`coahuila_residencia_full.csv` / `coahuila_ocurrencia_full.csv`)

Contienen el **microdato completo** (64 columnas originales, sin modificar)
de todos los nacimientos vinculados a Coahuila, representando universos
distintos que **no deben sumarse** entre sí:

| Archivo | Filtro | Registros |
|---|---|---|
| `coahuila_residencia_full.csv` | `ENTIDADRESIDENCIA = 05` (la madre reside en Coahuila) | 38,122 |
| `coahuila_ocurrencia_full.csv` | `ENTIDADFEDERATIVAPARTO = 05` (el parto ocurrió en Coahuila) | 38,975 |

`scripts/build_xlsx.py` arma, a partir de estos dos CSV, un libro de Excel
formateado (una hoja por universo + hoja de metadatos) para quien prefiera
ese formato; no se incluye el `.xlsx` ya compilado en el repositorio por ser
un formato binario poco amigable con control de versiones en Git.

## Metodología

### Columnas utilizadas (confirmadas por inspección de datos)

El SINAC cambia nombres de columnas entre años, así que estas se verificaron
contra los datos (no se asumieron por el nombre):

| Variable solicitada | Columna real | Verificación |
|---|---|---|
| Residencia de la madre | `ENTIDADRESIDENCIA`, `MUNICIPIORESIDENCIA` | — |
| Ocurrencia del parto | `ENTIDADFEDERATIVAPARTO`, `MUNICIPIOPARTO` | Difiere de residencia en casos donde la madre fue atendida en otro municipio/entidad |
| Edad de la madre | `EDAD` | Consistente con `FECHANACIMIENTOMADRE` al calcular la edad en la fecha del parto |
| Edad del padre | `EDADPADRE` | — |

`ENTIDADNACIMIENTO` / `MUNICIPIONACIMIENTO` (al inicio del layout) **no** se
usaron para el indicador: corresponden al lugar de nacimiento **de la
madre**, no al del parto actual — se confirmó porque anteceden a `EDAD` y
coinciden con `FECHANACIMIENTOMADRE` en el registro, además de coincidir en
la mayoría de los casos con la propia residencia de la madre.

### Detalles técnicos

- **Codificación:** UTF-8 (verificado con un escaneo completo byte a byte
  del archivo; no es Latin-1, a diferencia de otros años del SINAC).
- **Separador:** coma, con comillas dobles.
- **Procesamiento:** streaming línea por línea con el módulo `csv` de
  Python, sin cargar el archivo completo en memoria.

### Códigos "no especificado"

- `EDAD` (madre): no presenta ningún valor 99/vacío en todo el archivo
  nacional — 0 casos no especificados.
- `EDADPADRE`: usa **999** (no 99) como código de "no especificado" —
  67,265 casos a nivel nacional. Estos se excluyen del cruce
  edad-madre × edad-padre y se cuentan aparte.

### Clasificación del padre

- **Adulto:** `EDADPADRE >= 18`
- **Menor de edad:** `EDADPADRE < 18`
- **No especificado:** `EDADPADRE == 999` o vacío

## Resultados — Coahuila, madres <15 años

| | Residencia | Ocurrencia |
|---|---|---|
| Total nacimientos Coahuila | 38,122 | 38,975 |
| **Madres <15 años** | **170** | **173** |

Desglose por edad simple (residencia / ocurrencia): 10 años → 0 / 0,
11 → 1 / 1, 12 → 4 / 4, 13 → 21 / 21, 14 → 144 / 147.

Municipios con más casos (residencia): Saltillo (46), Torreón (23), Acuña
(14), Matamoros (12), Piedras Negras (12).

Cruce edad madre × edad padre: padre adulto (≥18) en 30.0% de los casos
(residencia) / 30.1% (ocurrencia); brecha etaria promedio en esos casos:
7.53 años (residencia) / 7.46 años (ocurrencia).

## Nota ética y de privacidad

Estos microdatos ya son de acceso público (Datos Abiertos de la DGIS); este
repositorio los reorganiza y documenta, no los origina. Aun así, dado que
el subconjunto de madres de 10-14 años tiene celdas muy pequeñas en varios
municipios (varios con un solo caso), `coahuila_top10_brecha_edad.csv`
generaliza la fecha exacta de nacimiento del bebé a mes-año (en vez de día
exacto) para reducir el riesgo de identificación indirecta de casos
individuales. El resto de las tablas agregadas no requieren este
tratamiento porque no desagregan a nivel de caso individual. El microdato
completo (`Nacimientos_2025_Coahuila.xlsx`) conserva la fecha exacta tal
como viene en el archivo fuente, ya que así se solicitó expresamente.

## Licencia

Los datos provienen de Datos Abiertos de la DGIS / Secretaría de Salud y
se rigen por los términos de esa fuente. El código de este repositorio
(`scripts/`) se publica bajo licencia MIT.
