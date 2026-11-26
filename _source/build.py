import json, os, sys, shutil, html
from content import *

MODE = sys.argv[1] if len(sys.argv) > 1 else "prod"   # prod = clean URLs, preview = .html links
OUT = "dist" if MODE == "prod" else "preview"
shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)

def link(slug):
    if slug in ("", "index"):
        return "/" if MODE == "prod" else "index.html"
    return f"/{slug}" if MODE == "prod" else f"{slug}.html"

def canon(slug):
    return SITE + ("/" if slug in ("", "index") else f"/{slug}")

ICONS = {
 "trowel": '<path d="M3 21l6-6m0 0l9-9a2.1 2.1 0 013 3l-9 9m-3-3l3 3"/><path d="M14 4l6 6"/>',
 "house": '<path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/><path d="M10 20v-6h4v6"/>',
 "layers": '<path d="M12 3l9 5-9 5-9-5 9-5z"/><path d="M3 13l9 5 9-5"/>',
 "drop": '<path d="M12 3s7 7.5 7 12a7 7 0 01-14 0c0-4.5 7-12 7-12z"/>',
 "column": '<path d="M4 21h16M6 18h12M7 18V7m10 11V7M5 7h14l-7-4-7 4z"/><path d="M12 7v11"/>',
 "ceiling": '<path d="M3 5h18"/><path d="M5 5c0 3 2 4 7 4s7-1 7-4"/><path d="M12 9v4"/><circle cx="12" cy="15" r="2"/>',
 "board": '<rect x="4" y="3" width="7" height="18"/><rect x="13" y="3" width="7" height="18"/>',
 "phone": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 005 5L15 13l5 2v4a2 2 0 01-2 2A16 16 0 013 6a2 2 0 012-2z"/>',
 "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
 "check": '<path d="M5 12l5 5L20 7"/>',
 "shield": '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6l8-3z"/><path d="M9 12l2 2 4-4"/>',
 "family": '<circle cx="8" cy="7" r="3"/><circle cx="17" cy="9" r="2.5"/><path d="M2 20c0-3.5 3-6 6-6s6 2.5 6 6M13 20c0-2.5 2-4.5 4-4.5s4 2 4 4.5"/>',
 "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
 "pin": '<path d="M12 21s-7-6.5-7-12a7 7 0 0114 0c0 5.5-7 12-7 12z"/><circle cx="12" cy="9" r="2.5"/>',
 "broom": '<path d="M14 3l-4 9"/><path d="M6 12h10l2 9H4l2-9z"/>',
 "light": '<path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 00-3.5 10.9c.6.5 1 1.2 1 2.1h5c0-.9.4-1.6 1-2.1A6 6 0 0012 3z"/>',
 "wa": '<path d="M4 20l1.3-4A8 8 0 1112 20a8 8 0 01-4-1l-4 1z"/><path d="M9 9c0 3 3 6 6 6l1-1.5-2-1-1 1c-1-.5-2-1.5-2.5-2.5l1-1-1-2L9 9z"/>',
}
def asset(p):
    return ("/" if MODE == "prod" else "") + p

GBY = {g[0]: g for g in GALLERY}
def photo(g, cls="ph-card", lb=True):
    slug, _, cap, alt, cat, _s = g
    return (f'<figure class="{cls}" data-cat="{cat}"><a href="{asset("images/"+slug+".jpg")}" class="lb" data-cap="{html.escape(cap)}">'
            f'<img src="{asset("images/"+slug+"-sm.jpg")}" srcset="{asset("images/"+slug+"-sm.jpg")} 640w, {asset("images/"+slug+".jpg")} 1400w" '
            f'sizes="(max-width:600px) 100vw, 33vw" alt="{html.escape(alt)}" loading="lazy" decoding="async"></a>'
            f'<figcaption>{cap}</figcaption></figure>')

def photo_grid(items):
    return '<div class="pgrid">' + "".join(photo(g) for g in items) + '</div>'

LIGHTBOX = """<div id="lbx" class="lbx" hidden><button class="lbx-x" aria-label="Close">&times;</button><button class="lbx-p" aria-label="Previous">&#8249;</button><figure><img alt=""><figcaption></figcaption></figure><button class="lbx-n" aria-label="Next">&#8250;</button></div>
<script>(function(){var L=document.getElementById('lbx');if(!L)return;var I=L.querySelector('img'),C=L.querySelector('figcaption'),A=[],i=0;
function vis(){return Array.prototype.filter.call(document.querySelectorAll('a.lb'),function(a){return a.offsetParent!==null});}
function show(){var a=A[i];I.src=a.href;I.alt=a.querySelector('img').alt;C.textContent=a.dataset.cap;}
document.addEventListener('click',function(e){var a=e.target.closest('a.lb');if(!a)return;e.preventDefault();A=vis();i=A.indexOf(a);show();L.hidden=false;});
function mv(d){i=(i+d+A.length)%A.length;show();}
L.querySelector('.lbx-x').onclick=function(){L.hidden=true};L.querySelector('.lbx-p').onclick=function(){mv(-1)};L.querySelector('.lbx-n').onclick=function(){mv(1)};
L.addEventListener('click',function(e){if(e.target===L)L.hidden=true});
document.addEventListener('keydown',function(e){if(L.hidden)return;if(e.key==='Escape')L.hidden=true;if(e.key==='ArrowLeft')mv(-1);if(e.key==='ArrowRight')mv(1);});})();</script>"""

