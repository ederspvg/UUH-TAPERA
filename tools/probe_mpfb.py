#!/usr/bin/env python3
"""Sonda temporaria (apagar apos uso): tenta habilitar o MPFB e checa HumanService/assets."""
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_characters as gen

for ext in ("bl_ext.blender_org.mpfb", "bl_ext.user_default.mpfb", "mpfb"):
    try:
        bpy.ops.preferences.addon_enable(module=ext)
        print("[MPFB-PROBE] addon_enable OK:", ext)
    except Exception as ex:
        print("[MPFB-PROBE] addon_enable falhou:", ext, "->", ex)

HS = gen.dynamic_import_mpfb("mpfb.services.humanservice", "HumanService")
print("[MPFB-PROBE] HumanService:", HS)
AS = gen.dynamic_import_mpfb("mpfb.services.assetservice", "AssetService")
print("[MPFB-PROBE] AssetService:", AS)
if AS is not None:
    try:
        roots = AS.get_asset_roots() if hasattr(AS, "get_asset_roots") else "n/a"
        print("[MPFB-PROBE] asset roots:", roots)
    except Exception as ex:
        print("[MPFB-PROBE] roots err:", ex)
    try:
        clothes = AS.list_assets("clothes") if hasattr(AS, "list_assets") else []
        print("[MPFB-PROBE] clothes count:", len(clothes) if clothes else 0)
    except Exception as ex:
        print("[MPFB-PROBE] list err:", ex)
print("[MPFB-PROBE DONE]")
