# =============================================================
# config.py — Configuración de Google Sheets y exportación
# =============================================================
# Cómo obtener el ID de un Google Sheet:
#   Abre el sheet en el navegador. La URL tiene esta forma:
#   https://docs.google.com/spreadsheets/d/<SHEET_ID>/edit
#   Copia el valor entre /d/ y /edit — ese es el ID.
# =============================================================

SHEETS_CONFIG = [
    {
        "name": "Sheet Principal",        # Nombre descriptivo (libre)
        "id": "YOUR_SHEET_ID_HERE",       # ID del spreadsheet
        "worksheets": None,               # None = todas las hojas
        #                                 # O lista de nombres: ["Enero", "Febrero"]
    },
    # Agrega más sheets aquí, por ejemplo:
    # {
    #     "name": "Ventas 2024",
    #     "id": "1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgVE2upms",
    #     "worksheets": ["Q1", "Q2", "Q3", "Q4"],
    # },
    # {
    #     "name": "Clientes",
    #     "id": "otro_id_aqui",
    #     "worksheets": None,
    # },
]

# --- Exportación ---
EXPORT_DIR = "output"           # Carpeta donde se guardan los resultados

# Para escribir resultados de vuelta a un Google Sheet:
EXPORT_TO_SHEETS = False        # Cambiar a True para activar
RESULTS_SHEET_ID = ""           # ID del sheet donde escribir resultados
