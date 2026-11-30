#!/usr/bin/env python3
"""Gera o índice da busca (lupa do cabeçalho) em terreno-curitiba-e-regiao/assets/data/busca.json.

Fontes:
  - array PROD embutido em terreno-curitiba-e-regiao/index.html (empreendimentos: cidade, bairro,
    metragem, preço, entrada, parcela);
  - <title>, <h1>, <meta name="description"> e breadcrumb de cada página index.html do site
    (cidades, perfis /terrenos/, conteúdos e páginas institucionais).

Uso (da raiz do repositório):  python3 scripts/busca/gerar-indice.py
Idempotente. Rode sempre que criar/renomear páginas ou alterar o PROD. Veja docs/busca.md.
"""
import html
import json
import os
import re
import sys
import unicodedata

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..",
                                     os.environ.get("BUSCA_ROOT", "terreno-curitiba-e-regiao")))
OUT = os.path.join(ROOT, "assets", "data", "busca.json")

# Pastas que não entram na busca
SKIP_DIRS = {"admin", "assets", "functions", "obrigado", "node_modules"}
# Páginas institucionais que não ajudam quem procura terreno
SKIP_URLS = {"/politica-de-cookies/", "/politica-de-privacidade/", "/termos-de-uso/", "/contato/"}

CITY_ALIASES = {
    "almirante-tamandare": "tamandare almirante",
    "sao-jose-dos-pinhais": "sjp sao jose pinhais",
    "fazenda-rio-grande": "frg fazenda rio grande",
    "campo-largo": "campo largo",
    "quatro-barras": "4 barras",
    "curitiba": "cwb capital",
    "araucaria": "araucaria",
    "pinhais": "pinhais",
    "piraquara": "piraquara",
}


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def strip_tags(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).replace("\xa0", " ")


def clean(s):
    return re.sub(r"\s+", " ", strip_tags(s)).strip()


def num(v):
    """'8.392' / '1.930,61' → número (None se vazio ou 'sob consulta')."""
    v = re.sub(r"[^\d,]", "", str(v or ""))
    if not v:
        return None
    try:
        return round(float(v.replace(",", ".")), 2)
    except ValueError:
        return None


def norm(s):
    s = (s or "").replace("m²", "m2").replace("m³", "m3")
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", s.lower())).strip()


def meta(src, name):
    m = re.search(r'<meta name="%s" content="([^"]*)"' % name, src)
    return clean(m.group(1)) if m else ""


def first(pat, src, flags=re.S):
    m = re.search(pat, src, flags)
    return clean(m.group(1)) if m else ""


def load_prod():
    src = read(os.path.join(ROOT, "index.html"))
    m = re.search(r"var PROD=(\[.*?\]);", src, re.S)
    if not m:
        sys.exit("PROD não encontrado em index.html")
    return json.loads(m.group(1))


