#!/usr/bin/env python3
"""
tools/goblin_glb_patch.py — pos-processa GLBs do GoblinConstructor (UPD-094).

O exportador glTF do Blender 5.3 grava os materiais alpha (blend CLIP/HASHED)
como alphaMode=BLEND, e o renderer gl_compatibility os renderiza opacos
(fundo preto da textura). Este patch reescreve alphaMode=MASK +
alphaCutoff no chunk JSON para os materiais listados, sem tocar no BIN.
"""
import json
import struct


def patch_glb_alpha(path, material_names=None, cutoff=0.45, cutoffs=None):
    cutoffs = cutoffs or {}
    with open(path, "rb") as fp:
        data = fp.read()
    if data[:4] != b"glTF":
        raise ValueError(f"nao e GLB: {path}")
    total_len = struct.unpack("<I", data[8:12])[0]
    offset = 12
    chunks = []
    while offset < total_len:
        clen, ctype = struct.unpack("<II", data[offset:offset + 8])
        chunks.append((ctype, data[offset + 8:offset + 8 + clen]))
        offset += 8 + clen
    json_chunk = next(c for t, c in chunks if t == 0x4E4F534A)
    doc = json.loads(json_chunk.decode("utf-8"))
    patched = []
    for mat in doc.get("materials", []):
        name = mat.get("name", "")
        if material_names is not None and name not in material_names:
            continue
        if "alpha" in name.lower() or "guilhotina" in name.lower():
            mat["alphaMode"] = "MASK"
            mat["alphaCutoff"] = cutoffs.get(name, cutoff)
            mat["doubleSided"] = True
            patched.append(name)
    new_json = json.dumps(doc, separators=(",", ":")).encode("utf-8")
    new_json += b" " * ((4 - len(new_json) % 4) % 4)
    out = bytearray()
    out += data[:12]
    body = bytearray()
    body += struct.pack("<II", len(new_json), 0x4E4F534A) + new_json
    for ctype, content in chunks:
        if ctype == 0x4E4F534A:
            continue
        body += struct.pack("<II", len(content), ctype) + content
    out += body
    struct.pack_into("<I", out, 8, len(out))
    with open(path, "wb") as fp:
        fp.write(bytes(out))
    return patched


if __name__ == "__main__":
    import sys
    names = patch_glb_alpha(sys.argv[1])
    print("[GLB PATCH OK]", names)
