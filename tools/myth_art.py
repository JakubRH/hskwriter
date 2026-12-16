"""Original flat SVG illustrations for the myth pages (800 x 450). Drawn in code for this site."""
import json, math, os, random

W, H = 800, 450
_HWD = None


def set_stroke_dir(path):
    global _HWD
    _HWD = path


def glyph_paths(ch, x, y, size, fill):
    """A character drawn from Hanzi Writer stroke outlines (no font needed)."""
    d = json.load(open(os.path.join(_HWD, ch + '.json'), encoding='utf-8'))
    s = size / 1024
    paths = ''.join(f'<path d="{p}"/>' for p in d['strokes'])
    return f'<g fill="{fill}" transform="translate({x},{y}) scale({s:.4f}) translate(0,900) scale(1,-1)">{paths}</g>'


def svg(title, defs, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img">'
            f'<title>{title}</title><defs>{defs}</defs>{body}</svg>\n')


def lg(id_, *stops, x2=0, y2=1):
    st = ''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id_}" x1="0" y1="0" x2="{x2}" y2="{y2}">{st}</linearGradient>'


def rg(id_, *stops, cx=.5, cy=.5, r=.5):
    st = ''.join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
    return f'<radialGradient id="{id_}" cx="{cx}" cy="{cy}" r="{r}">{st}</radialGradient>'


def ridge(seed, y, amp, fill, n=9, op=1):
    r = random.Random(seed)
    pts = [(0, y + r.uniform(-amp, amp) * .4)]
    for i in range(1, n):
        pts.append((i * W / (n - 1), y - r.uniform(0, amp)))
    d = f'M0 {H} L{pts[0][0]:.0f} {pts[0][1]:.0f} '
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        mx = (x0 + x1) / 2
        d += f'Q{mx:.0f} {min(y0, y1) - amp * .35:.0f} {x1:.0f} {y1:.0f} '
    return f'<path d="{d}L{W} {H}Z" fill="{fill}" opacity="{op}"/>'


def peak(cx, base, w, h, fill, op=1):
    return f'<path d="M{cx - w/2} {base} Q{cx - w*.18} {base - h*.7} {cx} {base - h} Q{cx + w*.2} {base - h*.65} {cx + w/2} {base}Z" fill="{fill}" opacity="{op}"/>'


def cloud(x, y, s, fill='#fff', op=.9):
    return (f'<g fill="{fill}" opacity="{op}"><ellipse cx="{x}" cy="{y}" rx="{38*s}" ry="{14*s}"/>'
            f'<circle cx="{x - 14*s}" cy="{y - 8*s}" r="{14*s}"/><circle cx="{x + 8*s}" cy="{y - 13*s}" r="{18*s}"/>'
            f'<circle cx="{x + 24*s}" cy="{y - 4*s}" r="{11*s}"/></g>')


def swirl_cloud(x, y, s, fill, op=.85):
    return (f'<g fill="none" stroke="{fill}" stroke-width="{5*s}" stroke-linecap="round" opacity="{op}">'
            f'<path d="M{x-50*s} {y} q20 {-28*s} {44*s} {-8*s} q14 {12*s} 0 {22*s} q-14 {6*s} -18 {-8*s}"/>'
            f'<path d="M{x-6*s} {y-8*s} q34 {-26*s} {60*s} 0"/></g>')


def stars(seed, n, ymax, color='#fff', rmax=1.8):
    r = random.Random(seed)
    return ''.join(f'<circle cx="{r.uniform(0, W):.0f}" cy="{r.uniform(0, ymax):.0f}" r="{r.uniform(.5, rmax):.1f}" fill="{color}" opacity="{r.uniform(.4, 1):.2f}"/>' for _ in range(n))


def waves(y, fill, amp=10, wl=70, phase=0, op=1):
    d = f'M0 {H} L0 {y} '
    x = -phase
    up = True
    while x < W + wl:
        d += f'Q{x + wl/4:.0f} {y - amp if up else y + amp} {x + wl/2:.0f} {y} '
        x += wl / 2
        up = not up
    return f'<path d="{d}L{W} {H}Z" fill="{fill}" opacity="{op}"/>'


def sun(x, y, r, color, glow_id=None, rays=0):
    g = f'<circle cx="{x}" cy="{y}" r="{r*2.4}" fill="url(#{glow_id})"/>' if glow_id else ''
    ray = ''.join(f'<line x1="{x + math.cos(a)*r*1.25:.1f}" y1="{y + math.sin(a)*r*1.25:.1f}" x2="{x + math.cos(a)*r*1.6:.1f}" y2="{y + math.sin(a)*r*1.6:.1f}" stroke="{color}" stroke-width="{max(2, r*.12):.1f}" stroke-linecap="round"/>'
                  for a in [i * math.pi / rays * 2 for i in range(rays)]) if rays else ''
    return f'{g}{ray}<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>'


