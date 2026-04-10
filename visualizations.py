"""
visualizations.py — Gráficas y dashboard de métricas
=====================================================
Funciones disponibles:
  - bar_chart(df, x, y, ...)
  - line_chart(df, x, y, ...)
  - pie_chart(df, category_col, value_col, ...)
  - heatmap_correlation(df, ...)
  - dashboard(df, ...)         ← genera un panel de 4 gráficas combinadas

Todas las funciones aceptan un parámetro 'filename' para guardar la imagen
en la carpeta output/ definida en config.py.
"""

import os

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from config import EXPORT_DIR

sns.set_theme(style="whitegrid", palette="Set2")
plt.rcParams["figure.dpi"] = 120
plt.rcParams["font.size"] = 11

os.makedirs(EXPORT_DIR, exist_ok=True)


def _save(fig, filename):
    if filename:
        path = os.path.join(EXPORT_DIR, filename)
        fig.savefig(path, bbox_inches="tight")
        print(f"  Imagen guardada: {path}")


def bar_chart(df, x, y, title="", filename=None, rotate_x=45, horizontal=False):
    """Gráfico de barras verticales u horizontales."""
    fig, ax = plt.subplots(figsize=(12, 6))
    if horizontal:
        sns.barplot(data=df, x=y, y=x, ax=ax, orient="h")
    else:
        sns.barplot(data=df, x=x, y=y, ax=ax)
        plt.xticks(rotation=rotate_x, ha="right")
    ax.set_title(title, fontsize=14, fontweight="bold")
    plt.tight_layout()
    _save(fig, filename)
    plt.show()
    return fig


def line_chart(df, x, y, title="", filename=None, hue=None):
    """Gráfico de línea, ideal para series de tiempo."""
    fig, ax = plt.subplots(figsize=(14, 6))
    sns.lineplot(data=df, x=x, y=y, hue=hue, ax=ax, marker="o")
    ax.set_title(title, fontsize=14, fontweight="bold")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    _save(fig, filename)
    plt.show()
    return fig


def pie_chart(df, category_col, value_col, title="", filename=None, top_n=8):
    """Gráfico de torta con las top N categorías."""
    data = df.nlargest(top_n, value_col)
    fig, ax = plt.subplots(figsize=(9, 9))
    ax.pie(
        data[value_col],
        labels=data[category_col],
        autopct="%1.1f%%",
        startangle=140,
    )
    ax.set_title(title, fontsize=14, fontweight="bold")
    plt.tight_layout()
    _save(fig, filename)
    plt.show()
    return fig


def heatmap_correlation(df, title="Correlación entre métricas", filename=None):
    """Mapa de calor de la correlación entre columnas numéricas."""
    numeric_df = df.select_dtypes(include="number")
    if numeric_df.shape[1] < 2:
        print("  Se necesitan al menos 2 columnas numéricas para el heatmap.")
        return None
    fig, ax = plt.subplots(figsize=(10, 8))
    sns.heatmap(
        numeric_df.corr(),
        annot=True,
        fmt=".2f",
        cmap="coolwarm",
        ax=ax,
        linewidths=0.5,
    )
    ax.set_title(title, fontsize=14, fontweight="bold")
    plt.tight_layout()
    _save(fig, filename)
    plt.show()
    return fig


def dashboard(df, date_col=None, value_col=None, category_col=None, filename="dashboard.png"):
    """
    Panel de 4 gráficas combinadas:
      1. Distribución del valor principal (histograma)
      2. Serie de tiempo (requiere date_col y value_col)
      3. Top 10 categorías (requiere category_col y value_col)
      4. Mapa de correlación

    Args:
        df:            DataFrame combinado
        date_col:      columna de fechas (str), ej: "fecha"
        value_col:     columna numérica principal, ej: "ventas"
        category_col:  columna de categorías, ej: "producto"
        filename:      nombre del archivo de salida en output/
    """
    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    fig, axes = plt.subplots(2, 2, figsize=(18, 12))
    fig.suptitle("Dashboard de Métricas", fontsize=18, fontweight="bold", y=1.01)

    # --- 1. Histograma de distribución ---
    ax1 = axes[0, 0]
    col = value_col if (value_col and value_col in df.columns) else (numeric_cols[0] if numeric_cols else None)
    if col:
        df[col].dropna().hist(bins=30, ax=ax1, color="steelblue", edgecolor="white")
        ax1.set_title(f"Distribución de {col}")
        ax1.set_xlabel(col)
        ax1.set_ylabel("Frecuencia")

    # --- 2. Serie de tiempo ---
    ax2 = axes[0, 1]
    if date_col and date_col in df.columns and col:
        ts = df[[date_col, col]].copy()
        ts[date_col] = pd.to_datetime(ts[date_col], errors="coerce")
        ts = ts.dropna().groupby(date_col)[col].sum().reset_index()
        ax2.plot(ts[date_col], ts[col], marker="o", color="steelblue")
        ax2.set_title(f"{col} en el tiempo")
        ax2.set_xlabel(date_col)
        plt.setp(ax2.get_xticklabels(), rotation=45, ha="right")
    else:
        ax2.text(0.5, 0.5, "Configura date_col y value_col\npara ver la serie de tiempo",
                 ha="center", va="center", transform=ax2.transAxes, color="gray")
        ax2.set_title("Serie de tiempo")

    # --- 3. Top 10 categorías ---
    ax3 = axes[1, 0]
    if category_col and category_col in df.columns and col:
        top = df.groupby(category_col)[col].sum().nlargest(10).reset_index()
        sns.barplot(data=top, x=col, y=category_col, ax=ax3, orient="h")
        ax3.set_title(f"Top 10 por {category_col}")
    else:
        ax3.text(0.5, 0.5, "Configura category_col y value_col\npara ver el ranking",
                 ha="center", va="center", transform=ax3.transAxes, color="gray")
        ax3.set_title("Top categorías")

    # --- 4. Correlación ---
    ax4 = axes[1, 1]
    if len(numeric_cols) >= 2:
        sns.heatmap(df[numeric_cols].corr(), annot=True, fmt=".2f", cmap="coolwarm",
                    ax=ax4, linewidths=0.5)
        ax4.set_title("Correlación entre métricas")
    else:
        ax4.text(0.5, 0.5, "Se necesitan 2+ columnas\nnuméricas para la correlación",
                 ha="center", va="center", transform=ax4.transAxes, color="gray")
        ax4.set_title("Correlación")

    plt.tight_layout()
    _save(fig, filename)
    plt.show()
    return fig
