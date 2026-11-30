"""Arma una DEMO de la agenda (mismo diseño y funciones que la plantilla, con datos de ejemplo
guardados en el navegador; no usa Supabase ni envía correos).
Uso:  python3 demos/demo.py demos/rubros/barberia.json ../demo/barberia/index.html
"""
import re, json, os, sys, base64
AQUI = os.path.dirname(os.path.abspath(__file__))
CFG_PATH, SALIDA = sys.argv[1], sys.argv[2]
cfg = json.load(open(CFG_PATH))
# Variante de colores opcional: demo.py cfg.json salida.html '{"ink":"#..","accent":"#..","bg":"#.."}'
if len(sys.argv) > 3: cfg['business'].update(json.loads(sys.argv[3]))

# Reutiliza construir.py tal cual (todas las mejoras de la plantilla) hasta el ensamblado final
src = open(os.path.join(AQUI, '..', 'construir.py')).read()
src = src[:src.index('\nout=s\n')]
g = {'__file__': os.path.join(AQUI, '..', 'construir.py'), '__name__': 'construir'}
sys_argv = sys.argv; sys.argv = ['x', 'https://demo.local', 'demo', '/dev/null']
exec(compile(src, 'construir.py', 'exec'), g)
sys.argv = sys_argv
s, sc, n2, n3, rep = g['s'], g['sc'], g['n2'], g['n3'], g['rep']

# Volver a usar el backend de demostración del diseño (localStorage), con rutas extra
for orig, name in ((sc[2], 'n2'), (sc[3], 'n3')):
    m = re.search(r'if\(window\.AGENDA_DEMO\)return(\(await Promise\.resolve\(\)\.then\(\(\)=>\(\w+\(\),\w+\)\)\))\.handle\(e,', orig)
    code = g[name] if name == 'n2' else n3
    new = rep(n2 if name == 'n2' else n3, 'return window.AGENDA_API(e,',
              'if(window.DEMO_EXTRA){let __x=window.DEMO_EXTRA(e);if(__x)return __x}return' + m.group(1) + '.handle(e,')
    if name == 'n2': n2 = new
    else: n3 = new

# Datos del negocio
biz = dict(cfg['business'])
foto = biz.pop('photo_file', None)
if foto:
    p = os.path.join(os.path.dirname(os.path.abspath(CFG_PATH)), foto)
    biz['photo'] = 'data:image/jpeg;base64,' + base64.b64encode(open(p, 'rb').read()).decode()
conf = {
    'business': biz,
    'demoReviewComments': cfg['reviews'], 'demoNames': cfg['names'],
    'demoKey': 'demo-' + cfg['id'] + '-v' + str(cfg.get('dataVersion', 1)) + 's2', 'demoDensity': cfg.get('density', .05), 'demoPastDensity': .3,
    'timezone': 'America/Santiago', 'daysAhead': 30, 'slotStep': cfg.get('slotStep', 15),
    'minNoticeMinutes': 60, 'holdMinutes': cfg.get('holdMinutes', 30), 'reminderHoursBefore': 24, 'reviewDelayHours': 3,
    'googleReviewUrl': '', 'services': cfg['services'], 'hours': cfg['hours'],
}
LIT = json.dumps(conf, ensure_ascii=False)
for name, var in (('n2', 'b'), ('n3', 'w')):
    code = n2 if name == 'n2' else n3
    i = code.index(var + '={business:'); k = i + len(var) + 1; d = 0
    for j in range(k, len(code)):
        d += {'{': 1, '}': -1}.get(code[j], 0)
        if d == 0: break
    code = code[:i] + var + '=' + LIT + code[j + 1:]
    if name == 'n2': n2 = code
    else: n3 = code

# Cómo se le dice a quien reserva (pacientes / clientes / clientas)
VOC = {
  'pacientes_f': [],
  'pacientes': [('otras pacientes', 'otros pacientes'), ('otra paciente', 'otro paciente'), ('tus pacientes', 'tus pacientes')],
  'clientes': [('otras pacientes', 'otros clientes'), ('otra paciente', 'otro cliente'), ('Pacientes', 'Clientes'), ('pacientes', 'clientes'), ('paciente', 'cliente')],
  'clientas': [('Pacientes', 'Clientas'), ('pacientes', 'clientas'), ('paciente', 'clienta')],
}[cfg.get('gente', 'pacientes_f')]
for a, b in VOC:
    n2 = n2.replace(a, b); n3 = n3.replace(a, b)