def person(x, y, h, fill, pose='stand', robe=None, hair=True):
    """Simple robed figure standing on (x, y), height h."""
    robe = robe or fill
    hr = h * .085
    hx, hy = x, y - h * .86
    sh = y - h * .72
    body = f'<path d="M{x - h*.11} {sh} Q{x} {sh - h*.05} {x + h*.11} {sh} L{x + h*.21} {y} Q{x} {y + h*.03} {x - h*.21} {y}Z" fill="{robe}"/>'
    head = f'<circle cx="{hx}" cy="{hy}" r="{hr}" fill="{fill}"/>'
    bun = f'<circle cx="{hx}" cy="{hy - hr*1.05}" r="{hr*.5}" fill="{fill}"/>' if hair else ''
    sw = h * .055
    arm = lambda x1, y1, x2, y2, x3=None, y3=None: (f'<path d="M{x1} {y1} L{x2} {y2}' + (f' L{x3} {y3}' if x3 is not None else '') +
                                                    f'" stroke="{robe}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" fill="none"/>')
    if pose == 'up':
        arms = arm(x - h*.1, sh + h*.02, x - h*.24, sh - h*.2, x - h*.2, sh - h*.42) + arm(x + h*.1, sh + h*.02, x + h*.24, sh - h*.2, x + h*.2, sh - h*.42)
    elif pose == 'bow':
        arms = arm(x - h*.08, sh + h*.03, x - h*.42, sh - h*.06) + arm(x + h*.08, sh + h*.03, x + h*.02, sh - h*.04, x - h*.02, sh - h*.07)
    elif pose == 'reach':
        arms = arm(x + h*.09, sh + h*.03, x + h*.3, sh - h*.02) + arm(x - h*.09, sh + h*.03, x - h*.16, sh + h*.28)
    elif pose == 'mouth':
        arms = arm(x + h*.09, sh + h*.04, x + h*.17, sh + h*.18, x + h*.05, hy + hr*.6) + arm(x - h*.09, sh + h*.03, x - h*.16, sh + h*.3)
    else:
        arms = arm(x - h*.1, sh + h*.03, x - h*.17, sh + h*.33) + arm(x + h*.1, sh + h*.03, x + h*.17, sh + h*.33)
    return f'<g>{body}{arms}{head}{bun}</g>'


def runner(x, y, h, fill):
    """Figure running to the left."""
    sw = h * .07
    hx, hy = x - h*.12, y - h*.88
    return (f'<g stroke="{fill}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" fill="none">'
            f'<path d="M{x} {y - h*.42} L{x - h*.1} {y - h*.74}"/>'
            f'<path d="M{x} {y - h*.42} L{x - h*.2} {y - h*.2} L{x - h*.32} {y - h*.04}"/>'
            f'<path d="M{x} {y - h*.42} L{x + h*.14} {y - h*.18} L{x + h*.34} {y - h*.22}"/>'
            f'<path d="M{x - h*.08} {y - h*.7} L{x - h*.3} {y - h*.56} L{x - h*.4} {y - h*.66}"/>'
            f'<path d="M{x - h*.08} {y - h*.7} L{x + h*.14} {y - h*.62} L{x + h*.24} {y - h*.72}"/></g>'
            f'<path d="M{x + h*.02} {y - h*.4} L{x - h*.14} {y - h*.78} L{x - h*.02} {y - h*.8} L{x + h*.1} {y - h*.44}Z" fill="{fill}"/>'
            f'<circle cx="{hx}" cy="{hy}" r="{h*.08}" fill="{fill}"/>')


def bird(x, y, s, fill, sw=3):
    return f'<path d="M{x - s} {y} Q{x - s*.45} {y - s*.6} {x} {y} Q{x + s*.45} {y - s*.6} {x + s} {y}" stroke="{fill}" stroke-width="{sw}" fill="none" stroke-linecap="round"/>'


def songbird(x, y, s, body, beak='#fff', feet='#e63946'):
    return (f'<g><ellipse cx="{x}" cy="{y}" rx="{18*s}" ry="{10*s}" fill="{body}"/>'
            f'<circle cx="{x + 15*s}" cy="{y - 6*s}" r="{7*s}" fill="{body}"/>'
            f'<path d="M{x + 21*s} {y - 7*s} l{9*s} {2*s} l{-9*s} {3*s}Z" fill="{beak}"/>'
            f'<path d="M{x - 4*s} {y - 4*s} Q{x - 18*s} {y - 34*s} {x - 34*s} {y - 22*s} Q{x - 22*s} {y - 10*s} {x - 4*s} {y - 4*s}Z" fill="{body}"/>'
            f'<path d="M{x - 16*s} {y + 2*s} l{-16*s} {6*s} l{2*s} {-9*s}Z" fill="{body}"/>'
            f'<circle cx="{x + 17*s}" cy="{y - 8*s}" r="{1.6*s}" fill="#fff"/>'
            f'<path d="M{x} {y + 9*s} l{-3*s} {7*s} M{x + 5*s} {y + 9*s} l{-2*s} {7*s}" stroke="{feet}" stroke-width="{2*s}"/></g>')


def tree(x, y, s, trunk='#5b3a29', leaf='#2d6a4f', fruit=None, seed=0):
    r = random.Random(seed)
    f = ''
    if fruit:
        f = ''.join(f'<circle cx="{x + r.uniform(-34, 34)*s:.0f}" cy="{y - 60*s + r.uniform(-26, 18)*s:.0f}" r="{4.5*s:.1f}" fill="{fruit}"/>' for _ in range(9))
    return (f'<g><rect x="{x - 5*s}" y="{y - 42*s}" width="{10*s}" height="{42*s}" fill="{trunk}" rx="{3*s}"/>'
            f'<circle cx="{x}" cy="{y - 62*s}" r="{30*s}" fill="{leaf}"/><circle cx="{x - 24*s}" cy="{y - 48*s}" r="{20*s}" fill="{leaf}"/>'
            f'<circle cx="{x + 24*s}" cy="{y - 50*s}" r="{22*s}" fill="{leaf}"/>{f}</g>')


