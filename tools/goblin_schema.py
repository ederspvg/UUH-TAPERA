#!/usr/bin/env python3
"""
tools/goblin_schema.py — schema v1 da planta-baixa do GoblinConstructor (UPD-092).

Validador/normalizador compartilhado pelo arquiteto-prompt (host Python) e pelo
construtor Blender. Coordenadas da planta: metros, origem no centro do terreo,
x = leste, z = sul (frente da construcao = lado +z). Alturas (y) sao calculadas
a partir dos niveis e dos pe-direitos — o JSON nunca guarda elevacao solta.

Uso como biblioteca:
    from goblin_schema import validate_and_normalize, ASSET_TYPES
    data, errors, warnings = validate_and_normalize(raw_dict)
"""
import copy
import math

SCHEMA_VERSION = 1
WALL_MATERIALS = ("concrete", "brick", "wood", "metal", "plaster", "tile")
ROOF_TYPES = ("laje", "duas_aguas", "piramide", "sotao", "misto", "hibrido")
ROOF_MATERIALS = ("barro", "fibrocimento", "zinco", "concreto", "metalico", "painel_solar")
FLOOR_MATERIALS = ("concrete", "wet_asphalt", "wood", "brick", "tile", "gravel",
                   "deck", "court", "pool_water", "garage", "sao_tome", "basalt")
OPENING_TYPES = ("door", "window", "gate", "shutter")
FEATURES = ("caixa_dagua", "antena", "toldo_porta", "ac_externo", "grades_janelas")
ASSET_TYPES = (
    "counter", "table", "chair", "bed", "sofa", "bookshelf", "desk_terminal",
    "crate", "barrel", "bench", "neon_sign", "motorcycle", "water_tank",
    "lamp_post", "tv", "wardrobe", "stove", "sink", "column", "palm_tree", "steps",
    "car", "bus", "pickup", "scooter", "framed_art",
)
INDOOR_ASSETS = {"desk_terminal", "tv", "bed", "sofa", "wardrobe"}
OUTDOOR_ROOM_TYPES = {"estacionamento", "patio", "rua", "externo", "outdoor"}
DIRS = {"north": (0.0, -1.0), "south": (0.0, 1.0), "east": (1.0, 0.0), "west": (-1.0, 0.0)}


