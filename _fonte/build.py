#!/usr/bin/env python3
"""Gera o site estático da AZX a partir de content.json.
Uso: python3 build.py <pasta-de-saída>. Fotos, textos e status mudam só no content.json; as animações ficam em static/."""
import json, sys, os, shutil, html, datetime
from house import house_svg

SRC = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(SRC, "..")
C = json.load(open(os.path.join(SRC, "content.json"), encoding="utf-8"))
DIMS = json.load(open(os.path.join(SRC, "dims.json")))
E = C["empresa"]
OB = {o["slug"]: o for o in C["obras"]}
SV = {s["slug"]: s for s in C["servicos"]}
SG = {s["slug"]: s for s in C["segmentos"]}
FRENTES = {"edificacoes": "Edificações", "infraestrutura": "Infraestrutura", "reabilitacao": "Reabilitação", "manutencao": "Manutenção", "gestao": "Gestão de contratos"}
BASE = E["base_url"].rstrip("/")
esc = lambda s: html.escape(str(s), quote=True)
WA = f"https://wa.me/{E['whatsapp_numero']}"
PAGES = []

# página do PDF de onde vem cada foto (para o manifesto)
ORIGEM = {"fasano-acesso-pavimentado": "p. 1 e 12", "galpao-industrial-cobertura": "p. 4 e 17", "industria-equipe-servicos": "p. 5 e 15",
          "porto-sul-frente": "p. 7 e 13", "txai-vista-aerea-lote16": "p. 8", "txai-render-piscina": "p. 9", "txai-render-implantacao": "p. 9",
          "txai-render-interior": "p. 9", "economart-recuperacao-asfaltica": "p. 10 e 20", "aeroporto-ilheus-cobertura": "p. 11",
          "fasano-equipe-campo": "p. 12", "porto-sul-equipe": "p. 13", "ceep-vista-aerea-1": "p. 14", "ceep-vista-aerea-2": "p. 14",
          "industria-fachada": "p. 15", "muro-industrial-1": "p. 16", "muro-industrial-2": "p. 16", "muro-industrial-3": "p. 16", "fabrica-linha-de-vida": "p. 17"}
ALT = {}
for o in C["obras"]:
    for g in o["galeria"]:
        ALT.setdefault(g["img"], g["legenda"])
    for g in o.get("projeto", {}).get("imagens", []):
        ALT.setdefault(g["img"], g["legenda"])
ALT.setdefault("galpao-industrial-cobertura", "Galpão industrial com cobertura recuperada.")
ALT.setdefault("porto-sul-frente", "Frente de trabalho no projeto Porto Sul, em Ilhéus.")


def wa_link(text):
    from urllib.parse import quote
    return f"{WA}?text={quote(text)}"


POS = {}


def pic(key, alt=None, sizes="100vw", root="", eager=False, vt=None, cls=""):
    d = DIMS[key]
    ss = ", ".join(f"{root}assets/img/{key}-{w}.webp {min(w, d['w'])}w" for w in d["sizes"])
    mid = 1280 if 1280 in d["sizes"] else d["sizes"][-1]
    h = round(d["h"] * min(mid, d["w"]) / d["w"])
    sty = (f"view-transition-name:{vt};" if vt else "") + (f"object-position:{POS[key]};" if key in POS else "")
    st = f' style="{sty}"' if sty else ""
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return (f'<img src="{root}assets/img/{key}-{mid}.webp" srcset="{ss}" sizes="{sizes}" width="{min(mid, d["w"])}" height="{h}" '
            f'alt="{esc(alt if alt is not None else ALT.get(key, ""))}" {load}{st}{" class=" + chr(34) + cls + chr(34) if cls else ""}>')


PIN = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6a2.5 2.5 0 0 1 0 5.5z"/></svg>'
WAI = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 0 0 1.8-1.2 2.2 2.2 0 0 0 .1-1.3c0-.1-.2-.2-.4-.3z"/></svg>'


def org_ld():
    a = E["endereco"]
    return {"@context": "https://schema.org", "@type": "GeneralContractor", "@id": BASE + "/#empresa", "name": E["nome"], "slogan": E["slogan"],
            "url": BASE + "/", "logo": BASE + "/assets/logo-azx-escuro.png", "image": BASE + "/assets/img/fasano-acesso-pavimentado-1200.jpg",
            "telephone": E["telefone_e164"], "email": E["email"],
            "address": {"@type": "PostalAddress", "streetAddress": a["rua"], "addressLocality": a["cidade"], "addressRegion": a["uf"], "addressCountry": a["pais"], "description": a["bairro"]},
            "areaServed": [{"@type": "City", "name": c} for c in ["Ilhéus", "Itabuna", "Itacaré", "Trancoso"]] + [{"@type": "AdministrativeArea", "name": "Sul da Bahia"}],
            "knowsAbout": [s["nome"] for s in C["servicos"]] + ["Pavimentação", "Recuperação asfáltica", "Manutenção predial", "Manutenção industrial", "Linha de vida"],
            "contactPoint": {"@type": "ContactPoint", "telephone": E["telefone_e164"], "email": E["email"], "contactType": "sales", "areaServed": "BR", "availableLanguage": "pt-BR"}}


NAV = [("index.html", "Início"), ("azx.html", "AZX"), ("servicos.html", "Serviços"), ("obras.html", "Obras"), ("segmentos.html", "Segmentos"), ("contato.html", "Contato")]


