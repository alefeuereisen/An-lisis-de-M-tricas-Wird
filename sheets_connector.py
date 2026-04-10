"""
sheets_connector.py — Carga y combinación de Google Sheets
===========================================================
Funciones principales:
  - load_all_sheets(): conecta a todos los sheets de config.py y los carga como DataFrames
  - merge_sheets(): combina todos los DataFrames en uno solo (concatenación o join)
"""

import pandas as pd

from auth import get_gspread_client
from config import SHEETS_CONFIG


def load_all_sheets():
    """
    Conecta y carga todos los Google Sheets definidos en config.py.

    Returns:
        dict con estructura:
        {
            "Nombre Sheet": {
                "NombreHoja": DataFrame,
                "OtraHoja":   DataFrame,
            },
            ...
        }
    """
    if not SHEETS_CONFIG:
        print("SHEETS_CONFIG está vacío. Edita config.py y agrega tus Google Sheets.")
        return {}

    client = get_gspread_client()
    all_data = {}

    for sheet_config in SHEETS_CONFIG:
        name = sheet_config["name"]
        sheet_id = sheet_config["id"]
        worksheets = sheet_config.get("worksheets")

        if sheet_id == "YOUR_SHEET_ID_HERE":
            print(f"  [SKIP] '{name}': reemplaza 'YOUR_SHEET_ID_HERE' por el ID real en config.py")
            continue

        print(f"Conectando a '{name}' ({sheet_id})...")
        try:
            spreadsheet = client.open_by_key(sheet_id)
        except Exception as e:
            print(f"  Error al abrir '{name}': {e}")
            continue

        all_data[name] = {}

        ws_list = spreadsheet.worksheets() if worksheets is None else [
            spreadsheet.worksheet(ws_name) for ws_name in worksheets
        ]

        for ws in ws_list:
            ws_title = ws.title if hasattr(ws, "title") else str(ws)
            print(f"  Cargando hoja '{ws_title}'...")
            try:
                records = ws.get_all_records()
                df = pd.DataFrame(records)
                print(f"    {df.shape[0]} filas x {df.shape[1]} columnas")
                all_data[name][ws_title] = df
            except Exception as e:
                print(f"    Error al cargar '{ws_title}': {e}")

    return all_data


def merge_sheets(all_data, on=None, how="outer"):
    """
    Combina todos los DataFrames cargados en uno solo.

    Args:
        all_data: dict devuelto por load_all_sheets()
        on:       columna(s) para hacer JOIN entre tablas.
                  Si es None, concatena verticalmente (apila filas).
        how:      tipo de join si se especifica 'on' ('inner', 'outer', 'left', 'right')

    Returns:
        DataFrame combinado. Incluye columnas '_source_sheet' y '_source_worksheet'
        para identificar el origen de cada fila.
    """
    frames = []
    for sheet_name, worksheets in all_data.items():
        for ws_name, df in worksheets.items():
            df = df.copy()
            df["_source_sheet"] = sheet_name
            df["_source_worksheet"] = ws_name
            frames.append(df)

    if not frames:
        return pd.DataFrame()

    if on is None:
        # Concatenación vertical: apila todas las filas
        return pd.concat(frames, ignore_index=True)

    # Join progresivo por columna(s) compartida(s)
    merged = frames[0]
    for df in frames[1:]:
        source_tag = df["_source_sheet"].iloc[0] if len(df) > 0 else "extra"
        merged = merged.merge(df, on=on, how=how, suffixes=("", f"_{source_tag}"))
    return merged
