"""Demo de un negocio con varios profesionales (opción "una agenda por persona"):
página para elegir con quién atenderse + una agenda demo por persona.
Uso:  python3 demos/equipo.py demos/rubros/goleros.json ../../demos/goleros
El JSON del negocio debe tener "equipo": [{"id","nombre","rol","iniciales"}] y opcionalmente "equipoTitulo".
"""
import json, os, sys, subprocess, html, base64, shutil
AQUI = os.path.dirname(os.path.abspath(__file__))
CFG, SALIDA = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
cfg = json.load(open(CFG)); carpeta = os.path.dirname(CFG); b = cfg['business']
os.makedirs(SALIDA, exist_ok=True)
E = html.escape

# 1) Una agenda demo por persona
for p in cfg['equipo']:
    c = json.loads(json.dumps(cfg)); c.pop('equipo', None)
    c['id'] = cfg['id'] + '-' + p['id']
    c['rubro'] = p['nombre']
    c['business']['tagline'] = f"Agenda de {p['nombre']} · {p['rol']}"
    c['panel'] = f"Panel de {p['nombre'].split()[0]}"
    if p.get('servicios'): c['services'] = [s for s in cfg['services'] if s['id'] in p['servicios']]
    tmp = os.path.join(carpeta, f"_tmp_{c['id']}.json")
    json.dump(c, open(tmp, 'w'), ensure_ascii=False)
    try:
        out = os.path.join(SALIDA, p['id'], 'index.html')
        subprocess.run([sys.executable, os.path.join(AQUI, 'demo.py'), tmp, out], check=True)
    finally:
        os.remove(tmp)
    s = open(out).read()
    s = s.replace('>‹ Demos</a> · ', '>‹ Elegir barbero</a> · ' if 'barber' in cfg['rubro'].lower() else '>‹ Elegir profesional</a> · ', 1)
    open(out, 'w').write(s)

# 2) Página para elegir con quién
def uri(f):
    t = 'webp' if f.endswith('.webp') else 'jpeg'
    return f'data:image/{t};base64,' + base64.b64encode(open(os.path.join(carpeta, f), 'rb').read()).decode()
logo = uri(b['photo_file']) if b.get('photo_file') else ''
fotos = ''.join(f'<img src="{uri(f["file"])}" alt="{E(f["alt"])}" loading="lazy">' for f in cfg.get('gallery', {}).get('photos', []))
gente = ''.join(f'''<a class="pro" href="{p['id']}/"><span class="av">{E(p.get('iniciales') or ''.join(w[0] for w in p['nombre'].split()[:2]))}</span><span class="tx"><b>{E(p['nombre'])}</b><small>{E(p['rol'])}</small></span><span class="go">Ver horas →</span></a>''' for p in cfg['equipo'])
paneles = ' · '.join(f'<a href="{p["id"]}/#panel">{E(p["nombre"].split()[0])}</a>' for p in cfg['equipo'])
titulo = cfg.get('equipoTitulo', '¿Con quién te quieres atender?')
ig = b.get('instagram'); wa = ''.join(ch for ch in str(b.get('whatsapp', '')) if ch.isdigit())
page = f'''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Demo · Reserva en {E(b['name'])}</title><meta name="robots" content="noindex">
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap" rel="stylesheet">
<style>
:root{{--ink:{b['ink']};--ac:{b['accent']};--bg:{b['bg']}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font-family:"Plus Jakarta Sans",system-ui,sans-serif}}
.top{{background:var(--ink);color:#fff;text-align:center;padding:9px 12px;font-size:13px}}.top a{{color:#fff;opacity:.85;text-decoration:none}}
main{{max-width:560px;margin:0 auto;padding:26px 16px 40px}}
.head{{display:flex;gap:16px;align-items:center}}.head img{{width:78px;height:78px;border-radius:24px;object-fit:cover;background:var(--ac)}}
h1{{font-size:24px;margin:0;line-height:1.15}}.head p{{margin:4px 0 0;font-size:14px;opacity:.7}}
.soc{{display:flex;gap:8px;margin:16px 0 18px;flex-wrap:wrap}}.soc a{{border:1px solid rgba(0,0,0,.12);background:#fff;border-radius:999px;padding:8px 14px;font-size:14px;font-weight:600;color:inherit;text-decoration:none}}
.fotos{{display:flex;gap:10px;overflow-x:auto;margin:0 -16px 22px;padding:0 16px;scrollbar-width:none}}.fotos::-webkit-scrollbar{{display:none}}
.fotos img{{flex:none;width:118px;aspect-ratio:9/14;object-fit:cover;border-radius:16px}}
.card{{background:#fff;border-radius:24px;padding:20px 16px;box-shadow:0 10px 30px rgba(0,0,0,.06)}}
h2{{font-size:20px;margin:0 0 4px}}.sub{{margin:0 0 16px;font-size:14px;opacity:.7}}
.pro{{display:flex;align-items:center;gap:14px;padding:14px;border:1.5px solid rgba(0,0,0,.1);border-radius:18px;text-decoration:none;color:inherit;margin-bottom:10px;transition:.15s}}
.pro:hover{{border-color:var(--ink);transform:translateY(-1px)}}
.av{{width:56px;height:56px;border-radius:50%;background:var(--ink);color:var(--ac);display:grid;place-items:center;font-weight:800;font-size:19px;flex:none}}
.tx b{{display:block;font-size:17px}}.tx small{{opacity:.65;font-size:13.5px}}
.go{{margin-left:auto;background:var(--ac);color:var(--ink);font-weight:700;font-size:13.5px;padding:8px 12px;border-radius:999px;white-space:nowrap}}
.foot{{text-align:center;font-size:13px;opacity:.65;margin:18px 0 0}}.foot a{{color:inherit}}
</style></head><body>
<div class="top"><a href="../">‹ Demos</a> · {E(cfg['rubro'])}</div>
<main>
<div class="head">{f'<img src="{logo}" alt="">' if logo else ''}<div><h1>{E(b['name'])}</h1><p>{E(b['address'])}</p></div></div>
<div class="soc">{f'<a href="https://wa.me/{wa}" target="_blank" rel="noopener">WhatsApp</a>' if wa else ''}{f'<a href="#" onclick="return false">Instagram</a>' if ig else ''}</div>
{f'<div class="fotos">{fotos}</div>' if fotos else ''}
<section class="card"><h2>{E(titulo)}</h2><p class="sub">Cada uno tiene su propia agenda. Elige y ve sus horas libres.</p>{gente}</section>
<p class="foot">Panel de cada barbero: {paneles}</p>
<p class="foot">Agenda de demostración · Desarrollada por <a href="https://solismedia.cl">www.solismedia.cl</a></p>
</main></body></html>'''
open(os.path.join(SALIDA, 'index.html'), 'w').write(page)
print('equipo ok', [p['id'] for p in cfg['equipo']])
