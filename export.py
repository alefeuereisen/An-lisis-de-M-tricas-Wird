"""
export.py — Exportación de resultados
======================================
Funciones disponibles:
  - to_csv(df, filename):          exporta a CSV en output/
  - to_excel(dfs_dict, filename):  exporta múltiples DataFrames a hojas de Excel
  - to_google_sheet(df, ...):      escribe de vuelta a un Google Sheet
                                   (requiere EXPORT_TO_SHEETS=True en config.py)
"""

import os

import pandas as pd

from config import EXPORT_DIR, EXPORT_TO_SHEETS, RESULTS_SHEET_ID

os.makedirs(EXPORT_DIR, exist_ok=True)


def to_csv(df, filename):
    """
    Exporta un DataFrame a CSV (con encoding UTF-8 con BOM para Excel).

    Args:
        df:       DataFrame a exportar
        filename: nombre del archivo (ej: "datos.csv")

    Returns:
        Ruta completa del archivo generado.
    """
    path = os.path.join(EXPORT_DIR, filename)
    df.to_csv(path, index=False, encoding="utf-8-sig")
    print(f"  CSV guardado: {path}")
    return path


def to_excel(dfs_dict, filename="resultados.xlsx"):
    """
    Exporta múltiples DataFrames a hojas de un archivo Excel.

    Args:
        dfs_dict: dict de la forma {"Nombre hoja": DataFrame, ...}
        filename: nombre del archivo Excel

    Returns:
        Ruta completa del archivo generado.
    """
    path = os.path.join(EXPORT_DIR, filename)
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        for sheet_name, df in dfs_dict.items():
            safe_name = str(sheet_name)[:31]  # Excel limita a 31 chars
            df.to_excel(writer, sheet_name=safe_name, index=False)
    print(f"  Excel guardado: {path}")
    return path


def to_google_sheet(df, sheet_name="Resultados", clear_first=True):
    """
    Escribe un DataFrame de vuelta a un Google Sheet existente.

    Requiere en config.py:
      - EXPORT_TO_SHEETS = True
      - RESULTS_SHEET_ID = "id_del_sheet_destino"

    Args:
        df:          DataFrame a escribir
        sheet_name:  nombre de la hoja dentro del spreadsheet
        clear_first: si True, borra el contenido previo antes de escribir
    """
    if not EXPORT_TO_SHEETS:
        print("  Exportación a Google Sheets desactivada.")
        print("  Activa EXPORT_TO_SHEETS = True en config.py para usar esta función.")
        return

    if not RESULTS_SHEET_ID:
        print("  Define RESULTS_SHEET_ID en config.py para exportar a Google Sheets.")
        return

    # Importar aquí para no requerir auth cuando no se usa
    from auth import get_gspread_client

    client = get_gspread_client()
    spreadsheet = client.open_by_key(RESULTS_SHEET_ID)

    try:
        ws = spreadsheet.worksheet(sheet_name)
    except Exception:
        ws = spreadsheet.add_worksheet(
            title=sheet_name,
            rows=len(df) + 10,
            cols=len(df.columns) + 2,
        )

    if clear_first:
        ws.clear()

    # Convertir NaN a string vacío para compatibilidad con Sheets
    data = [df.columns.tolist()] + df.fillna("").astype(str).values.tolist()
    ws.update(data)
    print(f"  Datos escritos en Google Sheets → hoja '{sheet_name}'")