def _num(v, default=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def _rect(room):
    r = room.get("rect", {})
    return (_num(r.get("x")), _num(r.get("z")), _num(r.get("w")), _num(r.get("d")))


def _overlaps(a, b):
    ax, az, aw, ad = a
    bx, bz, bw, bd = b
    ox = min(ax + aw, bx + bw) - max(ax, bx)
    oz = min(az + ad, bz + bd) - max(az, bz)
    return ox > 0.03 and oz > 0.03


def _touching(a, b):
    """Retangulos encostados (borda comum com sobreposicao > 0.3 m) = passagem aberta."""
    ax, az, aw, ad = a
    bx, bz, bw, bd = b
    gap_x = max(bx - (ax + aw), ax - (bx + bw))
    gap_z = max(bz - (az + ad), az - (bz + bd))
    over_x = min(ax + aw, bx + bw) - max(ax, bx)
    over_z = min(az + ad, bz + bd) - max(az, bz)
    encostado = (abs(gap_x) <= 0.02 and over_z > 0.3) or (abs(gap_z) <= 0.02 and over_x > 0.3)
    return encostado


def _door_center(wall, op):
    x1, z1, x2, z2 = wall["_x1"], wall["_z1"], wall["_x2"], wall["_z2"]
    length = math.hypot(x2 - x1, z2 - z1) or 1.0
    off = _num(op.get("offset_m"))
    return (x1 + (x2 - x1) * off / length, z1 + (z2 - z1) * off / length)


def validate_and_normalize(raw):
    """Retorna (dados_normalizados, erros, avisos). Normaliza elevacoes, ids e assets."""
    data = copy.deepcopy(raw)
    errors, warnings = [], []
    if not isinstance(data, dict):
        return data, ["raiz do JSON nao e um objeto"], warnings
    data.setdefault("schema_version", SCHEMA_VERSION)
    if int(data.get("schema_version", 1)) != SCHEMA_VERSION:
        errors.append(f"schema_version suportada: {SCHEMA_VERSION}")
    bid = str(data.get("building_id", "")).strip()
    if not bid or not all(c.islower() or c.isdigit() or c == "_" for c in bid):
        errors.append("building_id obrigatorio (minusculas, digitos, _)")
    floors = data.get("floors") or []
    if not floors:
        errors.append("floors vazio")
        return data, errors, warnings
    levels = [int(f.get("level", 0)) for f in floors]
    if len(set(levels)) != len(levels):
        errors.append("niveis duplicados em floors")
    floors.sort(key=lambda f: int(f.get("level", 0)))
    # Elevacoes ancoradas no nivel 0
    by_level = {}
    up = 0.0
    for f in floors:
        lv = int(f.get("level", 0))
        ch = _num(f.get("ceiling_height"), 3.0)
        if ch < 2.4 or ch > 5.0:
            warnings.append(f"pe-direito fora da faixa usual no nivel {lv}: {ch:.2f} m")
        f["ceiling_height"] = round(max(2.2, min(6.0, ch)), 2)
        by_level[lv] = f
    if 0 not in by_level:
        errors.append("deve existir o nivel 0")
    for f in floors:
        lv = int(f.get("level", 0))
        if lv >= 0:
            f["elevation_y"] = round(up, 2)
            up += f["ceiling_height"]
    down = 0.0
    for f in reversed([x for x in floors if int(x.get("level", 0)) < 0]):
        down -= f["ceiling_height"]
        f["elevation_y"] = round(down, 2)

    for f in floors:
        lv = int(f.get("level", 0))
        rooms = f.get("rooms") or []
        if not rooms:
            errors.append(f"nivel {lv} sem rooms")
        seen = set()
        for r in rooms:
            rid = str(r.get("id", ""))
            if not rid or rid in seen:
                errors.append(f"nivel {lv}: room id invalido/duplicado: {rid!r}")
            seen.add(rid)
            x, z, w, d = _rect(r)
            if w < 1.2 or d < 1.2:
                errors.append(f"nivel {lv} sala {rid}: dimensao minima 1,2 m (w={w}, d={d})")
            r["rect"] = {"x": round(x, 2), "z": round(z, 2), "w": round(w, 2), "d": round(d, 2)}
            r.setdefault("type", "sala")
            r.setdefault("floor_material", "concrete")
            if r["floor_material"] not in FLOOR_MATERIALS:
                warnings.append(f"nivel {lv} sala {rid}: floor_material '{r['floor_material']}' -> concrete")
                r["floor_material"] = "concrete"
        for i in range(len(rooms)):
            for j in range(i + 1, len(rooms)):
                if _overlaps(_rect(rooms[i]), _rect(rooms[j])):
                    errors.append(f"nivel {lv}: salas {rooms[i].get('id')} e {rooms[j].get('id')} se sobrepoem")
        for wseg in f.get("walls") or []:
            x1, z1 = _num(wseg.get("x1")), _num(wseg.get("z1"))
            x2, z2 = _num(wseg.get("x2")), _num(wseg.get("z2"))
            wseg.update({"_x1": round(x1, 2), "_z1": round(z1, 2), "_x2": round(x2, 2), "_z2": round(z2, 2)})
            length = math.hypot(x2 - x1, z2 - z1)
            if length < 0.4:
                errors.append(f"nivel {lv}: parede curta demais ({length:.2f} m)")
            wseg["thickness"] = round(max(0.12, min(0.6, _num(wseg.get("thickness"), 0.25))), 2)
            wseg["height"] = round(min(f["ceiling_height"], max(1.0, _num(wseg.get("height"), f["ceiling_height"]))), 2)
            if wseg.get("material") not in WALL_MATERIALS:
                warnings.append(f"nivel {lv}: material de parede '{wseg.get('material')}' -> concrete")
                wseg["material"] = "concrete"
            ops = []
            for op in wseg.get("openings") or []:
                typ = op.get("type", "door")
                if typ not in OPENING_TYPES:
                    errors.append(f"nivel {lv}: abertura tipo invalido '{typ}'")
                    continue
                off = _num(op.get("offset_m"))
                wid = _num(op.get("width"), 1.0)
                hei = _num(op.get("height"), 2.2)
                sill = _num(op.get("sill"), 0.0 if typ == "door" else 1.0)
                if off - wid / 2 < 0.12 or off + wid / 2 > length - 0.12:
                    errors.append(f"nivel {lv} parede {wseg.get('id')}: abertura {typ} fora do segmento (off={off}, w={wid}, L={length:.2f})")
                if sill + hei > wseg["height"] - 0.1:
                    errors.append(f"nivel {lv} parede {wseg.get('id')}: abertura {typ} altura+sill excede a parede")
                op.update({"type": typ, "offset_m": round(off, 2), "width": round(max(0.3, wid), 2),
                           "height": round(max(0.3, hei), 2), "sill": round(max(0.0, sill), 2),
                           "style": op.get("style", "wood" if typ == "door" else "glass_dark")})
                ops.append(op)
            ops.sort(key=lambda o: o["offset_m"])
            for a, b in zip(ops, ops[1:]):
                if a["offset_m"] + a["width"] / 2 > b["offset_m"] - b["width"] / 2 + 0.05:
                    errors.append(f"nivel {lv} parede {wseg.get('id')}: aberturas se sobrepoem")
            wseg["openings"] = ops
            scr = wseg.get("screen")
            if scr is not None:
                if not scr.get("texture"):
                    errors.append(f"nivel {lv} parede {wseg.get('id')}: screen sem texture")
                scr["width"] = round(max(0.5, _num(scr.get("width"), length - 0.4)), 2)
                scr["offset_m"] = round(max(scr["width"] / 2 + 0.1, min(length - scr["width"] / 2 - 0.1, _num(scr.get("offset_m"), length / 2))), 2)
                scr["height_m"] = round(max(0.4, min(wseg["height"] - 0.2, _num(scr.get("height_m"), 2.0))), 2)
                scr["y_center"] = round(max(scr["height_m"] / 2, min(wseg["height"] - scr["height_m"] / 2, _num(scr.get("y_center"), wseg["height"] / 2))), 2)
                # UPD-098: tela sobre abertura = erro de layout (brise sobre vidro e' excecao intencional via establishment do prompt — ainda assim avisar)
                sa0 = scr["offset_m"] - scr["width"] / 2
                sa1 = scr["offset_m"] + scr["width"] / 2
                for op in ops:
                    oo0 = op["offset_m"] - op["width"] / 2
                    oo1 = op["offset_m"] + op["width"] / 2
                    if min(sa1, oo1) - max(sa0, oo0) > 0.05:
                        warnings.append(f"nivel {lv} parede {wseg.get('id')}: screen {scr.get('texture')} sobrepoe abertura {op.get('type')}")

    stairs = data.get("stairs") or []
    for st in stairs:
        fl, tl = int(st.get("from_level", 0)), int(st.get("to_level", 1))
        if fl not in by_level or tl not in by_level or abs(tl - fl) != 1:
            errors.append(f"escada {st.get('id')}: niveis invalidos {fl}->{tl}")
        if st.get("dir") not in DIRS:
            errors.append(f"escada {st.get('id')}: dir invalida '{st.get('dir')}'")
        st["width"] = round(max(0.7, _num(st.get("width"), 1.1)), 2)
        st["length"] = round(max(1.5, _num(st.get("length"), 4.0)), 2)
    if levels and max(levels) > min(levels) and not stairs:
        warnings.append("predio com varios niveis sem escadas declaradas")

    roof = data.get("roof") or {}
    rtype = roof.get("type", "laje")
    if rtype not in ROOF_TYPES:
        errors.append(f"roof.type invalido: {rtype}")
    roof["type"] = rtype if rtype in ROOF_TYPES else "laje"
    if roof.get("material") not in ROOF_MATERIALS:
        roof["material"] = "concreto"
    roof.setdefault("end_wall_material", "brick")
    roof["height"] = round(max(0.3, _num(roof.get("height"), 1.8)), 2)
    roof["parapet_height"] = round(max(0.0, _num(roof.get("parapet_height"), 0.5)), 2)
    data["roof"] = roof
    if rtype == "sotao" and roof["height"] < 1.6:
        errors.append("sotao exige roof.height >= 1,6 m (altura util)")

    plinth = data.get("plinth")
    if plinth is not None:
        plinth["height"] = round(max(0.15, min(1.2, _num(plinth.get("height"), 0.5))), 2)
        if plinth.get("material") not in WALL_MATERIALS and plinth.get("material") not in FLOOR_MATERIALS:
            warnings.append(f"plinth.material '{plinth.get('material')}' desconhecido -> basalt")
            plinth["material"] = "basalt"
    feats = [x for x in (data.get("features") or []) if x in FEATURES]
    unknown = [x for x in (data.get("features") or []) if x not in FEATURES]
    if unknown:
        warnings.append(f"features desconhecidas ignoradas: {unknown}")
    data["features"] = feats

    # Assets: ancora em sala, coordenadas absolutas da planta
    for f in floors:
        lv = int(f.get("level", 0))
        room_by_id = {r.get("id"): r for r in f.get("rooms") or []}
        for a in f.get("assets") or []:
            typ = a.get("type")
            if typ not in ASSET_TYPES:
                errors.append(f"nivel {lv}: asset tipo invalido '{typ}' (registro fechado)")
                continue
            rid = a.get("room")
            a["rot_y"] = round(_num(a.get("rot_y")), 2)
            a["scale"] = round(max(0.3, min(3.0, _num(a.get("scale"), 1.0))), 2)
            if rid in room_by_id:
                rx, rz, rw, rd = _rect(room_by_id[rid])
                x = _num(a.get("x"), rx + rw / 2)
                z = _num(a.get("z"), rz + rd / 2)
                if not (rx - 0.2 <= x <= rx + rw + 0.2 and rz - 0.2 <= z <= rz + rd + 0.2):
                    errors.append(f"nivel {lv} asset {typ}: fora da sala {rid}")
                a["x"], a["z"] = round(x, 2), round(z, 2)
                if typ in INDOOR_ASSETS and str(room_by_id[rid].get("type")) in OUTDOOR_ROOM_TYPES:
                    errors.append(f"nivel {lv} asset {typ}: proibido em ambiente externo ({rid})")
            elif a.get("x") is None or a.get("z") is None:
                errors.append(f"nivel {lv} asset {typ}: sem room nem coordenadas")

    # Decals de parede inteira (plano alpha destacado da fachada, gerado pelo construtor)
    for d in data.get("decals") or []:
        lv = int(d.get("floor_level", 0))
        f = by_level.get(lv)
        if f is None:
            errors.append(f"decal {d.get('id')}: nivel {lv} inexistente")
            continue
        wall = next((w for w in f.get("walls") or [] if w.get("id") == d.get("wall_id")), None)
        if wall is None:
            errors.append(f"decal {d.get('id')}: parede '{d.get('wall_id')}' nao existe no nivel {lv}")
            continue
        length = math.hypot(wall["x2"] - wall["x1"], wall["z2"] - wall["z1"])
        d["width"] = round(max(0.5, _num(d.get("width"), length - 0.4)), 2)
        d["offset_m"] = round(max(d["width"] / 2 + 0.1, min(length - d["width"] / 2 - 0.1, _num(d.get("offset_m"), length / 2))), 2)
        d["height"] = round(max(0.4, min(wall["height"] - 0.2, _num(d.get("height"), 2.0))), 2)
        d["y_center"] = round(max(d["height"] / 2, min(wall["height"] - d["height"] / 2, _num(d.get("y_center"), wall["height"] / 2))), 2)
        if not d.get("texture"):
            errors.append(f"decal {d.get('id')}: sem texture (prefixo em assets/texturas)")
        # UPD-096: decal sobre janela/porta viraria obstaculo visual de passagem — avisar
        a0 = d["offset_m"] - d["width"] / 2
        a1 = d["offset_m"] + d["width"] / 2
        for op in wall.get("openings") or []:
            o0 = float(op.get("offset_m", 0)) - float(op.get("width", 0)) / 2
            o1 = float(op.get("offset_m", 0)) + float(op.get("width", 0)) / 2
            if min(a1, o1) - max(a0, o0) > 0.05:
                warnings.append(f"decal {d.get('id')}: sobrepoe abertura {op.get('type')} da parede {wall.get('id')}")

    # Grafo de circulacao: salas (portas + encostadas) e escadas ligando niveis
    graph = {}
    def node_room(f, r):
        return f"r{int(f.get('level', 0))}:{r.get('id')}"
    def edge(a, b):
        graph.setdefault(a, set()).add(b)
        graph.setdefault(b, set()).add(a)
    room_nodes = {}
    for f in floors:
        lv = int(f.get("level", 0))
        rooms = f.get("rooms") or []
        for r in rooms:
            room_nodes[(lv, r.get("id"))] = node_room(f, r)
        for i in range(len(rooms)):
            for j in range(i + 1, len(rooms)):
                if _touching(_rect(rooms[i]), _rect(rooms[j])):
                    edge(node_room(f, rooms[i]), node_room(f, rooms[j]))
        for wseg in f.get("walls") or []:
            for op in wseg.get("openings") or []:
                if op["type"] not in ("door", "gate", "shutter"):
                    continue
                cx, cz = _door_center(wseg, op)
                near = []
                for r in rooms:
                    x, z, w, d = _rect(r)
                    if x - 0.65 <= cx <= x + w + 0.65 and z - 0.65 <= cz <= z + d + 0.65:
                        near.append(r)
                for i in range(len(near)):
                    for j in range(i + 1, len(near)):
                        edge(node_room(f, near[i]), node_room(f, near[j]))
    for st in stairs:
        snode = f"stair:{st.get('id')}"
        for lv in (int(st.get("from_level", 0)), int(st.get("to_level", 1))):
            f = by_level.get(lv)
            if not f:
                continue
            sx, sz = _num(st.get("x")), _num(st.get("z"))
            for r in f.get("rooms") or []:
                x, z, w, d = _rect(r)
                if x - 0.4 <= sx <= x + w + 0.4 and z - 0.4 <= sz <= z + d + 0.4:
                    edge(snode, node_room(f, r))
    # Entrada: sala da abertura main (ou entrance_room_id)
    entrance = None
    want = data.get("entrance_room_id")
    if want:
        for (lv, rid), n in room_nodes.items():
            if rid == want:
                entrance = n
    if entrance is None:
        for f in floors:
            if int(f.get("level", 0)) != 0:
                continue
            for wseg in f.get("walls") or []:
                for op in wseg.get("openings") or []:
                    if op.get("main"):
                        cx, cz = _door_center(wseg, op)
                        best, bd = None, 1e9
                        for r in f.get("rooms") or []:
                            x, z, w, d = _rect(r)
                            dist = max(x - cx, 0, cx - (x + w)) + max(z - cz, 0, cz - (z + d))
                            if dist < bd:
                                best, bd = r, dist
                        if best:
                            entrance = node_room(f, best)
    if entrance is None:
        warnings.append("sem porta principal marcada (main) nem entrance_room_id — acessibilidade nao verificada")
    else:
        seen, stack = set(), [entrance]
        while stack:
            n = stack.pop()
            if n in seen:
                continue
            seen.add(n)
            stack.extend(graph.get(n, ()))
        for (lv, rid), n in sorted(room_nodes.items()):
            if n not in seen:
                errors.append(f"sala inalcançavel a partir da entrada: nivel {lv} sala {rid}")
    # Remove chaves temporarias de trabalho
    for f in floors:
        for wseg in f.get("walls") or []:
            for k in ("_x1", "_z1", "_x2", "_z2"):
                wseg.pop(k, None)
    return data, errors, warnings
