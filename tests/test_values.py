"""Tests de la logique pure (aucun accès réseau, aucun Home Assistant requis)."""

from __future__ import annotations

import asyncio
import importlib
import sys
import types
from pathlib import Path

PKG_DIR = Path(__file__).resolve().parents[1] / "custom_components" / "carel_pcoweb"
# On charge le composant comme un paquet isolé : __init__.py (qui importe Home Assistant) n'est pas exécuté.
_pkg = types.ModuleType("carel_under_test")
_pkg.__path__ = [str(PKG_DIR)]
sys.modules["carel_under_test"] = _pkg
const = importlib.import_module("carel_under_test.const")
client = importlib.import_module("carel_under_test.client")


def test_oids_et_cles_uniques():
    """Un OID = une variable : attrape les doublons du type other.integer28."""
    oids = [v.oid for v in const.VARIABLES]
    keys = [v.key for v in const.VARIABLES]
    assert len(set(oids)) == len(oids)
    assert len(set(keys)) == len(keys)
    assert all(o.startswith("1.3.6.1.") for o in oids)


def test_champ_de_lecture_par_defaut_et_lecture_seule():
    """Toutes les variables sont lisibles, aucune écriture n'existe."""
    assert const.variables_for_tier(const.TIER_FAST)
    assert const.variables_for_tier(const.TIER_SLOW)
    total = len(const.variables_for_tier(const.TIER_FAST)) + len(const.variables_for_tier(const.TIER_SLOW))
    assert total == len(const.VARIABLES)
    assert not hasattr(client.CarelPcoWebClient, "async_set")


def test_conversion_temperature():
    """Le contrôleur renvoie les températures multipliées par 10."""
    setpoint = const.VARIABLES_BY_KEY["circuit_setpoint"]
    assert setpoint.convert("180") == 18.0
    assert setpoint.convert("155") == 15.5
    assert setpoint.convert("-49") == -4.9


def test_conversion_compteurs():
    assert const.VARIABLES_BY_KEY["compressor_runtime"].convert("24978") == 24978
    assert const.VARIABLES_BY_KEY["heatingpump_runtime"].convert("24265") == 24265


def test_conversion_uptime_en_secondes():
    """sysUpTime est en centièmes de seconde."""
    uptime = const.VARIABLES_BY_KEY["controller_uptime"]
    assert uptime.convert("3114908200") == 31149082


def test_conversion_etats():
    assert const.VARIABLES_BY_KEY["mode"].convert("1") == "Auto"
    assert const.VARIABLES_BY_KEY["mode"].convert("4") == "Fuel"
    assert const.VARIABLES_BY_KEY["mode"].convert("9") is None


def test_valeur_absente():
    hp = const.VARIABLES_BY_KEY["highpressure"]
    assert hp.convert("No Such Instance currently exists at this OID") is None
    assert hp.convert(None) is None
    assert hp.convert("") is None


def test_etats_binaires():
    assert const.VARIABLES_BY_KEY["highpressure"].is_on("1") is True
    assert const.VARIABLES_BY_KEY["highpressure"].is_on("0") is False
    assert const.VARIABLES_BY_KEY["highpressure"].is_on(None) is None
    assert const.VARIABLES_BY_KEY["additional_pump"].is_on("1") is True


def test_decoupage_des_requetes():
    assert client.chunked(range(45), 20) == [list(range(20)), list(range(20, 40)), list(range(40, 45))]
    assert client.chunked([], 20) == [[]]


def test_agregation_des_lectures():
    """async_get regroupe les paquets et renvoie toutes les valeurs."""
    class FauxClient(client.CarelPcoWebClient):
        def __init__(self):  # pas de réseau
            super().__init__("127.0.0.1", "public")

        async def _async_get_group(self, oids):
            return {oid: str(len(oid)) for oid in oids}

    faux = FauxClient()
    oids = [f"1.3.6.1.4.1.9839.9.{i}.0" for i in range(45)]
    resultat = asyncio.run(faux.async_get(oids))
    assert len(resultat) == 45
    assert set(resultat) == set(oids)


def test_moteur_snmp_cree_une_seule_fois():
    """Un moteur par client : le construire par requête rescannerait les MIB.

    Mesure du 15/10/2026 : 38 accès disque à la construction d'un moteur
    pysnmp, 0 ensuite. Un moteur neuf à chaque lecture bloquait donc la
    boucle d'événements de Home Assistant à chaque cycle.
    """
    c = client.CarelPcoWebClient("127.0.0.1", "public")
    assert c._engine is None
    asyncio.run(c.async_setup())
    premier = c._engine
    assert premier is not None
    asyncio.run(c.async_setup())
    assert c._engine is premier


def test_aucune_resolution_de_mib_et_aucun_moteur_jetable():
    """Les OID sont numériques : pas de résolution de MIB, pas de moteur jetable."""
    source = (PKG_DIR / "client.py").read_text(encoding="utf-8")
    assert "lookupMib=False" in source
    assert "self._engine" in source
    assert "SnmpEngine()" not in source


