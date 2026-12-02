# -*- coding: utf-8 -*-
"""Actualiza el catálogo de países del paquete de modelos con tasas de
crecimiento 2000--2025, sin reentrenar los modelos.

Uso:
    python -m src.ml.actualizar_catalogo_anual
"""

from __future__ import annotations

import json
from pathlib import Path

from .tasas_crecimiento import calcular_tasas

RAIZ = Path(__file__).resolve().parents[2]
RUTA_JSON = RAIZ / "app" / "modelos" / "modelo_prediccion.json"


def actualizar(ruta: Path = RUTA_JSON) -> Path:
    paquete = json.loads(ruta.read_text(encoding="utf-8"))
    tasas = calcular_tasas()

    for pais in paquete["catalogo"]["paises"]:
        tasa = tasas.get(pais["iso"], {})
        pais["crecimiento_poblacion"] = round(float(tasa.get("poblacion", 0.0)), 6)
        pais["crecimiento_pib_pc"] = round(float(tasa.get("pib_pc", 0.0)), 6)

    paquete["proyeccion"] = {
        "anio_base": 2025,
        "horizonte_maximo": 10,
        "descripcion": (
            "Proyección socioeconómica simple: la población y el PIB per cápita "
            "se ajustan con la tendencia 2000–2025 del país (WDI)."
        ),
    }

    ruta.write_text(
        json.dumps(paquete, ensure_ascii=False, separators=(",", ":"), default=float),
        encoding="utf-8",
    )
    return ruta


if __name__ == "__main__":
    destino = actualizar()
    print(f"Actualizado {destino.relative_to(RAIZ)}")
