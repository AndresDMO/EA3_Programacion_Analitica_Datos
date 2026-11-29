"""Carga, filtrado y estadísticas del dataset generado en EA1/EA2."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from app.scraper import formatear_precio, limpiar_precio

COLUMNAS = ["Método", "Tienda", "Criterio", "Título / Edición", "Precio_COP", "Enlace"]


def cargar_dataset(ruta: Path) -> pd.DataFrame:
    """Lee el CSV (UTF-8 con BOM) y agrega la columna numérica ``Precio``."""
    df = pd.read_csv(ruta, encoding="utf-8-sig", dtype=str).fillna("N/A")
    faltantes = set(COLUMNAS) - set(df.columns)
    if faltantes:
        raise ValueError(f"El dataset no tiene las columnas: {sorted(faltantes)}")
    df["Precio"] = df["Precio_COP"].map(limpiar_precio)
    # Se muestra con punto como separador de miles ($92.000 COP); las filas
    # sin precio conservan el texto original (N/A).
    con_precio = df["Precio"].notna()
    df.loc[con_precio, "Precio_COP"] = df.loc[con_precio, "Precio"].map(formatear_precio)
    # Los enlaces relativos de BuscaLibre se convierten en absolutos.
    df["Enlace"] = df["Enlace"].where(
        ~df["Enlace"].str.startswith("/"), "https://www.buscalibre.com.co" + df["Enlace"]
    )
    return df


def filtrar(df: pd.DataFrame, tienda: str | None = None, criterio: str | None = None) -> pd.DataFrame:
    """Filtra por tienda y criterio sin distinguir mayúsculas."""
    resultado = df
    if tienda:
        resultado = resultado[resultado["Tienda"].str.lower() == tienda.lower()]
    if criterio:
        resultado = resultado[resultado["Criterio"].str.contains(criterio, case=False, regex=False)]
    return resultado


def a_registros(df: pd.DataFrame) -> list[dict]:
    """Convierte el DataFrame en una lista JSON-serializable (NaN -> None)."""
    limpio = df.astype(object).where(pd.notna(df), None)
    registros = limpio.to_dict(orient="records")
    for fila in registros:
        if fila.get("Precio") is not None:
            fila["Precio"] = int(fila["Precio"])
    return registros


def estadisticas_por_tienda(df: pd.DataFrame) -> list[dict]:
    """Precio mínimo, máximo y promedio por tienda (solo filas con precio)."""
    con_precio = df.dropna(subset=["Precio"])
    resumen = []
    for tienda, grupo in df.groupby("Tienda", sort=True):
        precios = con_precio[con_precio["Tienda"] == tienda]["Precio"]
        resumen.append(
            {
                "tienda": tienda,
                "registros": int(len(grupo)),
                "con_precio": int(len(precios)),
                "precio_min": int(precios.min()) if len(precios) else None,
                "precio_max": int(precios.max()) if len(precios) else None,
                "precio_promedio": round(float(precios.mean()), 2) if len(precios) else None,
            }
        )
    return resumen


def mejor_oferta(df: pd.DataFrame, criterio: str) -> dict | None:
    """Fila con el menor precio para un criterio (por ejemplo, el ISBN analizado)."""
    candidatos = filtrar(df, criterio=criterio).dropna(subset=["Precio"])
    if candidatos.empty:
        return None
    return a_registros(candidatos.sort_values("Precio").head(1))[0]
