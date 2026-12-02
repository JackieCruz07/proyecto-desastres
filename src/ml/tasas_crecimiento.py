# -*- coding: utf-8 -*-
"""Tasas de crecimiento anual por país para la proyección en la app.

La app permite elegir un año futuro. Como los modelos no usan el año como
variable directa, la proyección ajusta la población y el PIB per cápita de
cada país con su tendencia histórica 2000--2025 (World Bank WDI). Es una
proyección socioeconómica simple, no una predicción climática.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
RUTA_POBLACION = RAIZ / "datos" / "originales" / "API_SP.POP.TOTL_DS2_EN_csv_v2_26.csv"
RUTA_PIB = RAIZ / "datos" / "originales" / "API_NY.GDP.MKTP.CD_DS2_EN_csv_v2_20.csv"

ANIO_INICIO = 2000
ANIO_FIN = 2025
ANIOS = ANIO_FIN - ANIO_INICIO


def _cargar_serie(ruta: Path) -> pd.DataFrame:
    """Lee un CSV del WDI y deja solo código ISO3 y los años de interés."""
    df = pd.read_csv(ruta, skiprows=4)
    columnas = ["Country Code", str(ANIO_INICIO), str(ANIO_FIN)]
    df = df[columnas].copy()
    df = df.dropna(subset=["Country Code"])
    for columna in [str(ANIO_INICIO), str(ANIO_FIN)]:
        df[columna] = pd.to_numeric(df[columna], errors="coerce")
    return df.set_index("Country Code")


def _cagr(inicio: float, fin: float) -> float:
    """Crecimiento anual compuesto; devuelve NaN si no se puede calcular."""
    if not np.isfinite(inicio) or not np.isfinite(fin):
        return np.nan
    if inicio <= 0 or fin <= 0 or ANIOS <= 0:
        return np.nan
    return (fin / inicio) ** (1 / ANIOS) - 1


def _limitar(valor: float, minimo: float, maximo: float) -> float:
    if not np.isfinite(valor):
        return np.nan
    return float(np.clip(valor, minimo, maximo))


def calcular_tasas() -> dict[str, dict[str, float]]:
    """Devuelve ``{iso: {poblacion, pib_pc}}`` con tasas anuales acotadas."""
    poblacion = _cargar_serie(RUTA_POBLACION)
    pib = _cargar_serie(RUTA_PIB)

    unido = pib.join(poblacion, lsuffix="_pib", rsuffix="_pob", how="outer")
    tasas: dict[str, dict[str, float]] = {}

    for iso, fila in unido.iterrows():
        pob_ini = fila.get(f"{ANIO_INICIO}_pob")
        pob_fin = fila.get(f"{ANIO_FIN}_pob")
        pib_ini = fila.get(f"{ANIO_INICIO}_pib")
        pib_fin = fila.get(f"{ANIO_FIN}_pib")

        tasa_pob = _cagr(pob_ini, pob_fin)
        pib_pc_ini = pib_ini / pob_ini if np.isfinite(pib_ini) and np.isfinite(pob_ini) and pob_ini > 0 else np.nan
        pib_pc_fin = pib_fin / pob_fin if np.isfinite(pib_fin) and np.isfinite(pob_fin) and pob_fin > 0 else np.nan
        tasa_pib_pc = _cagr(pib_pc_ini, pib_pc_fin)

        tasas[str(iso)] = {
            "poblacion": _limitar(tasa_pob, -0.05, 0.08),
            "pib_pc": _limitar(tasa_pib_pc, -0.15, 0.20),
        }

    # Respaldo para países sin serie: mediana de las tasas calculadas.
    medianas = {
        "poblacion": float(np.nanmedian([t["poblacion"] for t in tasas.values()])),
        "pib_pc": float(np.nanmedian([t["pib_pc"] for t in tasas.values()])),
    }
    for valores in tasas.values():
        for clave, mediana in medianas.items():
            if not np.isfinite(valores[clave]):
                valores[clave] = mediana

    return tasas


if __name__ == "__main__":
    tasas = calcular_tasas()
    print(f"Tasas calculadas para {len(tasas)} países")
    for iso in ["MEX", "USA", "BRA", "IND", "JPN"]:
        if iso in tasas:
            print(iso, tasas[iso])
