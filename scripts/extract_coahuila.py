"""
Extrae el indicador de embarazo infantil (madres <15 años) para Coahuila
a partir de los microdatos de nacimientos del SINAC 2025 (Datos Abiertos,
DGIS, Secretaría de Salud, versión definitiva, corte 01/abr/2026).

Uso:
    python3 extract_coahuila.py /ruta/a/Nacimientos_2025.csv

El archivo fuente (300+ MB) NO se incluye en este repositorio por su tamaño;
descárgalo desde el portal de Datos Abiertos de la DGIS.

Detalles técnicos verificados sobre el archivo fuente:
- Codificación: UTF-8 (verificado con un escaneo completo byte a byte).
- Separador: coma, con comillas dobles.
- 1,347,810 registros a nivel nacional en la versión 2025.

Columnas utilizadas (confirmadas por inspección de datos, no por supuesto):
- ENTIDADRESIDENCIA / MUNICIPIORESIDENCIA: entidad/municipio de residencia
  de la madre.
- ENTIDADFEDERATIVAPARTO / MUNICIPIOPARTO: entidad/municipio de OCURRENCIA
  del parto (donde se atendió, puede diferir de la residencia).
- EDAD: edad de la madre (no tiene valores "no especificado" en todo el
  archivo nacional).
- EDADPADRE: edad del padre; "999" es el código de "no especificado"
  (no "99" como en otros catálogos de este mismo archivo).
- ENTIDADNACIMIENTO / MUNICIPIONACIMIENTO: NO se usan para el indicador;
  corresponden al lugar de nacimiento de LA MADRE (verificado: coinciden
  con FECHANACIMIENTOMADRE y anteceden a EDAD en el layout del registro),
  no al nacimiento del bebé ni al parto.

Nota ética/metodológica: el cruce de edad madre x edad padre y la tabla de
"top 10" por brecha etaria generalizan la fecha exacta del nacimiento a
mes-año (en vez de día exacto) para reducir el riesgo de identificación
indirecta de casos individuales de niñas de 10-14 años, dado el tamaño
pequeño de celda en varios municipios. El resto de las tablas agregadas
no requieren este tratamiento por no desagregar a nivel de caso individual.
"""
import csv
import sys
from collections import Counter

MUN_COAH = {
    "001": "Abasolo", "002": "Acuña", "003": "Allende", "004": "Arteaga",
    "005": "Candela", "006": "Castaños", "007": "Cuatro Ciénegas",
    "008": "Escobedo", "009": "Francisco I. Madero", "010": "Frontera",
    "011": "General Cepeda", "012": "Guerrero", "013": "Hidalgo",
    "014": "Jiménez", "015": "Juárez", "016": "Lamadrid", "017": "Matamoros",
    "018": "Monclova", "019": "Morelos", "020": "Múzquiz", "021": "Nadadores",
    "022": "Nava", "023": "Ocampo", "024": "Parras", "025": "Piedras Negras",
    "026": "Progreso", "027": "Ramos Arizpe", "028": "Sabinas",
    "029": "Sacramento", "030": "Saltillo", "031": "San Buenaventura",
    "032": "San Juan de Sabinas", "033": "San Pedro", "034": "Sierra Mojada",
    "035": "Torreón", "036": "Viesca", "037": "Villa Unión", "038": "Zaragoza",
}

COAHUILA = "05"

MESES = {"01": "ene", "02": "feb", "03": "mar", "04": "abr", "05": "may",
          "06": "jun", "07": "jul", "08": "ago", "09": "sep", "10": "oct",
          "11": "nov", "12": "dic"}


def mes_anio(fecha):
    try:
        _, m, a = fecha.strip().split("/")
        return f"{MESES.get(m, m)}-{a}"
    except Exception:
        return fecha


def clasif_padre(v):
    v = v.strip()
    if v == "999" or v == "":
        return None
    try:
        return int(v)
    except ValueError:
        return None