def rabbit(x, y, s, fill):
    return (f'<g fill="{fill}"><ellipse cx="{x}" cy="{y}" rx="{26*s}" ry="{20*s}"/><circle cx="{x + 22*s}" cy="{y - 18*s}" r="{13*s}"/>'
            f'<ellipse cx="{x + 18*s}" cy="{y - 44*s}" rx="{5*s}" ry="{17*s}" transform="rotate(-12 {x + 18*s} {y - 44*s})"/>'
            f'<ellipse cx="{x + 29*s}" cy="{y - 42*s}" rx="{5*s}" ry="{16*s}" transform="rotate(14 {x + 29*s} {y - 42*s})"/>'
            f'<circle cx="{x - 26*s}" cy="{y - 4*s}" r="{7*s}"/></g>')


def monkey(x, y, s, fill, face='#e9c59a'):
    return (f'<g><path d="M{x - 16*s} {y + 2*s} q{-34*s} {-6*s} {-30*s} {-36*s} q{4*s} {-14*s} {14*s} {-8*s}" stroke="{fill}" stroke-width="{5*s}" fill="none" stroke-linecap="round"/>'
            f'<ellipse cx="{x}" cy="{y - 10*s}" rx="{16*s}" ry="{20*s}" fill="{fill}"/>'
            f'<circle cx="{x}" cy="{y - 40*s}" r="{14*s}" fill="{fill}"/><circle cx="{x - 14*s}" cy="{y - 42*s}" r="{6*s}" fill="{fill}"/>'
            f'<circle cx="{x + 14*s}" cy="{y - 42*s}" r="{6*s}" fill="{fill}"/><ellipse cx="{x}" cy="{y - 37*s}" rx="{9*s}" ry="{8*s}" fill="{face}"/>'
            f'<circle cx="{x - 3.5*s}" cy="{y - 39*s}" r="{1.6*s}" fill="#222"/><circle cx="{x + 3.5*s}" cy="{y - 39*s}" r="{1.6*s}" fill="#222"/></g>')


# ---------------------------------------------------------------- scenes
def pangu():
    defs = (lg('sk', (0, '#0b1026'), (1, '#27306b')) + lg('ea', (0, '#8a5a2b'), (1, '#3b2614')) +
            rg('gl', (0, '#ffd27a', .9), (.5, '#ff9f43', .35), (1, '#ff9f43', 0)))
    shell = ''.join(f'<path d="{d}" fill="#f2e8d5" opacity=".9"/>' for d in (
        'M0 0 L130 0 L95 38 L120 60 L70 88 L0 70Z', 'M800 0 L660 0 L700 34 L672 64 L730 92 L800 74Z',
        'M0 450 L0 380 L60 395 L45 420 L110 450Z', 'M800 450 L800 372 L742 392 L760 418 L690 450Z'))
    body = (f'<rect width="800" height="450" fill="url(#sk)"/>{stars(3, 90, 200)}'
            f'<rect y="300" width="800" height="150" fill="url(#ea)"/>{ridge(5, 315, 26, "#4e7d3a")}{ridge(8, 345, 18, "#355f2a")}'
            f'<path d="M0 118 Q200 96 400 118 T800 118" stroke="#9fb4ff" stroke-width="3" fill="none" opacity=".6"/>'
            f'<circle cx="400" cy="215" r="200" fill="url(#gl)"/>'
            f'{sun(170, 70, 26, "#ffcf33")}<circle cx="640" cy="70" r="22" fill="#e9edf5"/><circle cx="632" cy="64" r="22" fill="#27306b"/>'
            f'{person(400, 345, 230, "#2b1d14", "up", "#3a2618")}'
            f'<circle cx="352" cy="125" r="9" fill="#2b1d14"/><circle cx="448" cy="125" r="9" fill="#2b1d14"/>{shell}')
    return svg('Pangu holding the sky and the earth apart', defs, body)


def nuwa_people():
    defs = lg('sk', (0, '#ffe8b0'), (1, '#f6c177')) + lg('rv', (0, '#6fb7d6'), (1, '#3b8fb5')) + lg('bk', (0, '#d9a45b'), (1, '#b07a34'))
    tail = '<path d="M300 345 C240 360 220 410 300 410 C380 410 420 380 470 400" stroke="#5f3b1f" stroke-width="22" fill="none" stroke-linecap="round"/>'
    clay = ''.join(person(x, y, h, '#a8642f', 'stand' if i % 2 else 'up', hair=False) for i, (x, y, h) in enumerate(
        [(520, 380, 48), (575, 392, 42), (625, 376, 50), (680, 395, 40), (470, 405, 38), (735, 385, 46)]))
    drops = ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#a8642f"/>' for x, y, r in [(250, 150, 6), (300, 120, 5), (350, 110, 6), (410, 118, 4), (460, 140, 5), (505, 170, 6)])
    body = (f'<rect width="800" height="450" fill="url(#sk)"/>{sun(650, 90, 38, "#fff3c4")}{cloud(150, 80, 1.3, "#fff", .7)}'
            f'{ridge(11, 250, 40, "#c98f4d", op=.6)}<rect y="270" width="800" height="60" fill="url(#rv)"/>'
            f'{waves(270, "#8fcbe2", 4, 60, op=.6)}<rect y="320" width="800" height="130" fill="url(#bk)"/>'
            f'{tail}{person(300, 350, 170, "#5f3b1f", "reach", "#8c2f39")}'
            f'<path d="M200 230 Q330 70 520 190" stroke="#6b4423" stroke-width="5" fill="none"/>{drops}{clay}')
    return svg('Nüwa making the first people from yellow earth', defs, body)


