"""Tests de la logique pure (aucun accès réseau, aucun Home Assistant requis)."""

from __future__ import annotations

import asyncio
import importlib
import re
from datetime import datetime, timezone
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
    """Un OID = une variable, sauf alias déclaré : attrape les doublons d'OID.

    `other.integer28` était un doublon exact de `circuit_setpoint` (même OID, deux
    capteurs). Seul un alias inscrit dans `ALIASED_OIDS` — et justifié en commentaire —
    a le droit de faire exception.
    """
    oids = [v.oid for v in const.VARIABLES]
    keys = [v.key for v in const.VARIABLES]
    doublons = {o for o in oids if oids.count(o) > 1}
    assert doublons <= const.ALIASED_OIDS, doublons
    assert len(set(keys)) == len(keys)
    assert all(o.startswith("1.3.6.1.") for o in oids)


def test_requete_par_etage_sans_doublon():
    """Une requête groupée n'énumère jamais deux fois le même registre."""
    for tier in (const.TIER_FAST, const.TIER_SLOW):
        oids = const.oids_for_tier(tier)
        assert len(set(oids)) == len(oids), tier
        assert len(oids) == len({v.oid for v in const.variables_for_tier(tier)})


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


def test_entrees_et_sorties_numeriques_du_wpm_2006_plus():
    """Indice SNMP, borne de l'annexe A-XII, et sens de commutation (16/10/2026).

    Deux sources nomment chaque indice : la liste de points 08/2023 (§ 6.6 pour
    les entrées, § 6.7 pour les sorties, colonne `WPM_H`) et les pages
    `h_inputs.html` / `h_outputs.html` du régulateur lui-même. L'annexe A-XII du
    manuel WPM 2006/2007 donne la borne physique, et le § 6.3 le sens de
    commutation — c'est lui qui décide de `on_values`, sans quoi une entrée
    d'alarme se lit à l'envers.
    """
    attendus = {
        # clé : (indice, borne du bornier, valeur brute « surveillée »)
        "evu": ("56", "N1-J5-ID3", "1"),                       # ouvert = blocage
        "defrost_end_pressostat": ("55", "N1-J5-ID7", "0"),     # fermé = fin de dégivrage
        "compressor_motor_protection": ("60", "N1-J5-ID6", "1"),
        "fan_motor_protection": ("61", "N1-J5-ID5", "1"),
        "external_lock": ("63", "N1-J5-ID4", "1"),
        "lowpressure": ("53", "N1-J8-ID14", "1"),
        "highpressure": ("54", "N1-J8-ID13", "1"),
        "compressor": ("80", "N1-J12-NO1", "1"),
        "mixing_valve_generator2_open": ("86", "N1-J14-NO7", "1"),
        "mixing_valve_generator2_close": ("87", "N1-J15-NO8", "1"),
    }
    for cle, (index, borne, allume) in attendus.items():
        variable = const.VARIABLES_BY_KEY[cle]
        assert variable.oid == f"1.3.6.1.4.1.9839.2.1.1.{index}.0", cle
        assert variable.on_values == (allume,), cle
        assert const.TERMINALS[index][0] == borne, cle
    # le sens de commutation se vérifie dans le résultat, pas seulement en commentaire
    fin_degivrage = const.VARIABLES_BY_KEY["defrost_end_pressostat"]
    assert fin_degivrage.is_on("0") is True   # contact fermé : dégivrage terminé
    assert fin_degivrage.is_on("1") is False  # contact ouvert : pas en fin de dégivrage
    assert const.VARIABLES_BY_KEY["compressor_motor_protection"].is_on("1") is True
    assert const.VARIABLES_BY_KEY["external_lock"].is_on("1") is True


def test_fonctions_non_installees_non_exposees():
    """Un registre conditionné à une configuration absente ne devient pas une entité.

    Ces fonctions (thermostat ECS, piscine, antigel, contrôle du débit réservé aux
    PAC eau, gaz chaud, point de rosée, basse pression eau glycolée, thermoplongeur,
    piscine, rafraîchissement, variante N2 du WPM 2006 R) ne sont pas installées —
    et elles lisent 1 à l'état flottant : les exposer produirait de fausses alarmes.
    """
    ecartes = {"57", "58", "59", "62", "64", "65", "66", "85", "89",
               "91", "93", "94", "95", "96", "97", "98", "99"}
    exposes = set()
    for variable in const.VARIABLES:
        trouve = re.search(r"\.9839\.2\.1\.1\.(\d+)\.0$", variable.oid)
        if trouve:
            exposes.add(trouve.group(1))
    assert not (ecartes & exposes), sorted(ecartes & exposes)


def test_tout_registre_numerique_nomme_a_une_borne():
    """Un registre numérique nommé doit avoir sa borne documentée.

    Le bornier est la seule donnée qui dise *où* le régulateur agit : un registre
    nommé sans borne est un nom sans câblage. Seuls les emplacements que personne
    ne nomme y échappent (`digital_46`, `digital_79`).
    """
    sans_borne = []
    for variable in const.VARIABLES:
        trouve = re.search(r"\.9839\.2\.1\.1\.(\d+)\.0$", variable.oid)
        if not trouve or "unlabelled" in variable.name:
            continue
        if trouve.group(1) not in const.TERMINALS:
            sans_borne.append(variable.key)
    assert sans_borne == [], sans_borne
    # le bornier ne documente que des indices de la table 1
    assert all(i.isdigit() for i in const.TERMINALS)


def test_instant_de_demarrage_du_controleur():
    """Le controleur publie une DUREE de fonctionnement ; l'integration en fait une DATE.

    « 31 200 000 s » ne dit rien a personne, « demarre le ... » si. Les deux capteurs lisent
    le meme registre (sysUpTime, en centiemes de seconde) : la duree brute d'un cote,
    l'instant calcule de l'autre.
    """
    duree = const.VARIABLES_BY_KEY["controller_uptime"]
    demarre = const.VARIABLES_BY_KEY["controller_started"]
    assert demarre.oid == duree.oid
    assert demarre.device_class == "timestamp"
    assert demarre.state_class is None and demarre.unit is None  # une date ne s'agrege pas
    assert duree.convert("3120000000") == 31200000               # la duree reste un nombre
    valeur = demarre.convert("3120000000")
    assert isinstance(valeur, datetime) and valeur.tzinfo is not None
    age = (datetime.now(timezone.utc) - valeur).total_seconds()
    assert abs(age - 31200000) <= 5, age
    # une lecture absente ne doit pas fabriquer une date
    assert demarre.convert("") is None
    assert demarre.convert("No Such Instance currently exists at this OID") is None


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