# mensajes de PlanesSM se quedan igual (hablan del producto)

out = s
out = rep(out, sc[2], n2); out = rep(out, sc[3], n3)
nom = biz['name']
out = rep(out, '<title>Demo · Agenda online Matrona Eileen Cartes</title>', f'<title>Demo · Agenda online {nom}</title>')
out = rep(out, "<span>Demo preparada por Solís Media para Matrona Eileen Cartes</span>", f"<span><a href=\"../\" style=\"color:inherit;padding:0;background:none\">‹ Demos</a> · {cfg['rubro']}</span>")
out = rep(out, '>Panel de Eileen</a>', '>' + cfg['panel'] + '</a>') if cfg.get('panel') else rep(out, '>Panel de Eileen</a>', '>Panel del profesional</a>' if cfg.get('gente') != 'pacientes_f' and cfg.get('gente') != 'clientas' else '>Panel de la profesional</a>')
out = rep(out, '>Agenda para pacientes</a>', '>Agenda para ' + {'clientes': 'clientes', 'clientas': 'clientas'}.get(cfg.get('gente'), 'pacientes') + '</a>')
out = out.replace('background:#4E2145;color:#fff', f'background:{biz["ink"]};color:#fff').replace('color:#4E2145}', f'color:{biz["ink"]}}}')
out = out.replace('.demo-nav a.on{background:#F6BDE0', f'.demo-nav a.on{{background:{biz["accent"]}')
out = out.replace(' <a href="privacidad.html" target="_blank" rel="noopener" style="color:inherit">Política de privacidad</a>', '')
out = rep(out, '<p class="foot" id="foot"></p>', '<p class="foot" id="foot"></p>\n  <p class="foot">Agenda de demostración · Desarrollada por <a href="https://solismedia.cl">www.solismedia.cl</a></p>')
# Foto más grande y nombre con tipografía más sofisticada
out = out.replace('</style>', '\n.head .mark{width:78px;height:78px;border-radius:24px;font-size:26px}.head p{margin-top:4px}\n</style>', 1)
out = rep(out, '<button class="svc" data-id="${v(n.id)}">', '<button class="svc${n.photo?" hasimg":""}" data-id="${v(n.id)}">${n.photo?`<img class="svcimg" src="${(window.GFOTO||{})[n.photo]||""}" alt="" loading="lazy">`:""}')
out = out.replace('</style>', '.svc.hasimg{grid-template-columns:72px 1fr auto;column-gap:14px}.svc .svcimg{grid-row:1/span 2;width:72px;height:72px;border-radius:14px;object-fit:cover;align-self:center;background:var(--accent)}.svc.hasimg .meta{grid-column:2/-1}\n</style>', 1)
# Si el día elegido de entrada no tiene horas (p. ej. hoy ya lleno), pasar solo al siguiente día con horas
out = rep(out, 'S.querySelector(".day.sel")?.scrollIntoView({block:"nearest",inline:"nearest"}),$e()}', 'S.querySelector(".day.sel")?.scrollIntoView({block:"nearest",inline:"nearest"}),window.__auto=20,$e()}')
out = rep(out, "if(!t.length){e.innerHTML='<div class=\"empty\">", "if(!t.length&&window.__auto>0){window.__auto--;let nx=S.querySelector(\".day.sel\")?.nextElementSibling;if(nx){nx.click();nx.scrollIntoView({block:\"nearest\",inline:\"nearest\"});return}}window.__auto=0;if(!t.length){e.innerHTML='<div class=\"empty\">")
# Galería de fotos del lugar (opcional): al lado de la agenda en computador, en fila deslizable en celular
gal = cfg.get('gallery')
if gal:
    import html as H
    carpeta = os.path.dirname(os.path.abspath(CFG_PATH))
    def uri(f):
        tipo = 'webp' if f.endswith('.webp') else 'jpeg'
        return f'data:image/{tipo};base64,' + base64.b64encode(open(os.path.join(carpeta, f), 'rb').read()).decode()
    figs = ''.join(f'<button type="button" class="gph" aria-label="Ver foto: {H.escape(p["alt"])}"><img src="{uri(p["file"])}" alt="{H.escape(p["alt"])}" loading="lazy"></button>' for p in gal['photos'])
    bloque = (f'<aside class="galeria" aria-label="{H.escape(gal["title"])}"><h2>{H.escape(gal["title"])}</h2>'
              f'<div class="gfotos">{figs}</div>' + (f'<p class="gcred">{H.escape(gal["credit"])}</p>' if gal.get('credit') else '') + '</aside>')
    out = rep(out, '<div class="socials" id="socials"></div>', '<div class="socials" id="socials"></div>\n  ' + bloque)
    # Fotos dentro de cada servicio (campo "photo" del servicio = archivo de la galería)
    usadas = {sv['photo'] for sv in cfg['services'] if sv.get('photo')}
    if usadas:
        mapa = json.dumps({f: uri(f) for f in usadas})
        out = rep(out, '<script>window.AGENDA_DEMO = true;', '<script>window.GFOTO=' + mapa + ';</script>\n<script>window.AGENDA_DEMO = true;')
    out = out.replace('</style>', '''
.galeria{margin:0 0 20px}.galeria h2{font-size:15px;margin:0 0 10px;letter-spacing:.01em}
.gfotos{display:flex;gap:10px;overflow-x:auto;scroll-snap-type:x mandatory;padding-bottom:4px;margin:0 -16px;padding-left:16px;padding-right:16px;scrollbar-width:none}
.gfotos::-webkit-scrollbar{display:none}
.gph{flex:none;width:128px;aspect-ratio:9/14;padding:0;border:0;border-radius:18px;overflow:hidden;background:var(--accent);cursor:zoom-in;scroll-snap-align:start;box-shadow:0 6px 18px rgba(0,0,0,.08)}
.gph img{width:100%;height:100%;object-fit:cover;display:block;transition:transform .3s}.gph:hover img{transform:scale(1.04)}
.gcred{font-size:12.5px;opacity:.65;margin:8px 0 0}
.gbox{position:fixed;inset:0;z-index:50;background:rgba(10,20,15,.86);display:flex;align-items:center;justify-content:center;padding:20px;cursor:zoom-out}
.gbox img{max-width:100%;max-height:100%;border-radius:16px}
@media (min-width:1000px){
 .wrap{max-width:1000px;display:grid;grid-template-columns:330px minmax(0,580px);column-gap:40px;justify-content:center;align-items:start}
 .wrap>*{grid-column:2}
 .wrap>.galeria{grid-column:1;grid-row:1/span 6;position:sticky;top:24px;margin:0}
 .galeria h2{font-size:17px}
 .gfotos{display:grid;grid-template-columns:1fr 1fr;overflow:visible;margin:0;padding:0}
 .gph{width:auto}
}
</style>''', 1)
    out = out.replace('</body>', '<script>document.addEventListener("click",function(e){var b=e.target.closest&&e.target.closest(".gph");if(b){var d=document.createElement("div");d.className="gbox";d.innerHTML="<img alt=\'\'>";d.firstChild.src=b.querySelector("img").src;d.onclick=function(){d.remove()};document.body.appendChild(d)}});document.addEventListener("keydown",function(e){if(e.key==="Escape"){var d=document.querySelector(".gbox");if(d)d.remove()}})</script>\n</body>', 1)