def nuwa_sky():
    defs = lg('sk', (0, '#1d1b3a'), (1, '#5b3a6b')) + rg('cr', (0, '#fff7d6', 1), (1, '#ffb347', 0))
    crack = '<path d="M250 40 L300 70 L280 95 L350 110 L330 140 L420 150 L400 120 L470 115 L450 80 L520 70" stroke="#ffd58a" stroke-width="7" fill="none" stroke-linejoin="round"/>'
    colors = ['#e63946', '#ffb703', '#2a9d8f', '#f1faee', '#457b9d']
    stones = ''.join(f'<polygon points="{" ".join(f"{x + 18*math.cos(a):.0f},{y + 18*math.sin(a):.0f}" for a in [k*math.pi/3 for k in range(6)])}" fill="{c}" stroke="#fff" stroke-width="2"/>'
                     f'<circle cx="{x}" cy="{y}" r="34" fill="{c}" opacity=".18"/>' for (x, y), c in zip([(250, 200), (320, 175), (390, 165), (460, 175), (530, 200)], colors))
    flames = ''.join(f'<path d="M{x} 450 Q{x - 25} {400 - h} {x + 5} {380 - h} Q{x + 10} {410 - h/2} {x + 30} 450Z" fill="{c}"/>' for x, h, c in
                     [(20, 40, '#e85d04'), (60, 70, '#f48c06'), (110, 30, '#dc2f02'), (150, 55, '#faa307')])
    ribbon = '<path d="M400 300 C340 330 360 380 300 400" stroke="#ffb3c6" stroke-width="6" fill="none"/><path d="M412 300 C470 340 450 390 520 410" stroke="#bde0fe" stroke-width="6" fill="none"/>'
    body = (f'<rect width="800" height="450" fill="url(#sk)"/>{stars(7, 60, 300)}<ellipse cx="385" cy="100" rx="190" ry="70" fill="url(#cr)" opacity=".5"/>{crack}'
            f'{stones}{ridge(21, 400, 30, "#2b2140")}{flames}{waves(415, "#3a86ff", 8, 50)}{ribbon}{person(405, 320, 120, "#f4e1c1", "up", "#c1121f")}')
    return svg('Nüwa mending the broken sky with stones of five colours', defs, body)


def houyi():
    defs = lg('sk', (0, '#ff7b00'), (.6, '#ffb000'), (1, '#ffd166')) + rg('gl', (0, '#fff3b0', .9), (1, '#fff3b0', 0))
    suns = ''
    pos = [(90, 70), (170, 45), (250, 80), (330, 40), (430, 60), (510, 35), (590, 75), (660, 45), (730, 85)]
    for i, (x, y) in enumerate(pos):
        suns += sun(x, y, 17, '#fff1a8', 'gl')
        if i % 2 == 0:
            suns += f'<line x1="{x - 40}" y1="{y + 30}" x2="{x + 6}" y2="{y - 4}" stroke="#5a2d0c" stroke-width="3"/>'
    big = sun(560, 170, 46, '#fff8d6', 'gl', 16)
    arrows = ''.join(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#5a2d0c" stroke-width="3" stroke-linecap="round"/>' for x1, y1, x2, y2 in
                     [(250, 230, 330, 150), (280, 210, 360, 130), (300, 250, 420, 170)])
    cracks = '<path d="M80 430 l40 -20 l30 10 M400 440 l30 -25 l50 6 M620 430 l40 -18" stroke="#6b3e12" stroke-width="3" fill="none"/>'
    body = (f'<rect width="800" height="450" fill="url(#sk)"/>{suns}{big}{arrows}'
            f'{ridge(31, 360, 30, "#c06014")}{peak(200, 450, 330, 160, "#7a3b0c")}<rect y="410" width="800" height="40" fill="#a0522d"/>{cracks}'
            f'<g transform="translate(410 0) scale(-1 1)">{person(220, 320, 120, "#2a1405", "bow")}'
            f'<path d="M172 186 Q140 226 172 266" stroke="#3a1f08" stroke-width="5" fill="none"/><line x1="172" y1="186" x2="172" y2="266" stroke="#3a1f08" stroke-width="1.5"/></g>')
    return svg('Hou Yi shooting down the extra suns', defs, body)


def change():
    defs = lg('sk', (0, '#081229'), (1, '#1f3b73')) + rg('mg', (0, '#fffbe6', .9), (.6, '#fff3c4', .25), (1, '#fff3c4', 0))
    rib = ('<path d="M392 240 C330 260 300 330 230 350" stroke="#ff8fab" stroke-width="7" fill="none" stroke-linecap="round"/>'
           '<path d="M408 240 C470 280 440 340 520 380" stroke="#a2d2ff" stroke-width="7" fill="none" stroke-linecap="round"/>')
    house = ('<rect x="560" y="370" width="150" height="80" fill="#14213d"/><path d="M545 372 L635 330 L725 372Z" fill="#0d1b2a"/>'
             '<rect x="600" y="392" width="26" height="30" fill="#ffd166"/><rect x="646" y="392" width="26" height="30" fill="#ffd166"/>')
    body = (f'<rect width="800" height="450" fill="url(#sk)"/>{stars(13, 120, 330)}<circle cx="600" cy="120" r="170" fill="url(#mg)"/>'
            f'<circle cx="600" cy="120" r="78" fill="#fff6d5"/><circle cx="575" cy="100" r="12" fill="#efe3b8"/><circle cx="625" cy="140" r="9" fill="#efe3b8"/>'
            f'{cloud(150, 330, 1.6, "#3d5a80", .8)}{cloud(330, 395, 2, "#293f6e", .9)}{ridge(41, 420, 22, "#0d1b2a")}{house}{rib}'
            f'{person(400, 300, 120, "#f6e7d8", "up", "#e5989b")}')
    return svg('Chang’e floating up towards the moon', defs, body)