def icon(n, cls="ic"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{ICONS[n]}</svg>'

ADDRESS = {"@type": "PostalAddress", "streetAddress": STREET, "addressLocality": TOWN,
           "addressRegion": COUNTY, "addressCountry": "GB"}
BIZ_ID = SITE + "/#business"
AREA_NAMES = [a["town"] for a in AREAS] + ALSO

def business_schema():
    return {
      "@context": "https://schema.org", "@type": "HomeAndConstructionBusiness", "@id": BIZ_ID,
      "name": BRAND, "alternateName": ["PD Clarke", "Clarke Plastering"],
      "description": "Family run plastering, rendering and damp proofing company based in Angmering, West Sussex, with over 40 years' experience.",
      "url": SITE + "/", "telephone": TEL, "email": EMAIL,
      "founder": {"@type": "Person", "name": OWNER},
      "address": ADDRESS, "geo": {"@type": "GeoCoordinates", "latitude": LAT, "longitude": LNG},
      "areaServed": [{"@type": "Place", "name": f"{n}, West Sussex"} for n in AREA_NAMES],
      "priceRange": "££", "image": SITE + "/og-image.jpg", "logo": SITE + "/favicon.svg",
      "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
          "dayOfWeek": ["Monday","Tuesday","Wednesday","Thursday","Friday"], "opens": "08:00", "closes": "17:30"},
          {"@type": "OpeningHoursSpecification", "dayOfWeek": "Saturday", "opens": "08:00", "closes": "13:00"}],
      "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Plastering and rendering services",
          "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": s["name"], "url": canon(s["slug"])}} for s in SERVICES]},
      "knowsAbout": ["LED feature ceilings", "Tray ceilings", "Plastering", "Skimming", "Rendering", "Monocouche render", "Silicone render", "K Rend", "Damp proofing", "Lime plaster", "Dry lining", "Coving"],
    }

def crumbs(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i+1, "name": n, "item": canon(s)} for i,(n,s) in enumerate(items)]}

def faq_schema(faqs):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q,a in faqs]}

