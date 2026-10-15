"""Constantes et table des variables de l'intégration Carel pCOWeb (Dimplex).

Toutes les adresses de ce fichier ont été vérifiées en lecture sur le contrôleur
réel (Carel pCOWeb, OID entreprise 9839) le 15/10/2026, via la communauté `public`
en lecture seule. Aucune écriture n'est implémentée dans cette version.

D'où viennent les libellés
--------------------------
Deux sources concordantes quand elles existent :

* la liste de points officielle Dimplex / Glen Dimplex « Modbus RTU Anbindung »,
  édition 08/2023 (colonne `WPM_H`), valable pour les régulateurs WPM à partir de
  la version H50 — le contrôleur de cette installation tourne en `WPM_H_55` ;
* les pages HTML du plugin web NWPM du régulateur lui-même (`h_outputs.html`,
  `h_inputs.html`), qui affichent chaque variable avec son libellé allemand à côté
  de son indice (`var(0,TYPE,INDEX)`, mêmes indices que la table SNMP).

Un registre que les deux sources laissent sans libellé garde un nom descriptif
(« sans libellé ») : c'est un choix, pas un oubli. Voir `DECISIONS.md` (§ 4 et § 10).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

DOMAIN = "carel_pcoweb"
NAME = "Carel pCOWeb"
MANUFACTURER = "Carel"
MODEL = "pCOWeb (CAREL PCOETH)"

# --- Configuration ---------------------------------------------------------
CONF_HOST = "host"
CONF_PORT = "port"
CONF_COMMUNITY = "community"
CONF_SCAN_FAST = "scan_interval_fast"
CONF_SCAN_SLOW = "scan_interval_slow"
CONF_SYS_DESCR = "sys_descr"

DEFAULT_PORT = 161
# Communauté RO du contrôleur : elle ne permet aucune écriture.
DEFAULT_COMMUNITY = "public"
DEFAULT_SCAN_FAST = 30
DEFAULT_SCAN_SLOW = 300
# Plancher volontaire : la carte est un ARM 16 Mo. Mesure du 15/10/2026 :
# ~10-15 ms de CPU par variable, indépendamment du regroupement des requêtes.
MIN_SCAN_FAST = 10

# --- OID d'identité -------------------------------------------------------
OID_SYS_DESCR = "1.3.6.1.2.1.1.1.0"
OID_SYS_UPTIME = "1.3.6.1.2.1.1.3.0"
OID_IF_PHYS_ADDRESS = "1.3.6.1.2.1.2.2.1.6"
# Registre connu (température circuit) : sert à reconnaître un pCOWeb.
OID_CAREL_PROBE = "1.3.6.1.4.1.9839.2.1.2.29.0"

TIER_FAST = "fast"
TIER_SLOW = "slow"

# --- Codes du régulateur (WPM_H_55) ---------------------------------------
# Trois registres analogiques portent un code numérique. Chaque table est
# transcrite depuis la colonne `WPM_H` de la liste de points 08/2023, complétée
# par le document « Datenpunktliste » du régulateur (§ 5.5.1 à 5.5.3).
# Le libellé allemand d'origine est conservé en commentaire pour pouvoir
# remonter à la source.
STATUS_CODES: dict[str, str] = {
    "0": "Arrêt",  # Aus
    "1": "PAC en marche — chauffage",  # Wärmepumpe Ein Heizen
    # La liste de points donne le même texte pour 1 et 2 ; le code 2 existe
    # comme variante distincte dans la table H_55.
    "2": "PAC en marche — chauffage (variante 2)",
    "3": "PAC en marche — piscine",  # Wärmepumpe Ein Schwimmbad
    "4": "PAC en marche — ECS",  # Wärmepumpe Ein Warmwasser
    "5": "Chauffage + 2ᵉ générateur",  # + 2.Wärmeerzeuger
    "6": "Piscine + 2ᵉ générateur",
    "7": "ECS + 2ᵉ générateur",
    "8": "Pré-marche pompe primaire",  # Primärpumpenvorlauf
    "9": "Ringage chauffage",  # Heizung Spülen
    "10": "Blocage (voir code de blocage)",  # Sperre
    "11": "Limite de service basse",  # Untere Einsatzgrenze
    "12": "Seuil basse pression",  # Niederdruckgrenze
    "13": "Coupure basse pression",  # Niederdruckabschaltung
    "14": "Sécurité haute pression",  # Hochdrucksicherung
    "15": "Anti-cyclage",  # Schaltspielsperre
    "16": "Temps d'arrêt minimal",  # Mindeststandzeit
    "17": "Charge réseau (EVU)",  # Netzbelastung
    "18": "Surveillance du débit",  # Durchflussüberwachung
    "19": "2ᵉ générateur seul",  # 2.Wärmeerzeuger
    "20": "Basse pression eau glycolée",  # Niederdruck Sole
    "21": "PAC en marche — dégivrage",  # Wärmepumpe Ein Abtauen
    "22": "Limite de service haute",  # Obere Einsatzgrenze
    "23": "Blocage externe",  # Sperre Extern
    "24": "Mode rafraîchissement",  # Betriebsmodus Kühlung
    "25": "Protection antigel froid",  # Frostschutz Kälte
    "26": "Limite de départ",  # Vorlaufgrenze
    "27": "Garde point de rosée",  # Taupunktwächter
    "28": "Point de rosée",  # Taupunkt
    "29": "Rafraîchissement passif",  # Kühlen passiv
}

FAULT_CODES: dict[str, str] = {
    "0": "Aucun défaut",  # kein Fehler
    "3": "Charge compresseur",  # Last Verdichter
    "4": "Codage",  # Codierung
    "5": "Basse pression",  # Niederdruck
    "6": "Protection antigel",  # Frostschutz
    "7": "Sonde extérieure — court-circuit ou rupture",
    "8": "Sonde retour — court-circuit ou rupture",
    "9": "Sonde ECS — court-circuit ou rupture",
    "10": "Sonde antigel — court-circuit ou rupture",
    "11": "Sonde circuit 2 — court-circuit ou rupture",
    "12": "Sonde protection gel — court-circuit ou rupture",
    "13": "Basse pression eau glycolée",  # Niederdruck Sole
    "14": "Protection moteur primaire",  # Motorschutz Primär
    "15": "Débit",  # Durchfluss
    "16": "Eau chaude sanitaire",  # Warmwasser
    "17": "Haute pression",  # Hochdruck
    "19": "Thermostat gaz chaud",  # Heissgasthermostat
    "20": "Limite de service rafraîchissement",  # Einsatzgrenze Kühlung
    "23": "Écart de température",  # Temperatur Differenz
}

LOCK_CODES: dict[str, str] = {
    # La liste de points ne nomme pas la valeur 0 (comme pour les deux tables
    # ci-dessus, où 0 = « rien ») : 1 à 7 sont nommées, 0 signifie aucun blocage.
    "0": "Aucun blocage",
    "1": "Température extérieure",  # Außentemperatur
    "2": "Bivalent alternatif",  # Bivalent-Alternativ
    "3": "Bivalent régénératif",  # Bivalent-Regenerativ
    "4": "Retour",  # Rücklauf
    "5": "ECS",  # Warmwasser
    "6": "Contrôle système",  # Systemkontrolle
    "7": "Blocage réseau (EVU)",  # EVU-Sperre
}


@dataclass(frozen=True)
class CarelVariable:
    """Une variable du contrôleur, avec sa conversion en valeur Home Assistant."""

    key: str
    oid: str
    name: str
    tier: str = TIER_FAST
    scale: float = 1.0
    unit: str | None = None
    device_class: str | None = None
    state_class: str | None = None
    binary: bool = False
    binary_class: str | None = None
    # Valeur brute considérée comme "allumée" (binary_sensor).
    on_values: tuple[str, ...] = ("1",)
    # Correspondance brute -> texte (capteurs à états).
    enums: dict[str, str] = field(default_factory=dict)

    def convert(self, raw: Any) -> float | int | str | None:
        """Convertit la valeur brute lue sur le contrôleur."""
        if raw is None:
            return None
        text = str(raw).strip()
        if not text:
            return None
        if text in ("No Such Instance currently exists at this OID",
                    "No Such Object currently exists at this OID",
                    "No Such Instance", "No Such Object"):
            return None
        if self.enums:
            return self.enums.get(text)
        try:
            number = float(text) * self.scale
        except ValueError:
            return None
        if self.scale == 0.1:
            return round(number, 1)
        if self.scale in (1.0, 0.01):
            return int(round(number))
        return round(number, 3)

    def is_on(self, raw: Any) -> bool | None:
        """État logique d'un binary_sensor."""
        if raw is None:
            return None
        return str(raw).strip() in self.on_values