def jade_rabbit():
    defs = lg('sk', (0, '#0b132b'), (1, '#1c2541')) + rg('mg', (0, '#fffbe6', .7), (1, '#fffbe6', 0))
    mortar = ('<path d="M450 290 L520 290 L508 330 L462 330Z" fill="#8d99ae"/><rect x="455" y="282" width="60" height="10" rx="4" fill="#adb5bd"/>'
              '<rect x="466" y="190" width="9" height="105" rx="4" fill="#c9a66b" transform="rotate(18 470 240)"/>')
    body = (f'<rect width="800" height="450" fill="url(#sk)"/>{stars(17, 140, 450)}<circle cx="400" cy="225" r="260" fill="url(#mg)"/>'
            f'<circle cx="400" cy="225" r="175" fill="#fdf3d0"/><circle cx="330" cy="160" r="22" fill="#f3e6bb"/><circle cx="470" cy="150" r="14" fill="#f3e6bb"/>'
            f'<circle cx="300" cy="300" r="16" fill="#f3e6bb"/>{rabbit(400, 300, 2.1, "#c9b37e")}{mortar}'
            f'{tree(250, 330, .9, "#b39a64", "#d8c48b")}{cloud(640, 380, 1.4, "#3a506b", .8)}')
    return svg('The Jade Rabbit pounding medicine on the moon', defs, body)


def kuafu():
    defs = lg('sk', (0, '#ff6d00'), (.5, '#ff9e00'), (1, '#ffd000')) + rg('gl', (0, '#fff8dc', 1), (1, '#ffb703', 0))
    grove = ''.join(tree(x, 420, s, '#6d4c41', '#7cb518', '#ff8fa3', seed=x) for x, s in [(600, 1.1), (680, 1.3), (760, 1.05), (540, .85)])
    body = (f'<rect width="800" height="450" fill="url(#sk)"/><circle cx="90" cy="250" r="220" fill="url(#gl)"/>{sun(90, 250, 80, "#fff3b0")}'
            f'{ridge(51, 330, 35, "#d1495b", op=.5)}<rect y="360" width="800" height="90" fill="#bc6c25"/>'
            f'<path d="M0 395 Q200 380 400 400 T800 390" stroke="#dda15e" stroke-width="10" fill="none" opacity=".7"/>'
            f'{grove}{runner(380, 380, 190, "#3d1c02")}')
    return svg('Kuafu running after the setting sun, with a peach grove behind him', defs, body)


def jingwei():
    defs = lg('sk', (0, '#a8dadc'), (1, '#f1faee')) + lg('se', (0, '#1d3557'), (1, '#0b1a33'))
    body = (f'<rect width="800" height="450" fill="url(#sk)"/>{sun(110, 90, 36, "#fff3c4")}{cloud(560, 90, 1.5, "#fff", .8)}'
            f'{peak(700, 300, 260, 140, "#6c8ea4", .7)}{peak(610, 300, 180, 90, "#88a7bb", .7)}'
            f'<rect y="290" width="800" height="160" fill="url(#se)"/>{waves(292, "#457b9d", 12, 90)}{waves(330, "#2a5d8a", 14, 110, 30)}'
            f'{waves(380, "#1d3557", 16, 130, 60)}'
            f'<path d="M120 380 q40 -70 90 -30 q-30 -10 -40 20" fill="#f1faee" opacity=".8"/><path d="M520 400 q40 -60 85 -25 q-28 -8 -38 18" fill="#f1faee" opacity=".7"/>'
            f'{songbird(380, 170, 2.2, "#3a3a3a", "#ffffff")}<circle cx="456" cy="158" r="7" fill="#9c8f80"/>'
            f'<path d="M400 140 q-6 -12 -2 -24" stroke="#c2185b" stroke-width="3" fill="none"/>')
    return svg('The Jingwei bird carrying a pebble over the sea', defs, body)


def yu():
    defs = lg('sk', (0, '#8ecae6'), (1, '#e0f2f7')) + lg('wt', (0, '#219ebc'), (1, '#023047'))
    channel = '<path d="M0 360 C150 340 260 380 380 350 S620 300 800 320" stroke="#8ecae6" stroke-width="26" fill="none" opacity=".9"/>'
    spade = '<line x1="306" y1="190" x2="270" y2="318" stroke="#5c3d2e" stroke-width="6" stroke-linecap="round"/><path d="M262 312 l20 6 l-6 22 l-22 -6Z" fill="#6c757d"/>'
    people = ''.join(person(x, y, h, '#3d405b', 'stand') for x, y, h in [(560, 255, 60), (600, 250, 55), (640, 258, 58)])
    body = (f'<rect width="800" height="450" fill="url(#sk)"/>{cloud(140, 70, 1.4, "#fff", .9)}{cloud(620, 60, 1.1, "#fff", .8)}'
            f'{peak(600, 300, 300, 120, "#588157")}{people}<rect y="290" width="800" height="160" fill="url(#wt)"/>'
            f'{waves(292, "#219ebc", 10, 70)}{channel}<path d="M180 330 L420 330 L380 300 L220 300Z" fill="#a98467"/>'
            f'{person(300, 300, 130, "#2b2d42", "reach", "#9a031e")}{spade}<path d="M700 340 l60 0 l20 30 l-100 0Z" fill="#a98467"/>')
    return svg('Yu the Great digging channels to lead the flood to the sea', defs, body)