# Instagram y web de ejemplo: se ven, pero no llevan a ninguna parte
out = out.replace('</body>', '<script>document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest("a.soc");if(a&&!/wa\\.me/.test(a.href))e.preventDefault()},true)</script>\n</body>', 1)
PLAN = {"plan": {"plan": "agenda", "estado": "prueba", "desde": None, "proximo_cobro": None, "monto": 24990, "link_pago": None, "nota": "Demo: así ves tu suscripción."}}
OPS = [{"nombre": n, "rating": r, "comment": c} for n, r, c in zip(cfg['names'], [5, 5, 5, 4, 5, 5], cfg['reviews'])]
prom = round(sum(o['rating'] for o in OPS) / len(OPS), 1)
extra = ('<script>window.AGENDA_DEMO = true;window.DEMO_EXTRA=function(u){u=String(u);'
         'if(u.indexOf("/api/opiniones")===0)return Promise.resolve(' + json.dumps({"total": 23, "promedio": prom, "items": OPS}, ensure_ascii=False) + ');'
         'if(u.indexOf("/api/admin/plan")===0)return Promise.resolve(' + json.dumps(PLAN) + ');return null};</script>')
out = rep(out, '<script>window.AGENDA_DEMO = true;</script>', extra)
# Servicios tipo "evento" (campo "evento": true): preguntas extra al reservar y abono con datos de transferencia
ev = cfg.get('evento')
if ev:
    EVJS = r'''<script>(function(){var E=__EV__;
function esc(x){return String(x==null?"":x).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function plata(n){return "$"+Math.round(n).toLocaleString("es-CL")}
function precio(s){var m=String(s.price||"").replace(/\D/g,"");return m?+m:0}
window.XQ=function(s,f){if(!s||!s.evento)return"";f=f||{};var ch=(f.__ex||[]);
 return '<div class="evbox"><h3>'+esc(E.titulo)+'</h3><div class="row2"><div class="field"><label for="ninos">'+esc(E.ninos)+'</label><input id="ninos" name="ninos" type="number" inputmode="numeric" min="1" max="'+(E.maxNinos||99)+'" required value="'+esc(f.ninos)+'"></div>'
 +'<div class="field"><label for="adultos">'+esc(E.adultos)+' <span>(opcional)</span></label><input id="adultos" name="adultos" type="number" inputmode="numeric" min="0" value="'+esc(f.adultos)+'"></div></div>'
 +'<div class="field"><label for="tematica">'+esc(E.tematica)+'</label><input id="tematica" name="tematica" maxlength="80" placeholder="Ej: Stitch · Martina, 6 años" value="'+esc(f.tematica)+'"></div>'
 +'<div class="field"><label>¿Necesitas algo especial? <span>(opcional)</span></label><div class="evchips">'+E.extras.map(function(x){return '<label class="evchip"><input type="checkbox" name="extra" value="'+esc(x)+'"'+(ch.indexOf(x)>=0?" checked":"")+'><span>'+esc(x)+'</span></label>'}).join("")+'</div></div></div>'};
window.XV=function(s,a){if(!s||!s.evento)return"";var f=document.getElementById("f");a.__ex=f?[].slice.call(f.querySelectorAll('input[name=extra]:checked')).map(function(i){return i.value}):[];
 var n=+a.ninos;if(!n||n<1)return"Cuéntanos cuántos niños vienen.";if(E.maxNinos&&n>E.maxNinos)return"La casa recibe hasta "+E.maxNinos+" niños. Escríbenos por WhatsApp si son más.";return""};
window.XN=function(s,a){var b={};for(var k in a)if(["ninos","adultos","tematica","extra","__ex"].indexOf(k)<0)b[k]=a[k];if(!s||!s.evento)return b;
 var p=["Niños: "+a.ninos];if(a.adultos)p.push("Adultos: "+a.adultos);if(a.tematica)p.push("Temática: "+a.tematica);if(a.__ex&&a.__ex.length)p.push("Especial: "+a.__ex.join(", "));
 var ab=E.abono,t=precio(s);if(ab&&t)p.push("Abono "+ab.porcentaje+"% ("+plata(t*ab.porcentaje/100)+"): pendiente");
 b.note=p.join(" · ")+(a.note?" · "+a.note:"");return b};
window.XA=function(s){var ab=E.abono;return !!(s&&s.evento&&ab&&precio(s))};
window.XB=function(s,f){var ab=E.abono,t=precio(s),m=t*ab.porcentaje/100;
 var filas=[["Titular",ab.titular],["RUT",ab.rut],["Banco",ab.banco],["Tipo de cuenta",ab.tipo],["N° de cuenta",ab.numero],["Correo",ab.correo],["Monto",plata(m)]];
 var txt=filas.map(function(r){return r[0]+": "+r[1]}).join("\n");
 return '<div class="abono"><div class="abtop"><span>Abono para confirmar</span><b>'+plata(m)+'</b><small>'+ab.porcentaje+'% de '+plata(t)+' · el resto se paga el día de la celebración</small></div>'
 +'<dl>'+filas.slice(0,6).map(function(r){return '<div><dt>'+esc(r[0])+'</dt><dd>'+esc(r[1])+'</dd></div>'}).join("")+'</dl>'
 +'<button type="button" class="btn ghost abcopy" data-t="'+esc(txt)+'">Copiar datos de transferencia</button>'
 +'<p class="abnota">Tienes '+ab.plazoHoras+' horas para transferir. Si no recibimos el abono, la fecha se libera.</p>'
 +(f&&f.ninos?'<p class="abres">'+esc(f.ninos)+' niños'+(f.adultos?' · '+esc(f.adultos)+' adultos':'')+(f.tematica?' · '+esc(f.tematica):'')+'</p>':'')
 +'<p class="abdemo">Datos bancarios de ejemplo</p></div>'};
document.addEventListener("click",function(e){var b=e.target.closest&&e.target.closest(".abcopy");if(!b)return;var t=b.getAttribute("data-t");
 (navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){b.textContent="¡Datos copiados!"},function(){b.textContent="Mantén presionado para copiar"});setTimeout(function(){b.textContent="Copiar datos de transferencia"},2500)});
})();</script>'''.replace('__EV__', json.dumps(ev, ensure_ascii=False))
    out = out.replace('</body>', EVJS + '\n</body>', 1)
    out = rep(out, '<div class="field"><label for="note">Comentario <span>(opcional)</span></label>',
              '${window.XQ?window.XQ(p.service,n):""}<div class="field"><label for="note">${p.service&&p.service.evento?"Otro comentario":"Comentario"} <span>(opcional)</span></label>')
    out = rep(out, 'let a=Object.fromEntries(new FormData(t.target));if(!a.consent){',
              'let a=Object.fromEntries(new FormData(t.target));if(window.XV){let __e=window.XV(p.service,a);if(__e){p.form=a;_e(__e);return}}if(!a.consent){')
    out = rep(out, 'R("/api/bookings",{method:"POST",body:{...a,service:p.service.id',
              'R("/api/bookings",{method:"POST",body:{...(window.XN?window.XN(p.service,a):a),service:p.service.id')
    out = rep(out, 'Mi nombre es ${n.name}.`;S.innerHTML=`<div class="done"><div class="icon">✓</div><h2>¡Tu hora está reservada!</h2><p>Te enviamos un correo con los detalles y un enlace por si necesitas cancelar. Un día antes te llegará un recordatorio.</p>${oe()}',
              'Mi nombre es ${n.name}.`;let __ab=window.XA&&window.XA(p.service);if(__ab)m+=" Te envío el comprobante del abono.";S.innerHTML=`<div class="done"><div class="icon">✓</div><h2>${__ab?"¡Tu fecha quedó apartada!":"¡Tu hora está reservada!"}</h2><p>${__ab?"Para dejarla confirmada, transfiere el abono y envíanos el comprobante por WhatsApp.":"Te enviamos un correo con los detalles y un enlace por si necesitas cancelar. Un día antes te llegará un recordatorio."}</p>${oe()}${__ab?window.XB(p.service,n):""}')
    # Panel: comentario en líneas, estado "esperando abono" y botón para marcar el abono como recibido
    out = rep(out, '<span class="k">Comentario</span><br>${p(e.note)}</p>', '<span class="k">Comentario</span><br>${p(e.note).split(" · ").join("<br>")}</p>')
    out = rep(out, '${e.status==="pending"?"Por confirmar (esperando que confirme por correo)"', '${e.status==="pending"&&/Abono/.test(e.note||"")?"Por confirmar · esperando el abono":e.status==="pending"?"Por confirmar (esperando que confirme por correo)"')
    out = rep(out, '${n?"":\'<button class="btn ghost small" data-c>Cancelar hora</button>\'}', '${e.status==="pending"&&/Abono/.test(e.note||"")?`<button class="btn small" onclick="window.XOK(\'${p(e.id)}\')">Abono recibido ✓</button>`:""}${n?"":\'<button class="btn ghost small" data-c>Cancelar hora</button>\'}')
    out = out.replace('</body>', '<script>window.XOK=function(id){for(var k in localStorage){if(k.indexOf("agenda-demo-")!==0)continue;try{var d=JSON.parse(localStorage.getItem(k));var b=(d.bookings||[]).find(function(x){return x.id===id});if(b){b.status="confirmed";b.note=String(b.note||"").replace(": pendiente",": recibido ✓");localStorage.setItem(k,JSON.stringify(d));location.reload();return}}catch(e){}}}</script>\n</body>', 1)
    out = rep(out, '<button class="btn dark" id="go">Reservar hora</button>', '<button class="btn dark" id="go">${p.service&&p.service.evento?"Apartar mi fecha":"Reservar hora"}</button>')
    out = rep(out, 'rel="noopener">Avisar por WhatsApp</a>`', 'rel="noopener">${__ab?"Enviar comprobante por WhatsApp":"Avisar por WhatsApp"}</a>`')
    out = out.replace('</style>', '''
.evbox{background:color-mix(in srgb,var(--accent) 22%,#fff);border:1px solid color-mix(in srgb,var(--accent) 60%,#fff);border-radius:18px;padding:14px 14px 2px;margin:0 0 14px}
.evbox h3{font-size:15px;margin:0 0 10px}
.evchips{display:flex;flex-wrap:wrap;gap:8px}
.evbox .evchips .evchip{display:inline-flex;cursor:pointer;margin:0;padding:0;line-height:1.2;font-weight:600}
.evchip input{position:absolute;opacity:0;pointer-events:none}
.evchip span{display:inline-block;border:1.5px solid var(--line,#ddd);background:#fff;border-radius:999px;padding:7px 12px;font-size:13.5px;font-weight:600;color:var(--text,#222);transition:.15s}
.evchip input:checked+span{background:var(--ink);border-color:var(--ink);color:#fff}
.evchip input:focus-visible+span{outline:2px solid var(--ink);outline-offset:2px}
.abono{text-align:left;border:2px dashed var(--ink);border-radius:20px;padding:16px;margin:14px 0}
.abtop{text-align:center;margin-bottom:12px}.abtop span{display:block;font-size:13px;font-weight:700;opacity:.7;text-transform:uppercase;letter-spacing:.04em}
.abtop b{display:block;font-size:30px;color:var(--ink);line-height:1.2}.abtop small{font-size:12.5px;opacity:.7}
.abono dl{margin:0 0 12px;display:grid;gap:6px}.abono dl div{display:flex;justify-content:space-between;gap:10px;font-size:14px;border-bottom:1px solid rgba(0,0,0,.06);padding-bottom:6px}
.abono dt{opacity:.65}.abono dd{margin:0;font-weight:700;text-align:right}
.abnota{font-size:12.5px;opacity:.75;margin:10px 0 0;text-align:center}.abres{font-size:13px;margin:6px 0 0;text-align:center;font-weight:600}
.abdemo{font-size:11px;opacity:.5;margin:6px 0 0;text-align:center}
</style>''', 1)
# Horas de ejemplo: nunca dejar un día sin espacio para el servicio más largo (si no, aparece "No quedan horas")
_pat = re.compile(r'for\(let (\w+) of (\w+)\.slice\(0,10\)\)for\(let (\w+) of (\w+)\.services\)for\(let (\w+) of (\w+)\(\{config:\4,date:\1,service:\3,data:(\w+)\(\)\}\)\)(.*?)token:`seed\$\{(\w+)\.seq\}`\}\)')
def _fix(m):
    f, cfgv, B, D, R = m.group(1), m.group(4), m.group(6), m.group(7), m.group(9)
    return m.group(0) + f';if(!{cfgv}.services.every(z=>{B}({{config:{cfgv},date:{f},service:z,data:{D}()}}).length>=2)){R}.bookings.pop()'
out, _n = _pat.subn(_fix, out)
assert _n == 2, ('semilla demo', _n)
assert 'Eileen' not in out and '74813574' not in out, 'quedaron datos de Eileen'
os.makedirs(os.path.dirname(os.path.abspath(SALIDA)), exist_ok=True)
open(SALIDA, 'w').write(out)
print(cfg['id'], len(out))