def head(title, desc, slug, schemas):
    sj = "\n".join(f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>' for s in schemas)
    return f'''<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{canon(slug)}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="geo.region" content="GB-WSX">
<meta name="geo.placename" content="Angmering">
<meta name="geo.position" content="{LAT};{LNG}">
<meta name="ICBM" content="{LAT}, {LNG}">
<meta property="og:type" content="website">
<meta property="og:locale" content="en_GB">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{canon(slug)}">
<meta property="og:image" content="{SITE}/og-image.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1f2a33">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{'/' if MODE=='prod' else ''}style.css">
{sj}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
'''

def header(active=""):
    svc = "".join(f'<li><a href="{link(s["slug"])}">{s["nav"]}</a></li>' for s in SERVICES)
    ar = "".join(f'<li><a href="{link(a["slug"])}">{a["town"]}</a></li>' for a in AREAS)
    def cls(k): return ' class="active"' if k == active else ''
    return f'''<div class="topbar"><div class="wrap">
<span>{icon("shield","ic sm")} Family run &middot; 40 years' experience &middot; Fully insured</span>
<a href="mailto:{EMAIL}">{icon("mail","ic sm")} {EMAIL}</a>
</div></div>
<header class="site-header"><div class="wrap hdr">
<a class="logo" href="{link('')}" aria-label="{BRAND} home"><span class="mark">PD</span><span class="lt"><b>PD Clarke</b><small>Plastering &amp; Rendering</small></span></a>
<input type="checkbox" id="nav-toggle" class="nav-toggle" aria-label="Open menu"><label for="nav-toggle" class="burger"><span></span><span></span><span></span></label>
<nav class="nav" aria-label="Main">
<ul>
<li><a href="{link('')}"{cls('home')}>Home</a></li>
<li class="dd"><a href="{link('services')}"{cls('services')}>Services</a><ul>{svc}</ul></li>
<li class="dd"><a href="{link('areas')}"{cls('areas')}>Areas</a><ul>{ar}</ul></li>
<li><a href="{link('gallery')}"{cls('gallery')}>Gallery</a></li>
<li><a href="{link('about')}"{cls('about')}>About</a></li>
<li><a href="{link('contact')}"{cls('contact')}>Contact</a></li>
</ul>
<a class="btn btn-call" href="tel:{TEL}">{icon("phone","ic sm")} {PHONE}</a>
</nav>
</div></header>
<main id="main">
'''

def cta_band(h="Need a plasterer you can rely on?", p="Free, no obligation quotes across Angmering and West Sussex. Call Phil directly, or send us a message."):
    return f'''<section class="cta-band"><div class="wrap">
<div><h2>{h}</h2><p>{p}</p></div>
<div class="cta-btns"><a class="btn btn-light" href="tel:{TEL}">{icon("phone","ic sm")} {PHONE}</a><a class="btn btn-ghost" href="{link('contact')}">Request a free quote</a></div>
</div></section>'''

def footer():
    svc = "".join(f'<li><a href="{link(s["slug"])}">{s["name"]}</a></li>' for s in SERVICES)
    ar = "".join(f'<li><a href="{link(a["slug"])}">Plasterer {a["town"]}</a></li>' for a in AREAS)
    return f'''</main>
<footer class="site-footer"><div class="wrap fgrid">
<div><a class="logo light" href="{link('')}"><span class="mark">PD</span><span class="lt"><b>PD Clarke</b><small>Plastering &amp; Rendering</small></span></a>
<p>Family run plasterers, renderers and damp proofing specialists based in Angmering, West Sussex. Over 40 years of quality workmanship. Fully insured.</p>
<p class="nap"><strong>{BRAND}</strong><br>{STREET}, {TOWN}<br>{COUNTY}<br><a href="tel:{TEL}">{PHONE}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></p></div>
<div><h3>Services</h3><ul>{svc}</ul></div>
<div><h3>Areas we cover</h3><ul>{ar}<li><a href="{link('areas')}">All areas</a></li></ul></div>
<div><h3>Company</h3><ul><li><a href="{link('about')}">About us</a></li><li><a href="{link('gallery')}">Gallery</a></li><li><a href="{link('contact')}">Free quote</a></li><li><a href="{link('privacy')}">Privacy</a></li></ul>
<h3>Opening hours</h3><p>Mon to Fri 8am to 5:30pm<br>Saturday 8am to 1pm</p></div>
</div>
<div class="wrap legal">&copy; <span id="yr">2026</span> {BRAND}. Phil Clarke trading as PD Clarke. All rights reserved.</div>
</footer>
<div class="mobile-bar"><a href="tel:{TEL}">{icon("phone","ic sm")} Call Phil</a><a href="https://wa.me/{WA}">{icon("wa","ic sm")} WhatsApp</a><a href="{link('contact')}">{icon("mail","ic sm")} Quote</a></div>
{LIGHTBOX}
<script>document.getElementById('yr').textContent=new Date().getFullYear();</script>
</body></html>'''

def page(name, title, desc, slug, schemas, body, active=""):
    with open(os.path.join(OUT, f"{name}.html"), "w") as f:
        f.write(head(title, desc, slug, schemas) + header(active) + body + footer())

def breadcrumb_html(items):
    parts = []
    for i,(n,s) in enumerate(items):
        parts.append(f'<a href="{link(s)}">{n}</a>' if i < len(items)-1 else f'<span aria-current="page">{n}</span>')
    return '<nav class="crumbs" aria-label="Breadcrumb"><div class="wrap">' + ' <span class="sep">/</span> '.join(parts) + '</div></nav>'

def faq_html(faqs, h="Frequently asked questions"):
    items = "".join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in faqs)
    return f'<section class="sec"><div class="wrap narrow"><h2>{h}</h2><div class="faq">{items}</div></div></section>'

TRUST = [("clock","40 years' experience","Four decades on the tools"),
         ("family","Family run business","You deal with Phil and family, start to finish"),
         ("shield","Fully insured","Public liability cover on every job"),
         ("broom","Clean and tidy","Floors and furniture protected, sites left swept")]

def trust_strip():
    return '<section class="trust"><div class="wrap tgrid">' + "".join(
        f'<div class="t">{icon(i)}<div><b>{h}</b><span>{p}</span></div></div>' for i,h,p in TRUST) + '</div></section>'

def svc_cards(exclude=None):
    return '<div class="cards">' + "".join(
        f'<a class="card" href="{link(s["slug"])}">{icon(s["icon"],"ic lg")}<h3>{s["name"]}</h3><p>{s["short"]}</p><span class="more">Find out more &rarr;</span></a>'
        for s in SERVICES if s["slug"] != exclude) + '</div>'

def gallery_slots(n=6, tag=""):
    out = []
    labels = ["Ceiling replaster", "Monocouche render", "Damp proofing &amp; replaster", "Full room reskim", "Render repair", "Lime plaster cottage", "Extension plastering", "Silicone render", "Artex covered"]
    for i in range(n):
        out.append(f'''<figure class="ba"><div class="ba-pair"><div class="ph before"><span>Before</span></div><div class="ph after"><span>After</span></div></div><figcaption>{labels[i % len(labels)]}{tag}</figcaption></figure>''')
    return '<div class="gallery">' + "".join(out) + '</div>'