def page_entries(prod_urls):
    out = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        rel = os.path.relpath(dirpath, ROOT)
        parts = [] if rel == "." else rel.split(os.sep)
        if parts and parts[0] in SKIP_DIRS:
            dirnames[:] = []
            continue
        if "index.html" not in filenames:
            continue
        url = "/" if not parts else "/" + "/".join(parts) + "/"
        if url == "/" or url in SKIP_URLS or url in prod_urls:
            continue
        src = read(os.path.join(dirpath, "index.html"))
        if 'name="robots" content="noindex' in src:
            continue
        h1 = first(r"<h1[^>]*>(.*?)</h1>", src)
        title = first(r"<title>(.*?)</title>", src).split("|")[0].strip()
        desc = meta(src, "description")
        crumb = first(r'<li aria-current="page">(.*?)</li>', src)
        if len(parts) == 1 and parts[0] in CITY_ALIASES:
            kind, city = "Cidade", crumb or h1
            name = "Terrenos em " + (crumb or parts[0].replace("-", " ").title())
            alias = CITY_ALIASES[parts[0]]
        elif parts[0] == "terrenos":
            kind, city, name, alias = "Perfil", "", h1 or title, "perfil filtro"
            # cidade do perfil, quando o slug termina com ela
            for slug, al in CITY_ALIASES.items():
                if len(parts) > 1 and parts[1].endswith(slug):
                    city = slug.replace("-", " ").title().replace("Sao Jose Dos", "São José dos").replace("Tamandare", "Tamandaré").replace("Araucaria", "Araucária")
                    alias += " " + al
        elif parts[0] == "conteudos":
            kind, city, name, alias = "Conteúdo", "", h1 or title, "artigo blog guia dica"
            if len(parts) == 1:
                name = "Conteúdos: artigos e guias"
        elif parts[0] == "comparar":
            kind, city, name, alias = "Ferramenta", "", "Comparar empreendimentos", "comparativo comparacao tabela lado a lado"
        elif parts[0] == "financiamento":
            kind, city, name, alias = "Ferramenta", "", "Financiamento direto e simulador", "simulador simulacao parcela entrada prazo juros"
        elif len(parts) == 2 and parts[1] == "comparativo":
            kind, city, name, alias = "Ferramenta", parts[0].replace("-", " ").title(), h1 or title, "comparativo comparacao " + CITY_ALIASES.get(parts[0], "")
            city = {"Almirante Tamandare": "Almirante Tamandaré", "Sao Jose Dos Pinhais": "São José dos Pinhais", "Araucaria": "Araucária"}.get(city, city)
        else:
            kind, city, name, alias = "Página", "", h1 or title, ""
        if not name:
            continue
        out.append({
            "k": kind, "t": name, "u": url, "c": city, "d": desc[:160],
            "s": norm(" ".join([name, title, desc, city, alias])),
        })
    return out


def prod_entries(prod):
    out = []
    for e in prod:
        if not os.path.exists(os.path.join(ROOT, e["url"].strip("/"), "index.html")):
            continue
        cond = []
        if e.get("parcela"):
            cond.append("parcela R$ %s/mês" % e["parcela"])
        if e.get("entrada"):
            cond.append("entrada R$ %s" % e["entrada"])
        if e.get("precoDisp") and e["precoDisp"].startswith("R$"):
            cond.append("a partir de %s" % e["precoDisp"])
        elif not cond:
            cond.append("valores sob consulta")
        metr = e.get("metragem", "")
        if metr.lower().startswith("sob consulta"):
            metr = ""
        d = " · ".join(x for x in [e.get("bairro", ""), metr] if x)
        if cond:
            d += (" · " if d else "") + " · ".join(cond)
        s = " ".join([e["nome"], e["cidade"], e.get("bairro", ""), e.get("tipo", ""), e.get("metragem", ""),
                      CITY_ALIASES.get(e["cid"], ""), "empreendimento lote terreno",
                      "financiamento direto parcela entrada" if e.get("parcela") else "sob consulta"])
        out.append({
            "k": "Empreendimento", "t": e["nome"], "u": e["url"], "c": e["cidade"], "d": d[:160],
            "s": norm(s), "p": e.get("preco") or 0,
            "e": num(e.get("entrada")) or 0, "m": num(e.get("parcela")) or 0,
        })
    return out


def main():
    prod = load_prod()
    emps = prod_entries(prod)
    pages = page_entries({e["u"] for e in emps})
    order = {"Empreendimento": 0, "Cidade": 1, "Perfil": 2, "Ferramenta": 3, "Conteúdo": 4, "Página": 5}
    items = sorted(emps + pages, key=lambda x: (order.get(x["k"], 9), x["t"]))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, separators=(",", ":"))
    kinds = {}
    for it in items:
        kinds[it["k"]] = kinds.get(it["k"], 0) + 1
    print("%s: %d itens %s" % (os.path.relpath(OUT, os.path.join(ROOT, "..")), len(items), kinds))


if __name__ == "__main__":
    main()
