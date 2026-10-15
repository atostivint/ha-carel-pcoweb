"""Constantes et table des variables de l'intégration Carel pCOWeb (Dimplex).

Toutes les adresses de ce fichier ont été vérifiées en lecture sur le contrôleur
réel (Carel pCOWeb, OID entreprise 9839) le 15/10/2026, via la communauté `public`
en lecture seule. Aucune écriture n'est implémentée dans cette version.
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
# Table "dig" (digital,   1.3.6.1.4.1.9839.2.1.1) : 0/1.
# Table "int" (entier,    1.3.6.1.4.1.9839.2.1.3) : modes et consignes.
VARIABLES: tuple[CarelVariable, ...] = (
    _v("outside_temperature", "1.3.6.1.4.1.9839.2.1.2.27.0", "Outside temperature",
       scale=0.1, unit="\u00b0C", device_class="temperature", state_class="measurement"),
    _v("circuit_setpoint", "1.3.6.1.4.1.9839.2.1.2.28.0", "Heating circuit setpoint",
       scale=0.1, unit="\u00b0C", device_class="temperature", state_class="measurement"),
    _v("circuit_temperature", "1.3.6.1.4.1.9839.2.1.2.29.0", "Heating circuit temperature",
       scale=0.1, unit="\u00b0C", device_class="temperature", state_class="measurement"),
    _v("heatpump_temperature", "1.3.6.1.4.1.9839.2.1.2.31.0", "Heat pump temperature",
       scale=0.1, unit="\u00b0C", device_class="temperature", state_class="measurement"),
    _v("mode", "1.3.6.1.4.1.9839.2.1.3.6.0", "Operating mode",
       device_class="enum",
       enums={"0": "Summer", "1": "Auto", "2": "Vacations", "3": "Party", "4": "Fuel"}),
    _v("heatpump", "1.3.6.1.4.1.9839.2.1.1.82.0", "Heat pump", binary=True, binary_class="running",
       enums={"0": "off", "1": "on"}),
    _v("circuit_pump", "1.3.6.1.4.1.9839.2.1.1.88.0", "Heating circuit pump", binary=True,
       binary_class="running", enums={"0": "off", "1": "on"}),
    _v("fuelbackup", "1.3.6.1.4.1.9839.2.1.1.83.0", "Fuel backup heater", binary=True,
       binary_class="running", enums={"0": "off", "1": "on"}),
    _v("highpressure", "1.3.6.1.4.1.9839.2.1.1.54.0", "High pressure alarm", binary=True,
       binary_class="problem", enums={"0": "OK", "1": "ALARM"}),
    _v("lowpressure", "1.3.6.1.4.1.9839.2.1.1.53.0", "Low pressure alarm", binary=True,
       binary_class="problem", enums={"0": "OK", "1": "ALARM"}),
    _v("evu", "1.3.6.1.4.1.9839.2.1.1.56.0", "Utility lock (EVU)", binary=True, enums={"0": "no", "1": "yes"}),
    _v("compressor_runtime", "1.3.6.1.4.1.9839.2.1.2.64.0", "Compressor runtime",
       tier=TIER_SLOW, unit="h", state_class="total_increasing"),
    _v("fan_runtime", "1.3.6.1.4.1.9839.2.1.2.66.0", "Fan runtime",
       tier=TIER_SLOW, unit="h", state_class="total_increasing"),
    _v("fuelbackup_runtime", "1.3.6.1.4.1.9839.2.1.2.67.0", "Fuel backup runtime",
       tier=TIER_SLOW, unit="h", state_class="total_increasing"),
    _v("heatpump_runtime", "1.3.6.1.4.1.9839.2.1.2.68.0", "Heat pump runtime",
       tier=TIER_SLOW, unit="h", state_class="total_increasing"),
    _v("controller_uptime", OID_SYS_UPTIME, "Controller uptime", tier=TIER_SLOW,
       scale=0.01, unit="s", device_class="duration", state_class="total_increasing"),

    # --- Registres bruts, pour le tableau de bord de diagnostic ------------
    # Série issue du contrôleur lui-même, remise à disposition après la
    # réduction du nombre de capteurs. Ce sont des variables du projet pCO
    # dont la table des noms appartient à EasyTools : les libellés restent
    # donc descriptifs (index dans la table), pas sémantiques.
    # Coût : étage lent, un seul GET groupé toutes les 5 min pour les seize.
    # Attention : 2.1.2.27.0 (température extérieure) et 2.1.2.28.0 (consigne
    # de circuit) sont déjà ci-dessus ; l'ancien YAML les reprenait sous les
    # noms `integer27` et `integer28`, un doublon d'OID qui n'existe plus.
    # La table `ang` stocke ses valeurs multipliées par 10 (d'où scale=0.1).
    _v("analog_8", "1.3.6.1.4.1.9839.2.1.2.8.0", "Analog input 8",
       tier=TIER_SLOW, scale=0.1, state_class="measurement"),
    _v("analog_11", "1.3.6.1.4.1.9839.2.1.2.11.0", "Analog input 11",
       tier=TIER_SLOW, scale=0.1, state_class="measurement"),
    _v("analog_14", "1.3.6.1.4.1.9839.2.1.2.14.0", "Analog input 14",
       tier=TIER_SLOW, scale=0.1, state_class="measurement"),
    _v("analog_25", "1.3.6.1.4.1.9839.2.1.2.25.0", "Analog input 25",
       tier=TIER_SLOW, scale=0.1, state_class="measurement"),
    _v("analog_26", "1.3.6.1.4.1.9839.2.1.2.26.0", "Analog input 26",
       tier=TIER_SLOW, scale=0.1, state_class="measurement"),
    _v("analog_30", "1.3.6.1.4.1.9839.2.1.2.30.0", "Analog input 30",
       tier=TIER_SLOW, scale=0.1, state_class="measurement"),
    _v("analog_32", "1.3.6.1.4.1.9839.2.1.2.32.0", "Analog input 32",
       tier=TIER_SLOW, scale=0.1, state_class="measurement"),
    _v("analog_33", "1.3.6.1.4.1.9839.2.1.2.33.0", "Analog input 33",
       tier=TIER_SLOW, scale=0.1, state_class="measurement"),
    _v("analog_34", "1.3.6.1.4.1.9839.2.1.2.34.0", "Analog input 34",
       tier=TIER_SLOW, scale=0.1, state_class="measurement"),
    _v("analog_35", "1.3.6.1.4.1.9839.2.1.2.35.0", "Analog input 35",
       tier=TIER_SLOW, scale=0.1, state_class="measurement"),
    _v("analog_36", "1.3.6.1.4.1.9839.2.1.2.36.0", "Analog input 36",
       tier=TIER_SLOW, scale=0.1, state_class="measurement"),
    _v("integer_13", "1.3.6.1.4.1.9839.2.1.2.13.0", "Integer 13 (minutes)",
       tier=TIER_SLOW, unit="min", state_class="measurement"),
    _v("digital_46", "1.3.6.1.4.1.9839.2.1.1.46.0", "Digital 46",
       tier=TIER_SLOW, binary=True, enums={"0": "off", "1": "on"}),
    _v("digital_79", "1.3.6.1.4.1.9839.2.1.1.79.0", "Digital 79",
       tier=TIER_SLOW, binary=True, enums={"0": "off", "1": "on"}),
    _v("digital_90", "1.3.6.1.4.1.9839.2.1.1.90.0", "Digital 90",
       tier=TIER_SLOW, binary=True, enums={"0": "off", "1": "on"}),
    _v("digital_92", "1.3.6.1.4.1.9839.2.1.1.92.0", "Digital 92",
       tier=TIER_SLOW, binary=True, enums={"0": "off", "1": "on"}),
)

VARIABLES_BY_KEY: dict[str, CarelVariable] = {v.key: v for v in VARIABLES}
VARIABLES_BY_OID: dict[str, CarelVariable] = {v.oid: v for v in VARIABLES}


def variables_for_tier(tier: str) -> tuple[CarelVariable, ...]:
    """Variables d'un étage de rafraîchissement."""
    return tuple(v for v in VARIABLES if v.tier == tier)


def oids_for_tier(tier: str) -> list[str]:
    """Liste d'OID d'un étage, dans un ordre stable."""
    return [v.oid for v in variables_for_tier(tier)]
