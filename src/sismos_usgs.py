"""
Integración del catálogo sísmico del USGS al Atlas de Desastres.

Fuente
------
USGS · ANSS Comprehensive Earthquake Catalog (ComCat).
https://earthquake.usgs.gov/fdsnws/event/1/

Se descargan todos los sismos de magnitud 5.5 o superior registrados entre
2000 y 2026. A diferencia de EM-DAT, el catálogo del USGS es continuo y se
actualiza en tiempo casi real, por lo que complementa los años recientes y
aporta decenas de miles de eventos que EM-DAT no recoge.

Decisiones
----------
1. Los sismos no traen fallecidos, afectados ni daños económicos. Por eso
   se integran como una fuente independiente: no alteran los indicadores de
   impacto ni el entrenamiento del modelo de predicción.
2. La asignación geográfica se hace por geometría (punto dentro del país o
   del estado). Si el epicentro cae en el mar, se asigna al territorio más
   cercano dentro de 1.2° (~130 km) y, como respaldo, se usa el nombre del
   lugar que reporta el USGS.
3. Solo se agregan los países que ya existen en el mapa (175 territorios).
   Los sismos de territorios sin polígono se conservan como puntos, pero no
   se suman a ningún país.

Salidas
-------
app/datos/sismos.geojson          puntos de los 13 mil sismos
app/datos/sismos.json             totales por año, país y estado
app/datos/paises.geojson          agrega las propiedades sismos y sismos_m6
app/datos/metadatos.json          agrega la variable "sismos"
resultados/tablas/sismos_por_pais.csv
resultados/tablas/sismos_por_estado.csv

Uso:
    python -m src.sismos_usgs
"""

from __future__ import annotations

import json
import math
import sys
import unicodedata
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import geopandas as gpd
import pandas as pd

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.config import (  # noqa: E402
    APP_DATOS,
    DATOS_ORIGINALES,
    RESULTADOS_TABLAS,
)

ARCHIVO_CRUDO = DATOS_ORIGINALES / "usgs_sismos_2000_2026.geojson"
ARCHIVO_PUNTOS = APP_DATOS / "sismos.geojson"
ARCHIVO_RESUMEN = APP_DATOS / "sismos.json"
ARCHIVO_PAISES = APP_DATOS / "paises.geojson"
ARCHIVO_METADATOS = APP_DATOS / "metadatos.json"
ARCHIVO_ESTADOS = APP_DATOS / "estados_mexico.geojson"

URL_USGS = (
    "https://earthquake.usgs.gov/fdsnws/event/1/query"
    "?format=geojson&starttime=2000-01-01&endtime=2026-12-31"
    "&minmagnitude=5.5&orderby=time&limit=20000"
)

MAGNITUD_MINIMA = 5.5
DISTANCIA_PAIS_GRADOS = 1.2
DISTANCIA_ESTADO_GRADOS = 1.0
VERSION = "2026-12-01"

# Nombres que el USGS usa en el campo "place" y que no coinciden con el
# nombre oficial del país en el GeoJSON.
ALIAS_PAISES = {
    "united states": "USA",
    "united states of america": "USA",
    "usa": "USA",
    "us": "USA",
    "alaska": "USA",
    "california": "USA",
    "hawaii": "USA",
    "puerto rico": "PRI",
    "aleutian islands": "USA",
    "russia": "RUS",
    "iran": "IRN",
    "turkey": "TUR",
    "turkiye": "TUR",
    "south korea": "KOR",
    "north korea": "PRK",
    "czech republic": "CZE",
    "czechia": "CZE",
    "democratic republic of the congo": "COD",
    "dr congo": "COD",
    "republic of the congo": "COG",
    "congo": "COG",
    "tanzania": "TZA",
    "vietnam": "VNM",
    "laos": "LAO",
    "syria": "SYR",
    "egypt": "EGY",
    "venezuela": "VEN",
    "bolivia": "BOL",
    "moldova": "MDA",
    "north macedonia": "MKD",
    "macedonia": "MKD",
    "palestine": "PSE",
    "brunei": "BRN",
    "cape verde": "CPV",
    "cabo verde": "CPV",
    "ivory coast": "CIV",
    "cote d'ivoire": "CIV",
    "eswatini": "SWZ",
    "swaziland": "SWZ",
    "timor-leste": "TLS",
    "east timor": "TLS",
    "myanmar": "MMR",
    "burma": "MMR",
    "taiwan": "TWN",
    "hong kong": "HKG",
    "greenland": "GRL",
    "fiji": "FJI",
    "vanuatu": "VUT",
    "solomon islands": "SLB",
    "papua new guinea": "PNG",
    "new zealand": "NZL",
    "philippines": "PHL",
    "micronesia": "FSM",
    "french polynesia": "PYF",
    "new caledonia": "NCL",
    "guam": "GUM",
    "american samoa": "ASM",
    "tonga": "TON",
    "samoa": "WSM",
    "kiribati": "KIR",
    "marshall islands": "MHL",
    "palau": "PLU",
    "cook islands": "COK",
    "niue": "NIU",
    "wallis and futuna": "WLF",
    "northern mariana islands": "MNP",
    "mexico": "MEX",
}