# ---------------- HOME ----------------
home_faqs = [
 ("Where are you based and which areas do you cover?", "We are based in Woodlands Close, Angmering, and cover the whole of the Sussex coast and nearby villages including Rustington, East Preston, Littlehampton, Worthing, Goring, Ferring, Arundel and Bognor Regis."),
 ("Do you give free quotes?", "Yes. We will visit, look at the job and give you a clear written price with no obligation."),
 ("Are you insured?", "Yes, PD Clarke is fully insured, and we are happy to show proof of cover before starting work."),
 ("What plastering and rendering work do you do?", "Skimming, full replastering, ceilings, coving, dry lining, sand and cement render, monocouche and silicone render, pebble dash, lime plaster and damp proofing with specialist replastering."),
 ("How soon can you start?", "It depends on the time of year, but we always give you an honest start date when we quote. Call Phil on 07747 841811 to check availability."),
]
areas_inline = ", ".join(f'<a href="{link(a["slug"])}">{a["town"]}</a>' for a in AREAS)
home = f'''<section class="hero photo" style="--bg:url('{asset("images/led-tray-ceiling-living-room.jpg")}')"><div class="wrap hero-in">
<div class="hero-copy">
<p class="eyebrow">{icon("pin","ic sm")} Angmering &middot; Rustington &middot; Worthing &middot; Littlehampton</p>
<h1>Plasterers in Angmering &amp; West Sussex</h1>
<p class="lead">Plastering, rendering, monocouche, damp proofing and <strong>LED feature ceilings</strong> by a family firm with <strong>40 years' experience</strong>. Local, reliable, fully insured and proud of every finish.</p>
<div class="hero-btns"><a class="btn btn-primary" href="tel:{TEL}">{icon("phone","ic sm")} Call {PHONE}</a><a class="btn btn-outline" href="{link('contact')}">Get a free quote</a></div>
<ul class="ticks">{"".join(f'<li>{icon("check","ic sm")} {t}</li>' for t in ["Free, fixed written quotes","Speak directly to Phil","Clean, tidy and on time"])}</ul>
</div>
<div class="hero-card">
<h2>Free quote</h2><p>Tell us about your job and we will get back to you, usually the same day.</p>
<a class="btn btn-primary full" href="tel:{TEL}">{icon("phone","ic sm")} {PHONE}</a>
<a class="btn btn-wa full" href="https://wa.me/{WA}?text=Hi%20Phil%2C%20I%27d%20like%20a%20quote%20for%20some%20plastering%20work.">{icon("wa","ic sm")} WhatsApp photos of your job</a>
<a class="btn btn-outline full" href="mailto:{EMAIL}?subject=Quote%20request">{icon("mail","ic sm")} Email us</a>
</div>
</div></section>
{trust_strip()}
<section class="sec"><div class="wrap">
<div class="sec-head"><p class="eyebrow">What we do</p><h2>Plastering, rendering and damp proofing services</h2>
<p>Everything from a single ceiling repair to rendering a whole house. One firm, one point of contact, one standard of finish.</p></div>
{svc_cards()}
</div></section>
<section class="sec feature-band"><div class="wrap split">
<div>
<p class="eyebrow">Our speciality</p>
<h2>Feature ceilings with hidden LED lighting</h2>
<p>Tray ceilings, coffer ceilings and lighting recesses that bathe a room in soft light. LED light shows every flaw, so these ceilings need a plasterer who works to a perfect finish. That is exactly what we do.</p>
<ul class="list">{"".join(f'<li>{icon("check","ic sm")} {t}</li>' for t in ["Living rooms, kitchens and extensions","Bathrooms in moisture resistant board","Loft conversions and sloping ceilings"])}</ul>
<a class="btn btn-primary" href="{link('feature-ceilings')}">See feature ceilings</a>
</div>
<div class="feature-pics">{photo(GBY["led-tray-ceiling-bay-window"],"ph-card big")}{photo(GBY["led-coffer-ceiling-bathroom"],"ph-card")}{photo(GBY["led-lighting-loft-bedroom"],"ph-card")}</div>
</div></section>
<section class="sec alt"><div class="wrap split">
<div>
<p class="eyebrow">Why choose PD Clarke</p>
<h2>Four decades of getting it right first time</h2>
<p>PD Clarke is a family plastering company run by Phil Clarke from Angmering. For over 40 years we have plastered, rendered and repaired homes along the West Sussex coast, and a lot of our work still comes from people who recommend us to friends and neighbours.</p>
<p>We are not a call centre or a lead generation website. When you ring, you speak to Phil. He comes out to look at the job, gives you an honest opinion and a fixed price, and the same family team does the work.</p>
<ul class="list">{"".join(f'<li>{icon("check","ic sm")} {t}</li>' for t in ["Experienced with old and new buildings, from flint cottages to new builds","Honest advice, we will tell you if a cheaper fix will do","Fixed prices, no surprises at the end","Fully insured for your peace of mind","We turn up when we say we will"])}</ul>
<a class="btn btn-primary" href="{link('about')}">About the family</a>
</div>
<div class="stat-panel">
<div class="stat"><b>40+</b><span>years in the trade</span></div>
<div class="stat"><b>LED</b><span>feature ceiling specialists</span></div>
<div class="stat"><b>100%</b><span>family run</span></div>
<div class="stat"><b>Free</b><span>quotes and advice</span></div>
</div>
</div></section>
<section class="sec"><div class="wrap">
<div class="sec-head"><p class="eyebrow">How it works</p><h2>Simple, from first call to final sweep</h2></div>
<ol class="steps">
<li><b>Call or message</b><span>Ring Phil, or WhatsApp a few photos of the job.</span></li>
<li><b>Free visit</b><span>We look at the work and talk through the options.</span></li>
<li><b>Fixed quote</b><span>A clear written price and an honest start date.</span></li>
<li><b>Quality finish</b><span>Work done properly, protected and cleaned up.</span></li>
</ol>
</div></section>
<section class="sec alt"><div class="wrap">
<div class="sec-head"><p class="eyebrow">Our work</p><h2>Recent projects</h2><p>A selection of recent plastering, rendering and feature ceiling work.</p></div>
{photo_grid([GBY[k] for k in ["rear-extension-plastered","rendered-parapet-wall","open-plan-replaster","new-build-open-plan","loft-room-skimmed","hallway-skimmed"]])}
<p class="center"><a class="btn btn-outline" href="{link('gallery')}">View the full gallery</a></p>
</div></section>
<section class="sec"><div class="wrap narrow">
<p class="eyebrow">Areas we cover</p>
<h2>Your local plasterer on the Sussex coast</h2>
<p>From our base in Angmering we cover {areas_inline}, plus {", ".join(ALSO[:-1])} and {ALSO[-1]}. If you are nearby and not on the list, just ask.</p>
<p><a href="{link('areas')}">See all the areas we cover &rarr;</a></p>
</div></section>
{faq_html(home_faqs)}
{cta_band()}
'''
page("index", "Plasterers Angmering | Plastering, Rendering & Damp Proofing West Sussex | PD Clarke",
     "PD Clarke, family plasterers in Angmering with 40 years' experience. Plastering, rendering, monocouche, damp proofing and LED feature ceilings across Worthing, Rustington and West Sussex. Free quotes.",
     "", [business_schema(), faq_schema(home_faqs), {"@context":"https://schema.org","@type":"WebSite","name":BRAND,"url":SITE+"/"}], home, "home")