def write_csv(path, rows, fieldnames):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def main(source_path):
    with open(source_path, "r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        idx = {h: i for i, h in enumerate(header)}
        c_ent_res = idx["ENTIDADRESIDENCIA"]
        c_ent_ocu = idx["ENTIDADFEDERATIVAPARTO"]

        res_rows, ocu_rows = [], []
        total = 0
        for row in reader:
            total += 1
            if row[c_ent_res].strip() == COAHUILA:
                res_rows.append(row)
            if row[c_ent_ocu].strip() == COAHUILA:
                ocu_rows.append(row)

    print(f"Total nacional procesado: {total}")
    print(f"Residencia Coahuila: {len(res_rows)}  Ocurrencia Coahuila: {len(ocu_rows)}")

    def dictrows(rows):
        return [dict(zip(header, r)) for r in rows]

    res_d, ocu_d = dictrows(res_rows), dictrows(ocu_rows)

    # Full microdata export
    write_csv("data/coahuila_residencia_full.csv", res_d, header)
    write_csv("data/coahuila_ocurrencia_full.csv", ocu_d, header)

    res15 = [r for r in res_d if r["EDAD"].strip().isdigit() and int(r["EDAD"]) < 15]
    ocu15 = [r for r in ocu_d if r["EDAD"].strip().isdigit() and int(r["EDAD"]) < 15]
    print(f"Menores de 15 -> residencia: {len(res15)}  ocurrencia: {len(ocu15)}")

    write_csv("data/coahuila_embarazo_infantil_resumen_total.csv",
              [{"universo": "residencia", "total_menores_15": len(res15)},
               {"universo": "ocurrencia", "total_menores_15": len(ocu15)}],
              ["universo", "total_menores_15"])

    def edad_simple(rows, label):
        c = Counter(int(r["EDAD"]) for r in rows)
        out = [{"universo": label, "edad_madre": a, "n": c.get(a, 0)} for a in range(10, 15)]
        out.append({"universo": label, "edad_madre": "TOTAL", "n": len(rows)})
        return out

    write_csv("data/coahuila_embarazo_infantil_edad_simple.csv",
              edad_simple(res15, "residencia") + edad_simple(ocu15, "ocurrencia"),
              ["universo", "edad_madre", "n"])

    def municipio_dist(rows, field, label):
        c = Counter(r[field].strip() for r in rows)
        return [{"universo": label, "clave_municipio": k,
                  "municipio": MUN_COAH.get(k, "NO IDENTIFICADO"), "n": v}
                for k, v in sorted(c.items(), key=lambda x: -x[1])]

    write_csv("data/coahuila_embarazo_infantil_municipio_residencia.csv",
              municipio_dist(res15, "MUNICIPIORESIDENCIA", "residencia"),
              ["universo", "clave_municipio", "municipio", "n"])
    write_csv("data/coahuila_embarazo_infantil_municipio_ocurrencia.csv",
              municipio_dist(ocu15, "MUNICIPIOPARTO", "ocurrencia"),
              ["universo", "clave_municipio", "municipio", "n"])

    def cruce(rows, label):
        out, n_adulto, brechas = [], 0, []
        for r in rows:
            em = int(r["EDAD"])
            ep = clasif_padre(r["EDADPADRE"])
            if ep is None:
                clase, epv, brecha = "no especificado", "no especificado", ""
            else:
                clase = "adulto" if ep >= 18 else "menor de edad"
                epv, brecha = ep, ep - em
                if clase == "adulto":
                    n_adulto += 1
                    brechas.append(ep - em)
            out.append({"universo": label, "edad_madre": em, "edad_padre": epv,
                         "clasificacion_padre": clase, "brecha_anios": brecha})
        total_c = len(rows)
        pct = round(100 * n_adulto / total_c, 1) if total_c else 0
        prom = round(sum(brechas) / len(brechas), 2) if brechas else None
        resumen = {"universo": label, "n_total": total_c, "n_padre_adulto": n_adulto,
                   "pct_padre_adulto": pct, "brecha_promedio_casos_adulto": prom}
        return out, resumen

    cr_res, sum_res = cruce(res15, "residencia")
    cr_ocu, sum_ocu = cruce(ocu15, "ocurrencia")
    write_csv("data/coahuila_embarazo_infantil_cruce_edad_padre.csv", cr_res + cr_ocu,
              ["universo", "edad_madre", "edad_padre", "clasificacion_padre", "brecha_anios"])
    write_csv("data/coahuila_embarazo_infantil_cruce_edad_padre_resumen.csv", [sum_res, sum_ocu],
              ["universo", "n_total", "n_padre_adulto", "pct_padre_adulto", "brecha_promedio_casos_adulto"])

    # Top 10 por brecha etaria (universo residencia), fecha generalizada a mes-año
    casos = []
    for r in res15:
        ep = clasif_padre(r["EDADPADRE"])
        if ep is None:
            continue
        em = int(r["EDAD"])
        casos.append({
            "edad_madre": em, "edad_padre": ep, "brecha_anios": ep - em,
            "municipio_residencia_madre": MUN_COAH.get(r["MUNICIPIORESIDENCIA"].strip(), "N/D"),
            "mes_nacimiento_bebe": mes_anio(r["FECHANACIMIENTO"]),
        })
    casos.sort(key=lambda c: (-c["brecha_anios"], c["edad_madre"]))
    top10 = casos[:10]
    for i, c in enumerate(top10, 1):
        c["rank"] = i
    write_csv("data/coahuila_top10_brecha_edad.csv", top10,
              ["rank", "edad_madre", "edad_padre", "brecha_anios",
               "municipio_residencia_madre", "mes_nacimiento_bebe"])

    print("Listo. Archivos escritos en data/.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Uso: python3 extract_coahuila.py /ruta/a/Nacimientos_2025.csv")
        sys.exit(1)
    main(sys.argv[1])