def _v(key, oid, name, **kwargs) -> CarelVariable:
    return CarelVariable(key=key, oid=oid, name=name, **kwargs)


# --- Table des variables (vérifiée sur le contrôleur le 15/10/2026) --------
# Table "ang" (analogique, 1.3.6.1.4.1.9839.2.1.2) : températures stockées x10.
# Table "dig" (digital,   1.3.6.1.4.1.9839.2.1.1) : 0/1 (0 = repos, 1 = marche).
# Table "int" (entier,    1.3.6.1.4.1.9839.2.1.3) : modes et consignes.
#
# Les codes d'état / défaut / blocage (2.1.2.13, .14 et .94) sont dans l'étage
# rapide : ce sont les trois valeurs qui expliquent ce que fait la machine à
# l'instant présent, et elles ne coûtent aucune requête supplémentaire (les
# seize variables rapides tiennent dans un seul GET groupé).
VARIABLES: tuple[CarelVariable, ...] = (
    _v("outside_temperature", "1.3.6.1.4.1.9839.2.1.2.27.0", "Outside temperature",
       scale=0.1, unit="\u00b0C", device_class="temperature", state_class="measurement"),
    _v("circuit_setpoint", "1.3.6.1.4.1.9839.2.1.2.28.0", "Heating circuit 1 return setpoint",
       scale=0.1, unit="\u00b0C", device_class="temperature", state_class="measurement"),
    _v("return_temperature", "1.3.6.1.4.1.9839.2.1.2.29.0", "Heating circuit 1 return temperature (R2)",
       scale=0.1, unit="\u00b0C", device_class="temperature", state_class="measurement"),
    _v("flow_temperature", "1.3.6.1.4.1.9839.2.1.2.31.0", "Heat pump flow temperature (R9)",
       scale=0.1, unit="\u00b0C", device_class="temperature", state_class="measurement"),
    _v("mode", "1.3.6.1.4.1.9839.2.1.3.6.0", "Operating mode",
       device_class="enum",
       enums={"0": "Summer", "1": "Auto", "2": "Vacations", "3": "Party", "4": "Fuel"}),
    _v("status_code", "1.3.6.1.4.1.9839.2.1.2.14.0", "Status code",
       device_class="enum", enums=STATUS_CODES),
    _v("fault_code", "1.3.6.1.4.1.9839.2.1.2.13.0", "Fault code",
       device_class="enum", enums=FAULT_CODES),
    _v("lock_code", "1.3.6.1.4.1.9839.2.1.2.94.0", "Lock code",
       device_class="enum", enums=LOCK_CODES),
    _v("compressor", "1.3.6.1.4.1.9839.2.1.1.80.0", "Compressor 1 running", binary=True,
       binary_class="running", enums={"0": "off", "1": "on"}),
    _v("fan_primary_pump", "1.3.6.1.4.1.9839.2.1.1.82.0", "Fan / primary pump (M11)", binary=True,
       binary_class="running", enums={"0": "off", "1": "on"}),
    _v("heating_pump", "1.3.6.1.4.1.9839.2.1.1.84.0", "Heating pump (M13)", binary=True,
       binary_class="running", enums={"0": "off", "1": "on"}),
    _v("additional_pump", "1.3.6.1.4.1.9839.2.1.1.88.0", "Additional circulator (M16)", binary=True,
       binary_class="running", enums={"0": "off", "1": "on"}),
    _v("fuelbackup", "1.3.6.1.4.1.9839.2.1.1.83.0", "Fuel backup heater", binary=True,
       binary_class="running", enums={"0": "off", "1": "on"}),
    _v("highpressure", "1.3.6.1.4.1.9839.2.1.1.54.0", "High pressure alarm", binary=True,
       binary_class="problem", enums={"0": "OK", "1": "ALARM"}),
    _v("lowpressure", "1.3.6.1.4.1.9839.2.1.1.53.0", "Low pressure alarm", binary=True,
       binary_class="problem", enums={"0": "OK", "1": "ALARM"}),
    _v("evu", "1.3.6.1.4.1.9839.2.1.1.56.0", "Utility lock (EVU)", binary=True, enums={"0": "no", "1": "yes"}),

    # --- Compteurs d'heures et valeurs lentes ------------------------------
    _v("compressor_runtime", "1.3.6.1.4.1.9839.2.1.2.64.0", "Compressor runtime",
       tier=TIER_SLOW, unit="h", state_class="total_increasing"),
    # 2.1.2.66 = même sortie M11 vue en heures (voir `fan_primary_pump`) :
    # le libellé d'origine est conservé, la page h_outputs.html du plugin NWPM
    # le nomme « Ventilator/Primärpumpe ».
    _v("fan_runtime", "1.3.6.1.4.1.9839.2.1.2.66.0", "Fan runtime",
       tier=TIER_SLOW, unit="h", state_class="total_increasing"),
    _v("fuelbackup_runtime", "1.3.6.1.4.1.9839.2.1.2.67.0", "Fuel backup runtime",
       tier=TIER_SLOW, unit="h", state_class="total_increasing"),
    # 2.1.2.68 = Heizungspumpe (M13) : ce n'est pas la pompe à chaleur
    # (le compresseur est compté en 2.1.2.64), c'est la pompe de chauffage.
    _v("heatingpump_runtime", "1.3.6.1.4.1.9839.2.1.2.68.0", "Heating pump runtime (M13)",
       tier=TIER_SLOW, unit="h", state_class="total_increasing"),
    _v("controller_uptime", OID_SYS_UPTIME, "Controller uptime", tier=TIER_SLOW,
       scale=0.01, unit="s", device_class="duration", state_class="total_increasing"),

    # --- Registres identifiés par la liste de points 08/2023 ----------------
    # Ces registres alimentaient le tableau de bord de diagnostic sous le nom
    # « Entrée analogique NN ». La liste de points officielle leur donne un nom
    # précis : ils reprennent ici ce nom, avec la sonde d'origine entre
    # parenthèses. Les valeurs franchement négatives (≈ −49 °C) signalent une
    # sonde non raccordée, pas une panne du contrôleur.
    _v("hotwater_temperature", "1.3.6.1.4.1.9839.2.1.2.30.0", "Hot water temperature (R3)",
       tier=TIER_SLOW, scale=0.1, unit="\u00b0C", device_class="temperature",
       state_class="measurement"),
    _v("circuit2_setpoint", "1.3.6.1.4.1.9839.2.1.2.32.0", "Heating circuit 2 setpoint",
       tier=TIER_SLOW, scale=0.1, unit="\u00b0C", device_class="temperature",
       state_class="measurement"),
    _v("circuit2_temperature", "1.3.6.1.4.1.9839.2.1.2.33.0", "Heating circuit 2 temperature (R5)",
       tier=TIER_SLOW, scale=0.1, unit="\u00b0C", device_class="temperature",
       state_class="measurement"),
    _v("circuit3_setpoint", "1.3.6.1.4.1.9839.2.1.2.34.0", "Heating circuit 3 setpoint",
       tier=TIER_SLOW, scale=0.1, unit="\u00b0C", device_class="temperature",
       state_class="measurement"),
    _v("circuit3_temperature", "1.3.6.1.4.1.9839.2.1.2.35.0", "Heating circuit 3 temperature (R13)",
       tier=TIER_SLOW, scale=0.1, unit="\u00b0C", device_class="temperature",
       state_class="measurement"),
    _v("room_temperature", "1.3.6.1.4.1.9839.2.1.2.36.0", "Room temperature (RT/RTH Econ)",
       tier=TIER_SLOW, scale=0.1, unit="\u00b0C", device_class="temperature",
       state_class="measurement"),
    _v("heating_pump_circuit2", "1.3.6.1.4.1.9839.2.1.1.90.0", "Heating pump circuit 2 (M15)",
       tier=TIER_SLOW, binary=True, binary_class="running", enums={"0": "off", "1": "on"}),
    # M22 : 91 = ouverture, 92 = fermeture (page h_outputs.html du plugin NWPM).
    _v("mixing_valve_circuit2", "1.3.6.1.4.1.9839.2.1.1.92.0", "Mixing valve circuit 2 — closing (M22)",
       tier=TIER_SLOW, binary=True, enums={"0": "off", "1": "on"}),

    # --- Registres sans libellé dans les deux sources -----------------------
    # Ni la liste de points 08/2023 ni les pages du plugin NWPM ne nomment ces
    # emplacements pour WPM_H_55 : la table des noms appartient au projet pCO
    # (EasyTools). Le nom reste donc descriptif, et ne prétend rien de plus.
    # Coût : étage lent, un seul GET groupé toutes les 5 min pour ces six.
    # Attention : 2.1.2.27.0 (température extérieure) et 2.1.2.28.0 (consigne)
    # sont déjà ci-dessus ; l'ancien YAML les reprenait sous les noms
    # `integer27` et `integer28`, un doublon d'OID qui n'existe plus.
    _v("analog_8", "1.3.6.1.4.1.9839.2.1.2.8.0", "Analog input 8 (unlabelled)",
       tier=TIER_SLOW, scale=0.1, state_class="measurement"),
    _v("analog_11", "1.3.6.1.4.1.9839.2.1.2.11.0", "Analog input 11 (unlabelled)",
       tier=TIER_SLOW, scale=0.1, state_class="measurement"),
    _v("analog_25", "1.3.6.1.4.1.9839.2.1.2.25.0", "Analog input 25 (unlabelled)",
       tier=TIER_SLOW, scale=0.1, state_class="measurement"),
    _v("analog_26", "1.3.6.1.4.1.9839.2.1.2.26.0", "Analog input 26 (unlabelled)",
       tier=TIER_SLOW, scale=0.1, state_class="measurement"),
    _v("digital_46", "1.3.6.1.4.1.9839.2.1.1.46.0", "Digital 46 (unlabelled)",
       tier=TIER_SLOW, binary=True, enums={"0": "off", "1": "on"}),
    _v("digital_79", "1.3.6.1.4.1.9839.2.1.1.79.0", "Digital 79 (unlabelled)",
       tier=TIER_SLOW, binary=True, enums={"0": "off", "1": "on"}),
)