def cowherd():
    defs = lg('sk', (0, '#03045e'), (1, '#240046')) + lg('mw', (0, '#ffffff'), (1, '#bde0fe'), x2=1, y2=0)
    galaxy = ('<path d="M0 330 C200 250 300 120 520 80 S760 20 800 0 L800 120 C700 140 560 190 470 230 S200 360 0 450Z" fill="url(#mw)" opacity=".18"/>'
              + stars(23, 220, 450, '#e0fbfc', 1.4))
    magpies = ''
    for i in range(13):
        t = i / 12
        x = 230 + t * 340
        y = 300 - math.sin(t * math.pi) * 120
        magpies += bird(x, y, 16, '#f8f9fa', 4) + f'<circle cx="{x}" cy="{y - 2}" r="3" fill="#212529"/>'
    body = (f'<rect width="800" height="450" fill="url(#sk)"/>{galaxy}{magpies}'
            f'<circle cx="190" cy="120" r="5" fill="#fff" /><circle cx="190" cy="120" r="14" fill="#fff" opacity=".2"/>'
            f'<circle cx="640" cy="90" r="5" fill="#fff"/><circle cx="640" cy="90" r="14" fill="#fff" opacity=".2"/>'
            f'{person(215, 330, 100, "#f1e3d3", "reach", "#2a9d8f")}<g transform="translate(800 0) scale(-1 1)">{person(215, 330, 100, "#f1e3d3", "reach", "#e76f51")}</g>'
            f'{cloud(110, 380, 1.6, "#3c096c", .9)}{cloud(690, 380, 1.6, "#3c096c", .9)}')
    return svg('The Cowherd and the Weaver Girl meeting on a bridge of magpies across the Milky Way', defs, body)


def nian():
    defs = lg('bg', (0, '#7b0d1e'), (1, '#3d0a12')) + rg('gl', (0, '#ffd166', .8), (1, '#ffd166', 0))
    def lantern(x, y, s):
        return (f'<line x1="{x}" y1="0" x2="{x}" y2="{y - 34*s}" stroke="#2b0a0f" stroke-width="2"/><circle cx="{x}" cy="{y}" r="{60*s}" fill="url(#gl)"/>'
                f'<ellipse cx="{x}" cy="{y}" rx="{34*s}" ry="{28*s}" fill="#e63946"/><rect x="{x - 14*s}" y="{y - 34*s}" width="{28*s}" height="{8*s}" fill="#ffb703"/>'
                f'<rect x="{x - 14*s}" y="{y + 26*s}" width="{28*s}" height="{8*s}" fill="#ffb703"/><path d="M{x} {y - 28*s} V{y + 28*s}" stroke="#ffb703" stroke-width="{2*s}"/>'
                f'<path d="M{x - 4*s} {y + 34*s} l-3 {26*s} M{x} {y + 34*s} v{28*s} M{x + 4*s} {y + 34*s} l3 {26*s}" stroke="#ffb703" stroke-width="{2*s}"/>')
    crackers = ''.join(f'<rect x="{150 + (i % 2) * 14}" y="{140 + i * 22}" width="22" height="12" rx="3" fill="#d00000" stroke="#ffba08" stroke-width="1.5"/>' for i in range(9))
    sparks = ''.join(f'<line x1="{180}" y1="{350}" x2="{180 + 40*math.cos(a):.0f}" y2="{350 + 40*math.sin(a):.0f}" stroke="#ffd60a" stroke-width="3" stroke-linecap="round"/>' for a in [k*math.pi/6 for k in range(12)])
    beast = ('<g fill="#1b0307"><ellipse cx="610" cy="360" rx="120" ry="60"/><circle cx="690" cy="300" r="46"/>'
             '<path d="M670 262 q-20 -50 10 -70 q-6 34 14 60Z"/><path d="M712 262 q20 -50 -6 -72 q2 36 -12 64Z"/>'
             '<rect x="530" y="390" width="26" height="50" rx="10"/><rect x="610" y="395" width="26" height="45" rx="10"/><rect x="660" y="390" width="26" height="50" rx="10"/>'
             '<path d="M495 345 q-50 -10 -60 -50" stroke="#1b0307" stroke-width="14" fill="none" stroke-linecap="round"/></g>'
             '<circle cx="705" cy="292" r="6" fill="#ffd166"/><path d="M700 318 l26 6 l-8 8" fill="#ffd166"/>'
             '<path d="M520 250 l-24 -12 M540 236 l-14 -22 M498 276 l-28 -2" stroke="#ffd166" stroke-width="3" stroke-linecap="round"/>')
    door = ('<rect x="40" y="160" width="90" height="290" fill="#2b0a0f"/><rect x="48" y="180" width="14" height="230" fill="#e63946"/><rect x="108" y="180" width="14" height="230" fill="#e63946"/>'
            f'{glyph_paths("福", 62, 260, 46, "#ffd166")}')
    body = (f'<rect width="800" height="450" fill="url(#bg)"/>{lantern(260, 90, 1.2)}{lantern(420, 70, .9)}{lantern(760, 80, 1)}'
            f'{door}<line x1="161" y1="120" x2="161" y2="345" stroke="#2b0a0f" stroke-width="2"/>{crackers}{sparks}{beast}<rect y="440" width="800" height="10" fill="#2b0a0f"/>')
    return svg('Red lanterns, firecrackers and the Nian monster running away', defs, body)


