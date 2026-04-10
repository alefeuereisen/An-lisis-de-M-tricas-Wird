"""
analysis.py — Métricas, KPIs y análisis estadístico
=====================================================
Funciones disponibles:
  - summary_stats(df):                  estadísticas descriptivas
  - calculate_kpis(df, group_by, metrics): KPIs agrupados por categoría
  - variation_over_time(df, ...):       variación de una métrica en el tiempo
  - top_n(df, ...):                     top N categorías por valor
"""

import numpy as np
import pandas as pd


def summary_stats(df, numeric_cols=None):
    """
    Estadísticas descriptivas (count, mean, std, min, max, percentiles).

    Args:
        df:            DataFrame de entrada
        numeric_cols:  lista de columnas a analizar. Si es None, usa todas las numéricas.

    Returns:
        DataFrame con una fila por columna y estadísticas como columnas.
    """
    subset = df[numeric_cols] if numeric_cols else df
    return subset.select_dtypes(include=[np.number]).describe().T


def calculate_kpis(df, group_by=None, metrics=None):
    """
    Calcula KPIs (sumas, promedios, conteos) opcionalmente agrupados.

    Args:
        df:        DataFrame de entrada
        group_by:  columna o lista de columnas para agrupar (ej: "categoria", ["mes", "region"])
        metrics:   dict de la forma {nombre_kpi: (columna, funcion)}
                   Funciones soportadas: "sum", "mean", "count", "min", "max", "std"
                   Ejemplo:
                     {
                       "total_ventas":  ("ventas",  "sum"),
                       "ticket_promedio": ("monto", "mean"),
                       "num_pedidos":   ("id",      "count"),
                     }
                   Si es None, calcula suma y promedio de todas las columnas numéricas.

    Returns:
        DataFrame con los KPIs calculados.
    """
    if metrics is None:
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        metrics = {
            **{f"total_{col}": (col, "sum") for col in numeric_cols},
            **{f"promedio_{col}": (col, "mean") for col in numeric_cols},
        }

    agg_dict = {
        name: pd.NamedAgg(column=col, aggfunc=fn)
        for name, (col, fn) in metrics.items()
    }

    if group_by:
        return df.groupby(group_by).agg(**agg_dict).reset_index()
    else:
        return pd.DataFrame({k: [df[v[0]].agg(v[1])] for k, v in metrics.items()})


def variation_over_time(df, date_col, value_col, freq="M"):
    """
    Agrega una métrica por período y calcula variación absoluta y porcentual.

    Args:
        df:        DataFrame de entrada
        date_col:  nombre de la columna de fechas (string o datetime)
        value_col: nombre de la columna de valores a agregar (suma)
        freq:      frecuencia de agrupación:
                     "D" = día, "W" = semana, "ME" = mes, "QE" = trimestre, "YE" = año

    Returns:
        DataFrame con columnas: [date_col, value_col, "variacion", "variacion_pct"]
    """
    df = df.copy()
    df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
    df = df.dropna(subset=[date_col])

    grouped = (
        df.groupby(pd.Grouper(key=date_col, freq=freq))[value_col]
        .sum()
        .reset_index()
    )
    grouped["variacion"] = grouped[value_col].diff()
    grouped["variacion_pct"] = grouped[value_col].pct_change() * 100
    return grouped


def top_n(df, value_col, category_col, n=10, ascending=False):
    """
    Devuelve el top N de categorías ordenadas por valor (suma).

    Args:
        df:            DataFrame de entrada
        value_col:     columna numérica a sumar
        category_col:  columna de categorías para agrupar
        n:             cuántos resultados devolver
        ascending:     False = de mayor a menor (top), True = de menor a mayor (bottom)

    Returns:
        DataFrame con [category_col, value_col] ordenado.
    """
    return (
        df.groupby(category_col)[value_col]
        .sum()
        .reset_index()
        .sort_values(value_col, ascending=ascending)
        .head(n)
        .reset_index(drop=True)
    )