def test_registres_identifies_par_la_liste_de_points():
    """Les registres que la liste de points officielle nomme (15/10/2026).

    Chaque adresse est vérifiée sur deux sources concordantes : la liste de
    points Dimplex 08/2023 (colonne WPM_H) et les pages HTML du plugin NWPM du
    régulateur (`h_outputs.html`, `h_inputs.html`), qui affichent le libellé
    allemand à côté de l'indice `var(0,TYPE,INDEX)` — même couple que le SNMP.
    """
    attendus = {
        # analogiques
        "hotwater_temperature": "1.3.6.1.4.1.9839.2.1.2.30.0",
        "return_temperature": "1.3.6.1.4.1.9839.2.1.2.29.0",
        "flow_temperature": "1.3.6.1.4.1.9839.2.1.2.31.0",
        "circuit2_setpoint": "1.3.6.1.4.1.9839.2.1.2.32.0",
        "circuit2_temperature": "1.3.6.1.4.1.9839.2.1.2.33.0",
        "circuit3_setpoint": "1.3.6.1.4.1.9839.2.1.2.34.0",
        "circuit3_temperature": "1.3.6.1.4.1.9839.2.1.2.35.0",
        "room_temperature": "1.3.6.1.4.1.9839.2.1.2.36.0",
        "heatingpump_runtime": "1.3.6.1.4.1.9839.2.1.2.68.0",
        # digitaux
        "compressor": "1.3.6.1.4.1.9839.2.1.1.80.0",
        "fan_primary_pump": "1.3.6.1.4.1.9839.2.1.1.82.0",
        "heating_pump": "1.3.6.1.4.1.9839.2.1.1.84.0",
        "additional_pump": "1.3.6.1.4.1.9839.2.1.1.88.0",
        "heating_pump_circuit2": "1.3.6.1.4.1.9839.2.1.1.90.0",
        "mixing_valve_circuit2": "1.3.6.1.4.1.9839.2.1.1.92.0",
    }
    for cle, oid in attendus.items():
        assert const.VARIABLES_BY_KEY[cle].oid == oid, cle


def test_registres_sans_libelle_conserves():
    """Six emplacements que les deux sources laissent sans nom.

    Ils restent exposés (tableau de bord de diagnostic) sous un nom descriptif :
    leur donner un nom métier inventerait une sémantique. La table des noms de
    ces variables appartient au projet pCO (EasyTools), pas aux documents
    Dimplex.
    """
    sans_nom = {"analog_8", "analog_11", "analog_25", "analog_26",
                "digital_46", "digital_79"}
    assert sans_nom <= set(const.VARIABLES_BY_KEY)
    for cle in sans_nom:
        assert "unlabelled" in const.VARIABLES_BY_KEY[cle].name, cle
        assert const.VARIABLES_BY_KEY[cle].tier == const.TIER_SLOW, cle


def test_conversion_registres_bruts():
    assert const.VARIABLES_BY_KEY["analog_8"].convert("123") == 12.3
    assert const.VARIABLES_BY_KEY["room_temperature"].convert("-55") == -5.5
    assert const.VARIABLES_BY_KEY["digital_79"].is_on("1") is True
    assert const.VARIABLES_BY_KEY["digital_79"].is_on("0") is False
    assert const.VARIABLES_BY_KEY["digital_79"].binary is True


def test_codes_etat_defaut_blocage():
    """Les trois registres de codes du WPM_H_55 : 2.1.2.13, .14 et .94."""
    etat = const.VARIABLES_BY_KEY["status_code"]
    defaut = const.VARIABLES_BY_KEY["fault_code"]
    blocage = const.VARIABLES_BY_KEY["lock_code"]
    assert etat.oid.endswith("2.14.0")
    assert defaut.oid.endswith("2.13.0")
    assert blocage.oid.endswith("2.94.0")
    assert etat.convert("0") == "Arrêt"
    assert etat.convert("4") == "PAC en marche — ECS"
    assert etat.convert("21") == "PAC en marche — dégivrage"
    assert defaut.convert("0") == "Aucun défaut"
    assert defaut.convert("7") == "Sonde extérieure — court-circuit ou rupture"
    assert blocage.convert("0") == "Aucun blocage"
    assert blocage.convert("7") == "Blocage réseau (EVU)"
    # un code absent de la table ne doit pas devenir un texte inventé
    assert etat.convert("99") is None
    assert defaut.convert("99") is None
    assert blocage.convert("99") is None
    # ce sont des capteurs à états : ni unité, ni statistique
    for variable in (etat, defaut, blocage):
        assert variable.unit is None
        assert variable.state_class is None
        assert variable.device_class == "enum"


def test_tables_de_codes_coherentes():
    """Chaque table ne contient que des libellés non vides."""
    for cle, taille in (("status_code", 30), ("fault_code", 19), ("lock_code", 8)):
        table = const.VARIABLES_BY_KEY[cle].enums
        assert len(table) == taille, cle
        assert all(isinstance(v, str) and v.strip() for v in table.values()), cle
    # les libellés sont uniques : un état ne peut pas en désigner deux
    assert len(set(const.STATUS_CODES.values())) == len(const.STATUS_CODES)


def test_etage_rapide_tient_dans_une_requete():
    """16 variables rapides : un seul GET groupé par cycle (paquet de 20)."""
    rapides = const.variables_for_tier(const.TIER_FAST)
    assert len(rapides) == 16
    assert len(rapides) <= 20
    cles = {v.key for v in rapides}
    assert {"status_code", "fault_code", "lock_code"} <= cles
    assert {"compressor", "heating_pump", "additional_pump"} <= cles


def test_migration_des_cles_renommees():
    """Chaque ancienne clé renommée désigne une variable qui existe aujourd'hui.

    L'ancienne clé ne doit plus être utilisée (sinon l'entité serait recréée) et
    aucune clé actuelle ne doit être visée deux fois (sinon la reprise sauterait
    une entité au second passage).
    """
    cles = {v.key for v in const.VARIABLES}
    assert const.RENAMED_KEYS
    for ancienne, actuelle in const.RENAMED_KEYS.items():
        assert ancienne not in cles, ancienne
        assert actuelle in cles, actuelle
    assert len(set(const.RENAMED_KEYS.values())) == len(const.RENAMED_KEYS)
