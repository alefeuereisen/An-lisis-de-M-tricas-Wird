"""
main.py — Análisis de Métricas con Google Sheets
=================================================
Punto de entrada principal del proyecto.

Uso rápido:
    python main.py

Configuración necesaria (una sola vez):
    1. Descarga credentials.json desde Google Cloud Console
       → https://console.cloud.google.com/  (ver instrucciones en auth.py)
    2. Edita config.py y agrega los IDs de tus Google Sheets
    3. Ejecuta: python main.py
       La primera vez abrirá el navegador para autorizar el acceso.

Personalización:
    Descomenta o ajusta las secciones marcadas con "PERSONALIZA AQUÍ"
    según las columnas reales de tus Google Sheets.
"""

from analysis import calculate_kpis, summary_stats, top_n, variation_over_time
from export import to_csv, to_excel, to_google_sheet
from sheets_connector import load_all_sheets, merge_sheets
from visualizations import bar_chart, dashboard, heatmap_correlation, line_chart


def run():
    print("=" * 60)
    print("   Análisis de Métricas — Google Sheets")
    print("=" * 60)

    # ─────────────────────────────────────────────────────────
    # PASO 1: Cargar todos los Google Sheets configurados
    # ─────────────────────────────────────────────────────────
    print("\n[1/4] Cargando datos desde Google Sheets...")
    all_data = load_all_sheets()

    if not all_data:
        print("\nNo se cargaron datos. Verifica lo siguiente:")
        print("  - Que hayas reemplazado 'YOUR_SHEET_ID_HERE' en config.py")
        print("  - Que credentials.json exista en la raíz del proyecto")
        print("  - Que la cuenta tenga acceso a los Google Sheets indicados")
        return

    total_filas = sum(
        df.shape[0]
        for worksheets in all_data.values()
        for df in worksheets.values()
    )
    print(f"\nResumen de datos cargados ({total_filas} filas en total):")
    for sheet_name, worksheets in all_data.items():
        for ws_name, df in worksheets.items():
            print(f"  [{sheet_name}] {ws_name}: {df.shape[0]} filas × {df.shape[1]} columnas")

    # ─────────────────────────────────────────────────────────
    # PASO 2: Combinar todos los sheets en un solo DataFrame
    # ─────────────────────────────────────────────────────────
    print("\n[2/4] Combinando datos...")
    df = merge_sheets(all_data)
    # Para hacer JOIN por columna compartida en vez de concatenar, usa:
    # df = merge_sheets(all_data, on="id_comun", how="left")
    print(f"  DataFrame combinado: {df.shape[0]} filas × {df.shape[1]} columnas")
    print(f"  Columnas: {df.columns.tolist()}")

    # ─────────────────────────────────────────────────────────
    # PASO 3: Análisis y KPIs
    # ─────────────────────────────────────────────────────────
    print("\n[3/4] Calculando estadísticas...")
    stats = summary_stats(df)
    print("\nEstadísticas descriptivas:")
    print(stats.to_string())

    # ── PERSONALIZA AQUÍ ──────────────────────────────────────
    # Reemplaza los nombres de columna según tus datos reales.
    #
    # Ejemplo 1: KPIs agrupados por categoría
    # kpis = calculate_kpis(
    #     df,
    #     group_by="categoria",
    #     metrics={
    #         "total_ventas":    ("ventas",   "sum"),
    #         "ticket_promedio": ("monto",    "mean"),
    #         "num_pedidos":     ("pedido_id","count"),
    #     }
    # )
    # print("\nKPIs por categoría:")
    # print(kpis.to_string(index=False))
    #
    # Ejemplo 2: Tendencia mensual
    # tendencia = variation_over_time(df, date_col="fecha", value_col="ventas", freq="ME")
    # print("\nTendencia mensual:")
    # print(tendencia.to_string(index=False))
    #
    # Ejemplo 3: Top 10 productos
    # mejores = top_n(df, value_col="ventas", category_col="producto", n=10)
    # print("\nTop 10 productos:")
    # print(mejores.to_string(index=False))
    # ──────────────────────────────────────────────────────────

    # ─────────────────────────────────────────────────────────
    # PASO 4: Visualizaciones y exportación
    # ─────────────────────────────────────────────────────────
    print("\n[4/4] Generando visualizaciones y exportando resultados...")

    # Correlación entre métricas numéricas
    heatmap_correlation(df, filename="correlacion.png")

    # ── PERSONALIZA AQUÍ ──────────────────────────────────────
    # Dashboard general (ajusta los nombres de columna):
    # dashboard(
    #     df,
    #     date_col="fecha",
    #     value_col="ventas",
    #     category_col="categoria",
    #     filename="dashboard.png",
    # )
    #
    # Gráfico de barras:
    # bar_chart(mejores, x="producto", y="ventas",
    #           title="Top 10 Productos por Ventas",
    #           filename="top_productos.png", horizontal=True)
    #
    # Serie de tiempo:
    # line_chart(tendencia, x="fecha", y="ventas",
    #            title="Ventas Mensuales", filename="tendencia.png")
    # ──────────────────────────────────────────────────────────

    # Exportar todos los datos a Excel (una hoja por worksheet)
    all_dfs = {
        f"{sn} - {wn}": df_ws
        for sn, wss in all_data.items()
        for wn, df_ws in wss.items()
    }
    all_dfs["Datos Combinados"] = df
    all_dfs["Estadísticas"] = stats.reset_index()
    to_excel(all_dfs, filename="analisis_metricas.xlsx")

    # Exportar datos combinados a CSV
    to_csv(df, "datos_combinados.csv")

    # Opcional: escribir resultados de vuelta a Google Sheets
    # (activa EXPORT_TO_SHEETS y RESULTS_SHEET_ID en config.py primero)
    # to_google_sheet(stats.reset_index(), sheet_name="Estadísticas")

    print("\n¡Análisis completado!")
    print(f"  Resultados guardados en la carpeta 'output/'")


if __name__ == "__main__":
    run()