def normalizar(texto: str) -> str:
    """Minúsculas sin acentos ni espacios sobrantes."""
    texto = unicodedata.normalize("NFKD", str(texto or ""))
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return " ".join(texto.lower().strip().split())


def descargar_si_falta() -> None:
    if ARCHIVO_CRUDO.exists():
        print(f"Catálogo USGS en caché: {ARCHIVO_CRUDO.name}")
        return
    print("Descargando catálogo USGS (puede tardar un minuto)...")
    peticion = urllib.request.Request(
        URL_USGS, headers={"User-Agent": "AtlasDesastres/1.0"}
    )
    with urllib.request.urlopen(peticion, timeout=180) as respuesta:
        contenido = respuesta.read()
    ARCHIVO_CRUDO.write_bytes(contenido)
    print(f"Descargado: {len(contenido) / 1024 / 1024:.1f} MB")


def leer_sismos() -> pd.DataFrame:
    datos = json.loads(ARCHIVO_CRUDO.read_text(encoding="utf-8"))
    filas = []
    for rasgo in datos["features"]:
        propiedades = rasgo["properties"]
        longitud, latitud, profundidad = rasgo["geometry"]["coordinates"][:3]
        momento = datetime.fromtimestamp(
            propiedades["time"] / 1000, tz=timezone.utc
        )
        filas.append(
            {
                "anio": momento.year,
                "fecha": momento.strftime("%Y-%m-%d"),
                "mag": float(propiedades["mag"]),
                "prof": float(profundidad or 0),
                "lugar": propiedades.get("place") or "",
                "lon": float(longitud),
                "lat": float(latitud),
            }
        )
    tabla = pd.DataFrame(filas)
    tabla = tabla.dropna(subset=["mag", "lon", "lat"]).reset_index(drop=True)
    print(f"Sismos leídos: {len(tabla):,} · {tabla.anio.min()}–{tabla.anio.max()}")
    return tabla


def asignar_paises(tabla: pd.DataFrame) -> tuple[pd.DataFrame, gpd.GeoDataFrame]:
    puntos = gpd.GeoDataFrame(
        tabla, geometry=gpd.points_from_xy(tabla.lon, tabla.lat), crs="EPSG:4326"
    )
    paises = gpd.read_file(ARCHIVO_PAISES)[["codigo", "nombre", "geometry"]]

    # 1. Punto dentro del polígono.
    dentro = gpd.sjoin(puntos, paises, how="left", predicate="within")
    dentro = dentro[~dentro.index.duplicated(keep="first")]
    puntos["iso"] = dentro["codigo"].values

    # 2. Epicentro en el mar: país más cercano dentro de 1.2°.
    sin_pais = puntos[puntos["iso"].isna()].copy()
    if len(sin_pais):
        cercano = gpd.sjoin_nearest(
            sin_pais,
            paises,
            how="left",
            max_distance=DISTANCIA_PAIS_GRADOS,
            distance_col="distancia",
        )
        cercano = cercano[~cercano.index.duplicated(keep="first")]
        puntos.loc[cercano.index, "iso"] = cercano["codigo"].values

    # 3. Respaldo por el nombre del lugar que reporta el USGS.
    mapa_nombres = {}
    for _, pais in paises.iterrows():
        mapa_nombres[normalizar(pais["nombre"])] = pais["codigo"]
    try:
        paises_original = json.loads(ARCHIVO_PAISES.read_text(encoding="utf-8"))
        for rasgo in paises_original["features"]:
            propiedades = rasgo["properties"]
            if propiedades.get("nombre_original"):
                mapa_nombres[normalizar(propiedades["nombre_original"])] = propiedades["codigo"]
    except json.JSONDecodeError:
        pass
    mapa_nombres.update(ALIAS_PAISES)

    faltantes = puntos["iso"].isna()
    for indice in puntos[faltantes].index:
        lugar = normalizar(puntos.at[indice, "lugar"])
        partes = [parte.strip() for parte in lugar.split(",")]
        for parte in reversed(partes):
            if parte in mapa_nombres:
                puntos.at[indice, "iso"] = mapa_nombres[parte]
                break

    sin_asignar = int(puntos["iso"].isna().sum())
    print(f"País asignado: {len(puntos) - sin_asignar:,} · sin país: {sin_asignar:,}")
    return puntos, paises


