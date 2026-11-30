# -*- coding: utf-8 -*-
"""
diccionario_desastres.py — Nombres de los desastres en español
--------------------------------------------------------------
EM-DAT registra los tipos y subtipos de desastre en inglés ("Flood",
"Riverine flood", ...). En la app y en los reportes se muestran en español.

Este módulo es la fuente única del diccionario: de aquí se genera el archivo
JavaScript que usa la aplicación, para que no haya dos listas distintas.
"""

from __future__ import annotations

from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
RUTA_JS = RAIZ / "app" / "js" / "diccionario_desastres.js"

DICCIONARIO: dict[str, str] = {
    "Flood": "Inundación",
    "Storm": "Tormenta",
    "Earthquake": "Terremoto",
    "Drought": "Sequía",
    "Epidemic": "Epidemia",
    "Wildfire": "Incendio forestal",
    "Extreme temperature": "Temperatura extrema",
    "Mass movement (wet)": "Deslizamiento (húmedo)",
    "Mass movement (dry)": "Deslizamiento (seco)",
    "Volcanic activity": "Actividad volcánica",
    "Infestation": "Infestación",
    "Glacial lake outburst flood": "Ruptura de lago glacial",
    "Impact": "Impacto",
    "Animal incident": "Incidente con animales",
}

# Subtipos de EM-DAT. Se muestran en el selector "Subtipo" de la pestaña
# Predecir y en el resumen del escenario.
SUBTIPOS: dict[str, str] = {
    "Ash fall": "Caída de ceniza",
    "Avalanche (wet)": "Avalancha (húmeda)",
    "Avalanche (dry)": "Avalancha (seca)",
    "Bacterial disease": "Enfermedad bacteriana",
    "Blizzard/Winter storm": "Ventisca / tormenta invernal",
    "Coastal flood": "Inundación costera",
    "Cold wave": "Ola de frío",
    "Collision": "Colisión",
    "Derecho": "Derecho (viento recto)",
    "Drought": "Sequía",
    "Extra-tropical storm": "Tormenta extratropical",
    "Flash flood": "Inundación repentina",
    "Flood (General)": "Inundación (general)",
    "Forest fire": "Incendio forestal",
    "Glacial lake outburst flood": "Ruptura de lago glacial",
    "Ground movement": "Movimiento del suelo",
    "Hail": "Granizo",
    "Heat wave": "Ola de calor",
    "Infectious disease (General)": "Enfermedad infecciosa (general)",
    "Land fire (Brush, Bush, Pasture)": "Incendio de vegetación (matorral, arbusto, pastizal)",
    "Landslide (wet)": "Deslizamiento de tierra (húmedo)",
    "Landslide (dry)": "Deslizamiento de tierra (seco)",
    "Lahar": "Lahar (flujo volcánico de lodo)",
    "Lava flow": "Flujo de lava",
    "Lightning/Thunderstorms": "Rayos y tormentas eléctricas",
    "Locust infestation": "Infestación de langosta",
    "Mudslide": "Flujo de lodo",
    "Parasitic disease": "Enfermedad parasitaria",
    "Pyroclastic flow": "Flujo piroclástico",
    "Riverine flood": "Inundación fluvial",
    "Rockfall (wet)": "Caída de rocas (húmeda)",
    "Rockfall (dry)": "Caída de rocas (seca)",
    "Sand/Dust storm": "Tormenta de arena o polvo",
    "Severe weather": "Clima severo",
    "Severe winter conditions": "Condiciones invernales severas",
    "Storm (General)": "Tormenta (general)",
    "Storm surge": "Marea de tormenta",
    "Sudden Subsidence (wet)": "Hundimiento súbito (húmedo)",
    "Tornado": "Tornado",
    "Tropical cyclone": "Ciclón tropical",
    "Tsunami": "Tsunami",
    "Viral disease": "Enfermedad viral",
    "Volcanic activity (General)": "Actividad volcánica (general)",
    "Wildfire (General)": "Incendio forestal (general)",
    "Worms infestation": "Infestación de gusanos",
}

