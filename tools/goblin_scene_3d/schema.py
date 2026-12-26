#!/usr/bin/env python3
"""
GOBLIN-SCENE-3D — schema de peca/modelo (portado do ModeloJson do GOBLIN-SCENE-STUDIO).

Convencoes (fixadas aqui, vale para tudo):
  * unidades em METROS; origem no centro do modelo, no piso (y=0);
  * espaciais no formato Godot: X largura, Y altura (cima), Z profundidade (frente +Z);
  * posicao_m = CENTRO da peca; dimensoes_m = [largura_x, altura_y, profundidade_z]
    (cilindro/cone: [diametro, altura, diametro]; torus: [diam_externo, diam_tubo, diam_externo]);
  * pivo_local [0,0,0] = centro da peca (v1).

Uso como biblioteca:
    from schema import validate_modelo
    issues = validate_modelo(data)   # [{code, severity: critical|warning, pieceIds, message, suggestion}]
"""
CATEGORIAS = ("veiculo", "arquitetura", "ponte_modular", "prop", "arma", "vegetacao", "cenario")
PRIMITIVAS = ("box", "cylinder", "cone", "sphere", "arch", "extrude", "torus", "plane", "lathe", "prism",
              # UPD-238: primitivas modeladas/deformadas do builder (malha procedural unica)
              "telha_modelada", "porta_modelada", "macaneta_modelada", "janela_modelada", "cantoneira",
              # UPD-239: equipamentos modelados (deformados, malha unica)
              "caixa_agua_modelada", "vaso_planta", "ar_condicionado", "poste_luz", "antena_modelada",
              "torre_celular", "torre_agua", "gerador", "quadro_eletrico",
              # UPD-240: elementos urbanos modelados (parabolica, tubulacao, tanque, escada gaiola, grade)
              "antena_parabolica", "tubulacao", "tanque_industrial", "escada_gaiola", "grade_modelada")
FUNCOES = ("estrutural", "interior", "articulada", "vidro", "emissivo", "ornamento", "acessorio")
PADROES = ("concrete", "asphalt", "wood", "metal_painted", "metal_clean", "metal_rusted",
           "military_olive", "stone_medieval", "glass", "rubber", "fabric", "plaster")
ARTICULACOES = ("fixa", "rotacao_dobradica", "deslizante", "roda")
DECAL_TIPOS = ("logo", "pintura", "pichacao", "emblema", "numeracao", "placa")
FACES_ENCAIXE = ("topo", "base", "frente", "tras", "esquerda", "direita",
                 "interno_esq", "interno_dir", "interno_frente", "interno_tras", "centro")
MODOS_ENCAIXE = ("encostar", "embutir", "centralizar")


def _issue(code, sev, pieces, msg, sug):
    return {"code": code, "severity": sev, "pieceIds": list(pieces), "message": msg, "suggestion": sug}


