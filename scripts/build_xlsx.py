"""
Construye el libro de Excel Nacimientos_2025_Coahuila.xlsx a partir de los
dos extractos completos de microdatos generados por extract_coahuila.py
(data/coahuila_residencia_full.csv y data/coahuila_ocurrencia_full.csv).

Uso (ejecutar después de extract_coahuila.py, desde la raíz del repo):
    python3 scripts/build_xlsx.py

Requiere: pandas, xlsxwriter
"""
import pandas as pd

res = pd.read_csv("data/coahuila_residencia_full.csv", dtype=str, keep_default_na=False)
ocu = pd.read_csv("data/coahuila_ocurrencia_full.csv", dtype=str, keep_default_na=False)

out_path = "data/Nacimientos_2025_Coahuila.xlsx"

with pd.ExcelWriter(out_path, engine="xlsxwriter") as writer:
    wb = writer.book
    header_fmt = wb.add_format({
        "bold": True, "font_name": "Arial", "font_size": 10,
        "bg_color": "#D9E1F2", "border": 1, "text_wrap": True,
        "valign": "vcenter", "align": "center",
    })
    cell_fmt = wb.add_format({"font_name": "Arial", "font_size": 10})

    def write_sheet(df, sheet_name):
        df.to_excel(writer, sheet_name=sheet_name, index=False, startrow=1, header=False)
        ws = writer.sheets[sheet_name]
        ws.set_row(0, 30)
        for col_idx, col_name in enumerate(df.columns):
            ws.write(0, col_idx, col_name, header_fmt)
            maxlen = max([len(str(col_name))] + [len(str(v)) for v in df.iloc[:, col_idx].head(500)])
            width = min(max(maxlen + 2, 10), 26)
            ws.set_column(col_idx, col_idx, width, cell_fmt)
        ws.autofilter(0, 0, len(df), len(df.columns) - 1)
        ws.freeze_panes(1, 0)

    write_sheet(res, "Residencia_COAH")
    write_sheet(ocu, "Ocurrencia_COAH")

    meta_label = wb.add_format({"bold": True, "font_name": "Arial", "font_size": 10})
    meta_val = wb.add_format({"font_name": "Arial", "font_size": 10})
    ws = wb.add_worksheet("Metadatos")
    ws.set_column(0, 0, 32)
    ws.set_column(1, 1, 70)
    rows = [
        ("Fuente", "SINAC 2025 - Datos Abiertos DGIS, Secretaría de Salud (versión definitiva)"),
        ("Corte de la base", "01/abr/2026 (indicado por el usuario; no viene embebido en el CSV)"),
        ("Fecha máx. de certificación en archivo", "31/12/2025"),
        ("Total de registros", f"{len(res)} (residencia) / {len(ocu)} (ocurrencia) de 1,347,810 nacionales"),
        ("Filtro hoja Residencia_COAH", f"ENTIDADRESIDENCIA = 05 (madre reside en Coahuila) — {len(res)} registros"),
        ("Filtro hoja Ocurrencia_COAH", f"ENTIDADFEDERATIVAPARTO = 05 (parto ocurrió en Coahuila) — {len(ocu)} registros"),
        ("Nota", "Son universos distintos y no deben sumarse: un mismo nacimiento puede aparecer en una, otra, o ambas hojas."),
        ("Columnas", "64 columnas originales del archivo fuente, sin modificar (microdatos crudos)."),
        ("Codificación / separador detectados", "UTF-8, separador coma"),
    ]
    for i, (label, val) in enumerate(rows):
        ws.write(i, 0, label, meta_label)
        ws.write(i, 1, val, meta_val)

print("OK ->", out_path)
