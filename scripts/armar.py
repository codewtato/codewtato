"""Arma las imágenes del perfil (assets/*.svg) con el estilo de matiasdagostino.me.

Correr:  python scripts/armar.py   (necesita fonttools y pillow)
GitHub guarda las imágenes viejas un buen rato: si cambia una, conviene cambiarle el nombre acá y en el README.
"""
import base64, io, sys
from pathlib import Path
from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
WEB = Path(sys.argv[1] if len(sys.argv) > 1 else RAIZ.parent / 'mi-portfolio-web') / 'public' / 'media'
N, C, NAR = '#0C0C0E', '#FFFDF8', '#FF6A3D'

base = lambda **e: instantiateVariableFont(TTFont(RAIZ / 'scripts' / 'Bricolage.ttf'), {'wdth': 100, **e})
FUENTES = {'T': base(opsz=96, wght=700), 'X': base(opsz=20, wght=550), 'B': base(opsz=20, wght=650)}
def guardar_en_memoria(f):
    b = io.BytesIO(); f.save(b); return b.getvalue()
CRUDAS = {k: guardar_en_memoria(f) for k, f in FUENTES.items()}

def ancho(texto, tam, f='T', ls=0):
    c, h, u = FUENTES[f].getBestCmap(), FUENTES[f]['hmtx'], FUENTES[f]['head'].unitsPerEm
    return sum(h[c[ord(x)]][0] for x in texto) / u * tam + ls * tam * len(texto)