def validate_modelo(data):
    issues = []
    if not isinstance(data, dict):
        return [_issue("tipo_raiz", "critical", [], "raiz nao e objeto JSON", "exportar um objeto ModeloJson")]
    for k in ("modelo_id", "titulo", "categoria", "dimensoes_totais_m", "materiais", "pecas"):
        if k not in data:
            issues.append(_issue("campo_ausente", "critical", [], f"falta '{k}'", f"adicionar '{k}' ao schema"))
    if data.get("categoria") not in CATEGORIAS:
        issues.append(_issue("categoria_invalida", "critical", [], f"categoria={data.get('categoria')!r}", "usar uma de: " + ", ".join(CATEGORIAS)))
    materiais = data.get("materiais") or []
    mat_ids = set()
    for m in materiais:
        mid = m.get("id")
        if not mid:
            issues.append(_issue("material_sem_id", "critical", [], "material sem id", "dar id estavel ao material"))
            continue
        if mid in mat_ids:
            issues.append(_issue("material_duplicado", "critical", [mid], f"material '{mid}' repetido", "renomear um deles"))
        mat_ids.add(mid)
        if m.get("padrao_procedural") not in PADROES:
            issues.append(_issue("padrao_invalido", "warning", [mid], f"padrao_procedural={m.get('padrao_procedural')!r}", "mapear p/ um padrao conhecido ou documentar"))
    pecas = data.get("pecas") or []
    if not pecas:
        issues.append(_issue("sem_pecas", "critical", [], "modelo sem pecas", "descrever as pecas com posicao/dimensoes"))
    ids = [p.get("id") for p in pecas]
    idset = set(i for i in ids if i)
    for pid in ids:
        if not pid:
            issues.append(_issue("peca_sem_id", "critical", [], "peca sem id", "dar id unico a cada peca"))
    for pid in set(ids):
        if pid and ids.count(pid) > 1:
            issues.append(_issue("peca_duplicada", "critical", [pid], f"peca '{pid}' repetida", "unificar ou renomear"))
    tot = data.get("dimensoes_totais_m") or {}
    try:
        tx, ty, tz = float(tot["largura_x"]), float(tot["altura_y"]), float(tot["profundidade_z"])
    except (KeyError, TypeError, ValueError):
        tx = ty = tz = None
        issues.append(_issue("totais_invalidos", "critical", [], "dimensoes_totais_m incompleto", "informar largura_x/altura_y/profundidade_z"))
    minx = miny = minz = 1e18
    maxx = maxy = maxz = -1e18
    for p in pecas:
        pid = p.get("id", "?")
        if p.get("tipo_primitiva") not in PRIMITIVAS:
            issues.append(_issue("primitiva_invalida", "critical", [pid], f"{pid}: primitiva={p.get('tipo_primitiva')!r}", "usar uma primitiva do schema"))
        if p.get("funcao") not in FUNCOES:
            issues.append(_issue("funcao_invalida", "warning", [pid], f"{pid}: funcao={p.get('funcao')!r}", "classificar a funcao da peca"))
        if p.get("material_id") not in mat_ids:
            issues.append(_issue("material_inexistente", "critical", [pid], f"{pid}: material '{p.get('material_id')}' nao declarado", "declarar o material ou corrigir o id"))
        parent = p.get("parent_id") or ""
        if parent and parent not in idset:
            issues.append(_issue("pai_inexistente", "warning", [pid], f"{pid}: parent_id='{parent}' nao existe", "apontar p/ peca existente ou '' (raiz)"))
        if parent == pid:
            issues.append(_issue("pai_de_si_mesma", "critical", [pid], f"{pid} e pai de si mesma", "corrigir parent_id"))
        art = p.get("articulacao") or {}
        if art.get("tipo") not in ARTICULACOES:
            issues.append(_issue("articulacao_invalida", "warning", [pid], f"{pid}: articulacao={art.get('tipo')!r}", "fixa|rotacao_dobradica|deslizante|roda"))
        enc = p.get("encaixe")
        if enc:
            if enc.get("alvo_id") not in idset:
                issues.append(_issue("encaixe_alvo_inexistente", "critical", [pid], f"{pid}: encaixe alvo '{enc.get('alvo_id')}' nao existe", "apontar o guia-de-encaixe p/ peca real"))
            if enc.get("face") not in FACES_ENCAIXE:
                issues.append(_issue("encaixe_face_invalida", "warning", [pid], f"{pid}: face={enc.get('face')!r}", "usar face do schema"))
            if enc.get("modo", "encostar") not in MODOS_ENCAIXE:
                issues.append(_issue("encaixe_modo_invalido", "warning", [pid], f"{pid}: modo={enc.get('modo')!r}", "encostar|embutir|centralizar"))
        try:
            pos = [float(v) for v in p["posicao_m"]]
            dim = [float(v) for v in p["dimensoes_m"]]
            if len(pos) != 3 or len(dim) != 3 or any(d <= 0 for d in dim):
                raise ValueError
        except (KeyError, TypeError, ValueError):
            issues.append(_issue("geometria_invalida", "critical", [pid], f"{pid}: posicao/dimensoes nao numericas ou <=0", "posicao_m[3] e dimensoes_m[3] positivas, em metros"))
            continue
        if tx is not None:
            # caixa envolvente aproximada com rotacao (Euler XYZ em graus)
            import math as _m
            _r = p.get("rotacao_deg") or [0, 0, 0]
            _ax = [_m.radians(float(_r[0])), _m.radians(float(_r[1])), _m.radians(float(_r[2]))]
            _c = [_m.cos(a) for a in _ax]; _s = [_m.sin(a) for a in _ax]
            # |R| * meio-dim (aproximacao AABB suficiente p/ conferencia de totais)
            _hm = [dim[0] / 2, dim[1] / 2, dim[2] / 2]
            _R = [[_c[1] * _c[2], -_c[1] * _s[2], _s[1]],
                  [_c[0] * _s[2] + _s[0] * _s[1] * _c[2], _c[0] * _c[2] - _s[0] * _s[1] * _s[2], -_s[0] * _c[1]],
                  [_s[0] * _s[2] - _c[0] * _s[1] * _c[2], _s[0] * _c[2] + _c[0] * _s[1] * _s[2], _c[0] * _c[1]]]
            _he = [sum(abs(_R[i][j]) * _hm[j] for j in range(3)) for i in range(3)]
            minx = min(minx, pos[0] - _he[0]); maxx = max(maxx, pos[0] + _he[0])
            miny = min(miny, pos[1] - _he[1]); maxy = max(maxy, pos[1] + _he[1])
            minz = min(minz, pos[2] - _he[2]); maxz = max(maxz, pos[2] + _he[2])
    if tx is not None and pecas:
        ex, ey, ez = maxx - minx, maxy - miny, maxz - minz
        for nome, medido, decl in (("largura_x", ex, tx), ("altura_y", ey, ty), ("profundidade_z", ez, tz)):
            if abs(medido - decl) > max(0.05, decl * 0.05):
                sev = "critical" if abs(medido - decl) > 0.5 else "warning"
                issues.append(_issue("totais_divergentes", sev, [], f"{nome}: pecas somam {medido:.2f} m, declarado {decl:.2f} m", "corrigir dimensoes_totais_m ou as pecas"))
        if miny < -0.02:
            issues.append(_issue("abaixo_do_piso", "warning", [], f"pecas descem a y={miny:.2f} (piso=0)", "subir o modelo ou documentar apoio no piso"))
    for dcan in data.get("decals") or []:
        if dcan.get("alvo_peca_id") not in idset:
            issues.append(_issue("decal_alvo_inexistente", "warning", [], f"decal alvo '{dcan.get('alvo_peca_id')}' nao existe", "apontar o decal p/ peca real"))
        if dcan.get("tipo") not in DECAL_TIPOS:
            issues.append(_issue("decal_tipo_invalido", "warning", [], f"decal tipo={dcan.get('tipo')!r}", "logo|pintura|pichacao|emblema|numeracao|placa"))
    return issues


def summarize(issues):
    crit = sum(1 for i in issues if i["severity"] == "critical")
    warn = sum(1 for i in issues if i["severity"] == "warning")
    return crit, warn