def monkey_born():
    defs = lg('sk', (0, '#4cc9f0'), (1, '#caf0f8')) + rg('gl', (0, '#fff3b0', 1), (1, '#ffd60a', 0))
    beams = ''.join(f'<path d="M420 120 L{420 + 330*math.cos(a):.0f} {120 + 330*math.sin(a):.0f} L{420 + 330*math.cos(a + .08):.0f} {120 + 330*math.sin(a + .08):.0f}Z" fill="#ffe66d" opacity=".35"/>' for a in [-2.8, -2.3, -1.8, -1.35, -.9, -.4])
    fall = '<path d="M590 210 L640 210 L660 420 L570 420Z" fill="#bde0fe" opacity=".85"/><path d="M600 215 V410 M615 215 V415 M630 215 V412" stroke="#fff" stroke-width="3" opacity=".8"/>'
    trees = ''.join(tree(x, y, s, '#5c4033', '#52b788', '#ff6b6b' if i % 2 else None, seed=i) for i, (x, y, s) in enumerate([(250, 300, .8), (300, 280, .7), (530, 300, .75), (700, 330, .8)]))
    body = (f'<rect width="800" height="450" fill="url(#sk)"/>{beams}<circle cx="420" cy="120" r="120" fill="url(#gl)"/>'
            f'{waves(380, "#0077b6", 10, 80)}{waves(410, "#023e8a", 12, 100, 40)}'
            f'<path d="M150 400 Q260 260 360 180 Q420 140 480 180 Q600 270 720 400Z" fill="#2d6a4f"/>{trees}{fall}'
            f'<path d="M378 160 Q380 90 420 80 Q462 90 462 160Z" fill="#adb5bd"/><path d="M400 100 l12 18 l-8 14 l14 20" stroke="#495057" stroke-width="3" fill="none"/>'
            f'{monkey(470, 172, 1.2, "#8d5524")}')
    return svg('The stone egg on the Mountain of Flowers and Fruit bursting open', defs, body)


def havoc():
    defs = lg('sk', (0, '#3c096c'), (1, '#ff9e00')) + lg('hd', (0, '#ffe8a3'), (1, '#f4a261'))
    fingers = ''.join(f'<rect x="{x}" y="{y}" width="58" height="{h}" rx="29" fill="url(#hd)" opacity=".9"/>' for x, y, h in
                      [(300, 70, 240), (366, 40, 270), (432, 50, 260), (498, 85, 225), (220, 190, 150)])
    palm = '<rect x="210" y="250" width="350" height="230" rx="80" fill="url(#hd)" opacity=".9"/>'
    staff = '<line x1="560" y1="330" x2="700" y2="190" stroke="#ffd60a" stroke-width="8" stroke-linecap="round"/><circle cx="560" cy="330" r="7" fill="#e63946"/><circle cx="700" cy="190" r="7" fill="#e63946"/>'
    peaches = ''.join(f'<circle cx="{x}" cy="{y}" r="13" fill="#ff8fa3"/><path d="M{x} {y - 13} q6 -10 14 -6" stroke="#38b000" stroke-width="4" fill="none"/>' for x, y in [(90, 120), (120, 150), (70, 160)])
    body = (f'<rect width="800" height="450" fill="url(#sk)"/>{stars(29, 50, 150)}{fingers}{palm}'
            f'{swirl_cloud(150, 330, 1.5, "#fff")}{swirl_cloud(690, 380, 1.3, "#fff")}{cloud(640, 300, 2, "#fff", .95)}'
            f'{monkey(640, 262, 1.1, "#7f4f24")}{staff}{peaches}<path d="M372 300 l24 -6 M380 312 l20 0" stroke="#7f4f24" stroke-width="3" opacity=".7"/>')
    return svg('The Monkey King with his golden staff before the Buddha’s giant hand', defs, body)


def shennong():
    defs = lg('sk', (0, '#d8f3dc'), (1, '#b7e4c7'))
    leaves = ''.join(f'<path d="M{x} {y} q{s} {-s} {2*s} 0 q{-s} {s} {-2*s} 0Z" fill="{c}" transform="rotate({r} {x} {y})"/>' for x, y, s, c, r in
                     [(560, 380, 40, '#2d6a4f', -20), (600, 350, 46, '#40916c', -40), (650, 390, 38, '#52b788', -10), (700, 360, 44, '#2d6a4f', -50),
                      (90, 400, 40, '#40916c', -30), (140, 380, 34, '#52b788', -60), (60, 360, 30, '#2d6a4f', -15)])
    basket = '<path d="M450 360 L520 360 L510 410 L460 410Z" fill="#b08968"/><path d="M450 360 Q485 320 520 360" stroke="#7f5539" stroke-width="4" fill="none"/>'
    body = (f'<rect width="800" height="450" fill="url(#sk)"/>{peak(150, 330, 380, 200, "#74c69d", .8)}{peak(560, 330, 460, 240, "#52b788", .8)}'
            f'{peak(380, 330, 300, 150, "#40916c")}<rect y="320" width="800" height="130" fill="#95d5b2"/>'
            f'{person(340, 380, 160, "#3a2e2a", "mouth", "#6a994e")}<path d="M352 238 q14 -14 26 -4 q-12 12 -26 4Z" fill="#2d6a4f"/>{basket}{leaves}'
            f'{cloud(620, 70, 1.3, "#fff", .9)}')
    return svg('Shennong tasting a leaf among mountain herbs', defs, body)