class Svg:
    def __init__(s, w, h, alt):
        s.w, s.h, s.alt, s.css, s.cu, s.usa = w, h, alt, [], [], {}
    def mas(s, x): s.cu.append(x); return s
    def t(s, x, y, texto, tam, color=N, f='T', ls=None, anc='start', extra=''):
        s.usa.setdefault(f, set()).update(texto); ls = {'T': -.05, 'X': -.015, 'B': -.02}[f] if ls is None else ls
        lim = texto.replace('&', '&amp;')
        s.cu.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{f}" font-size="{tam}" letter-spacing="{ls * tam:.2f}" fill="{color}" text-anchor="{anc}" {extra}>{lim}</text>'); return s
    def fuentes(s):
        r = ''
        for f, l in s.usa.items():
            t = TTFont(io.BytesIO(CRUDAS[f])); o = Options(); o.flavor = 'woff'; o.layout_features = ['kern', 'mark', 'ccmp']; o.hinting = False; o.name_IDs = []; o.notdef_outline = True
            u = Subsetter(o); u.populate(text=''.join(l)); u.subset(t); t.flavor = 'woff'; b = io.BytesIO(); t.save(b)
            r += f'@font-face{{font-family:{f};src:url(data:font/woff;base64,{base64.b64encode(b.getvalue()).decode()})}}'
        return r
    def guardar(s, nombre):
        x = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{s.w}" height="{s.h}" viewBox="0 0 {s.w} {s.h}" role="img" aria-label="{s.alt}"><style>{s.fuentes()}{"".join(s.css)}'
             '@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>' + ''.join(s.cu) + '</svg>')
        (RAIZ / 'assets' / nombre).write_text(x, encoding='utf-8', newline='\n'); print(nombre, len(x) // 1024, 'KB')

PEST = '.oj{transform-box:fill-box;transform-origin:50% 50%;animation:pe 4.2s infinite}@keyframes pe{0%,94%,100%{transform:none}97%{transform:scaleY(.08)}}'
def cursor(alto, dx=0, dy=1, dentro='', clase='oj'):
    """El personaje, parado en (0,0)."""
    k = alto / 84
    ojos = f'<g class="{clase}"><ellipse cx="21" cy="32" rx="8" ry="10.5" fill="#fff"/><ellipse cx="41" cy="32" rx="8" ry="10.5" fill="#fff"/><circle cx="{22 + dx}" cy="{33 + dy}" r="4.6" fill="#17120E"/><circle cx="{42 + dx}" cy="{33 + dy}" r="4.6" fill="#17120E"/></g>'
    return f'<g transform="scale({k:.3f}) translate(-30 -80)"><rect x="4" y="4" width="52" height="76" rx="15" fill="{NAR}"/>{ojos}{dentro}</g>'
def foto(nombre, w, h, q=80):
    b = io.BytesIO(); Image.open(WEB / nombre).convert('RGB').resize((w, h), Image.LANCZOS).save(b, 'WEBP', quality=q, method=6)
    return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()

def escribiendo(s, x, y, texto, tam, color, fondo, ident='w'):
    """El título que escribe el cursor: una tapa del color del fondo se corre junto con él."""
    w = ancho(texto, tam, 'T', -.05); n = len(texto); h = tam * .92
    s.t(x, y, texto, tam, color)
    s.css.append(f'.{ident}{{transform:translateX({w:.0f}px);animation:{ident} 9s infinite}}@keyframes {ident}{{0%,3%{{transform:none;animation-timing-function:steps({n})}}21%,95%{{transform:translateX({w:.0f}px);animation-timing-function:steps({n})}}100%{{transform:none}}}}')
    s.mas(f'<g class="{ident}"><rect x="{x}" y="{y - tam:.0f}" width="{w + 6:.0f}" height="{tam * 1.35:.0f}" fill="{fondo}"/><g transform="translate({x + h * .42:.1f} {y + tam * .1:.1f})">{cursor(h)}</g></g>')

# 1 · portada con el teclado
s = Svg(880, 510, "I build apps, websites and systems people actually use. Matías D'Agostino, Full-Stack Developer."); s.css.append(PEST)
s.mas(f'<rect width="880" height="510" rx="28" fill="{N}"/>').t(440, 62, "Matías D'Agostino, Full-Stack Developer", 24, '#A9A7A2', 'X', anc='middle')
PAL = [('apps', '<rect x="5" y="2" width="14" height="20" rx="4" fill="#5FD4A0"/><circle cx="12" cy="18" r="1.4" fill="#0C0C0E"/>'), ('websites', '<rect x="2" y="4" width="20" height="16" rx="4" fill="#7FB2FF"/><path d="M2 9.5h20" stroke="#0C0C0E" stroke-width="2"/>'), ('APIs', '<path d="M8 5l-6 7 6 7M16 5l6 7-6 7" fill="none" stroke="#FFD23F" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>'), ('systems', '<rect x="3" y="3" width="18" height="7.5" rx="3" fill="#C79BFF"/><rect x="3" y="13.5" width="18" height="7.5" rx="3" fill="#C79BFF"/>')]
A = ancho('I build', 76, 'T', -.05); P = max(ancho(p, 76, 'T', -.05) for p, _ in PAL) + 104; x0 = (880 - A - 20 - P) / 2; px = x0 + A + 20
s.t(x0, 152, 'I build', 76, C).mas(f'<rect x="{px:.0f}" y="90" width="{P:.0f}" height="84" rx="26" fill="#232328"/>')
for i, (p, ic) in enumerate(PAL):
    s.mas(f'<g class="pa" style="animation-delay:{(i - 4) * 2.3 if i else 0}s;opacity:{0 if i else 1}"><g transform="translate({px + 14:.0f} 103) scale(2.4)">{ic}</g>').t(px + 82, 152, p, 76, C).mas('</g>')
s.css.append('.pa{animation:pa 9.2s infinite}@keyframes pa{0%{opacity:0;transform:translateY(20px)}4%,23%{opacity:1;transform:none}26%,100%{opacity:0;transform:translateY(-14px)}}')
s.t(440, 234, 'people actually use.', 76, C, anc='middle')
AN, G, TOP = 123.3, 12, 338
for i, l in enumerate('MATÍAS'):
    x = 40 + i * (AN + G); d = f'animation-delay:{(i - 6) * 1.2:.1f}s'
    s.mas(f'<rect x="{x:.1f}" y="{TOP + 14}" width="{AN}" height="122" rx="20" fill="#1B1A1F"/><g class="te" style="{d}"><rect x="{x:.1f}" y="{TOP}" width="{AN}" height="118" rx="20" fill="#322F36"/><rect class="na" style="{d}" x="{x:.1f}" y="{TOP}" width="{AN}" height="118" rx="20" fill="{NAR}"/>').t(x + AN / 2, TOP + 84, l, 74, '#F6F1E8', ls=0, anc='middle').mas('</g>')
s.css.append('.te{animation:te 7.2s infinite}@keyframes te{0%,1%,16%,100%{transform:none}3%,13%{transform:translateY(9px)}}.na{opacity:0;animation:na 7.2s infinite}@keyframes na{0%,1%,16%,100%{opacity:0}2.5%,13%{opacity:1}}')
paso = ''.join(f'{i * 16.667:.2f}%,{i * 16.667 + 11.5:.2f}%{{transform:translateX({i * (AN + G):.1f}px)}}' for i in range(6))
s.css.append(f'.cx{{animation:cx 7.2s infinite ease-in-out}}@keyframes cx{{{paso}100%{{transform:none}}}}.cy{{animation:cy 1.2s infinite}}@keyframes cy{{0%{{transform:none}}8%,68%{{transform:translateY(9px)}}84%{{transform:translateY(-44px);animation-timing-function:ease-in}}100%{{transform:none}}}}')
s.mas(f'<g class="cx"><g transform="translate({40 + AN / 2:.1f} {TOP + 14})"><g class="cy">{cursor(62)}</g></g></g>').guardar('inicio.svg')

# 2 · botones
for n, texto, fo, co in [('web', 'matiasdagostino.me', NAR, '#17120E'), ('teire', 'Teire', '#26262B', C), ('linkedin', 'LinkedIn', '#26262B', C), ('youtube', 'YouTube', '#26262B', C), ('email', 'Email me', '#26262B', C)]:
    w = round(ancho(texto, 24, 'B', -.02) + 52); Svg(w, 56, texto).mas(f'<rect width="{w}" height="56" rx="28" fill="{fo}"/>').t(w / 2, 36, texto, 24, co, 'B', anc='middle').guardar(f'ir-{n}.svg')

# 3 · un día con Teire
s = Svg(880, 640, "This is Teire, my app. In the morning, it sorts your day. In the afternoon, you build with friends. At night, your AI agents keep working."); s.css.append(PEST)
s.mas('<defs><clipPath id="r"><rect width="880" height="640" rx="28"/></clipPath><clipPath id="v"><path d="M88 650V232a20 20 0 0 1 20-20H772a20 20 0 0 1 20 20V650Z"/></clipPath>'
      '<linearGradient id="c0" x2="0" y2="1"><stop stop-color="#8CC8F5"/><stop offset=".7" stop-color="#DDF0FB"/></linearGradient><linearGradient id="c1" x2="0" y2="1"><stop stop-color="#6E4AA8"/><stop offset=".58" stop-color="#F2795B"/><stop offset="1" stop-color="#FFC98A"/></linearGradient><linearGradient id="c2" x2="0" y2="1"><stop stop-color="#070B22"/><stop offset=".75" stop-color="#1A2360"/><stop offset="1" stop-color="#33408C"/></linearGradient></defs><g clip-path="url(#r)">')
FASES = [('In the morning, it sorts your day.', "Today's list, your habits and your week, on one screen.", '08:00', 'manana', '#16243A', ('#6FB26A', '#4E9654')), ('In the afternoon, you build with friends.', "A live Space: notes, boards, charts and everyone's cursor.", '17:30', 'tarde', C, ('#7A3E5C', '#542448')), ("At night, you go to sleep.", "Your AI agents don't. They work through the cards you line up.", '22:10', 'noche', C, ('#0E1434', '#080C24'))]
s.css.append('.f0{animation:f0 18s infinite}.f1{opacity:0;animation:f1 18s infinite}.f2{opacity:0;animation:f2 18s infinite}@keyframes f0{0%,31%{opacity:1}34%,97%{opacity:0}100%{opacity:1}}@keyframes f1{0%,31%{opacity:0}34%,64%{opacity:1}67%,100%{opacity:0}}@keyframes f2{0%,64%{opacity:0}67%,97%{opacity:1}100%{opacity:0}}')
for i, (a, b, h, im, co, lo) in enumerate(FASES):
    astro = [f'<circle cx="150" cy="190" r="52" fill="#FFE278"/>', '<circle cx="770" cy="222" r="52" fill="#FFBE6E"/>', '<circle cx="176" cy="206" r="46" fill="#F3F0FF"/>' + ''.join(f'<circle cx="{(j * 137) % 880}" cy="{(j * 83) % 330}" r="{1.2 + j % 3 * .5}" fill="#fff" opacity=".8"/>' for j in range(1, 34))][i]
    s.mas(f'<g class="f{i}"><rect width="880" height="640" fill="url(#c{i})"/>{astro}<path d="M0 470Q110 400 232 445T464 432T690 440T880 405V640H0Z" fill="{lo[0]}"/><path d="M0 540Q146 490 318 540T611 527T880 534V640H0Z" fill="{lo[1]}"/><g clip-path="url(#v)"><image href="{foto(f"teire-{im}-en.webp", 1232, 725)}" x="88" y="212" width="704" height="414.300"/><rect x="88" y="626" width="704" height="20" fill="{["#7BE08E", "#0E0E10", "#121214"][i]}"/></g>')
    s.t(440, 84, a, 43, co, anc='middle').t(440, 122, b, 23, co, 'X', anc='middle').mas(f'<rect x="28" y="572" width="104" height="44" rx="22" fill="#1B1B20"/>').t(80, 602, h, 23, C, 'B', anc='middle').mas('</g>')
dorm = '<g class="f2" stroke="#17120E" stroke-width="3.4" stroke-linecap="round" fill="none"><rect x="10" y="18" width="42" height="28" fill="#FF6A3D" stroke="none"/><path d="M14 34q7 6 14 0"/><path d="M34 34q7 6 14 0"/></g>'
s.mas(f'<g transform="translate(716 214)">{cursor(68, -2, 2, dorm)}</g></g>').guardar('dia-con-teire.svg')

# 4 · los otros proyectos
V = '#6FDDA6'
s = Svg(880, 150, 'I also made these.'); s.mas(f'<rect width="880" height="150" rx="28" fill="{V}"/>'); s.css.append(PEST); escribiendo(s, 40, 98, 'I also made these.', 72, N, V); s.guardar('titulo-proyectos.svg')
for n, a, b, c in [('gasista', "Gasista D'Agostino", 'My dad is a gas fitter. I built his site so people find him on Google.', 'Visit'), ('viringos', "Viringo's Bar", 'Bookings and deposits for a bar. Java, Spring Boot and MySQL.', 'GitHub'), ('foodstore', 'Food Store', 'Food ordering. Python, FastAPI and React.', 'GitHub'), ('solicitudes', 'Request management', 'An old system cleaned up with tests. Python and pytest.', 'GitHub')]:
    w = ancho(c, 23, 'B', -.02) + 44; s = Svg(880, 128, f'{a}. {b}')
    s.mas(f'<rect width="880" height="128" rx="28" fill="{V}"/>').t(40, 62, a, 46, N, ls=-.04).t(40, 98, b, 22, N, 'X').mas(f'<rect x="{846 - w:.0f}" y="38" width="{w:.0f}" height="52" rx="26" fill="{N}"/>').t(846 - w / 2, 72, c, 23, C, 'B', anc='middle').guardar(f'proyecto-{n}.svg')

# 5 · los videos, cada uno en su tele
M = '#1D1147'
s = Svg(880, 150, 'And I explain them on video.'); s.mas(f'<rect width="880" height="150" rx="28" fill="{M}"/>'); s.css.append(PEST); escribiendo(s, 40, 97, 'And I explain them on video.', 60, C, M); s.guardar('titulo-videos.svg')
for i, (v, a, b, luz) in enumerate([(1, 'Food Store, final delivery', '8 minutes, in Spanish', '#FF8A5C'), (4, 'Refactoring with tests', '13 minutes, in Spanish', '#6FDDA6'), (6, 'Java and JPA', '11 minutes, in Spanish', '#B79BFF'), (8, 'Search and sorting algorithms', '12 minutes, in Spanish', '#FFA94D')], 1):
    s = Svg(440, 440, f'Video: {a}'); s.mas(f'<g transform="translate({0 if i % 2 else 10} 0)">')
    s.mas(f'<defs><radialGradient id="l"><stop stop-color="{luz}" stop-opacity=".5"/><stop offset="1" stop-color="{luz}" stop-opacity="0"/></radialGradient><linearGradient id="k" x2="0" y2="1"><stop stop-color="#FFF6E4"/><stop offset="1" stop-color="#E8DAC0"/></linearGradient><clipPath id="p"><rect x="50" y="86" width="268" height="201" rx="20"/></clipPath><clipPath id="r"><rect width="430" height="432" rx="28"/></clipPath></defs><g clip-path="url(#r)"><rect width="430" height="432" fill="{M}"/><ellipse cx="215" cy="190" rx="330" ry="240" fill="url(#l)"/></g>'
          '<path d="M196 74L158 24M234 74L272 24" stroke="#D9D4C8" stroke-width="5" stroke-linecap="round"/><circle cx="158" cy="24" r="7" fill="#FF6A3D"/><circle cx="272" cy="24" r="7" fill="#FF6A3D"/><path d="M96 296l-9 34M334 296l9 34" stroke="#C8B796" stroke-width="11" stroke-linecap="round"/>'
          '<rect x="30" y="68" width="370" height="242" rx="34" fill="#C8B796"/><rect x="30" y="68" width="370" height="236" rx="34" fill="url(#k)"/><rect x="44" y="80" width="280" height="213" rx="26" fill="#1B1712"/>'
          f'<g clip-path="url(#p)"><image href="{foto(f"v{v}.webp", 536, 402, 78)}" x="50" y="86" width="268" height="201"/></g><circle cx="88" cy="248" r="25" fill="{C}"/><path d="M81 236v24l20-12z" fill="{N}"/>'
          f'<circle cx="362" cy="116" r="24" fill="#2A231B"/><path d="M362 116V98" stroke="#FFF6E4" stroke-width="5" stroke-linecap="round" transform="rotate({i * 45} 362 116)"/><circle cx="362" cy="166" r="14" fill="#2A231B"/>' + ''.join(f'<path d="M342 {y}h40" stroke="#8f8067" stroke-width="4"/>' for y in range(200, 284, 12)))
    s.t(30, 370, a, 25, C, 'B').t(30, 402, b, 20, '#CFC6EA', 'X').mas('</g>').guardar(f'tele-{i}.svg')

# 6 · el stack
s = Svg(880, 854, 'What I work with. Backend: Java, Spring Boot, Python, FastAPI, Node.js, MySQL, MongoDB, R. Frontend: TypeScript, JavaScript, React, Tailwind, Vite, HTML, CSS. Tools: Linux, Git, Bash, Tauri, Supabase, Jira, Scrum.'); s.css.append(PEST + '.ab{animation:ab 6s infinite}.ar{animation:ar 6s infinite}@keyframes ab{0%,8%,100%{transform:translateX(26px)}20%,88%{transform:none}}@keyframes ar{0%,8%,100%{transform:translateX(-26px)}20%,88%{transform:none}}')
for i, (a, b, co, chips) in enumerate([('BACK', 'END', '#FFD23F', 'Java,Spring Boot,Python,FastAPI,Node.js,MySQL,MongoDB,R'), ('FRONT', 'END', '#8CCBFF', 'TypeScript,JavaScript,React,Tailwind,Vite,HTML,CSS'), ('TO', 'OLS', '#FFA8CB', 'Linux,Git,Bash,Tauri,Supabase,Jira,Scrum')]):
    y = i * 288; s.mas(f'<rect y="{y}" width="880" height="278" rx="28" fill="{co}"/>'); A, B = ancho(a, 112, 'T', -.05), ancho(b, 112, 'T', -.05); H = 78; x = (880 - A - B - H) / 2
    s.mas(f'<g class="ab" style="animation-delay:{i * .5}s">').t(x, y + 122, a, 112, N).mas(f'</g><g class="ar" style="animation-delay:{i * .5}s">').t(x + A + H, y + 122, b, 112, N).mas(f'</g><g transform="translate({x + A + H / 2 - 2:.0f} {y + 124})">{cursor(84)}</g>')
    ks = [(c, ancho(c, 24, 'B', -.02) + 36) for c in chips.split(',')]
    largo = lambda f: sum(k for _, k in f) + 9 * len(f)
    corte = len(ks) if largo(ks) < 790 else min(range(1, len(ks)), key=lambda n: max(largo(ks[:n]), largo(ks[n:])))
    filas = [(f, largo(f)) for f in (ks[:corte], ks[corte:]) if f]; yy = y + (156 if len(filas) > 1 else 180)
    for f, w in filas:
        x = (880 - w + 9) / 2
        for c, k in f: s.mas(f'<rect x="{x:.1f}" y="{yy}" width="{k:.1f}" height="46" rx="23" fill="{N}"/>').t(x + k / 2, yy + 31, c, 24, C, 'B', anc='middle'); x += k + 9
        yy += 55
s.guardar('con-esto-trabajo.svg')

# 7 · cierre
s = Svg(880, 450, "Let's talk. codewtato@gmail.com"); s.css.append(PEST + '.sa{animation:sa 5s infinite}@keyframes sa{0%,70%,86%,100%{transform:none}78%{transform:translateY(-34px)}}')
s.mas(f'<rect width="880" height="450" rx="28" fill="{N}"/>'); s.t(40, 116, "Let's talk.", 100, C); s.t(42, 172, 'codewtato@gmail.com', 30, C, 'X')
tam = 800 / ancho('MATÍAS', 1, 'T', .012); s.t(440, 420, 'MATÍAS', round(tam, 1), N, ls=.012, anc='middle', extra=f'stroke="{C}" stroke-width="7" stroke-linejoin="round" paint-order="stroke"')
s.mas(f'<g transform="translate(700 {420 - tam * .69:.0f})"><g class="sa">{cursor(70, -3, 0)}</g></g>').guardar('hablemos.svg')