# ---------------- SERVICES HUB ----------------
svc_body = f'''{breadcrumb_html([("Home",""),("Services","services")])}
<section class="page-hero"><div class="wrap"><h1>Plastering and Rendering Services</h1><p class="lead">Every service is carried out by our own family team, to the same standard, across Angmering and West Sussex.</p></div></section>
<section class="sec"><div class="wrap">{svc_cards()}</div></section>
{trust_strip()}
{cta_band()}'''
page("services", "Plastering, Rendering & Damp Proofing Services | PD Clarke, Angmering",
     "All plastering services from PD Clarke: skimming, rendering, monocouche, damp proofing, lime plaster, ceilings, coving and dry lining across West Sussex.",
     "services", [business_schema(), crumbs([("Home",""),("Services","services")])], svc_body, "services")

# ---------------- SERVICE PAGES ----------------
for s in SERVICES:
    bc = [("Home",""),("Services","services"),(s["name"], s["slug"])]
    service_schema = {"@context":"https://schema.org","@type":"Service","name":s["name"],"serviceType":s["name"],
        "description":s["meta"],"url":canon(s["slug"]),"provider":{"@id":BIZ_ID},
        "areaServed":[{"@type":"Place","name":f"{n}, West Sussex"} for n in AREA_NAMES]}
    pics = [g for g in GALLERY if s["slug"] in g[5]][:6]
    work_html = (f'<section class="sec alt"><div class="wrap"><div class="sec-head"><h2>Recent {s["name"].lower()} work</h2></div>{photo_grid(pics)}<p class="center"><a class="btn btn-outline" href="{link("gallery")}">View the full gallery</a></p></div></section>') if pics else ""
    area_links = "".join(f'<li><a href="{link(a["slug"])}">{s["nav"]} in {a["town"]}</a></li>' for a in AREAS)
    body = f'''{breadcrumb_html(bc)}
<section class="page-hero"><div class="wrap"><p class="eyebrow">{icon(s["icon"],"ic sm")} {s["name"]}</p><h1>{s["h1"]}</h1><p class="lead">{s["lead"]}</p>
<div class="hero-btns"><a class="btn btn-primary" href="tel:{TEL}">{icon("phone","ic sm")} {PHONE}</a><a class="btn btn-outline" href="{link('contact')}">Free quote</a></div></div></section>
<section class="sec"><div class="wrap split wide-left">
<div class="prose">{"".join(f"<p>{p}</p>" for p in s["body"])}
<h2>What we do</h2>
<ul class="list">{"".join(f'<li>{icon("check","ic sm")} {i}</li>' for i in s["includes"])}</ul>
<h2>Why choose PD Clarke for {s["name"].lower()}?</h2>
<p>We are a family business with over 40 years in the trade, based in Angmering. You get honest advice, a fixed written price and the same experienced people doing the work from start to finish. We are fully insured, we protect your home and we clean up properly every day.</p>
</div>
<aside class="side">
<div class="side-card"><h3>Free quote</h3><p>Speak directly to Phil about your {s["name"].lower()} job.</p><a class="btn btn-primary full" href="tel:{TEL}">{icon("phone","ic sm")} {PHONE}</a><a class="btn btn-wa full" href="https://wa.me/{WA}">{icon("wa","ic sm")} WhatsApp photos</a><a class="btn btn-outline full" href="mailto:{EMAIL}?subject={s['name'].replace(' ','%20').replace('&','and')}%20quote">{icon("mail","ic sm")} Email</a></div>
<div class="side-card"><h3>Other services</h3><ul class="plain">{"".join(f'<li><a href="{link(o["slug"])}">{o["name"]}</a></li>' for o in SERVICES if o["slug"]!=s["slug"])}</ul></div>
</aside>
</div></section>
{work_html}
{faq_html(s["faqs"])}
<section class="sec"><div class="wrap narrow"><h2>{s["name"]} across West Sussex</h2><p>Based in Angmering, we provide {s["name"].lower()} throughout the local area, including:</p><ul class="cols">{area_links}</ul></div></section>
{cta_band(f"Looking for {s['name'].lower()} in West Sussex?")}'''
    page(s["slug"], s["title"], s["meta"], s["slug"],
         [service_schema, crumbs(bc), faq_schema(s["faqs"])], body, "services")