def cangjie():
    defs = lg('sk', (0, '#dfe7ef'), (1, '#f8f9fa'))
    def track(x, y, s, ang):
        return (f'<g transform="rotate({ang} {x} {y})" stroke="#6c757d" stroke-width="{2.2*s}" stroke-linecap="round">'
                f'<path d="M{x} {y} l0 {-10*s} M{x} {y} l{-7*s} {-7*s} M{x} {y} l{7*s} {-7*s} M{x} {y} l0 {4*s}"/></g>')
    tracks = ''.join(track(120 + i * 48, 400 - (i % 2) * 16, 1.2, 30) for i in range(7))
    paws = ''.join(f'<g fill="#adb5bd"><ellipse cx="{x}" cy="{y}" rx="7" ry="6"/><circle cx="{x - 7}" cy="{y - 9}" r="2.6"/><circle cx="{x}" cy="{y - 11}" r="2.6"/><circle cx="{x + 7}" cy="{y - 9}" r="2.6"/></g>'
                   for x, y in [(520, 420), (560, 400), (600, 422), (640, 402), (680, 424), (720, 404)])
    panel = '<rect x="150" y="40" width="500" height="200" rx="14" fill="#fdf6e3" stroke="#d4a373" stroke-width="3"/>'
    chars = ''.join(glyph_paths(c, 175 + i * 120, 70, 100, '#2b2b2b') for i, c in enumerate('日月山人'))
    pics = ('<circle cx="225" cy="215" r="0"/>')
    body = (f'<rect width="800" height="450" fill="url(#sk)"/>{ridge(61, 300, 30, "#ced4da")}<rect y="320" width="800" height="130" fill="#ffffff"/>'
            f'{tracks}{paws}{panel}{chars}{pics}{person(80, 360, 120, "#343a40", "reach", "#6f4518")}')
    return svg('Animal tracks in the snow and the first characters 日 月 山 人', defs, body)


def zodiac():
    animals = '鼠牛虎兔龙蛇马羊猴鸡狗猪'
    colors = ['#e63946', '#f4a261', '#e9c46a', '#2a9d8f', '#264653', '#8ab17d', '#e76f51', '#b56576', '#6d597a', '#355070', '#eaac8b', '#457b9d']
    defs = lg('bg', (0, '#fff8e7'), (1, '#f6e3c5')) + rg('ct', (0, '#ffd166', 1), (1, '#f77f00', 1))
    ring = ''
    for i, (a, c) in enumerate(zip(animals, colors)):
        ang = -math.pi / 2 + i * 2 * math.pi / 12
        x, y = 400 + 175 * math.cos(ang), 225 + 175 * math.sin(ang)
        ring += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="34" fill="{c}"/>' + glyph_paths(a, x - 24, y - 24, 48, '#fff')
    center = (f'<circle cx="400" cy="225" r="95" fill="url(#ct)"/>' + glyph_paths('生', 330, 185, 70, '#7b2c00') + glyph_paths('肖', 400, 185, 70, '#7b2c00'))
    river = '<path d="M280 230 Q340 200 400 230 T520 230" stroke="#fff" stroke-width="0" fill="none"/>'
    body = (f'<rect width="800" height="450" fill="url(#bg)"/><circle cx="400" cy="225" r="212" fill="none" stroke="#d4a373" stroke-width="3" stroke-dasharray="6 8"/>'
            f'{ring}{center}{river}{waves(430, "#90e0ef", 6, 50, op=.6)}')
    return svg('The twelve animals of the Chinese zodiac', defs, body)


def foolish_old_man():
    defs = lg('sk', (0, '#ffcad4'), (1, '#f4acb7'))
    workers = ''.join(person(x, 400, h, '#3d405b', p, r) for x, h, p, r in [(220, 100, 'reach', '#6d6875'), (300, 80, 'stand', '#b5838d'), (360, 70, 'up', '#6d6875')])
    baskets = '<path d="M262 380 L292 380 L288 400 L266 400Z" fill="#a98467"/><path d="M386 345 L410 345 L406 362 L390 362Z" fill="#a98467"/>'
    hoe = '<line x1="250" y1="330" x2="300" y2="270" stroke="#5c3d2e" stroke-width="5"/><path d="M296 266 l16 -4 l-4 16Z" fill="#6c757d"/>'
    path = '<path d="M420 410 C520 390 600 420 800 380" stroke="#e5989b" stroke-width="18" fill="none" opacity=".7"/>'
    body = (f'<rect width="800" height="450" fill="url(#sk)"/>{sun(690, 80, 34, "#fff1e6")}'
            f'{peak(300, 380, 520, 300, "#6d597a")}{peak(560, 380, 420, 230, "#8e7dbe")}<rect y="370" width="800" height="80" fill="#b5838d"/>'
            f'{path}{workers}{baskets}{hoe}{bird(600, 140, 14, "#6d597a")}{bird(640, 120, 10, "#6d597a")}')
    return svg('The Foolish Old Man and his family digging away the mountains', defs, body)


ART = {
    'pangu': pangu, 'nuwa-makes-people': nuwa_people, 'nuwa-mends-the-sky': nuwa_sky, 'houyi-shoots-the-suns': houyi,
    'change-flies-to-the-moon': change, 'jade-rabbit': jade_rabbit, 'kuafu-chases-the-sun': kuafu, 'jingwei-fills-the-sea': jingwei,
    'yu-tames-the-flood': yu, 'cowherd-and-weaver-girl': cowherd, 'nian-monster': nian, 'monkey-king-is-born': monkey_born,
    'havoc-in-heaven': havoc, 'shennong-tastes-herbs': shennong, 'cangjie-invents-writing': cangjie, 'zodiac-race': zodiac,
    'foolish-old-man': foolish_old_man,
}
