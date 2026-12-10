#!/usr/bin/env python3
"""Avaliação comparativa de imóveis por fatores (NBR 14653-2, simplificada).

Uso:
    python avaliar.py dados.json          # relatório em Markdown
    python avaliar.py dados.json --json   # resultado em JSON

Formato de entrada: veja assets/exemplo-entrada.json.
Só usa a biblioteca padrão do Python.
"""
import argparse
import json
import math
import statistics
import sys

PADRAO = {"baixo": 0.80, "normal": 1.00, "alto": 1.25, "luxo": 1.55}
HEIDECKE = {"a": 0.0, "b": 0.0032, "c": 0.0252, "d": 0.0809,
            "e": 0.1810, "f": 0.3320, "g": 0.5260, "h": 0.7520}
VIDA_UTIL = {"apartamento": 60, "casa": 70, "sobrado": 70, "sala": 60,
             "loja": 60, "galpao": 50}
FRACAO_BENFEITORIA = {"apartamento": 0.70, "casa": 0.60, "sobrado": 0.60,
                      "sala": 0.70, "loja": 0.60, "galpao": 0.60}
# t de Student bicaudal 80% (t 0,90) por graus de liberdade
T80 = [3.078, 1.886, 1.638, 1.533, 1.476, 1.440, 1.415, 1.397, 1.383, 1.372,
       1.363, 1.356, 1.350, 1.345, 1.341, 1.337, 1.333, 1.330, 1.328, 1.325,
       1.323, 1.321, 1.319, 1.318, 1.316, 1.315, 1.314, 1.313, 1.311, 1.310]


def t80(gl):
    if gl < 1:
        return float("nan")
    return T80[gl - 1] if gl <= len(T80) else 1.282


def depreciacao(idade, estado, vida_util):
    x = max(0.0, min(float(idade), vida_util))
    r = 0.5 * (x / vida_util + (x / vida_util) ** 2)
    h = HEIDECKE[str(estado).lower()]
    return r + (1 - r) * h


def brl(v):
    s = f"{v:,.0f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {s}"


def dec(v, casas=2):
    return f"{v:.{casas}f}".replace(".", ",")


def arred(v):
    passo = 10000 if v >= 1_000_000 else 1000
    return round(v / passo) * passo


def homogeneizar(avaliado, comp, cfg):
    tipo = avaliado.get("tipo", "apartamento")
    terreno = tipo == "terreno"
    oferta = comp.get("natureza", "oferta") == "oferta"
    f_oferta = comp.get("fator_oferta", cfg["fator_oferta"] if oferta else 1.0)
    preco = comp["preco"] * f_oferta
    area_a, area_c = avaliado["area"], comp["area"]
    unit = preco / area_c

    fatores = {}
    # área
    dif = abs(area_c - area_a) / area_a
    n = 0.25 if dif <= 0.30 else 0.125
    fatores["area"] = (area_c / area_a) ** n
    if not terreno:
        # padrão
        if avaliado.get("padrao") and comp.get("padrao"):
            fatores["padrao"] = PADRAO[avaliado["padrao"]] / PADRAO[comp["padrao"]]
        # conservação
        if all(k in avaliado for k in ("idade", "estado")) and all(k in comp for k in ("idade", "estado")):
            vu = cfg.get("vida_util") or VIDA_UTIL.get(tipo, 60)
            fb = cfg.get("fracao_benfeitoria") or FRACAO_BENFEITORIA.get(tipo, 0.65)
            da = depreciacao(avaliado["idade"], avaliado["estado"], vu)
            dc = depreciacao(comp["idade"], comp["estado"], vu)
            fatores["conservacao"] = 1 + fb * ((1 - da) / (1 - dc) - 1)
        # vagas
        valor_vaga = cfg.get("valor_vaga")
        if valor_vaga and "vagas" in avaliado and "vagas" in comp:
            fatores["vagas"] = 1 + (avaliado["vagas"] - comp["vagas"]) * valor_vaga / preco
        # andar
        pct = cfg.get("pct_por_andar")
        if pct and "andar" in avaliado and "andar" in comp:
            ajuste = (avaliado["andar"] - comp["andar"]) * pct
            fatores["andar"] = 1 + max(-0.05, min(0.05, ajuste))
    fatores["localizacao"] = comp.get("fator_localizacao", 1.0)
    for nome, f in (comp.get("fatores_manuais") or {}).items():
        fatores[nome] = f

    total = 1 + sum(f - 1 for f in fatores.values())
    return {
        "id": comp.get("id") or comp.get("fonte", "?"),
        "fonte": comp.get("fonte", ""),
        "preco": comp["preco"],
        "area": area_c,
        "natureza": "oferta" if oferta else "venda",
        "fator_oferta": f_oferta,
        "unit_original": comp["preco"] / area_c,
        "fatores": {k: round(v, 4) for k, v in fatores.items()},
        "ajuste_total": total,
        "unit_homog": unit * total,
    }


def sanear(dados, limite=0.30):
    ativos = list(dados)
    descartados = []
    while len(ativos) > 2:
        media = statistics.mean(d["unit_homog"] for d in ativos)
        pior = max(ativos, key=lambda d: abs(d["unit_homog"] / media - 1))
        if abs(pior["unit_homog"] / media - 1) <= limite:
            break
        ativos.remove(pior)
        pior["motivo_descarte"] = f"{(pior['unit_homog'] / media - 1) * 100:+.0f}% da média"
        descartados.append(pior)
    return ativos, descartados