# ---------------- AREAS HUB ----------------
area_cards = "".join(f'<a class="card area" href="{link(a["slug"])}">{icon("pin","ic lg")}<h3>Plasterer in {a["town"]}</h3><p>{a["intro"]}</p><span class="more">{a["pc"]} &rarr;</span></a>' for a in AREAS)
areas_body = f'''{breadcrumb_html([("Home",""),("Areas","areas")])}
<section class="page-hero"><div class="wrap"><h1>Areas We Cover in West Sussex</h1><p class="lead">PD Clarke is based in Angmering and covers the coast from Worthing to Bognor Regis, and the villages inland.</p></div></section>
<section class="sec"><div class="wrap"><div class="cards">{area_cards}</div>
<div class="narrow" style="margin-top:2.5rem"><h2>We also cover</h2><p>{", ".join(ALSO)}. If your town is not listed, give Phil a call on <a href="tel:{TEL}">{PHONE}</a>.</p></div></div></section>
{cta_band()}'''
page("areas", "Areas Covered | Plasterer Angmering, Worthing, Littlehampton & West Sussex | PD Clarke",
     "PD Clarke covers Angmering, Rustington, East Preston, Littlehampton, Worthing, Goring, Ferring, Arundel, Bognor Regis and West Sussex for plastering and rendering.",
     "areas", [business_schema(), crumbs([("Home",""),("Areas","areas")])], areas_body, "areas")

# ---------------- AREA PAGES ----------------
for a in AREAS:
    bc = [("Home",""),("Areas","areas"),(a["town"], a["slug"])]
    afaqs = [
      (f"Do you cover all of {a['town']}?", f"Yes. We cover the whole of {a['town']} ({a['pc']}) and the surrounding area from our base in Angmering."),
      (f"How much does a plasterer cost in {a['town']}?", "Prices depend on the size of the job and the condition of the walls. We give free, fixed written quotes so you know exactly what you will pay."),
      (f"Do you do rendering and damp proofing in {a['town']} as well?", f"Yes. As well as internal plastering we offer external rendering, monocouche, damp proofing and lime work throughout {a['town']}."),
    ]
    svc_links = "".join(f'<li><a href="{link(s["slug"])}">{icon(s["icon"],"ic sm")} {s["name"]}</a></li>' for s in SERVICES)
    near = "".join(f'<li><a href="{link(b["slug"])}">Plasterer in {b["town"]}</a></li>' for b in AREAS if b["town"] in a["near"])
    body = f'''{breadcrumb_html(bc)}
<section class="page-hero"><div class="wrap"><p class="eyebrow">{icon("pin","ic sm")} {a["town"]}, {a["pc"]}</p><h1>Plasterer in {a["town"]}</h1>
<p class="lead">Plastering, rendering, monocouche and damp proofing in {a["town"]} by PD Clarke, a family firm with 40 years' experience.</p>
<div class="hero-btns"><a class="btn btn-primary" href="tel:{TEL}">{icon("phone","ic sm")} {PHONE}</a><a class="btn btn-outline" href="{link('contact')}">Free quote</a></div></div></section>
{trust_strip()}
<section class="sec"><div class="wrap split wide-left"><div class="prose">
<p>{a["intro"]}</p><p>{a["local"]}</p>
<h2>Plastering and rendering services in {a["town"]}</h2>
<ul class="svc-list">{svc_links}</ul>
<h2>Why {a["town"]} homeowners choose PD Clarke</h2>
<p>When you call, you speak to Phil Clarke himself. He will come and look at the job, give you straightforward advice and a fixed written price. The work is done by our own family team, fully insured, and we leave your home clean and tidy.</p>
</div>
<aside class="side"><div class="side-card"><h3>Free quote in {a["town"]}</h3><a class="btn btn-primary full" href="tel:{TEL}">{icon("phone","ic sm")} {PHONE}</a><a class="btn btn-wa full" href="https://wa.me/{WA}">{icon("wa","ic sm")} WhatsApp</a><a class="btn btn-outline full" href="mailto:{EMAIL}?subject=Quote%20in%20{a['town'].replace(' ','%20').replace('&','and')}">{icon("mail","ic sm")} Email</a></div>
<div class="side-card"><h3>Nearby areas</h3><ul class="plain">{near}</ul></div></aside>
</div></section>
{faq_html(afaqs)}
{cta_band(f"Need a plasterer in {a['town']}?")}'''
    page(a["slug"], f"Plasterer {a['town']} | Plastering & Rendering {a['pc']} | PD Clarke",
         f"Local plasterer covering {a['town']} ({a['pc']}). Plastering, skimming, rendering, monocouche and damp proofing. Family firm, 40 years' experience, fully insured. Free quotes.",
         a["slug"], [business_schema(), crumbs(bc), faq_schema(afaqs)], body, "areas")