REGIONES: dict[str, str] = {
    "Africa": "África",
    "Americas": "América",
    "Asia": "Asia",
    "Europe": "Europa",
    "Oceania": "Oceanía",
    "Sin dato": "Sin dato",
}


def traducir(tipo: str) -> str:
    """Devuelve el nombre en español de un tipo de desastre."""
    if not tipo:
        return tipo
    return DICCIONARIO.get(tipo, tipo)


def traducir_subtipo(subtipo: str) -> str:
    """Devuelve el nombre en español de un subtipo de desastre."""
    if not subtipo:
        return subtipo
    return SUBTIPOS.get(subtipo, traducir(subtipo))


def traducir_region(region: str) -> str:
    """Devuelve el nombre en español de una región."""
    if not region:
        return region
    return REGIONES.get(region, region)


def traducir_serie(valores):
    """Traduce una lista o Serie de pandas conservando el orden."""
    return [traducir(v) for v in valores]


def _bloque_js(nombre: str, datos: dict[str, str]) -> list[str]:
    lineas = [f"const {nombre} = {{\n"]
    entradas = list(datos.items())
    for i, (ingles, espanol) in enumerate(entradas):
        coma = "," if i < len(entradas) - 1 else ""
        lineas.append(f'  "{ingles}": "{espanol}"{coma}\n')
    lineas.append("};\n")
    return lineas


def exportar_js(ruta: Path = RUTA_JS) -> Path:
    """Escribe los diccionarios como archivo JavaScript para la app."""
    lineas = [
        "/* =========================================================================\n",
        "   diccionario_desastres.js — Traducción EN -> ES de tipos, subtipos y regiones\n",
        "   -------------------------------------------------------------------------\n",
        "   Archivo generado desde src/diccionario_desastres.py.\n",
        "   No editar a mano: cambiar el diccionario en Python y regenerarlo.\n",
        "   ========================================================================= */\n",
        "\n",
    ]
    lineas += _bloque_js("DICCIONARIO_DESASTRES", DICCIONARIO)
    lineas.append("\n")
    lineas += _bloque_js("DICCIONARIO_SUBTIPOS", SUBTIPOS)
    lineas.append("\n")
    lineas += _bloque_js("DICCIONARIO_REGIONES", REGIONES)
    lineas.extend(
        [
            "\n",
            "function traducirTipoDesastre(tipo) {\n",
            "  if (!tipo) return tipo;\n",
            "  return DICCIONARIO_DESASTRES[tipo] || tipo;\n",
            "}\n",
            "\n",
            "function traducirSubtipo(subtipo) {\n",
            "  if (!subtipo) return subtipo;\n",
            "  return DICCIONARIO_SUBTIPOS[subtipo] || traducirTipoDesastre(subtipo);\n",
            "}\n",
            "\n",
            "function traducirRegion(region) {\n",
            "  if (!region) return region;\n",
            "  return DICCIONARIO_REGIONES[region] || region;\n",
            "}\n",
            "\n",
            "window.DICCIONARIO_DESASTRES = DICCIONARIO_DESASTRES;\n",
            "window.DICCIONARIO_SUBTIPOS = DICCIONARIO_SUBTIPOS;\n",
            "window.DICCIONARIO_REGIONES = DICCIONARIO_REGIONES;\n",
            "window.traducirTipoDesastre = traducirTipoDesastre;\n",
            "window.traducirSubtipo = traducirSubtipo;\n",
            "window.traducirRegion = traducirRegion;\n",
        ]
    )

    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text("".join(lineas), encoding="utf-8")
    return ruta


if __name__ == "__main__":
    destino = exportar_js()
    print(
        f"Generado {destino.relative_to(RAIZ)} con "
        f"{len(DICCIONARIO)} tipos, {len(SUBTIPOS)} subtipos y "
        f"{len(REGIONES)} regiones"
    )