def asignar_estados(puntos: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    estados = gpd.read_file(ARCHIVO_ESTADOS)[["name", "geometry"]]
    puntos["estado"] = None

    mexicanos = puntos[puntos["iso"] == "MEX"].copy()
    if not len(mexicanos):
        return puntos

    dentro = gpd.sjoin(mexicanos, estados, how="left", predicate="within")
    dentro = dentro[~dentro.index.duplicated(keep="first")]
    puntos.loc[dentro.index, "estado"] = dentro["name"].values

    sin_estado = puntos[(puntos["iso"] == "MEX") & (puntos["estado"].isna())].copy()
    if len(sin_estado):
        cercano = gpd.sjoin_nearest(
            sin_estado,
            estados,
            how="left",
            max_distance=DISTANCIA_ESTADO_GRADOS,
            distance_col="distancia",
        )
        cercano = cercano[~cercano.index.duplicated(keep="first")]
        puntos.loc[cercano.index, "estado"] = cercano["name"].values

    print(
        "Estados de México asignados: "
        f"{int(puntos['estado'].notna().sum()):,} de {len(mexicanos):,} sismos mexicanos"
    )
    return puntos


def resumen(grupo: pd.DataFrame) -> dict:
    """Totales y serie anual de un conjunto de sismos."""
    por_anio = (
        grupo.groupby("anio")
        .agg(
            total=("mag", "size"),
            m6=("mag", lambda serie: int((serie >= 6.0).sum())),
            maxima=("mag", "max"),
        )
        .sort_index()
    )
    return {
        "total": int(len(grupo)),
        "m6": int((grupo["mag"] >= 6.0).sum()),
        "max": round(float(grupo["mag"].max()), 1),
        "por_anio": [
            [int(anio), int(fila.total), int(fila.m6), round(float(fila.maxima), 1)]
            for anio, fila in por_anio.iterrows()
        ],
    }


def escribir_puntos(puntos: gpd.GeoDataFrame) -> None:
    rasgos = []
    for fila in puntos.itertuples():
        rasgos.append(
            {
                "type": "Feature",
                "geometry": {
                    "type": "Point",
                    "coordinates": [round(fila.lon, 3), round(fila.lat, 3)],
                },
                "properties": {
                    "anio": int(fila.anio),
                    "mag": round(float(fila.mag), 1),
                    "prof": round(float(fila.prof), 1),
                    "lugar": fila.lugar,
                    "iso": fila.iso if isinstance(fila.iso, str) else "",
                    "estado": fila.estado if isinstance(fila.estado, str) else "",
                },
            }
        )
    coleccion = {"type": "FeatureCollection", "features": rasgos}
    ARCHIVO_PUNTOS.write_text(
        json.dumps(coleccion, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    print(f"Puntos escritos: {ARCHIVO_PUNTOS.name} ({ARCHIVO_PUNTOS.stat().st_size / 1024 / 1024:.1f} MB)")


def escribir_resumen(puntos: gpd.GeoDataFrame) -> dict:
    por_anio = puntos.groupby("anio").size().sort_index()
    paises = {}
    for iso, grupo in puntos.dropna(subset=["iso"]).groupby("iso"):
        paises[iso] = resumen(grupo)
    estados = {}
    for nombre, grupo in puntos.dropna(subset=["estado"]).groupby("estado"):
        estados[nombre] = resumen(grupo)

    documento = {
        "meta": {
            "fuente": "USGS · ANSS Comprehensive Earthquake Catalog (ComCat)",
            "url": "https://earthquake.usgs.gov/fdsnws/event/1/",
            "descripcion": (
                "Sismos de magnitud 5.5 o superior registrados entre 2000 y 2026. "
                "El USGS no reporta fallecidos, afectados ni daños económicos: "
                "esta capa complementa el conteo de eventos, no el impacto."
            ),
            "periodo": [int(puntos.anio.min()), int(puntos.anio.max())],
            "magnitud_minima": MAGNITUD_MINIMA,
            "n_eventos": int(len(puntos)),
            "n_paises": len(paises),
            "n_estados_mexico": len(estados),
            "actualizado": VERSION,
            "nota": (
                "Los epicentros en el mar se asignan al territorio más cercano "
                "dentro de 1.2° (~130 km). Los sismos sin país no se suman a "
                "ningún territorio."
            ),
        },
        "por_anio": [[int(anio), int(cantidad)] for anio, cantidad in por_anio.items()],
        "por_pais": dict(sorted(paises.items())),
        "por_estado": dict(
            sorted(estados.items(), key=lambda par: par[1]["total"], reverse=True)
        ),
    }
    ARCHIVO_RESUMEN.write_text(
        json.dumps(documento, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    print(f"Resumen escrito: {ARCHIVO_RESUMEN.name}")
    return documento


def actualizar_paises(puntos: gpd.GeoDataFrame) -> None:
    documento = json.loads(ARCHIVO_PAISES.read_text(encoding="utf-8"))
    conteos = puntos.dropna(subset=["iso"]).groupby("iso").agg(
        sismos=("mag", "size"), sismos_m6=("mag", lambda serie: int((serie >= 6).sum()))
    )
    for rasgo in documento["features"]:
        codigo = rasgo["properties"].get("codigo")
        if codigo in conteos.index:
            rasgo["properties"]["sismos"] = int(conteos.at[codigo, "sismos"])
            rasgo["properties"]["sismos_m6"] = int(conteos.at[codigo, "sismos_m6"])
        else:
            rasgo["properties"]["sismos"] = 0
            rasgo["properties"]["sismos_m6"] = 0
    ARCHIVO_PAISES.write_text(
        json.dumps(documento, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    print("paises.geojson actualizado con sismos y sismos_m6")


def actualizar_metadatos(documento: dict) -> None:
    metadatos = json.loads(ARCHIVO_METADATOS.read_text(encoding="utf-8"))
    valores = [
        pais["total"] for pais in documento["por_pais"].values() if pais["total"] > 0
    ]
    serie = pd.Series(valores, dtype=float)
    estadisticos = {
        "n": int(serie.size),
        "min": 0.0,
        "p50": float(serie.quantile(0.50)),
        "p75": float(serie.quantile(0.75)),
        "p90": float(serie.quantile(0.90)),
        "p95": float(serie.quantile(0.95)),
        "p99": float(serie.quantile(0.99)),
        "max": float(serie.max()),
        "media": float(serie.mean()),
    }
    metadatos["variables"]["sismos"] = {
        "etiqueta": "Sismos registrados (USGS)",
        "descripcion": (
            "Sismos de magnitud 5.5 o superior registrados por el USGS entre "
            "2000 y 2026. Complementa el conteo de EM-DAT; no incluye impacto."
        ),
        "unidad": "sismos",
        "formato": "entero",
        "escala_sugerida": "log",
        "categoria": "recuento",
        "fuente": "USGS · ANSS Comprehensive Earthquake Catalog",
        "estadisticos": estadisticos,
    }
    fuentes = metadatos.setdefault("fuentes_complementarias", [])
    if not any("USGS" in fuente for fuente in fuentes):
        fuentes.append(
            "USGS · ANSS Comprehensive Earthquake Catalog (sismos M≥5.5, 2000–2026)"
        )
    ARCHIVO_METADATOS.write_text(
        json.dumps(metadatos, ensure_ascii=False, indent=1),
        encoding="utf-8",
    )
    print("metadatos.json actualizado con la variable sismos")


def escribir_tablas(puntos: gpd.GeoDataFrame, documento: dict) -> None:
    RESULTADOS_TABLAS.mkdir(parents=True, exist_ok=True)
    filas_pais = [
        {
            "codigo": iso,
            "sismos": datos["total"],
            "sismos_m6": datos["m6"],
            "magnitud_maxima": datos["max"],
        }
        for iso, datos in documento["por_pais"].items()
    ]
    pd.DataFrame(filas_pais).sort_values("sismos", ascending=False).to_csv(
        RESULTADOS_TABLAS / "sismos_por_pais.csv", index=False
    )
    filas_estado = [
        {
            "estado": nombre,
            "sismos": datos["total"],
            "sismos_m6": datos["m6"],
            "magnitud_maxima": datos["max"],
        }
        for nombre, datos in documento["por_estado"].items()
    ]
    pd.DataFrame(filas_estado).to_csv(
        RESULTADOS_TABLAS / "sismos_por_estado.csv", index=False
    )
    print("Tablas de resultados escritas")


def main() -> None:
    descargar_si_falta()
    tabla = leer_sismos()
    puntos, _ = asignar_paises(tabla)
    puntos = asignar_estados(puntos)
    escribir_puntos(puntos)
    documento = escribir_resumen(puntos)
    actualizar_paises(puntos)
    actualizar_metadatos(documento)
    escribir_tablas(puntos, documento)
    print(
        f"Listo: {documento['meta']['n_eventos']:,} sismos · "
        f"{documento['meta']['n_paises']} países · "
        f"{documento['meta']['n_estados_mexico']} estados de México"
    )


if __name__ == "__main__":
    main()