# ---------------- GALLERY ----------------
cats = []
for g in GALLERY:
    if g[4] not in cats: cats.append(g[4])
filt = '<div class="filters" role="group" aria-label="Filter photos"><button class="on" data-f="all">All work</button>' + "".join(f'<button data-f="{c}">{c}</button>' for c in cats) + '</div>'
gal = f'''{breadcrumb_html([("Home",""),("Gallery","gallery")])}
<section class="page-hero"><div class="wrap"><h1>Our Work</h1><p class="lead">Feature ceilings, plastering, rendering and dry lining by PD Clarke. Tap any photo to see it larger.</p></div></section>
<section class="sec"><div class="wrap">
{filt}
{photo_grid(GALLERY)}
<script>document.querySelectorAll('.filters button').forEach(function(b){{b.onclick=function(){{document.querySelectorAll('.filters button').forEach(function(x){{x.classList.remove('on')}});b.classList.add('on');var f=b.dataset.f;document.querySelectorAll('.pgrid figure').forEach(function(fg){{fg.style.display=(f==='all'||fg.dataset.cat===f)?'':'none'}});}}}});</script>
</div></section>
{cta_band("Like what you see?")}'''
page("gallery", "Gallery | LED Feature Ceilings, Plastering & Rendering | PD Clarke",
     "Photos of LED feature ceilings, plastering, rendering and dry lining work by PD Clarke, family plasterers based in Angmering, West Sussex.",
     "gallery", [crumbs([("Home",""),("Gallery","gallery")])], gal, "gallery")

# ---------------- ABOUT ----------------
about = f'''{breadcrumb_html([("Home",""),("About","about")])}
<section class="page-hero"><div class="wrap"><h1>About PD Clarke Plastering</h1><p class="lead">A family plastering firm from Angmering, with over 40 years of experience on the tools.</p></div></section>
<section class="sec"><div class="wrap split wide-left"><div class="prose">
<p>PD Clarke is run by Phil Clarke, a plasterer who has spent more than 40 years learning the trade and perfecting it. Over that time we have worked on everything from Victorian terraces in Worthing and flint cottages in Angmering to new build estates and seafront homes along the coast.</p>
<p>We are a proper family business. That means you speak to the person who will be responsible for your job, you get honest advice rather than a sales pitch, and the work is done by people who care about their name and their reputation in the local area.</p>
<h2>How we work</h2>
<ul class="list">{"".join(f'<li>{icon("check","ic sm")} {t}</li>' for t in ["Free visits and fixed, written quotes","We arrive when we say we will","Floors, furniture and gardens protected","Clear communication throughout the job","Site cleaned at the end of every day","Fully insured for your peace of mind"])}</ul>
<h2>Old buildings and new</h2>
<p>Experience matters most on the difficult jobs. Older Sussex homes often need breathable lime plaster and careful damp diagnosis, while modern homes suit fast, crisp finishes like monocouche and silicone render. We know which is which, and we will always explain why we recommend something.</p>
</div>
<aside class="side"><figure class="ph-card about-pic"><img src="{asset('images/phil-clarke-on-site-sm.jpg')}" alt="PD Clarke plasterer on site" loading="lazy"><figcaption>On site with PD Clarke</figcaption></figure><div class="stat-panel">
<div class="stat"><b>40+</b><span>years' experience</span></div><div class="stat"><b>Family</b><span>run business</span></div>
<div class="stat"><b>Fully</b><span>insured</span></div><div class="stat"><b>Local</b><span>Angmering based</span></div></div></aside>
</div></section>
{cta_band()}'''
page("about", "About PD Clarke | Family Plasterers in Angmering for 40 Years",
     "Meet PD Clarke, a family plastering and rendering business run by Phil Clarke in Angmering, West Sussex, with over 40 years' experience. Fully insured.",
     "about", [business_schema(), crumbs([("Home",""),("About","about")])], about, "about")