def head(title, desc, path, root, og="fasano-acesso-pavimentado", ld=None, search=""):
    url = BASE + "/" + (path if path != "index.html" else "")
    lds = [org_ld()] + (ld or [])
    cfg = {"wa": E["whatsapp_numero"], "email": E["email"], "endpoint": E["form_endpoint"], "obras": {o["slug"]: o["titulo"] for o in C["obras"]}}
    return f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="claude:search" content="{esc(search or 'Site institucional da AZX Construtora, empresa de construção civil, infraestrutura, reabilitação e manutenção de Ilhéus, no sul da Bahia. Mostra obras, serviços, segmentos atendidos e formas de pedir visita técnica pelo WhatsApp. Visual escuro com laranja e fotos de obra, como um portfólio de construtora.')}">
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#0b0b0c">
<meta property="og:type" content="website"><meta property="og:locale" content="pt_BR"><meta property="og:site_name" content="AZX Construtora">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/assets/img/{og}-1200.jpg"><meta name="twitter:card" content="summary_large_image">
<meta name="geo.region" content="BR-BA"><meta name="geo.placename" content="Ilhéus">
<link rel="icon" type="image/png" href="{root}assets/favicon.png">
<link rel="preload" href="{root}assets/fonts/montserrat-latin-900-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{root}assets/fonts/inter-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}assets/site.css">
<script>window.AZX={json.dumps(cfg, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(lds if len(lds) > 1 else lds[0], ensure_ascii=False)}</script>
</head>
<body>
<a class="skip" href="#conteudo">Pular para o conteúdo</a>
'''


def header(root, cur):
    links = "".join(f'<a href="{root}{h}"{" aria-current=page" if h == cur else ""}>{t}</a>' for h, t in NAV)
    return f'''<header class="hd"><div class="wrap">
<a class="logo" href="{root}index.html" aria-label="AZX Construtora — página inicial"><img src="{root}assets/logo-azx-claro.png" width="1010" height="382" alt="AZX Construtora"></a>
<button class="menu-btn" aria-expanded="false" aria-controls="nav"><span></span><em style="font-style:normal">Menu</em></button>
<nav class="nav" id="nav" aria-label="Principal">{links}<a class="btn btn-p" href="{root}contato.html#visita">Agendar visita técnica</a></nav>
<a class="btn btn-p cta-hd" href="{root}contato.html#visita">Agendar visita técnica</a>
</div></header>
<main id="conteudo">
'''


def footer(root, extra=""):
    a = E["endereco"]
    return f'''</main>
<footer class="ft"><div class="wrap">
<div class="ft-g">
<div><img src="{root}assets/logo-azx-claro.png" width="1010" height="382" alt="AZX Construtora" style="width:130px"><p class="slog">“{esc(E['slogan'])}”</p></div>
<div><h4>Navegação</h4><ul>{''.join(f'<li><a href="{root}{h}">{t}</a></li>' for h, t in NAV)}</ul></div>
<div><h4>Serviços</h4><ul>{''.join(f'<li><a href="{root}servicos/{s["slug"]}.html">{s["nome"]}</a></li>' for s in C["servicos"])}<li><a href="{root}obras.html">Portfólio de obras</a></li></ul></div>
<div><h4>Contato</h4><ul>
<li><a href="{WA}">WhatsApp {E['whatsapp_display']}</a></li>
<li><a href="tel:{E['telefone_e164'].replace('-', '')}">Telefone {E['whatsapp_display']}</a></li>
<li><a href="mailto:{E['email']}">{E['email']}</a></li>
<li>{esc(a['rua'])}<br>{esc(a['bairro'])} · {esc(a['cidade'])}–{a['uf']}</li></ul></div>
</div>
<div class="ft-b"><span>© {datetime.date.today().year} AZX Construtora · Ilhéus, Bahia</span><span>As ilustrações da casa nas animações são visualizações conceituais. As imagens do TXAI identificadas como ilustrativas são do projeto arquitetônico.</span></div>
</div></footer>
{extra}
<script src="{root}assets/site.js" defer></script>
</body></html>'''


def tags(o, dark=True):
    t = []
    if o.get("status"):
        t.append(f'<span class="tag">{esc(o["status"])}</span>')
    if o["relacao"] == "trajetoria":
        t.append('<span class="tag t3">Trajetória técnica</span>')
    return "".join(t)


def card(o, root, vt=False, sm=False, extra_attr="", i=0):
    return (f'<a class="card{" sm" if sm else ""} rv" style="--i:{i % 4}" href="{root}obras/{o["slug"]}.html" data-slug="{o["slug"]}" data-frente="{o["frente"]}"{extra_attr}>'
            f'<div class="ph">{pic(o["capa"], "", "(max-width:700px) 100vw, 33vw", root, vt=("ob-" + o["slug"]) if vt else None)}</div>'
            f'<div class="top"><span class="n">{o["n"]}</span><span>{tags(o)}</span></div>'
            f'<div class="body"><div class="cat">{esc(o["categoria"])}</div><h3>{esc(o["titulo"])}</h3>'
            f'<div class="loc">{PIN}{esc(o["local"])}</div></div></a>')


def cota(label):
    return f'<div class="cota" aria-hidden="true"><span>{esc(label)}</span><i></i></div>'


def write(path, content):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf-8").write(content)
    PAGES.append(path)


def cta_final(root, foto="economart-recuperacao-asfaltica"):
    a = E["endereco"]
    return f'''<section class="band cta" id="contato-final" aria-labelledby="cta-t"><div class="wrap cta-g">
<div>
{cota("Próxima obra")}
<h2 id="cta-t" class="lines">Vamos construir o próximo projeto juntos?</h2>
<p class="lead">Agende uma visita técnica, uma reunião comercial ou solicite um orçamento. Nossa equipe avalia a sua demanda e apresenta a solução adequada.</p>
<div class="cta-btns">
<a class="btn btn-p" href="{root}contato.html#visita">Agendar visita técnica</a>
<a class="btn btn-g" href="{root}contato.html#orcamento">Solicitar orçamento</a>
<a class="btn btn-g" href="{root}contato.html#reuniao">Marcar reunião comercial</a>
</div>
<div class="contacts">
<div><span class="k">WhatsApp / Telefone</span><a href="{WA}">{E['whatsapp_display']}</a></div>
<div><span class="k">E-mail comercial</span><a href="mailto:{E['email']}">{E['email']}</a></div>
<div><span class="k">Site</span><span class="v">{E['site_pdf']}</span></div>
<div><span class="k">Endereço</span><span class="v">{esc(a['rua'])} · {esc(a['bairro'])} · {esc(a['cidade'])}–{a['uf']}</span></div>
</div>
</div>
<div class="ph mask depth">{pic(foto, None, "(max-width:820px) 100vw, 40vw", root)}</div>
</div></section>'''


# ============================================================== INÍCIO
def page_index():
    root = ""
    feat = ["txai-itacare", "aeroporto-ilheus-cobertura", "economart-itabuna", "muro-industrial"]
    layers = []
    for k, L in enumerate(C["camadas"]):
        pr = L.get("prova")
        if pr:
            o = OB[pr["obra"]]
            proof = (f'<a class="proof" href="obras/{o["slug"]}.html"><div class="ph">{pic(pr["img"], pr["legenda"], "150px", root)}</div>'
                     f'<div><strong>Registro: {esc(o["titulo"])}</strong><p>{esc(pr["legenda"])}</p><span class="go">Ver o case →</span></div></a>')
        else:
            proof = '<p class="concept-only">Explicação conceitual — sem registro fotográfico associado nesta etapa.</p>'
        layers.append(f'''<article class="layer" id="camada-{L["id"]}" data-l="{k+1}" tabindex="-1" aria-labelledby="q-{L["id"]}">
<div class="k">{k+1} de 4 · {esc(L["nome"])}</div>
<h3 class="q" id="q-{L["id"]}">“{esc(L["pergunta"])}”</h3>
<p>{esc(L["explicacao"])}</p>{proof}</article>''')
    dz_data = {"desafios": C["desafios"], "obras": {o["slug"]: o["titulo"] + " (" + o["cidade"] + ")" for o in C["obras"]}}
    opts = "".join(f'<button type="button" class="opt" data-d="{d["id"]}" aria-pressed="false">{esc(d["nome"])}</button>' for d in C["desafios"][:4])
    opts += "".join(f'<button type="button" class="opt alt" data-d="{d["id"]}" aria-pressed="false">{esc(d["nome"])}</button>' for d in C["desafios"][4:])
    sel = lambda id_, items, lab: f'<label class="l">{lab}<select id="{id_}">' + "".join(f"<option>{esc(i)}</option>" for i in items) + "</select></label>"
    default_msg = "Olá, equipe AZX! Gostaria de agendar uma visita técnica."
    fr = "".join(f'''<a href="servicos/{s["slug"]}.html" class="rv" style="--i:{k}"><div class="ph">{pic(s["foto"], "", "(max-width:560px) 100vw, 25vw", root)}</div>
<div class="tx"><span class="n">0{k+1}</span><h3>{s["nome"]}</h3><p>{esc(s["resumo"])}</p><span class="more">Ver serviço →</span></div></a>''' for k, s in enumerate(C["servicos"]))
    difs = "".join(f'<article class="rv" style="--i:{k}"><div class="n">0{k+1}</div><h3>{esc(d["titulo"])}</h3><p>{esc(d["texto"])}</p></article>' for k, d in enumerate(C["diferenciais"]))
    kp = "".join(f'<div class="kpi rv" style="--i:{k}"><b>{esc(i["valor"])}</b><span class="r">{esc(i["rotulo"])}</span><p>{esc(i["contexto"])}</p></div>' for k, i in enumerate(C["institucional"]["indicadores"]))
    sus = "".join(f'<article class="rv" style="--i:{k}"><h3>{esc(a["titulo"])}</h3><p>{esc(a["texto"])}</p><p class="pr">Na prática: {esc(a["na_pratica"])}</p></article>' for k, a in enumerate(C["sustentabilidade"]["acoes"]))
    segs = "".join(f'''<li class="rv" style="--i:{k%3}"><span class="n">0{k+1}</span><h3>{esc(s["nome"])}</h3><p>{esc(s["servicos"])}</p>
<div class="lk"><a class="more" href="segmentos.html#{s["slug"]}">Obras do segmento</a><a class="more" href="contato.html#seg-{s["slug"]}">Pedir visita</a></div></li>''' for k, s in enumerate(C["segmentos"]))
    ins = C["institucional"]
    body = f'''<section class="hero" aria-labelledby="h1"><div class="wrap hero-g">
<div>
<p class="eyebrow">AZX Construtora · Ilhéus · Bahia</p>
<h1 id="h1">Sonhos de concreto feitos para durar.</h1>
<p class="sup">{esc(E["apoio"])}</p>
<div class="ctas"><a class="btn btn-p" href="obras.html">Explorar obras</a><a class="btn btn-g" href="contato.html#visita">Agendar visita técnica</a></div>
</div>
<div class="stagebox">
{house_svg("hero-house")}
<div class="stage-hud" aria-live="off">
<span class="now" id="stage-now">Casa concluída</span><span class="bar" aria-hidden="true"><i id="stage-bar" style="width:100%"></i></span>
<button class="hud-btn" id="stage-skip" type="button" hidden>Pular abertura</button>
<button class="hud-btn" id="stage-again" type="button" hidden>Rever construção</button>
</div>
<p class="concept">Visualização conceitual — da locação ao acabamento.</p>
</div>
</div></section>

<section class="band dark" id="antes-de-fechar-a-parede" aria-labelledby="xp-t"><div class="wrap">
<div class="sec-h"><div>{cota("Corte por camadas")}<h2 id="xp-t" class="lines">Antes de fechar a parede.</h2></div>
<p class="lead">Numa obra pronta, quase tudo o que garante a durabilidade fica escondido. Abra a casa camada por camada e veja o que a equipe confere em cada etapa.</p></div>
<div class="xp">
<div class="xp-fig"><span class="lbl">Visualização conceitual</span>
{house_svg("xp-house", "Visualização conceitual da mesma casa aberta por camadas: fundação, estrutura, cobertura e acabamento.")}
<div class="xp-ctl">
<label for="xp-range" class="note" style="color:#a9a9b0">Arraste ou use as setas do teclado para revelar as camadas</label>
<input class="range" id="xp-range" type="range" min="1" max="4" step="1" value="1" aria-valuetext="Fundação">
<div class="ticks" role="group" aria-label="Saltar para a camada">{"".join(f'<button type="button" aria-pressed="{str(k==0).lower()}" aria-controls="camada-{L["id"]}">{L["nome"]}</button>' for k, L in enumerate(C["camadas"]))}</div>
</div></div>
<div class="layers" aria-live="polite">{"".join(layers)}</div>
</div>

<div class="dz" id="desafio" aria-labelledby="dz-t">
{cota("Sua obra")}
<h2 id="dz-t">Qual é o seu desafio?</h2>
<p>Escolha o tipo de demanda. Mostramos os casos do portfólio mais próximos e montamos um resumo do pedido de visita técnica, que você pode editar antes de enviar.</p>
<div class="opts" role="group" aria-label="Tipo de demanda">{opts}</div>
<div class="dz-g">
<div>
<p class="note" id="dz-count" aria-live="polite">Todos os casos do portfólio</p>
<div class="cards dz-cards">{"".join(card(o, root, sm=True, i=k) for k, o in enumerate(C["obras"]))}</div>
</div>
<div class="dz-sum">
<div class="f">
<label class="l">Seu nome (opcional)<input id="dz-nome" autocomplete="name"></label>
<div class="row">{sel("dz-cidade", C["cidades"], "Cidade")}{sel("dz-estagio", C["estagios"], "Estágio da demanda")}</div>
{sel("dz-servico", C["lista_servicos"], "Serviço")}
<label class="l">Resumo do pedido (editável)<textarea id="dz-sum">{esc(default_msg)}</textarea></label>
<div class="actions"><a class="btn btn-p" id="dz-wa" href="{wa_link(default_msg)}">{WAI} Abrir no WhatsApp</a><button class="btn btn-g" id="dz-reset" type="button">Refazer resumo</button></div>
<p class="note">Prazos e valores são definidos pela equipe comercial após a avaliação técnica no local. Prefere mais detalhes? <a id="dz-more" data-base="contato.html" href="contato.html#visita">Use o formulário completo</a>.</p>
</div></div>
</div>
<script type="application/json" id="dz-data">{json.dumps(dz_data, ensure_ascii=False)}</script>
</div>
</div></section>

<section class="band paper" id="obras" aria-labelledby="ob-t"><div class="wrap">
<div class="sec-h"><div>{cota("Portfólio 2026 · 09 projetos")}<h2 id="ob-t" class="lines">Experiência que se transforma em obras.</h2></div>
<p class="lead">Compromisso que se traduz em resultados — de residências de alto padrão a serviços em aeroporto e indústria. <a class="more" href="obras.html">Ver as 9 obras</a></p></div>
<div class="cards four">{"".join(card(OB[s], root, vt=True, i=k) for k, s in enumerate(feat))}</div>
</div></section>

<section class="band dark" id="atuacao" aria-labelledby="at-t"><div class="wrap">
<div class="sec-h"><div>{cota("Áreas de atuação")}<h2 id="at-t" class="lines">Versatilidade para diferentes demandas.</h2></div>
<p class="lead">A AZX atua nas etapas de concepção, planejamento, execução e gestão de obras, com soluções para quatro frentes complementares.</p></div>
<ol class="steps">{"".join(f"<li><b>0{k+1}</b>{e}</li>" for k, e in enumerate(C["etapas_atuacao"]))}</ol>
<div class="fr">{fr}</div>
</div></section>

<section class="band light" id="diferenciais" aria-labelledby="df-t"><div class="wrap">
<div class="sec-h"><div>{cota("Nossos diferenciais")}<h2 id="df-t" class="lines">Por que contratar a AZX.</h2></div>
<p class="lead">Equipe técnica qualificada, atendimento no local e compatibilização de projetos para evitar retrabalho.</p></div>
<div class="dif">{difs}</div>
</div></section>

<section class="band paper" id="institucional" aria-labelledby="in-t"><div class="wrap">
<div class="g2" style="align-items:center">
<div>{cota("Quem somos")}<h2 id="in-t" class="lines">{esc(ins["titulo"])}</h2>
<p>{esc(ins["historia"][0])}</p>
<p>À frente da empresa está o engenheiro <strong>Augusto Zugaib</strong>, especialista em estruturas, com atuação como gestor de contratos no Porto Sul e como responsável pela pavimentação do Resort Fasano Trancoso antes de fundar a AZX.</p>
<a class="more" href="azx.html">Conheça a AZX</a></div>
<figure style="margin:0"><div class="ph mask depth" style="aspect-ratio:4/3;border-radius:4px">{pic("porto-sul-frente", None, "(max-width:700px) 100vw, 45vw", root)}</div><figcaption class="cap"><b>Porto Sul, Ilhéus</b> — frente de obra da trajetória do responsável técnico.</figcaption></figure>
</div>
<div class="kpis" style="margin-top:56px">{kp}</div>
</div></section>

<section class="band orange" id="sustentabilidade" aria-labelledby="su-t"><div class="wrap">
<div class="g2" style="align-items:end"><h2 class="sus-big" id="su-t">Sustenta&shy;bilidade</h2><p style="font-size:18px;color:#2a0f00">{esc(C["sustentabilidade"]["intro"])}</p></div>
<div class="sus-g">{sus}</div>
</div></section>

<section class="band dark" id="segmentos" aria-labelledby="sg-t"><div class="wrap">
<div class="sec-h"><div>{cota("Soluções para o seu empreendimento")}<h2 id="sg-t" class="lines">Engenharia e manutenção para quem não pode parar.</h2></div>
<p class="lead">A AZX está preparada para atender demandas de construção, reabilitação e manutenção em diferentes segmentos, com planejamento compatível com a rotina de cada operação.</p></div>
<ul class="segl">{segs}</ul>
</div></section>
{cta_final(root)}'''
    write("index.html", head("AZX Construtora | Construção civil e manutenção em Ilhéus e sul da Bahia",
                             "Construtora em Ilhéus (BA): edificações, pavimentação, recuperação asfáltica, reabilitação e manutenção predial e industrial no sul da Bahia. Agende uma visita técnica.",
                             "index.html", root) + header(root, "index.html") + body + footer(root))


# ============================================================== AZX
def page_azx():
    root = ""
    ins = C["institucional"]
    tl = "".join(f'''<a href="obras/{t["obra"]}.html" class="rv" style="--i:{k}"><div class="ph">{pic(OB[t["obra"]]["capa"], "", "200px", root)}</div>
<div class="tx"><small>{esc(t["relacao"])}</small><h3>{esc(t["titulo"])}</h3><p>{esc(t["papel"])}</p></div></a>''' for k, t in enumerate(ins["trajetoria"]))
    kp = "".join(f'<div class="kpi rv" style="--i:{k}"><b>{esc(i["valor"])}</b><span class="r">{esc(i["rotulo"])}</span><p>{esc(i["contexto"])}</p></div>' for k, i in enumerate(ins["indicadores"]))
    difs = "".join(f'<article class="rv" style="--i:{k}"><div class="n">0{k+1}</div><h3>{esc(d["titulo"])}</h3><p>{esc(d["texto"])}</p></article>' for k, d in enumerate(C["diferenciais"]))
    sus = "".join(f'<article class="rv" style="--i:{k}"><h3>{esc(a["titulo"])}</h3><p>{esc(a["texto"])}</p><p class="pr">Na prática: {esc(a["na_pratica"])}</p></article>' for k, a in enumerate(C["sustentabilidade"]["acoes"]))
    logos = "".join(f'<figure><img src="assets/marcas/{m["arquivo"]}" alt="{esc(m["nome"])}" loading="lazy"></figure>' for m in C["marcas"])
    body = f'''<section class="ph-hd"><div class="wrap">{cota("01 — Quem somos")}<h1>{esc(ins["titulo"])}</h1><p>{esc(ins["pilares"])} Construtora fundada em Ilhéus, com atuação em construção civil, infraestrutura, reabilitação e manutenção no sul da Bahia.</p></div></section>
<section class="band light"><div class="wrap g2">
<div>{"".join(f"<p>{esc(p)}</p>" for p in ins["historia"][:1])}
<p>À frente da empresa está o engenheiro <strong>Augusto Zugaib</strong>, especialista em estruturas, com trajetória marcada pela liderança em obras de grande porte — com destaque para a atuação como gestor de contratos no Porto Sul, em Ilhéus, e como responsável pela execução de toda a pavimentação do Resort Fasano, em Trancoso.</p>
{"".join(f"<p>{esc(p)}</p>" for p in ins["historia"][2:])}</div>
<div><h2 style="font-size:28px">Trajetória que antecede a AZX</h2><p class="lead" style="font-size:16px">Os dois empreendimentos abaixo fazem parte da experiência do responsável técnico e da equipe — não são contratos da AZX.</p><div class="tl">{tl}</div></div>
</div></section>
<section class="band dark"><div class="wrap">{cota("Indicadores com contexto")}<div class="kpis">{kp}</div></div></section>
<section class="band paper" aria-labelledby="mvv"><div class="wrap">
<div class="sec-h"><div>{cota("02 — Nossa essência")}<h2 id="mvv" class="lines">O que nos move em cada obra.</h2></div><p class="lead">Com profissionais que atuam há mais de 7 anos no desenvolvimento de projetos e no gerenciamento de obras residenciais, comerciais e industriais, a AZX oferece soluções completas, ajustadas à necessidade de cada cliente.</p></div>
<div class="mvv">
<div class="rv"><h3>Missão</h3><p>{esc(ins["missao"])}</p></div>
<div class="rv"><h3>Visão</h3><p>{esc(ins["visao"])}</p></div>
<div class="rv"><h3>Valores</h3><div><p>{esc(ins["valores_texto"])}</p><div class="pills">{"".join(f"<span>{esc(v)}</span>" for v in ins["valores"])}</div></div></div>
</div></div></section>
<section class="band light"><div class="wrap">
<div class="sec-h"><div>{cota("04 — Nossos diferenciais")}<h2 class="lines">Por que contratar a AZX.</h2></div><p class="lead">+7 anos de atuação em obras residenciais, comerciais e industriais, do planejamento à entrega.</p></div>
<div class="dif">{difs}</div></div></section>
<section class="band orange" aria-labelledby="su-t"><div class="wrap">
<div class="g2" style="align-items:end"><h2 class="sus-big" id="su-t">Sustenta&shy;bilidade</h2><p style="font-size:18px;color:#2a0f00">{esc(C["sustentabilidade"]["intro"])}</p></div>
<div class="sus-g">{sus}</div></div></section>
<section class="band light" aria-labelledby="cl-t"><div class="wrap">
<div class="sec-h"><div>{cota("07 — Clientes e empreendimentos")}<h2 id="cl-t" class="lines">Experiência ao lado de grandes empreendimentos.</h2></div>
<p class="lead">Organizações e empreendimentos que fazem parte da trajetória da AZX e de sua equipe técnica.</p></div>
<div class="logos">{logos}</div>
<p class="note" style="margin-top:14px">Marcas exibidas conforme a apresentação institucional 2026. Algumas se referem à trajetória da equipe técnica, como o Resort Fasano Trancoso.</p>
</div></section>
{cta_final(root, "porto-sul-equipe")}'''
    write("azx.html", head("A AZX | Construtora em Ilhéus com engenharia estrutural — AZX Construtora",
                           "Conheça a AZX Construtora: fundada em Ilhéus (BA) e liderada pelo engenheiro Augusto Zugaib, especialista em estruturas. Missão, visão, valores, diferenciais e sustentabilidade.",
                           "azx.html", root, "porto-sul-equipe") + header(root, "azx.html") + body + footer(root))


# ============================================================== SERVIÇOS
def page_servicos():
    root = ""
    blocks = []
    for k, s in enumerate(C["servicos"]):
        cls = "light" if k % 2 == 0 else "paper"
        blocks.append(f'''<section class="band {cls}" id="{s["slug"]}" aria-labelledby="s-{s["slug"]}"><div class="wrap">
<div class="g2"><div>{cota(f"0{k+1} — Frente de atuação")}<h2 id="s-{s["slug"]}">{s["nome"]}</h2><p class="lead">{esc(s["resumo"])}</p>
<ul class="svc-items">{"".join(f"<li>{esc(i)}</li>" for i in s["itens"])}</ul>
<p style="margin-top:22px"><a class="btn btn-k" href="servicos/{s["slug"]}.html">Ver {s["nome"].lower()} em detalhe</a></p></div>
<div><div class="ph side-ph mask">{pic(s["foto"], None, "(max-width:700px) 100vw, 45vw", root)}</div></div></div>
<h3 style="margin-top:48px">Cases relacionados</h3>
<div class="cards">{"".join(card(OB[o], root, sm=True, i=j) for j, o in enumerate(s["obras"]))}</div>
</div></section>''')
    body = f'''<section class="ph-hd"><div class="wrap">{cota("03 — Áreas de atuação")}<h1>Versatilidade para diferentes demandas.</h1>
<p>A AZX atua nas etapas de concepção, planejamento, execução e gestão de obras, com soluções para quatro frentes complementares.</p>
<ol class="steps" style="margin:28px 0 0">{"".join(f"<li><b>0{k+1}</b>{e}</li>" for k, e in enumerate(C["etapas_atuacao"]))}</ol>
<nav aria-label="Frentes" style="display:flex;flex-wrap:wrap;gap:10px;margin-top:24px">{"".join(f'<a class="btn btn-g" style="color:#fff" href="#{s["slug"]}">{s["nome"]}</a>' for s in C["servicos"])}</nav>
</div></section>
{"".join(blocks)}
{cta_final(root)}'''
    write("servicos.html", head("Serviços | Edificações, infraestrutura, reabilitação e manutenção — AZX Construtora",
                                "Construção e reforma, pavimentação e recuperação asfáltica, muros, reparos e pintura, manutenção predial e industrial, coberturas e linha de vida em Ilhéus e no sul da Bahia.",
                                "servicos.html", root, "economart-recuperacao-asfaltica") + header(root, "servicos.html") + body + footer(root))
    # páginas individuais
    root = "../"
    for k, s in enumerate(C["servicos"]):
        segs = [g for g in C["segmentos"] if set(g["obras"]) & set(s["obras"])]
        msg = f"Olá, equipe AZX! Gostaria de conversar sobre um serviço de {s['nome'].lower()}."
        others = [x for x in C["servicos"] if x["slug"] != s["slug"]]
        body = f'''<section class="ph-hd"><div class="wrap"><p class="crumbs" style="color:#bbb"><a href="../servicos.html" style="color:#fff">Serviços</a> / {s["nome"]}</p>
{cota(f"0{k+1} — Frente de atuação")}<h1>{s["nome"]}</h1><p>{esc(s["resumo"])}</p>
<div class="ctas" style="display:flex;flex-wrap:wrap;gap:12px;margin-top:24px"><a class="btn btn-p" href="../contato.html#visita">Agendar visita técnica</a><a class="btn btn-g" style="color:#fff" href="{wa_link(msg)}">{WAI} Conversar no WhatsApp</a></div></div></section>
<section class="band light"><div class="wrap g2">
<div><h2>O que fazemos</h2><ul class="svc-items">{"".join(f"<li>{esc(i)}</li>" for i in s["itens"])}</ul>
<h3 style="margin-top:36px">Como conduzimos</h3><p>{esc(s["como"])}</p>
<p>Atuamos nas etapas de {", ".join(e.lower() for e in C["etapas_atuacao"][:-1])} e {C["etapas_atuacao"][-1].lower()}, com {C["diferenciais"][3]["texto"][0].lower()}{C["diferenciais"][3]["texto"][1:]}</p></div>
<div><div class="ph side-ph mask">{pic(s["foto"], None, "(max-width:700px) 100vw, 45vw", root)}</div></div>
</div></section>
<section class="band paper"><div class="wrap">{cota("Cases relacionados")}<h2>Onde já executamos</h2>
<div class="cards">{"".join(card(OB[o], root, vt=True, i=j) for j, o in enumerate(s["obras"]))}</div>
{"<h3 style='margin-top:48px'>Segmentos atendidos com este serviço</h3><div class='filters'>" + "".join(f'<a class="chip" href="../segmentos.html#{g["slug"]}">{esc(g["nome"])}</a>' for g in segs) + "</div>" if segs else ""}
<h3 style="margin-top:36px">Outras frentes</h3><div class="filters">{"".join(f'<a class="chip" href="{x["slug"]}.html">{x["nome"]}</a>' for x in others)}</div>
</div></section>
{cta_final(root, s["foto"])}'''
        ld = [{"@context": "https://schema.org", "@type": "Service", "name": s["nome"], "description": s["resumo"], "provider": {"@id": BASE + "/#empresa"}, "areaServed": "Ilhéus e sul da Bahia"}]
        write(f"servicos/{s['slug']}.html", head(f"{s['nome']} em Ilhéus e sul da Bahia — AZX Construtora", s["resumo"] + " Atendimento em Ilhéus, Itabuna e região.",
                                                 f"servicos/{s['slug']}.html", root, s["foto"], ld) + header(root, "servicos.html") + body + footer(root))


# ============================================================== OBRAS
def page_obras():
    root = ""
    cnt = {f: sum(1 for o in C["obras"] if o["frente"] == f) for f in FRENTES}
    chips = f'<button type="button" class="chip" data-f="todas" aria-pressed="true">Todas<span class="ct">{len(C["obras"])}</span></button>'
    chips += "".join(f'<button type="button" class="chip" data-f="{f}" aria-pressed="false">{n}<span class="ct">{cnt[f]}</span></button>' for f, n in FRENTES.items() if cnt[f])
    body = f'''<section class="ph-hd"><div class="wrap">{cota("06 — Nossa experiência em campo")}<h1>Experiência que se transforma em obras.</h1>
<p>Nove projetos do portfólio 2026, em Ilhéus, Itabuna, Itacaré e Trancoso. Os cases marcados como <strong>Trajetória técnica</strong> foram conduzidos pelo responsável técnico e pela equipe antes da fundação da AZX.</p></div></section>
<section class="band paper" aria-label="Lista de obras"><div class="wrap">
<div class="filters" id="filtros" role="group" aria-label="Filtrar por frente">{chips}</div>
<p class="note" id="filtro-status" aria-live="polite">{len(C["obras"])} obras exibidas</p>
<div class="cards" id="lista-obras">{"".join(card(o, root, vt=True, i=k) for k, o in enumerate(C["obras"]))}</div>
<p class="empty" id="vazio" hidden>Nenhuma obra nesta frente ainda.</p>
</div></section>
{cta_final(root, "aeroporto-ilheus-cobertura")}'''
    ld = [{"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": k + 1, "url": f"{BASE}/obras/{o['slug']}.html", "name": o["titulo"]} for k, o in enumerate(C["obras"])]}]
    write("obras.html", head("Obras | Portfólio da AZX Construtora em Ilhéus e sul da Bahia",
                             "Portfólio com 9 projetos: residência no TXAI Itacaré, cobertura no Aeroporto de Ilhéus, recuperação asfáltica em Itabuna, muro industrial, linha de vida e mais.",
                             "obras.html", root, "txai-vista-aerea-lote16", ld) + header(root, "obras.html") + body + footer(root))

    root = "../"
    lst = C["obras"]
    for k, o in enumerate(lst):
        prv, nxt = lst[k - 1], lst[(k + 1) % len(lst)]
        gal_items = o["galeria"]
        gal = "".join(f'''<figure><button type="button" data-lb="../assets/img/{g["img"]}-{DIMS[g["img"]]["sizes"][-1]}.webp" data-cap="{esc(g["legenda"])}" aria-label="Ampliar: {esc(g["legenda"])}">{pic(g["img"], g["legenda"], "(max-width:700px) 100vw, 50vw", root)}</button>
<figcaption class="cap"><b>Registro de obra</b> — {esc(g["legenda"])}</figcaption></figure>''' for g in gal_items)
        proj = ""
        if o.get("projeto"):
            p = o["projeto"]
            proj = f'''<section class="band dark" aria-labelledby="pj-t"><div class="wrap">
<div class="sec-h"><div>{cota("O projeto")}<h2 id="pj-t">{esc(p["titulo"])}</h2></div><p class="lead">{esc(p["texto"])} A AZX é responsável pela execução da obra, conforme o projeto arquitetônico.</p></div>
<div class="gal feat">{"".join(f"""<figure><button type="button" data-lb="../assets/img/{g['img']}-{DIMS[g['img']]['sizes'][-1]}.webp" data-cap="{esc(g['legenda'])}" aria-label="Ampliar: {esc(g['legenda'])}" style="position:relative">{pic(g['img'], g['legenda'], '(max-width:700px) 100vw, 60vw', root)}<span class="ilus">Imagem ilustrativa do projeto arquitetônico</span></button><figcaption class="cap">{esc(g['legenda'])}</figcaption></figure>""" for g in p["imagens"])}</div>
</div></section>'''
        segs = [g for g in C["segmentos"] if o["slug"] in g["obras"]]
        dest = f'<div class="kpis" style="margin-top:28px"><div class="kpi"><b>{o["destaque"]["valor"]}</b><span class="r">{esc(o["destaque"]["rotulo"])}</span></div></div>' if o.get("destaque") else ""
        dl = [("Local", o["local"]), ("Frente", FRENTES[o["frente"]]), ("Categoria", o["categoria"])]
        if o.get("status"):
            dl.append(("Status", o["status"] + " (portfólio 2026)"))
        dl.append(("Relação", "Obra executada pela AZX" if o["relacao"] == "azx" else "Trajetória do responsável técnico e da equipe"))
        msg = f"Olá, equipe AZX! Vi o case \"{o['titulo']}\" no site e gostaria de conversar sobre uma demanda parecida."
        body = f'''<section class="ohero"><div class="ph">{pic(o["capa"], o["galeria"][0]["legenda"], "100vw", root, eager=True, vt="ob-" + o["slug"])}</div>
<div class="wrap"><p class="crumbs"><a href="../index.html">Início</a> / <a href="../obras.html">Obras</a> / {esc(o["titulo"])}</p>
<div class="ometa" style="margin-bottom:16px"><span class="tag t2">{o["n"]} · {esc(o["categoria"])}</span>{tags(o)}</div>
<h1>{esc(o["titulo"])}</h1><div class="ometa"><span class="loc card" style="all:unset;display:flex;gap:6px;align-items:center;font-weight:600">{PIN.replace("<svg", '<svg width="16" height="16" fill="#ff5500"')}{esc(o["local"])}</span></div></div></section>
<section class="band light"><div class="wrap oinfo">
<div><dl class="dl">{"".join(f"<div><dt>{a}</dt><dd>{esc(b)}</dd></div>" for a, b in dl)}</dl>{dest}</div>
<div>{cota("Contexto e escopo")}<p class="lead" style="color:var(--ink)">{esc(o["contexto"])}</p>
{f'<p class="rel">{esc(o["relacao_texto"])}</p>' if o.get("relacao_texto") else ""}
<h2 style="font-size:24px;margin-top:28px">Escopo</h2><ul class="scope">{"".join(f"<li>{esc(i)}</li>" for i in o["escopo"])}</ul>
<div class="actions" style="margin-top:28px"><a class="btn btn-p" href="../contato.html#obra-{o["slug"]}">Pedir visita para demanda parecida</a><a class="btn btn-g" href="{wa_link(msg)}">{WAI} WhatsApp</a></div>
</div></div></section>
<section class="band paper" aria-labelledby="gl-t"><div class="wrap">{cota("Galeria")}<h2 id="gl-t" style="font-size:30px">{"Registros da obra" if o["relacao"] == "azx" else "Registros em campo"}</h2>
<div class="gal{" feat" if len(gal_items) > 2 else ""}">{gal}</div>
<p class="note" style="margin-top:14px">Fotografias da apresentação institucional AZX 2026.</p>
</div></section>
{proj}
<section class="band light"><div class="wrap">
{("<h2 style='font-size:24px'>Segmentos</h2><div class='filters'>" + "".join(f'<a class="chip" href="../segmentos.html#{g["slug"]}">{esc(g["nome"])}</a>' for g in segs) + "</div>") if segs else ""}
<h2 style="font-size:24px;margin-top:24px">Serviço relacionado</h2><div class="filters">{f'<a class="chip" href="../servicos/{o["frente"]}.html">{FRENTES[o["frente"]]}</a>' if o["frente"] in SV else '<a class="chip" href="../servicos.html">Todos os serviços</a>'}</div>
</div></section>
<nav class="pn" aria-label="Outras obras"><a href="{prv["slug"]}.html"><small>← Obra anterior</small><b>{esc(prv["titulo"])}</b></a><a href="{nxt["slug"]}.html"><small>Próxima obra →</small><b>{esc(nxt["titulo"])}</b></a></nav>
{cta_final(root, o["capa"] if o["capa"] != "economart-recuperacao-asfaltica" else "aeroporto-ilheus-cobertura")}'''
        lbx = '''<dialog class="lb" id="lb" aria-label="Imagem ampliada"><div class="lb-in"><div class="lb-top"><span id="lb-pos"></span><button type="button" id="lb-close">Fechar ✕</button></div>
<figure><img alt=""><figcaption></figcaption></figure><div class="lb-nav"><button type="button" id="lb-prev">← Anterior</button><button type="button" id="lb-next">Próxima →</button></div></div></dialog>'''
        ld = [{"@context": "https://schema.org", "@type": "CreativeWork", "name": o["titulo"], "about": o["categoria"], "description": o["contexto"], "locationCreated": {"@type": "Place", "name": o["local"]},
               "image": f"{BASE}/assets/img/{o['capa']}-1200.jpg", "creator": {"@id": BASE + "/#empresa"}},
              {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                  {"@type": "ListItem", "position": 1, "name": "Início", "item": BASE + "/"},
                  {"@type": "ListItem", "position": 2, "name": "Obras", "item": BASE + "/obras.html"},
                  {"@type": "ListItem", "position": 3, "name": o["titulo"], "item": f"{BASE}/obras/{o['slug']}.html"}]}]
        write(f"obras/{o['slug']}.html", head(f"{o['titulo']} · {o['cidade']} — Obras AZX Construtora", (o["contexto"][:150] + "…") if len(o["contexto"]) > 155 else o["contexto"],
                                              f"obras/{o['slug']}.html", root, o["capa"], ld) + header(root, "obras.html") + body + footer(root, lbx))


# ============================================================== SEGMENTOS
def page_segmentos():
    root = ""
    blocks = []
    for k, s in enumerate(C["segmentos"]):
        cls = "light" if k % 2 == 0 else "paper"
        msg = f"Olá, equipe AZX! Gostaria de agendar uma visita técnica para um(a) {s['nome'].lower()}."
        blocks.append(f'''<section class="band {cls}" id="{s["slug"]}" aria-labelledby="g-{s["slug"]}"><div class="wrap">
<div class="g2" style="align-items:center"><div>{cota(f"0{k+1} — Segmento")}<h2 id="g-{s["slug"]}">{esc(s["nome"])}</h2><p class="lead" style="color:var(--ink)">{esc(s["servicos"])}</p>
<div class="actions" style="margin-top:22px"><a class="btn btn-k" href="contato.html#seg-{s["slug"]}">Pedir visita técnica</a><a class="btn btn-g" href="{wa_link(msg)}">{WAI} WhatsApp</a></div></div>
<div class="ph mask" style="aspect-ratio:16/10;border-radius:4px">{pic(s["foto"], None, "(max-width:700px) 100vw, 45vw", root)}</div></div>
<h3 style="margin-top:44px">Obras do segmento</h3>
<div class="cards">{"".join(card(OB[o], root, sm=True, i=j) for j, o in enumerate(s["obras"]))}</div>
</div></section>''')
    body = f'''<section class="ph-hd"><div class="wrap">{cota("08 — Soluções para o seu empreendimento")}<h1>Engenharia e manutenção para quem não pode parar.</h1>
<p>A AZX está preparada para atender demandas de construção, reabilitação e manutenção em diferentes segmentos, com planejamento compatível com a rotina de cada operação.</p>
<nav aria-label="Segmentos" style="display:flex;flex-wrap:wrap;gap:10px;margin-top:24px">{"".join(f'<a class="btn btn-g" style="color:#fff" href="#{s["slug"]}">{esc(s["nome"])}</a>' for s in C["segmentos"])}</nav></div></section>
{"".join(blocks)}
{cta_final(root, "industria-fachada")}'''
    write("segmentos.html", head("Segmentos | Indústrias, comércio, aeroportos, condomínios e empresas — AZX Construtora",
                                 "Construção, reabilitação e manutenção para indústrias, centros comerciais e supermercados, aeroportos, condomínios e instalações corporativas em Ilhéus e no sul da Bahia.",
                                 "segmentos.html", root, "industria-fachada") + header(root, "segmentos.html") + body + footer(root))


# ============================================================== CONTATO
def page_contato():
    root = ""
    a = E["endereco"]
    segopts = '<option value="">Selecione</option>' + "".join(f'<option data-id="{s["slug"]}">{esc(s["nome"])}</option>' for s in C["segmentos"]) + '<option data-id="residencia">Residência</option><option>Outro</option>'
    body = f'''<section class="ph-hd"><div class="wrap">{cota("Contato")}<h1>Vamos construir o próximo projeto juntos?</h1>
<p>Agende uma visita técnica, uma reunião comercial ou solicite um orçamento. Nossa equipe avalia a sua demanda e apresenta a solução adequada.</p></div></section>
<section class="band paper"><div class="wrap g2" style="align-items:start">
<form class="f" id="form-contato" novalidate>
<fieldset class="seg3"><legend>O que você precisa?</legend>
<label><input type="radio" name="intencao" value="visita" checked><span>Agendar visita técnica</span></label>
<label><input type="radio" name="intencao" value="orcamento"><span>Solicitar orçamento</span></label>
<label><input type="radio" name="intencao" value="reuniao"><span>Marcar reunião comercial</span></label>
</fieldset>
<label class="l"><span>Nome <span class="req">*</span></span><input name="nome" required autocomplete="name"></label>
<div class="row">
<label class="l"><span>Canal de retorno <span class="req">*</span></span><select name="canal"><option>WhatsApp</option><option>Telefone</option><option>E-mail</option></select></label>
<label class="l"><span>Seu contato <span class="req">*</span></span><input name="contato" required></label>
</div>
<div class="row">
<label class="l"><span>Cidade <span class="req">*</span></span><select name="cidade" required>{"".join(f"<option>{esc(c)}</option>" for c in C["cidades"])}</select></label>
<label class="l">Segmento<select name="segmento">{segopts}</select></label>
</div>
<label class="l">Serviço<select name="servico"><option value="">Selecione</option>{"".join(f"<option>{esc(s)}</option>" for s in C["lista_servicos"])}</select></label>
<label class="l">Breve descrição<textarea name="descricao" placeholder="Conte o que precisa: local, tamanho aproximado, se a área está em operação…"></textarea></label>
<div class="actions"><button class="btn btn-p" type="submit">Preparar pedido</button><span class="note">Prazos e valores são definidos após a avaliação técnica.</span></div>
<div id="f-acoes" hidden>
<p class="status" id="f-status" role="status"></p>
<label class="l">Mensagem (editável)<textarea id="f-msg"></textarea></label>
<div class="actions"><a class="btn btn-p" id="f-wa" href="{WA}">{WAI} Enviar pelo WhatsApp</a><a class="btn btn-g" id="f-mail" href="mailto:{E["email"]}">Enviar por e-mail</a><button class="btn btn-g" type="button" id="f-copy">Copiar texto</button></div>
</div>
</form>
<aside>
<div class="ph mask" style="aspect-ratio:16/10;border-radius:4px;margin-bottom:28px">{pic("economart-recuperacao-asfaltica", None, "(max-width:700px) 100vw, 45vw", root)}</div>
<dl class="dl">
<div><dt>WhatsApp</dt><dd><a href="{WA}">{E["whatsapp_display"]}</a></dd></div>
<div><dt>Telefone</dt><dd><a href="tel:{E["telefone_e164"].replace("-", "")}">{E["whatsapp_display"]}</a></dd></div>
<div><dt>E-mail</dt><dd><a href="mailto:{E["email"]}" style="overflow-wrap:anywhere">{E["email"]}</a></dd></div>
<div><dt>Site</dt><dd>{E["site_pdf"]}</dd></div>
<div><dt>Endereço</dt><dd>{esc(a["rua"])}<br>{esc(a["bairro"])} · {esc(a["cidade"])}–{a["uf"]}</dd></div>
</dl>
<p class="note" style="margin-top:18px">Atendemos no local e no horário mais convenientes para o cliente, em Ilhéus e no sul da Bahia.</p>
</aside>
</div></section>'''
    write("contato.html", head("Contato | Agende uma visita técnica — AZX Construtora Ilhéus",
                               f"Fale com a AZX Construtora: WhatsApp {E['whatsapp_display']}, {E['email']}. {a['rua']}, {a['bairro']}, Ilhéus–BA. Visita técnica, orçamento e reunião comercial.",
                               "contato.html", root, "economart-recuperacao-asfaltica") + header(root, "contato.html") + body + footer(root))


def extras():
    today = datetime.date.today().isoformat()
    urls = "".join(f"<url><loc>{BASE}/{'' if p == 'index.html' else p}</loc><lastmod>{today}</lastmod></url>" for p in PAGES)
    open(os.path.join(OUT, "sitemap.xml"), "w").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    man = []
    for key, d in DIMS.items():
        obras = sorted({o["slug"] for o in C["obras"] if key == o["capa"] or any(g["img"] == key for g in o["galeria"] + o.get("projeto", {}).get("imagens", []))})
        tipo = "Imagem ilustrativa do projeto arquitetônico" if key.startswith("txai-render") else "Registro fotográfico de obra"
        man.append({"arquivo": f"assets/img/{key}-*.webp", "tipo": tipo, "origem": f"PDF Apresentação Institucional & Portfólio 2026, {ORIGEM.get(key, '')}",
                    "obras": obras, "alt": ALT.get(key, ""), "resolucao_original": f"{d['w']}x{d['h']}", "autorizacao": "Publicada no portfólio 2026 da AZX — confirmar uso no site"})
    for m in C["marcas"]:
        man.append({"arquivo": f"assets/marcas/{m['arquivo']}", "tipo": "Marca de cliente/empreendimento", "origem": "PDF p. 18", "alt": m["nome"], "autorizacao": "PENDENTE — confirmar autorização e se é cliente AZX ou trajetória"})
    man.append({"arquivo": "(SVG inline) #hero-house e #xp-house", "tipo": "Visualização conceitual gerada para o site", "origem": "Desenho vetorial isométrico — house.py", "alt": "Casa conceitual construída em etapas", "autorizacao": "Própria"})
    json.dump(man, open(os.path.join(OUT, "assets", "manifesto-ativos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for f in ["site.css", "site.js"]:
        shutil.copy(os.path.join(SRC, "static", f), os.path.join(OUT, "assets", f))
    page_index(); page_azx(); page_servicos(); page_obras(); page_segmentos(); page_contato(); extras()
    print(len(PAGES), "páginas geradas em", OUT)