def grau(n, ajustes):
    if n >= 12 and all(0.80 <= a <= 1.25 for a in ajustes):
        return "III"
    if n >= 5 and all(0.50 <= a <= 2.00 for a in ajustes):
        return "II"
    if n >= 3 and all(0.40 <= a <= 2.50 for a in ajustes):
        return "I"
    return "insuficiente"


def avaliar(entrada):
    avaliado = entrada["avaliado"]
    cfg = {"fator_oferta": 0.90, "margem_anuncio": 0.07, "pct_por_andar": None}
    cfg.update(entrada.get("parametros") or {})
    dados = [homogeneizar(avaliado, c, cfg) for c in entrada["comparaveis"]]
    ativos, descartados = sanear(dados, cfg.get("limite_saneamento", 0.30))

    avisos = []
    vals = [d["unit_homog"] for d in ativos]
    n = len(vals)
    if n < 3:
        avisos.append("Menos de 3 dados válidos: não há base para estimar valor.")
    elif n < 5:
        avisos.append(f"Só {n} dados válidos: resultado apenas indicativo (mínimo recomendado 5, ideal 12+).")
    for d in ativos:
        if not 0.80 <= d["ajuste_total"] <= 1.25:
            avisos.append(f"Comparável {d['id']}: ajuste total {dec(d['ajuste_total'])} fora de 0,80–1,25; "
                          "é diferente demais do avaliado, considere substituir.")

    res = {"avaliado": avaliado, "parametros": cfg, "dados": dados,
           "descartados": [d["id"] for d in descartados], "avisos": avisos}
    if n >= 2:
        media = statistics.mean(vals)
        dp = statistics.stdev(vals)
        cv = dp / media
        t = t80(n - 1)
        meia = t * dp / math.sqrt(n)
        area = avaliado["area"]
        central = media * area
        if cv > 0.25:
            avisos.append(f"Coeficiente de variação {cv * 100:.0f}%: amostra heterogênea, reveja os comparáveis.")
        amp = 2 * meia / media
        if amp > 0.30:
            avisos.append(f"Intervalo de confiança com amplitude de {amp * 100:.0f}%: precisão baixa.")
        res.update({
            "n_validos": n,
            "unit_medio": media,
            "desvio_padrao": dp,
            "cv": cv,
            "ic80_unit": [media - meia, media + meia],
            "valor_central": central,
            "ic80_valor": [(media - meia) * area, (media + meia) * area],
            "campo_arbitrio": [central * 0.85, central * 1.15],
            "valor_central_arredondado": arred(central),
            "faixa_negociacao": [arred((media - meia) * area), arred(central)],
            "preco_anuncio_sugerido": arred(central * (1 + cfg["margem_anuncio"])),
            "grau_fundamentacao": grau(n, [d["ajuste_total"] for d in ativos]),
        })
    return res


def markdown(res):
    a = res["avaliado"]
    out = [f"## Resultado da homogeneização\n",
           f"Avaliado: {a.get('descricao', a.get('tipo', ''))} — {a['area']} m²\n",
           "| # | Fonte | Natureza | Preço | Área | R$/m² original | Fatores | Ajuste total | R$/m² homog. | Situação |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    desc = set(res["descartados"])
    for d in res["dados"]:
        fat = "; ".join(f"{k} {dec(v, 3)}" for k, v in d["fatores"].items() if abs(v - 1) > 1e-4) or "—"
        sit = f"descartado ({d.get('motivo_descarte')})" if d["id"] in desc else "usado"
        out.append(f"| {d['id']} | {d['fonte']} | {d['natureza']} (×{dec(d['fator_oferta'])}) | {brl(d['preco'])} | "
                   f"{d['area']:g} | {brl(d['unit_original'])} | {fat} | {dec(d['ajuste_total'], 3)} | "
                   f"{brl(d['unit_homog'])} | {sit} |")
    if "valor_central" in res:
        out += ["",
                f"- Dados válidos: **{res['n_validos']}** (grau de fundamentação aproximado: **{res['grau_fundamentacao']}**)",
                f"- R$/m² médio homogeneizado: **{brl(res['unit_medio'])}** (CV {dec(res['cv'] * 100, 1)}%)",
                f"- Intervalo de confiança 80%: {brl(res['ic80_valor'][0])} a {brl(res['ic80_valor'][1])}",
                f"- Campo de arbítrio (±15%): {brl(res['campo_arbitrio'][0])} a {brl(res['campo_arbitrio'][1])}",
                f"- **Valor de mercado estimado: {brl(res['valor_central_arredondado'])}**",
                f"- Faixa de negociação: {brl(res['faixa_negociacao'][0])} a {brl(res['faixa_negociacao'][1])}",
                f"- Preço de anúncio sugerido (+{res['parametros']['margem_anuncio'] * 100:.0f}%): "
                f"**{brl(res['preco_anuncio_sugerido'])}**"]
    if res["avisos"]:
        out += ["", "### Avisos"] + [f"- {x}" for x in res["avisos"]]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("arquivo")
    ap.add_argument("--json", action="store_true", help="saída em JSON")
    args = ap.parse_args()
    with open(args.arquivo, encoding="utf-8") as f:
        entrada = json.load(f)
    try:
        res = avaliar(entrada)
    except KeyError as e:
        sys.exit(f"Campo obrigatório ausente ou valor inválido: {e}")
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(markdown(res))


if __name__ == "__main__":
    main()