# ---------------- CONTACT ----------------
opts = "".join(f'<option>{s["name"]}</option>' for s in SERVICES)
contact = f'''{breadcrumb_html([("Home",""),("Contact","contact")])}
<section class="page-hero"><div class="wrap"><h1>Get a Free Plastering Quote</h1><p class="lead">Call, WhatsApp or email. Photos of the job help us give you a quick idea of price.</p></div></section>
<section class="sec"><div class="wrap split">
<div>
<div class="contact-tiles">
<a class="tile" href="tel:{TEL}">{icon("phone","ic lg")}<b>Call Phil</b><span>{PHONE}</span></a>
<a class="tile" href="https://wa.me/{WA}">{icon("wa","ic lg")}<b>WhatsApp</b><span>Send photos of the job</span></a>
<a class="tile" href="mailto:{EMAIL}">{icon("mail","ic lg")}<b>Email</b><span>{EMAIL}</span></a>
<div class="tile">{icon("pin","ic lg")}<b>Based in</b><span>{STREET}, {TOWN}, {COUNTY}</span></div>
</div>
<p><strong>Opening hours:</strong> Monday to Friday 8am to 5:30pm, Saturday 8am to 1pm.</p>
</div>
<form class="qform" id="qform">
<h2>Send us your details</h2>
<label>Name<input name="name" required autocomplete="name"></label>
<label>Phone<input name="phone" type="tel" required autocomplete="tel"></label>
<label>Town or postcode<input name="town" autocomplete="postal-code"></label>
<label>Service<select name="service"><option>Not sure, please advise</option>{opts}</select></label>
<label>About the job<textarea name="msg" rows="5" placeholder="e.g. reskim lounge and hallway ceilings"></textarea></label>
<button class="btn btn-primary full" type="submit">Send enquiry</button>
<p class="small">This opens your email app with the details filled in. Prefer to talk? Call {PHONE}.</p>
</form>
</div></section>
<section class="map"><iframe title="Map of Angmering, West Sussex" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://www.google.com/maps?q=Woodlands+Close,+Angmering,+West+Sussex&output=embed"></iframe></section>
<script>
document.getElementById('qform').addEventListener('submit',function(e){{e.preventDefault();var f=e.target;
var b='Name: '+f.name.value+'\\nPhone: '+f.phone.value+'\\nTown: '+f.town.value+'\\nService: '+f.service.value+'\\n\\n'+f.msg.value;
location.href='mailto:{EMAIL}?subject='+encodeURIComponent('Quote request: '+f.service.value)+'&body='+encodeURIComponent(b);}});
</script>'''
page("contact", "Contact PD Clarke Plastering | Free Quotes | Angmering 07747 841811",
     "Contact PD Clarke for a free plastering, rendering or damp proofing quote in Angmering and West Sussex. Call Phil on 07747 841811 or WhatsApp photos.",
     "contact", [business_schema(), crumbs([("Home",""),("Contact","contact")])], contact, "contact")

# ---------------- PRIVACY & 404 ----------------
priv = f'''<section class="page-hero"><div class="wrap"><h1>Privacy</h1></div></section><section class="sec"><div class="wrap narrow prose">
<p>{BRAND} only uses the details you send us (by phone, email or WhatsApp) to reply to your enquiry and provide a quote. We do not sell or share your information. This website does not use advertising or tracking cookies.</p>
<p>To ask about or remove your information, email <a href="mailto:{EMAIL}">{EMAIL}</a>.</p></div></section>'''
page("privacy", "Privacy | PD Clarke Plastering", "Privacy notice for PD Clarke Plastering, Angmering.", "privacy", [], priv)
page("404", "Page not found | PD Clarke Plastering", "Page not found.", "", [],
     f'<section class="page-hero"><div class="wrap"><h1>Sorry, that page is not here</h1><p class="lead">Try the <a href="{link("")}">home page</a> or call Phil on <a href="tel:{TEL}">{PHONE}</a>.</p></div></section>')

# ---------------- STATIC FILES ----------------
[shutil.copy(x, OUT) for x in ("style.css","favicon.svg","og-image.jpg")]
shutil.copytree("img", os.path.join(OUT, "images"), dirs_exist_ok=True)
if MODE == "prod":
    urls = ["", "services"] + [s["slug"] for s in SERVICES] + ["areas"] + [a["slug"] for a in AREAS] + ["gallery", "about", "contact"]
    with open(f"{OUT}/sitemap.xml","w") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
                "".join(f"  <url><loc>{canon(u)}</loc><lastmod>2026-11-26</lastmod></url>\n" for u in urls) + "</urlset>\n")
    with open(f"{OUT}/robots.txt","w") as f:
        f.write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    with open(f"{OUT}/_headers","w") as f:
        f.write("/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Frame-Options: SAMEORIGIN\n\n/style.css\n  Cache-Control: public, max-age=604800\n/images/*\n  Cache-Control: public, max-age=2592000\n")
print("built", OUT, len(os.listdir(OUT)))
