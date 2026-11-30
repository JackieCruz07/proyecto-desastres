/* =========================================================================
   diccionario_desastres.js — Traducción EN -> ES de tipos, subtipos y regiones
   -------------------------------------------------------------------------
   Archivo generado desde src/diccionario_desastres.py.
   No editar a mano: cambiar el diccionario en Python y regenerarlo.
   ========================================================================= */

const DICCIONARIO_DESASTRES = {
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
  "Animal incident": "Incidente con animales"
};

const DICCIONARIO_SUBTIPOS = {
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
  "Worms infestation": "Infestación de gusanos"
};

const DICCIONARIO_REGIONES = {
  "Africa": "África",
  "Americas": "América",
  "Asia": "Asia",
  "Europe": "Europa",
  "Oceania": "Oceanía",
  "Sin dato": "Sin dato"
};

function traducirTipoDesastre(tipo) {
  if (!tipo) return tipo;
  return DICCIONARIO_DESASTRES[tipo] || tipo;
}

function traducirSubtipo(subtipo) {
  if (!subtipo) return subtipo;
  return DICCIONARIO_SUBTIPOS[subtipo] || traducirTipoDesastre(subtipo);
}

function traducirRegion(region) {
  if (!region) return region;
  return DICCIONARIO_REGIONES[region] || region;
}

window.DICCIONARIO_DESASTRES = DICCIONARIO_DESASTRES;
window.DICCIONARIO_SUBTIPOS = DICCIONARIO_SUBTIPOS;
window.DICCIONARIO_REGIONES = DICCIONARIO_REGIONES;
window.traducirTipoDesastre = traducirTipoDesastre;
window.traducirSubtipo = traducirSubtipo;
window.traducirRegion = traducirRegion;
