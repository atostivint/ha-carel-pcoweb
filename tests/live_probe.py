"""Sonde manuelle : lit le contrôleur réel avec le code de l'intégration.

    python tests/live_probe.py 192.168.59.230 [communaute]

Outil de diagnostic : lecture seule, une seule requête par étage.
"""

from __future__ import annotations

import asyncio
import importlib
import sys
import types
from pathlib import Path

PKG_DIR = Path(__file__).resolve().parents[1] / "custom_components" / "carel_pcoweb"
_pkg = types.ModuleType("carel_probe")
_pkg.__path__ = [str(PKG_DIR)]
sys.modules["carel_probe"] = _pkg
const = importlib.import_module("carel_probe.const")
client_mod = importlib.import_module("carel_probe.client")


async def main(host: str, community: str) -> int:
    cli = client_mod.CarelPcoWebClient(host, community)
    try:
        description, mac = await cli.async_probe()
    except client_mod.CarelPcoWebError as err:
        print(f"ECHEC : {err}")
        return 1
    print(f"Controleur  : {description}")
    print(f"Adresse MAC : {mac or 'inconnue'}")
    for tier in (const.TIER_FAST, const.TIER_SLOW):
        variables = const.variables_for_tier(tier)
        values = await cli.async_get(const.oids_for_tier(tier))
        print(f"\n--- etage {tier} ({len(variables)} variables, 1 requete) ---")
        for variable in variables:
            raw = values.get(variable.oid)
            value = variable.convert(raw)
            print(f"   {variable.name:<32} brut={str(raw):<12} -> {value}")
    return 0


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        raise SystemExit(2)
    raise SystemExit(asyncio.run(main(args[0], args[1] if len(args) > 1 else const.DEFAULT_COMMUNITY)))
