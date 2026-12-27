#!/usr/bin/env python3
"""UPD-274: troca o material das pecas de poste/luminaria nos GLBs GF5 ja
bakeados para mat_poste escuro (o mat_esquadria lia branco no sol).
Uso: python tools/patch_glb_poste.py <arquivo.glb> [<arquivo.glb> ...]
     python tools/patch_glb_poste.py --dir data/gf5/cell_32_86/glb
So remapeia primitivas de nos poste_luz*/luminaria*/lampada_cabeca* (exceto
*lente*); caixilhos e demais pecas com mat_esquadria ficam intactos."""
import glob
import json
import os
import struct
import sys

POSTE_MAT = {
    "name": "mat_poste",
    "pbrMetallicRoughness": {
        "baseColorFactor": [0.012, 0.014, 0.018, 1.0],
        "metallicFactor": 0.4,
        "roughnessFactor": 0.55,
    },
}
PREFIXES = ("poste_luz", "luminaria", "lampada_cabeca")


def patch(path):
    data = open(path, "rb").read()
    if data[:4] != b"glTF":
        return 0
    off = 12
    json_obj = None
    bin_chunk = b""
    extra = []
    while off + 8 <= len(data):
        clen, ctype = struct.unpack_from("<I4s", data, off)
        chunk = data[off + 8:off + 8 + clen]
        if ctype == b"JSON":
            json_obj = json.loads(chunk.decode("utf-8"))
        elif ctype == b"BIN\x00":
            bin_chunk = chunk
        else:
            extra.append((ctype, chunk))
        off += 8 + clen
    if json_obj is None:
        return 0
    mats = json_obj.setdefault("materials", [])
    names = [m.get("name") for m in mats]
    targets = []
    for node in json_obj.get("nodes", []):
        nm = (node.get("name") or "").lower()
        if "mesh" in node and "lente" not in nm and nm.startswith(PREFIXES):
            targets.append(node["mesh"])
    changed = 0
    if targets:
        if "mat_poste" in names:
            mi_poste = names.index("mat_poste")
        else:
            mats.append(dict(POSTE_MAT))
            mi_poste = len(mats) - 1
        for mi in set(targets):
            for prim in json_obj["meshes"][mi].get("primitives", []):
                if prim.get("material") != mi_poste:
                    prim["material"] = mi_poste
                    changed += 1
    if not changed:
        return 0
    jb = json.dumps(json_obj, separators=(",", ":")).encode("utf-8")
    jb += b" " * ((4 - len(jb) % 4) % 4)
    bb = bin_chunk + b"\x00" * ((4 - len(bin_chunk) % 4) % 4)
    total = 12 + 8 + len(jb) + 8 + len(bb) + sum(8 + len(c) for _t, c in extra)
    out = struct.pack("<4sII", b"glTF", 2, total)
    out += struct.pack("<I4s", len(jb), b"JSON") + jb
    out += struct.pack("<I4s", len(bb), b"BIN\x00") + bb
    for t, c in extra:
        out += struct.pack("<I4s", len(c), t) + c
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(out)
    os.replace(tmp, path)
    return changed


def main():
    args = sys.argv[1:]
    files = []
    if "--dir" in args:
        i = args.index("--dir")
        files = sorted(glob.glob(os.path.join(args[i + 1], "*.glb")))
    else:
        files = args
    tot = 0
    for p in files:
        n = patch(p)
        if n:
            tot += n
            print("PATCH", p, "primitivas:", n)
    print("total primitivas remapeadas:", tot, "em", len(files), "arquivos")


if __name__ == "__main__":
    main()
