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
    assert const.VARIABLES_BY_KEY["heatpump_runtime"].convert("24265") == 24265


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
    assert const.VARIABLES_BY_KEY["circuit_pump"].is_on("1") is True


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


def test_registres_bruts_reintegres():
    """Les registres rendus au tableau de bord de diagnostic (15/10/2026).

    Ce sont les seize registres bruts qui alimentaient les cartes muettes :
    onze analogiques, le compteur de minutes et quatre digitaux. Les deux
    anciens `integer27`/`integer28` n'en font pas partie : c'étaient des
    doublons d'OID de la température extérieure et de la consigne.
    """
    lents = {v.key for v in const.variables_for_tier(const.TIER_SLOW)}
    attendus = {f"analog_{n}" for n in (8, 11, 14, 25, 26, 30, 32, 33, 34, 35, 36)}
    attendus |= {"integer_13", "digital_46", "digital_79", "digital_90", "digital_92"}
    assert attendus <= lents
    assert len(attendus) == 16
    # aucun ne doit voler un OID déjà utilisé
    oids = [const.VARIABLES_BY_KEY[k].oid for k in attendus]
    autres = [v.oid for v in const.VARIABLES if v.key not in attendus]
    assert not set(oids) & set(autres)


def test_conversion_registres_bruts():
    assert const.VARIABLES_BY_KEY["analog_8"].convert("123") == 12.3
    assert const.VARIABLES_BY_KEY["analog_36"].convert("-55") == -5.5
    assert const.VARIABLES_BY_KEY["integer_13"].convert("42") == 42
    assert const.VARIABLES_BY_KEY["integer_13"].unit == "min"
    assert const.VARIABLES_BY_KEY["digital_79"].is_on("1") is True
    assert const.VARIABLES_BY_KEY["digital_79"].is_on("0") is False
    assert const.VARIABLES_BY_KEY["digital_79"].binary is True