VARIABLES_BY_KEY: dict[str, CarelVariable] = {v.key: v for v in VARIABLES}
VARIABLES_BY_OID: dict[str, CarelVariable] = {v.oid: v for v in VARIABLES}

# Anciennes clés → clés actuelles (renommages de la 0.3.0).
#
# Renommer une clé change l'identifiant interne de l'entité (`unique_id`), et
# Home Assistant crée alors une entité en double : l'ancienne reste inscrite au
# registre sans plus être alimentée, et son historique reste attaché à elle.
# `_async_migrate_renamed_entities()` (§ __init__.py) réutilise donc l'entité
# existante : elle lui donne la clé actuelle et garde son `entity_id`, donc son
# historique. Voir DECISIONS.md § 10.
RENAMED_KEYS: dict[str, str] = {
    "heatpump": "fan_primary_pump",
    "circuit_pump": "additional_pump",
    "digital_90": "heating_pump_circuit2",
    "digital_92": "mixing_valve_circuit2",
    "integer_13": "fault_code",
    "analog_14": "status_code",
    "circuit_temperature": "return_temperature",
    "analog_30": "hotwater_temperature",
    "heatpump_temperature": "flow_temperature",
    "analog_32": "circuit2_setpoint",
    "analog_33": "circuit2_temperature",
    "analog_34": "circuit3_setpoint",
    "analog_35": "circuit3_temperature",
    "analog_36": "room_temperature",
    "heatpump_runtime": "heatingpump_runtime",
}


def variables_for_tier(tier: str) -> tuple[CarelVariable, ...]:
    """Variables d'un étage de rafraîchissement."""
    return tuple(v for v in VARIABLES if v.tier == tier)


def oids_for_tier(tier: str) -> list[str]:
    """Liste d'OID d'un étage, dans un ordre stable."""
    return [v.oid for v in variables_for_tier(tier)]
