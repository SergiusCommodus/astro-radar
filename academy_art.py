"""Astro Academy artwork (Phase 12): one original scene per course, drawn by us as inline SVG, one family. Filled shapes with layered depth, the same light
from the upper left (a warm rim on the left of every subject, a cool violet shade on its right), the same star field, the same corner treatment.
Colors are the palette tokens only, through the classes in CSS (an SVG attribute cannot hold var()), so nothing here is a literal color. Each scene is
under 6 KB; scene(key, rich=True) is the larger version for a course page: the same drawing with more stars and a nebula behind it.
No animation. No logos, no real vehicles: generic shapes."""
import html

VB = "0 0 240 128"

CSS = """
.ar{display:block;width:100%;height:100%}
.ar .a0{stop-color:var(--bg)}.ar .a1{stop-color:var(--bg-2)}.ar .a2{stop-color:var(--surface-2)}.ar .ac{stop-color:var(--cool)}.ar .av{stop-color:var(--violet)}
.ar .aw{stop-color:var(--amber)}.ar .ao{stop-color:var(--ac-launches)}.ar .as{stop-color:var(--star)}.ar .ay{stop-color:var(--ac-space)}.ar .ag{stop-color:var(--ac-watch)}.ar .ap{stop-color:var(--accent)}
.ar .fb{fill:var(--bg)}.ar .fb2{fill:var(--bg-2)}.ar .f2{fill:var(--surface-2)}.ar .fc{fill:var(--cool)}.ar .fv{fill:var(--violet)}.ar .fa{fill:var(--amber)}
.ar .fo{fill:var(--ac-launches)}.ar .fs{fill:var(--star)}.ar .fy{fill:var(--ac-space)}.ar .fg{fill:var(--ac-watch)}.ar .fp{fill:var(--accent)}.ar .fr{fill:var(--live)}
.ar .k{fill:none;stroke-width:1.2;stroke-linecap:round;stroke-linejoin:round}.ar .kc{stroke:var(--cool)}.ar .ky{stroke:var(--ac-space)}.ar .kp{stroke:var(--accent)}
.ar .ka{stroke:var(--amber)}.ar .ks{stroke:var(--star)}.ar .kg{stroke:var(--ac-watch)}.ar .kv{stroke:var(--violet)}
"""

# the one star field (x, y, size): every scene draws these, a rich one adds RICH
STARS = ((14, 14, 1), (38, 30, .7), (62, 10, 1.2), (96, 22, .7), (132, 12, 1), (170, 26, .7), (206, 12, 1.2), (226, 40, .7), (24, 56, .7), (214, 70, 1),
         (186, 6, .7), (80, 44, .7), (150, 40, .7), (8, 92, .7))
RICH = ((48, 8, .7), (110, 6, .7), (156, 18, 1), (196, 36, .7), (232, 18, .7), (6, 40, 1), (72, 60, .7), (140, 58, .7), (228, 96, .7), (18, 76, .7),
        (100, 38, .7), (176, 50, .7), (56, 24, .7), (120, 28, .7), (234, 58, .7), (30, 44, .7), (200, 52, .7), (88, 8, .7))


def stars(rich):
    pts = STARS + (RICH if rich else ())
    out = "".join(f'<circle class="fs" cx="{x}" cy="{y}" r="{s}" opacity="{.9 if s >= 1 else .55}"/>' for x, y, s in pts)
    return out + '<circle class="fs" cx="62" cy="10" r="3" opacity=".12"/><circle class="fs" cx="206" cy="12" r="3" opacity=".12"/>'


def grad(i, kind, stops, attrs=""):
    """a gradient with id i; stops are (class, offset, opacity)"""
    body = "".join(f'<stop class="{c}" offset="{o}"' + (f' stop-opacity="{a}"' if a != 1 else "") + "/>" for c, o, a in stops)
    return f'<{kind}Gradient id="{i}" {attrs}>{body}</{kind}Gradient>'


def defs(p, body):
    """only the gradients the drawing uses"""
    d = [grad(p + "k", "linear", (("a0", 0, 1), ("a1", .6, 1), ("a2", 1, 1)), 'x1="0" y1="0" x2="0" y2="1"'),
         grad(p + "b", "linear", (("as", 0, 1), ("ac", .4, 1), ("av", 1, 1)), 'x1="0" y1="0" x2="1" y2="0"'),
         grad(p + "f", "linear", (("as", 0, 1), ("aw", .25, .95), ("ao", .65, .6), ("ao", 1, 0)), 'x1="0" y1="0" x2="0" y2="1"'),
         grad(p + "g", "radial", (("aw", 0, .55), ("ao", .5, .18), ("ao", 1, 0))),
         grad(p + "c", "radial", (("ac", 0, .5), ("av", .55, .16), ("av", 1, 0))),
         grad(p + "m", "radial", (("ay", 0, 1), ("ac", .45, 1), ("av", .8, 1), ("a1", 1, 1)), 'cx=".32" cy=".3" r=".85"'),
         grad(p + "r", "radial", (("as", 0, 1), ("ao", .35, 1), ("av", .85, 1), ("a1", 1, 1)), 'cx=".32" cy=".3" r=".85"'),
         grad(p + "h", "linear", (("a2", 0, 1), ("a0", 1, 1)), 'x1="0" y1="0" x2="0" y2="1"')]
    return "<defs>" + "".join(g for g in d if f'url(#{g.split(chr(34))[1]})' in body) + "</defs>"


def rocket(p, x, y, s=1.0, flame=True, rot=0):
    """a generic rocket standing on (x, y) = the middle of its engine bell; 60 tall at s=1"""
    f = (f'<path d="M-5 0C-5 12 -1 24 0 32C1 24 5 12 5 0z" fill="url(#{p}f)"/><path d="M-2.2 0C-2.2 7 -.6 13 0 18C.6 13 2.2 7 2.2 0z" class="fs" opacity=".9"/>') if flame else ""
    return (f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">{f}'
            f'<path d="M-4.6 0h9.2l1.6 5h-12.4z" class="fb2"/>'
            f'<path d="M-8 -6C-8 -34 -3 -50 0 -62C3 -50 8 -34 8 -6z" fill="url(#{p}b)"/>'
            '<path d="M0 -62C3 -50 8 -34 8 -6H2.5C3.5 -34 2.5 -50 0 -62z" class="fv" opacity=".4"/>'
            '<path d="M-8 -6L-15 6L-8 -1zM8 -6L15 6L8 -1z" class="fv"/><path d="M-8 -6L-15 6L-12 4.5L-8 -2z" class="fc" opacity=".6"/>'
            '<rect x="-8" y="-20" width="16" height="3.4" class="fa" opacity=".92"/>'
            '<ellipse cx="0" cy="-36" rx="3.2" ry="4" class="fy" opacity=".85"/><path d="M-1.6 -38.4C-.6 -39.4 .6 -39.4 1.2 -38.6" class="k ks" opacity=".9"/>'
            '<path d="M-8 -6C-8 -14 -7.4 -18 -7 -22" class="k ks" opacity=".5"/></g>')


def planet(p, cx, cy, r, grad_="m", rim="ky", ring=None):
    out = f'<circle cx="{cx}" cy="{cy}" r="{r + 2.5}" class="fy" opacity=".1"/><circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{p}{grad_})"/>'
    out += f'<path d="M{cx - r * .86:.1f} {cy - r * .5:.1f}A{r} {r} 0 0 1 {cx + r * .5:.1f} {cy - r * .86:.1f}" class="k {rim}" opacity=".7"/>'
    if ring:
        out = f'<ellipse cx="{cx}" cy="{cy}" rx="{r * 1.7:.1f}" ry="{r * .42:.1f}" class="k kc" opacity=".35" transform="rotate(-14 {cx} {cy})"/>' + out
    return out


def hills(p, y0, tone="fb2", top="f2"):
    return (f'<path d="M0 {y0}C40 {y0 - 8} 80 {y0 + 4} 120 {y0 - 2}S200 {y0 - 8} 240 {y0 - 1}V128H0z" class="{top}"/>'
            f'<path d="M0 {y0 + 10}C50 {y0 + 3} 100 {y0 + 14} 150 {y0 + 8}S215 {y0 + 4} 240 {y0 + 9}V128H0z" class="{tone}"/>')


# each scene returns the drawing between the star field and the close; p is the id prefix
def s_launch(p):
    tower = ('<path d="M52 100V44h9v56z" class="f2"/><path d="M52 44h9v56h-3V47h-3z" class="fc" opacity=".25"/>'
             '<path d="M52 52H88M52 66H88M52 80H88" class="k kc" opacity=".6"/><path d="M61 52L88 66M61 66L88 80" class="k kc" opacity=".35"/><circle cx="55" cy="42" r="1.6" class="fa"/>')
    smoke = ('<ellipse cx="118" cy="101" rx="44" ry="7" class="fo" opacity=".18"/><ellipse cx="102" cy="99" rx="18" ry="7" class="fs" opacity=".13"/>'
             '<ellipse cx="136" cy="98" rx="20" ry="8" class="fs" opacity=".1"/><ellipse cx="118" cy="100" rx="22" ry="5" class="fa" opacity=".3"/>')
    return (f'<ellipse cx="118" cy="96" rx="70" ry="30" fill="url(#{p}g)"/>' + hills(p, 100) + tower + smoke + rocket(p, 118, 76, 1.05))


def s_apollo(p):
    lander = ('<g transform="translate(112 82)"><path d="M-14 12L-24 26M14 12L24 26M0 12V26" class="k ks" opacity=".7"/><path d="M-27 27h8M21 27h8M-4 27h8" class="k ks"/>'
              '<path d="M-14 -2L-9 -10H9L14 -2V12H-14z" fill="url(#' + p + 'b)"/><path d="M-14 6h28v6h-28z" class="fa" opacity=".9"/>'
              '<path d="M-6 -10V-16H6V-10" class="fc"/><rect x="-3" y="-14" width="6" height="3" class="fb"/><path d="M0 -16V-24M-5 -22L5 -22" class="k ks"/>'
              '<path d="M9 -10L14 -2V12H4z" class="fv" opacity=".4"/></g>')
    return (planet(p, 190, 30, 15) + f'<path d="M0 98C50 84 110 86 150 92S220 100 240 96V128H0z" class="f2"/><path d="M0 98C50 84 110 86 150 92S220 100 240 96" class="k ks" opacity=".35"/>'
            '<path d="M0 112C60 104 130 112 240 106V128H0z" class="fb2"/><ellipse cx="46" cy="106" rx="14" ry="3" class="fb" opacity=".7"/><ellipse cx="190" cy="112" rx="18" ry="3.4" class="fb" opacity=".7"/>'
            + lander + '<ellipse cx="116" cy="112" rx="26" ry="3" class="fb" opacity=".6"/>')


def s_today(p):
    return (f'<ellipse cx="120" cy="104" rx="90" ry="22" fill="url(#{p}c)"/>' + hills(p, 102)
            + rocket(p, 88, 100, .95, False) + rocket(p, 152, 100, 1.45, False)
            + '<path d="M60 108H184" class="k kc" opacity=".35"/><path d="M60 105V111M122 105V111M184 105V111" class="k kc" opacity=".5"/><circle cx="198" cy="26" r="3" class="fa"/>')


def s_basics(p):
    return (f'<ellipse cx="120" cy="66" rx="108" ry="34" class="k kc" opacity=".45" transform="rotate(-18 120 66)"/>' + planet(p, 120, 66, 26)
            + '<path d="M18 80A110 40 0 0 0 150 98" class="k ky" opacity=".0"/><circle cx="196" cy="40" r="9" fill="url(#' + p + 'g)"/><g transform="translate(196 40)">'
            '<rect x="-4" y="-2.5" width="8" height="5" rx="1" class="fs"/><rect x="-11" y="-2" width="6" height="4" class="fc"/><rect x="5" y="-2" width="6" height="4" class="fc"/></g>'
            '<path d="M40 88A110 40 0 0 0 120 100" class="k kc" opacity=".0"/>')


def s_stars(p):
    big = '<path d="M120 20L126 56L162 64L126 72L120 108L114 72L78 64L114 56Z" class="fs"/><path d="M120 20L126 56L120 64L114 56Z M120 108L114 72L120 64L126 72Z" class="fc" opacity=".35"/>'
    return (f'<ellipse cx="86" cy="52" rx="62" ry="34" fill="url(#{p}c)"/><ellipse cx="170" cy="82" rx="58" ry="30" fill="url(#{p}g)" opacity=".8"/>'
            f'<circle cx="120" cy="64" r="34" fill="url(#{p}g)"/>' + big + '<circle cx="120" cy="64" r="5" class="fs"/>'
            '<path d="M178 30L181 40L191 43L181 46L178 56L175 46L165 43L175 40Z" class="fy" opacity=".9"/><path d="M52 92L54 99L61 101L54 103L52 110L50 103L43 101L50 99Z" class="fp" opacity=".9"/>'
            '<circle cx="198" cy="98" r="2.4" class="fa"/><circle cx="34" cy="34" r="2" class="fo"/>')


def s_howrockets(p):
    return (f'<ellipse cx="120" cy="76" rx="70" ry="40" fill="url(#{p}g)" opacity=".7"/>'
            f'<path d="M108 30h24l3 14l-4 8h-22l-4-8z" fill="url(#{p}b)"/><path d="M98 52h44l-3 6l16 34h-70l16-34z" fill="url(#{p}b)"/>'
            '<path d="M120 30l12 0l3 14l-4 8h-11z" class="fv" opacity=".4"/>'
            '<path d="M104 62h32M100 72h40M96 82h48" class="k fs" stroke="var(--star)" opacity=".45"/>'
            '<path d="M82 92h76l-4 8H86z" class="fb2"/><path d="M110 62v22M130 62v22" class="k ka" opacity=".8"/><circle cx="120" cy="72" r="6" class="fa" opacity=".9"/><circle cx="120" cy="72" r="2.6" class="fs"/>'
            f'<path d="M92 100C92 112 110 120 120 126C130 120 148 112 148 100z" fill="url(#{p}f)"/><path d="M110 100C110 108 118 114 120 118C122 114 130 108 130 100z" class="fs" opacity=".9"/>')


def s_history(p):
    r1 = rocket(p, 60, 102, .55, False)
    r2 = rocket(p, 112, 102, .85, False)
    r3 = (f'<g transform="translate(176 102)"><path d="M-9 -8C-9 -50 -4 -78 0 -92C4 -78 9 -50 9 -8z" fill="url(#{p}b)"/><path d="M0 -92C4 -78 9 -50 9 -8H3C4 -50 3 -78 0 -92z" class="fv" opacity=".4"/>'
          '<rect x="-9" y="-40" width="18" height="3" class="fa"/><rect x="-9" y="-62" width="18" height="3" class="fs" opacity=".8"/><path d="M-9 -8L-17 4L-9 0zM9 -8L17 4L9 0z" class="fv"/><path d="M-6 0h12l2 5h-16z" class="fb2"/></g>')
    return (hills(p, 102) + '<path d="M30 110H206" class="k kc" opacity=".4"/><path d="M60 107V113M112 107V113M176 107V113" class="k kc" opacity=".6"/>'
            + r1 + r2 + r3 + '<circle cx="60" cy="120" r="1.8" class="fa"/><circle cx="112" cy="120" r="1.8" class="fa"/><circle cx="176" cy="120" r="1.8" class="fa"/><circle cx="212" cy="28" r="9" fill="url(#' + p + 'g)"/>')


def s_spacex(p):
    tower = ('<path d="M156 108V18h12v90z" class="f2"/><path d="M168 18v90h-4V20z" class="fc" opacity=".25"/><path d="M156 30H168M156 46H168M156 62H168M156 78H168M156 94H168" class="k kc" opacity=".55"/>'
             '<path d="M156 18L168 46M168 18L156 46M156 46L168 74M168 46L156 74" class="k kc" opacity=".3"/>'
             '<path d="M156 44H128V50H156z M156 62H128V68H156z" class="fa"/><path d="M128 44V50M128 62V68" class="k ks"/><circle cx="162" cy="15" r="1.8" class="fa"/>')
    return (f'<ellipse cx="108" cy="100" rx="60" ry="22" fill="url(#{p}g)" opacity=".8"/>' + hills(p, 106) + tower
            + rocket(p, 104, 104, .98, True).replace('</g>', '<path d="M-8 -50L-14 -48L-8 -54zM8 -50L14 -48L8 -54z" class="fc"/></g>', 1)
            + '<path d="M70 108H188" class="k kc" opacity=".35"/><ellipse cx="104" cy="106" rx="26" ry="3" class="fo" opacity=".3"/>')


def s_mars(p):
    rover = ('<g transform="translate(96 96)"><path d="M-14 -4H14L16 4H-16z" fill="url(#' + p + 'b)"/><rect x="-9" y="-9" width="14" height="6" class="fc"/><path d="M10 -4V-16M6 -16H14" class="k ks"/>'
             '<circle cx="-12" cy="8" r="4.6" class="fb"/><circle cx="0" cy="8" r="4.6" class="fb"/><circle cx="12" cy="8" r="4.6" class="fb"/><circle cx="-12" cy="8" r="4.6" class="k ks" opacity=".7"/>'
             '<circle cx="0" cy="8" r="4.6" class="k ks" opacity=".7"/><circle cx="12" cy="8" r="4.6" class="k ks" opacity=".7"/><rect x="-6" y="-3" width="12" height="2" class="fa"/></g>')
    return (f'<circle cx="188" cy="34" r="22" fill="url(#{p}r)"/><circle cx="188" cy="34" r="25" class="fo" opacity=".1"/><circle cx="150" cy="22" r="3.2" class="fp" opacity=".8"/><circle cx="26" cy="38" r="1.8" class="fa"/>'
            '<path d="M0 96C40 84 90 90 130 96S210 104 240 92V128H0z" class="fo" opacity=".85"/><path d="M0 96C40 84 90 90 130 96S210 104 240 92" class="k ka" opacity=".5"/>'
            '<path d="M0 110C60 100 120 112 180 108S225 104 240 108V128H0z" class="fv" opacity=".75"/><path d="M0 118C70 112 140 122 240 114V128H0z" class="fb2"/>'
            + rover + '<ellipse cx="100" cy="106" rx="22" ry="3" class="fb" opacity=".5"/><path d="M168 98L176 90L190 100z" class="fv" opacity=".6"/>')


def s_scopes(p):
    cells = ""
    for dx, dy in ((0, 0), (-17, -10), (17, -10), (-17, 10), (17, 10), (0, -20), (0, 20)):
        x, y = 120 + dx, 56 + dy
        cells += f'<path d="M{x} {y - 10}l8.7 5v10l-8.7 5l-8.7-5v-10z" fill="url(#{p}b)" opacity=".95"/><path d="M{x} {y - 10}l8.7 5v10l-8.7 5l-8.7-5v-10z" class="k ka" opacity=".8"/>'
    return (f'<ellipse cx="120" cy="56" rx="64" ry="46" fill="url(#{p}c)"/>' + '<path d="M120 76V108M110 108H130" class="k ks" opacity=".7"/>'
            '<path d="M70 104L120 118L170 104L120 96z" class="fv" opacity=".7"/><path d="M62 108L120 124L178 108L120 100z" class="fc" opacity=".35"/>' + cells
            + '<circle cx="190" cy="30" r="2.4" class="fa"/><path d="M200 70L203 77L210 80L203 83L200 90L197 83L190 80L197 77Z" class="fs" opacity=".9"/>')


def s_careers(p):
    return (f'<ellipse cx="120" cy="64" rx="64" ry="50" fill="url(#{p}c)"/>' + planet(p, 60, 100, 26)
            + '<path d="M70 128C70 100 92 94 120 94S170 100 170 128z" class="fs" opacity=".95"/><path d="M120 94C150 94 170 100 170 128H138C146 108 138 98 120 94z" class="fv" opacity=".35"/>'
            '<path d="M96 100H144V108H96z" class="fa" opacity=".9"/><circle cx="120" cy="58" r="34" fill="url(#' + p + 'b)"/>'
            '<path d="M120 24A34 34 0 0 1 154 58A34 34 0 0 1 120 92z" class="fv" opacity=".25"/>'
            '<path d="M92 52C92 40 104 34 120 34S148 40 148 52V66C148 78 136 84 120 84S92 78 92 66z" class="fb"/>'
            f'<path d="M92 52C92 40 104 34 120 34S148 40 148 52V66C148 78 136 84 120 84S92 78 92 66z" fill="url(#{p}m)" opacity=".85"/>'
            '<path d="M98 46C102 40 110 38 118 38" class="k ks" opacity=".8"/><circle cx="136" cy="70" r="3" class="fs" opacity=".5"/><rect x="86" y="62" width="8" height="12" rx="3" class="fa"/>')


def s_orbits(p):
    return (f'<circle cx="120" cy="64" r="60" fill="url(#{p}g)"/><ellipse cx="120" cy="64" rx="104" ry="40" class="k kc" opacity=".4" transform="rotate(-16 120 64)"/>'
            '<ellipse cx="120" cy="64" rx="70" ry="26" class="k kp" opacity=".5" transform="rotate(-16 120 64)"/>'
            '<circle cx="120" cy="64" r="14" class="fa"/><circle cx="120" cy="64" r="14" class="fs" opacity=".3"/><circle cx="116" cy="60" r="5" class="fs" opacity=".6"/>'
            + planet(p, 206, 40, 9) + '<circle cx="64" cy="82" r="6" fill="url(#' + p + 'r)"/><circle cx="180" cy="86" r="3" class="fs"/><path d="M174 84L186 92" class="k ka" opacity=".6"/>')


def s_weather(p):
    ribbons = ""
    for i, (c, o) in enumerate((("fg", .55), ("fy", .4), ("fg", .35))):
        x = 74 + i * 38
        ribbons += f'<path d="M{x} 100C{x - 6} 78 {x + 8} 58 {x + 2} 36L{x + 12} 36C{x + 18} 58 {x + 4} 80 {x + 10} 100z" class="{c}" opacity="{o}"/>'
    return (f'<circle cx="26" cy="26" r="40" fill="url(#{p}g)"/><circle cx="26" cy="26" r="13" class="fa"/><circle cx="26" cy="26" r="13" class="fs" opacity=".3"/>'
            '<path d="M44 30C80 34 110 44 140 60M42 22C84 20 120 30 150 46M42 38C78 46 104 58 128 76" class="k ka" opacity=".55"/>'
            + ribbons + '<path d="M-20 148A150 80 0 0 1 260 148V128H0z" class="fb"/>'
            f'<path d="M0 118C60 98 180 98 240 118V128H0z" fill="url(#{p}m)"/><path d="M0 118C60 98 180 98 240 118" class="k ky" opacity=".8"/>'
            '<path d="M0 124C80 112 160 112 240 124V128H0z" class="fb2"/>')


def s_iss(p):
    panel = lambda x, y: (f'<rect x="{x}" y="{y}" width="22" height="9" fill="url(#{p}b)"/><path d="M{x + 7} {y}v9M{x + 14} {y}v9" class="k ks" opacity=".5"/><rect x="{x}" y="{y}" width="22" height="9" class="k kc" opacity=".6"/>')
    return (planet(p, 120, 168, 100) + '<path d="M20 128C60 100 180 100 220 128" class="k ky" opacity="0"/>'
            '<path d="M44 66H196" class="k ks" opacity=".8"/>' + panel(26, 40) + panel(26, 70) + panel(50, 40) + panel(50, 70) + panel(168, 40) + panel(168, 70) + panel(192, 40) + panel(192, 70)
            + '<rect x="98" y="58" width="44" height="16" rx="5" fill="url(#' + p + 'b)"/><rect x="108" y="50" width="22" height="8" rx="3" class="fc"/><rect x="108" y="74" width="22" height="8" rx="3" class="fc" opacity=".8"/>'
            '<rect x="84" y="61" width="14" height="10" rx="3" class="fs" opacity=".9"/><rect x="142" y="61" width="14" height="10" rx="3" class="fs" opacity=".9"/><circle cx="120" cy="66" r="3" class="fa"/><path d="M110 50V82" class="k ka" opacity=".0"/>')


def s_sats(p):
    sat = ('<g transform="translate(120 52) rotate(-12)"><rect x="-6" y="-6" width="12" height="12" rx="2" fill="url(#' + p + 'b)"/><rect x="-30" y="-4" width="22" height="8" fill="url(#' + p + 'b)"/>'
           '<rect x="8" y="-4" width="22" height="8" fill="url(#' + p + 'b)"/><path d="M-19 -4v8M-14 -4v8M16 -4v8M22 -4v8" class="k ks" opacity=".5"/><path d="M0 -6V-13" class="k ks"/><circle cx="0" cy="-14" r="1.8" class="fa"/></g>')
    arcs = '<path d="M134 38A24 24 0 0 1 146 50M139 32A32 32 0 0 1 154 50" class="k ky" opacity=".75"/>'
    return (planet(p, 120, 168, 100) + '<path d="M60 92L96 62M180 92L146 62" class="k ka" opacity=".5" stroke-dasharray="3 3"/>'
            '<circle cx="60" cy="92" r="2.8" class="fa"/><circle cx="180" cy="92" r="2.8" class="fa"/><circle cx="26" cy="36" r="2" class="fy"/><circle cx="210" cy="30" r="2" class="fy"/>'
            + sat + arcs)


def s_watch(p):
    fig = lambda x, s: (f'<g transform="translate({x} 108) scale({s})"><circle cx="0" cy="-26" r="5" class="fb"/><path d="M-7 0C-7 -14 -5 -19 0 -19S7 -14 7 0z" class="fb"/>'
                        '<path d="M-5 -28C-3 -33 3 -33 5 -28" class="k ka" opacity=".6"/></g>')
    return (f'<ellipse cx="150" cy="82" rx="70" ry="34" fill="url(#{p}g)"/><path d="M0 92C50 84 110 92 170 88S220 90 240 86V128H0z" class="f2"/>'
            + rocket(p, 152, 90, .62) + '<path d="M0 104C60 96 130 104 240 98V128H0z" class="fb2"/>' + fig(48, 1.2) + fig(66, 1.0) + '<path d="M40 110H78" class="k kc" opacity=".3"/>'
            + '<circle cx="204" cy="22" r="2.4" class="fa"/><path d="M96 66L106 74" class="k ka" opacity="0"/>')


def s_sites(p):
    lat = ('<path d="M42 64H198" class="k ky" opacity=".75"/><path d="M52 40C100 32 140 32 188 40M52 88C100 96 140 96 188 88" class="k ks" opacity=".28"/>'
           '<ellipse cx="120" cy="64" rx="34" ry="52" class="k ks" opacity=".28"/><ellipse cx="120" cy="64" rx="12" ry="52" class="k ks" opacity=".22"/>')
    pins = "".join(f'<circle cx="{x}" cy="{y}" r="6" class="fa" opacity=".22"/><circle cx="{x}" cy="{y}" r="2.8" class="fa"/><circle cx="{x}" cy="{y}" r="1" class="fs"/>'
                   for x, y in ((92, 52), (150, 60), (108, 70), (174, 46), (140, 80)))
    return (f'<circle cx="120" cy="64" r="60" fill="url(#{p}g)" opacity=".5"/>' + planet(p, 120, 64, 52) + lat + pins
            + '<path d="M92 52C104 26 142 26 150 60" class="k ka" stroke-dasharray="3 3" opacity=".9"/>' + rocket(p, 196, 40, .3, False, 24))


def s_countdown(p):
    ticks = "".join(f'<path d="M{120 + 46 * __import__("math").cos(a):.1f} {64 + 46 * __import__("math").sin(a):.1f}L{120 + 52 * __import__("math").cos(a):.1f} {64 + 52 * __import__("math").sin(a):.1f}" class="k kc" opacity="{.8 if i % 5 == 0 else .35}"/>'
                    for i, a in enumerate(__import__("math").radians(i * 12 - 90) for i in range(30)))
    leds = "".join(f'<circle cx="{x}" cy="{y}" r="3.4" class="{c}"/><rect x="{x + 8}" y="{y - 1.6}" width="{w}" height="3.2" rx="1.6" class="fs" opacity=".35"/>'
                   for x, y, c, w in ((26, 38, "fg", 26), (26, 56, "fg", 20), (26, 74, "fa", 24), (26, 92, "fg", 16)))
    return (f'<circle cx="120" cy="64" r="58" fill="url(#{p}c)"/><circle cx="120" cy="64" r="46" class="fb" opacity=".6"/>' + ticks
            + '<path d="M120 18A46 46 0 1 1 74 64" class="k ka" stroke-width="3" opacity=".95"/><path d="M120 64L148 40" class="k ks" stroke-width="2"/><circle cx="120" cy="64" r="4" class="fa"/><circle cx="120" cy="64" r="1.6" class="fb"/>'
            + leds + rocket(p, 206, 100, .5, True) + '<path d="M198 104H214" class="k ka" opacity=".5"/>')


def s_moon(p):
    orion = ('<g transform="translate(150 50) rotate(-24)"><path d="M-9 8L-6 -8H6L9 8z" fill="url(#' + p + 'b)"/><path d="M-6 -8L0 -18L6 -8z" class="fs"/>'
             '<path d="M-9 8H9V12H-9z" class="fa" opacity=".9"/><path d="M-9 12H9L12 22H-12z" class="f2"/><rect x="-24" y="14" width="12" height="4" class="fc"/><rect x="12" y="14" width="12" height="4" class="fc"/>'
             '<path d="M6 -8L9 8H3z" class="fv" opacity=".4"/><path d="M0 22V30" class="k ka" opacity=".8"/></g>')
    return (planet(p, 52, 40, 22) + '<path d="M52 40C80 6 130 4 150 50" class="k ka" stroke-dasharray="3 3" opacity=".75"/>'
            '<circle cx="196" cy="102" r="52" fill="url(#' + p + 'h)"/><path d="M150 84A52 52 0 0 1 226 56" class="k ks" opacity=".55"/><ellipse cx="178" cy="84" rx="7" ry="3" class="fb" opacity=".5"/>'
            '<ellipse cx="208" cy="96" rx="10" ry="4" class="fb" opacity=".5"/><ellipse cx="190" cy="108" rx="5" ry="2" class="fb" opacity=".5"/>' + orion)


def s_stations(p):
    mod = lambda x, y, w, h: f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="url(#{p}b)"/><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" class="k kc" opacity=".6"/>'
    panel = lambda x, y: f'<rect x="{x}" y="{y}" width="14" height="30" fill="url(#{p}b)"/><path d="M{x} {y + 10}h14M{x} {y + 20}h14" class="k ks" opacity=".45"/>'
    return (planet(p, 120, 190, 110) + '<path d="M120 20V92" class="k ks" opacity=".5"/>' + mod(78, 54, 84, 14) + mod(108, 30, 24, 62) + mod(114, 18, 12, 14)
            + panel(60, 32) + panel(60, 66) + panel(166, 32) + panel(166, 66) + '<circle cx="120" cy="61" r="3" class="fa"/><rect x="84" y="57" width="10" height="8" class="fa" opacity=".8"/>')


def s_astronaut(p):
    return (planet(p, 130, 176, 100) + '<path d="M62 60C84 74 96 70 104 62" class="k ks" opacity=".6"/><circle cx="62" cy="60" r="2.4" class="fa"/>'
            '<g transform="translate(118 56)"><path d="M-14 8C-14 -4 -6 -6 0 -6S14 -4 14 8V26H-14z" class="fs" opacity=".95"/><path d="M0 -6C8 -6 14 -2 14 8V26H6C10 14 8 0 0 -6z" class="fv" opacity=".35"/>'
            '<rect x="-9" y="10" width="18" height="6" class="fa" opacity=".9"/><circle cx="0" cy="-18" r="14" fill="url(#' + p + 'b)"/><path d="M-10 -22C-10 -30 -4 -32 0 -32S10 -30 10 -22V-16C10 -10 4 -8 0 -8S-10 -10 -10 -16z" class="fb"/>'
            '<path d="M-10 -22C-10 -30 -4 -32 0 -32S10 -30 10 -22V-16C10 -10 4 -8 0 -8S-10 -10 -10 -16z" fill="url(#' + p + 'm)" opacity=".85"/><path d="M-20 4L-12 14M20 4L30 -4M-8 26L-12 40M8 26L14 38" class="k ks" stroke-width="3.2" opacity=".95"/></g>')


def s_comets(p):
    tail = ('<path d="M168 40C120 50 70 70 14 100C70 86 120 76 168 52z" fill="url(#' + p + 'f)" opacity=".65" transform="rotate(-6 168 40)"/>'
            '<path d="M170 42C130 40 90 36 30 22" class="k ky" opacity=".5"/><path d="M168 46C130 56 86 70 40 96" class="k kc" opacity=".45"/>')
    rock = ('<path d="M20 108L34 98L52 102L60 114L46 124L26 122z" fill="url(#' + p + 'h)"/><path d="M34 98L52 102L48 108z" class="fs" opacity=".5"/><circle cx="40" cy="112" r="3" class="fb" opacity=".6"/>')
    return (tail + '<circle cx="176" cy="38" r="14" class="fy" opacity=".14"/><circle cx="176" cy="38" r="8.5" fill="url(#' + p + 'm)"/><circle cx="173" cy="35" r="2.6" class="fs" opacity=".8"/>'
            + rock + '<ellipse cx="214" cy="94" rx="5" ry="3.6" class="f2"/><ellipse cx="200" cy="112" rx="3.4" ry="2.6" class="f2"/>')


def s_exoworlds(p):
    return (f'<circle cx="120" cy="62" r="52" class="fa" opacity=".08"/><circle cx="120" cy="62" r="40" fill="url(#{p}r)"/><circle cx="120" cy="62" r="46" fill="url(#{p}g)"/>'
            '<circle cx="132" cy="68" r="9" class="fb"/><path d="M123 68A9 9 0 0 1 141 68" class="k ks" opacity=".5"/>'
            '<path d="M22 112H218" class="k kc" opacity=".35"/><path d="M22 112C60 112 80 112 96 112L108 100H138L150 112C170 112 190 112 218 112" class="k ka" stroke-width="1.6"/>'
            '<circle cx="36" cy="30" r="5" fill="url(#' + p + 'm)"/><circle cx="214" cy="26" r="3" class="fy" opacity=".7"/>')


def s_eyes(p):
    return (planet(p, 120, 176, 100) + '<circle cx="120" cy="40" r="3" class="fy" opacity=".7"/><rect x="104" y="24" width="32" height="14" rx="3" fill="url(#' + p + 'b)"/><path d="M104 31H92M136 31H148" class="k ks" stroke-width="3"/>'
            '<rect x="104" y="24" width="32" height="14" rx="3" class="k kc" opacity=".6"/><path d="M114 38L72 96M126 38L168 96" class="k ka" stroke-dasharray="3 3" opacity=".8"/>'
            '<ellipse cx="206" cy="86" rx="9" ry="34" class="k kc" opacity=".45"/><circle cx="206" cy="52" r="3.4" class="fa"/><circle cx="30" cy="30" r="2" class="fy" opacity=".6"/>')


def s_agencies(p):
    nodes = ((30, 56), (66, 34), (120, 24), (174, 34), (210, 56))
    arcs = "".join(f'<path d="M{a[0]} {a[1]}Q{(a[0] + b[0]) / 2:.0f} {min(a[1], b[1]) - 14} {b[0]} {b[1]}" class="k kc" opacity=".5" stroke-dasharray="2 3"/>' for a, b in zip(nodes, nodes[1:]))
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="4.5" class="fy" opacity=".2"/><circle cx="{x}" cy="{y}" r="2.4" class="fa"/>' for x, y in nodes)
    return (planet(p, 120, 168, 100) + arcs + dots + rocket(p, 62, 90, .42, True, -37) + rocket(p, 120, 70, .5, True, 0) + rocket(p, 178, 90, .42, True, 37))


def s_skywatch(p):
    return ('<path d="M18 74C70 22 160 14 222 40" class="k ks" opacity=".55" stroke-dasharray="3 4"/><circle cx="150" cy="22" r="9" class="fa" opacity=".16"/><circle cx="150" cy="22" r="4.5" class="fs"/>'
            '<path d="M150 12V32M140 22H160" class="k ks" opacity=".7"/><path d="M196 24A14 14 0 1 0 208 46A11 11 0 0 1 196 24z" class="fs" opacity=".9"/>'
            + hills(p, 104) + '<g transform="translate(70 96)"><circle cx="0" cy="-12" r="3.6" class="fb"/><path d="M-5 4C-5 -4 -3 -8 0 -8S5 -4 5 4z" class="fb"/><path d="M0 -9L12 -26" class="k ks" opacity=".7"/></g>')


def s_eclipses(p):
    return ('<circle cx="120" cy="62" r="52" class="fa" opacity=".08"/><circle cx="120" cy="62" r="42" class="fa" opacity=".16"/><circle cx="120" cy="62" r="34" class="fs"/>'
            '<circle cx="120" cy="62" r="34" class="k ka" opacity=".6"/><circle cx="128" cy="62" r="33" fill="url(#' + p + 'h)"/><path d="M96 46A33 33 0 0 1 150 38" class="k kc" opacity=".6"/>'
            '<ellipse cx="116" cy="54" rx="6" ry="3" class="fb" opacity=".4"/><ellipse cx="134" cy="72" rx="8" ry="3.5" class="fb" opacity=".4"/>'
            '<path d="M24 112C70 100 170 100 216 112" class="k kc" opacity=".35"/><circle cx="36" cy="108" r="6" fill="url(#' + p + 'm)"/><circle cx="204" cy="108" r="6" class="fa" opacity=".9"/>')


def s_spacewalks(p):
    return (planet(p, 150, 190, 110) + '<rect x="150" y="34" width="70" height="20" rx="4" fill="url(#' + p + 'b)"/><path d="M158 34V54M174 34V54M190 34V54M206 34V54" class="k ks" opacity=".35"/>'
            '<rect x="150" y="34" width="70" height="20" rx="4" class="k kc" opacity=".6"/><path d="M144 44H150" class="k ks" stroke-width="3"/><rect x="164" y="20" width="14" height="14" class="fc" opacity=".8"/>'
            '<path d="M104 64C130 78 140 66 158 54" class="k ka" stroke-dasharray="3 3" opacity=".85"/><circle cx="158" cy="54" r="2.4" class="fa"/>'
            '<g transform="translate(92 70)"><path d="M-14 8C-14 -4 -6 -6 0 -6S14 -4 14 8V26H-14z" class="fs" opacity=".95"/><path d="M0 -6C8 -6 14 -2 14 8V26H6C10 14 8 0 0 -6z" class="fv" opacity=".35"/>'
            '<rect x="-9" y="10" width="18" height="6" class="fa" opacity=".9"/><circle cx="0" cy="-18" r="14" fill="url(#' + p + 'b)"/><path d="M-10 -22C-10 -30 -4 -32 0 -32S10 -30 10 -22V-16C10 -10 4 -8 0 -8S-10 -10 -10 -16z" class="fb"/>'
            '<path d="M-10 -22C-10 -30 -4 -32 0 -32S10 -30 10 -22V-16C10 -10 4 -8 0 -8S-10 -10 -10 -16z" fill="url(#' + p + 'm)" opacity=".85"/><path d="M-20 6L-12 14M14 8L12 -6M-8 26L-12 40M8 26L14 38" class="k ks" stroke-width="3.2" opacity=".95"/></g>')


def s_engines(p):
    return ('<path d="M120 20V50" class="k ks" opacity=".7"/><path d="M96 50H144L136 84H104z" fill="url(#' + p + 'b)"/><path d="M96 50H144L136 84H104z" class="k kc" opacity=".6"/>'
            '<path d="M104 84L96 112H144L136 84" class="k ka" opacity=".9"/><path d="M110 92L120 138L130 92z" class="fa" opacity=".85"/><path d="M114 92L120 120L126 92z" class="fs"/>'
            '<circle cx="48" cy="70" r="3" class="fc" opacity=".8"/><circle cx="34" cy="70" r="2.4" class="fc" opacity=".6"/><circle cx="62" cy="70" r="3" class="fc" opacity=".8"/><circle cx="184" cy="70" r="3" class="fc" opacity=".8"/><circle cx="198" cy="70" r="2.4" class="fc" opacity=".6"/><circle cx="170" cy="70" r="3" class="fc" opacity=".8"/>')
def s_debris(p):
    return (planet(p, 120, 200, 96) + '<ellipse cx="120" cy="112" rx="104" ry="18" class="k kc" stroke-dasharray="3 4" opacity=".4"/>'
            '<rect x="170" y="30" width="16" height="9" rx="1.5" class="fb" opacity=".9" transform="rotate(24 178 34)"/><rect x="62" y="36" width="12" height="7" rx="1.5" class="fc" opacity=".85" transform="rotate(-30 68 40)"/>'
            '<path d="M194 66l7 3-4 6-6-2z" class="fa" opacity=".9"/><circle cx="98" cy="22" r="2.6" class="fa"/><circle cx="212" cy="50" r="2" class="fa"/><circle cx="40" cy="64" r="2.2" class="fa"/><circle cx="150" cy="16" r="1.8" class="fa"/>'
            '<g transform="translate(120 100)"><rect x="-9" y="-5" width="18" height="10" rx="2" class="fs"/><path d="M-26 -3H-12M12 -3H26" class="k ks" stroke-width="3"/><rect x="-26" y="-7" width="12" height="8" class="fv" opacity=".5"/></g>'
            '<path d="M150 74L170 56" class="k ka" stroke-dasharray="2 3" opacity=".8"/>')
def s_marsmissions(p):
    return (planet(p, 120, 176, 100) + '<path d="M40 70C80 30 170 24 214 56" class="k kc" opacity=".6" stroke-dasharray="3 4"/><rect x="146" y="30" width="30" height="12" rx="3" class="fb"/><path d="M146 36H134M176 36H188" class="k ks" opacity=".8"/>'
            '<path d="M96 78L104 70M92 84L98 74" class="k ka" opacity=".5"/><g transform="translate(80 80)"><rect x="-10" y="-6" width="20" height="9" rx="2" class="fs"/><circle cx="-6" cy="6" r="3" class="fb"/><circle cx="6" cy="6" r="3" class="fb"/><path d="M0 -6V-16" class="k ks" opacity=".8"/></g>')
def s_issparts(p):
    panel = lambda x, y: f'<rect x="{x}" y="{y}" width="16" height="34" fill="url(#{p}b)"/><rect x="{x}" y="{y}" width="16" height="34" class="k kc" opacity=".5"/><path d="M{x} {y + 11}h16M{x} {y + 22}h16" class="k ks" opacity=".4"/>'
    return (planet(p, 120, 190, 110) + '<path d="M34 62H206" class="k ks" stroke-width="3" opacity=".8"/>' + panel(40, 28) + panel(40, 66) + panel(184, 28) + panel(184, 66)
            + '<rect x="92" y="52" width="56" height="20" rx="4" fill="url(#' + p + 'b)"/><rect x="92" y="52" width="56" height="20" rx="4" class="k kc" opacity=".6"/><rect x="114" y="36" width="12" height="16" rx="3" class="fc" opacity=".8"/>'
            + '<path d="M146 62L168 46L180 52" class="k ka" stroke-dasharray="3 3" opacity=".85"/><circle cx="168" cy="46" r="2.4" class="fa"/>')
def s_landings(p):
    return (planet(p, 120, 200, 120) + hills(p, 100) + '<path d="M70 20C80 40 90 60 96 80" class="k kc" opacity=".5" stroke-dasharray="3 4"/>'
            '<path d="M150 10A20 20 0 0 1 190 10" class="k ka" opacity=".8"/><path d="M152 12L170 40M188 12L170 40" class="k ka" opacity=".6"/>'
            '<rect x="150" y="68" width="40" height="5" rx="1.5" class="fb2"/><path d="M130 80H210" class="k kc" opacity=".5"/>'
            '<g transform="translate(102 96)"><path d="M-6 0C-6 -26 -2 -40 0 -50C2 -40 6 -26 6 0z" fill="url(#' + p + 'b)"/><path d="M-6 -2L-14 8M6 -2L14 8" class="k ks" stroke-width="2.4"/><path d="M-4 0L0 10L4 0z" fill="url(#' + p + 'f)"/></g>')


def s_jwst(p):
    hexs = []
    for cx, cy in ((120, 46), (108, 53), (132, 53), (108, 39), (132, 39), (120, 32), (120, 60), (96, 46), (144, 46), (96, 32), (144, 32), (96, 60), (144, 60)):
        hexs.append(f'<path d="M{cx - 6} {cy}l3 -5.2h6l3 5.2l-3 5.2h-6z" class="fa" opacity=".9"/><path d="M{cx - 6} {cy}l3 -5.2h6l3 5.2" class="k ks" opacity=".45"/>')
    return (planet(p, 214, 112, 30) + '<path d="M40 100L120 84L200 100L120 116z" class="fv" opacity=".5"/><path d="M46 96L120 81L194 96L120 111z" class="fc" opacity=".35"/>'
            '<path d="M52 92L120 78L188 92L120 106z" fill="url(#' + p + 'b)" opacity=".75"/><path d="M52 92L120 78L188 92" class="k ks" opacity=".5"/>'
            '<path d="M120 78V68" class="k ks" stroke-width="2"/>' + "".join(hexs) + '<path d="M120 46V14M120 14l-14 30M120 14l14 30" class="k ks" opacity=".55"/><circle cx="120" cy="14" r="2.6" class="fs"/>')


def s_sun(p):
    return ('<circle cx="64" cy="70" r="56" fill="url(#' + p + 'g)"/><circle cx="64" cy="70" r="40" fill="url(#' + p + 'r)"/>'
            '<circle cx="52" cy="58" r="4" class="fb2" opacity=".55"/><circle cx="74" cy="80" r="3" class="fb2" opacity=".5"/><circle cx="60" cy="86" r="2" class="fb2" opacity=".45"/>'
            '<path d="M96 46C116 26 130 40 112 54" class="k ka" stroke-width="2.2" opacity=".9"/><path d="M100 50C114 38 122 46 110 54" class="k ks" opacity=".6"/>'
            '<path d="M104 72C130 64 160 66 186 74" class="k ka" stroke-dasharray="4 4" opacity=".7"/><path d="M104 80C134 80 162 84 186 88" class="k ka" stroke-dasharray="4 4" opacity=".5"/>'
            '<ellipse cx="150" cy="76" rx="16" ry="11" class="fa" opacity=".22"/>' + planet(p, 202, 80, 10, rim="kc"))


def s_blackholes(p):
    return ('<ellipse cx="120" cy="68" rx="86" ry="20" fill="url(#' + p + 'g)" opacity=".9"/><ellipse cx="120" cy="68" rx="74" ry="14" class="k ka" stroke-width="3" opacity=".85"/>'
            '<circle cx="120" cy="64" r="27" class="k ka" stroke-width="2" opacity=".6"/><circle cx="120" cy="64" r="22" class="fb"/>'
            '<path d="M46 68A74 14 0 0 0 194 68" class="k ks" stroke-width="2.6" opacity=".75"/>'
            '<circle cx="206" cy="24" r="3.4" class="fy"/><path d="M206 24L232 6M206 24L180 42" class="k ky" stroke-width="1.6" opacity=".7"/>'
            '<path d="M30 104C60 96 90 112 120 104" class="k kc" stroke-dasharray="2 4" opacity=".5"/>')


def s_rovers(p):
    lander = ('<g transform="translate(86 92)"><rect x="-14" y="-22" width="28" height="14" rx="3" fill="url(#' + p + 'b)"/><path d="M-14 -8L-22 6M14 -8L22 6M-4 -8L-6 6M4 -8L6 6" class="k ks" stroke-width="2"/>'
              '<path d="M-26 6H-18M18 6H26" class="k ks" stroke-width="2"/><path d="M0 -22V-34" class="k ks"/><circle cx="0" cy="-36" r="3" class="fa"/><rect x="16" y="-22" width="14" height="8" class="fv" opacity=".6"/></g>')
    rover = ('<g transform="translate(160 98)"><rect x="-12" y="-10" width="24" height="9" rx="2" class="fs"/><rect x="-10" y="-18" width="20" height="6" class="fc" opacity=".7"/>'
             '<circle cx="-8" cy="1" r="3.2" class="fb2"/><circle cx="0" cy="1" r="3.2" class="fb2"/><circle cx="8" cy="1" r="3.2" class="fb2"/><path d="M6 -18V-26" class="k ks"/></g>')
    return (planet(p, 196, 30, 16, ring=True) + hills(p, 98) + '<path d="M180 102C200 100 214 104 232 100" class="k kc" stroke-dasharray="2 3" opacity=".5"/>' + lander + rover)


def s_pioneers(p):
    return (planet(p, 120, 196, 116) + '<ellipse cx="120" cy="84" rx="104" ry="26" class="k kc" stroke-dasharray="3 4" opacity=".5"/>'
            '<g transform="translate(176 62) rotate(18)"><path d="M-10 6L-6 -10H6L10 6z" fill="url(#' + p + 'b)"/><path d="M-6 -10H6L4 -16H-4z" class="fc" opacity=".8"/><path d="M-10 6H10" class="k ka" stroke-width="2"/></g>'
            '<g transform="translate(70 58)"><circle cx="0" cy="0" r="16" fill="url(#' + p + 'b)"/><path d="M-11 -4C-11 -12 -5 -14 0 -14S11 -12 11 -4V2C11 8 5 10 0 10S-11 8 -11 2z" class="fb"/>'
            '<path d="M-11 -4C-11 -12 -5 -14 0 -14S11 -12 11 -4V2C11 8 5 10 0 10S-11 8 -11 2z" fill="url(#' + p + 'm)" opacity=".8"/><path d="M-16 14H16" class="k ka" stroke-width="2.4"/></g>'
            '<circle cx="104" cy="40" r="1.8" class="fa"/><circle cx="124" cy="30" r="1.4" class="fa"/><circle cx="146" cy="44" r="1.8" class="fa"/>')


def s_fuels(p):
    tank = lambda x, w, h, c: (f'<rect x="{x}" y="{96 - h}" width="{w}" height="{h}" rx="{w / 2:.0f}" fill="url(#{p}b)"/><rect x="{x}" y="{96 - h}" width="{w}" height="{h}" rx="{w / 2:.0f}" class="k {c}" opacity=".7"/>'
                               f'<path d="M{x + w / 2:.0f} 96V104H120" class="k {c}" stroke-width="1.6" opacity=".8"/>')
    return (tank(30, 22, 70, "kc") + tank(64, 18, 50, "ka") + tank(176, 22, 64, "ky") + '<path d="M187 96V104H120" class="k ky" stroke-width="1.6" opacity=".8"/>'
            '<path d="M106 96H134L130 106H110z" class="f2"/><path d="M110 106L104 118H136L130 106" class="k ks" opacity=".9"/>'
            '<path d="M108 118C108 124 116 128 120 128C124 128 132 124 132 118z" fill="url(#' + p + 'f)"/>'
            '<circle cx="128" cy="40" r="10" fill="url(#' + p + 'g)"/><path d="M118 40H138M128 30V50" class="k ka" opacity=".5"/>')


def s_transfer(p):
    return (planet(p, 92, 70, 20) + '<circle cx="92" cy="70" r="32" class="k kc" opacity=".6"/><circle cx="92" cy="70" r="88" class="k ky" opacity=".4"/>'
            '<ellipse cx="120" cy="70" rx="60" ry="46" class="k ka" stroke-dasharray="4 4" opacity=".85"/>'
            '<circle cx="60" cy="70" r="3" class="fs"/><path d="M60 62V52" class="k ka" stroke-width="2"/><path d="M56 56L60 50L64 56" class="k ka" stroke-width="2"/>'
            '<g transform="translate(180 70)"><rect x="-5" y="-4" width="10" height="8" rx="1.5" class="fs"/><path d="M-13 -2H-5M5 -2H13" class="k kc" stroke-width="2.6"/></g>'
            '<path d="M180 82V92M176 88L180 94L184 88" class="k ka" stroke-width="1.8"/>')


def s_lifesupport(p):
    return (planet(p, 210, 120, 50) + '<path d="M50 104L64 30H136L150 104z" fill="url(#' + p + 'b)" opacity=".9"/><path d="M50 104L64 30H136L150 104" class="k kc" opacity=".6"/>'
            '<rect x="74" y="44" width="52" height="40" rx="8" class="fb"/><rect x="74" y="44" width="52" height="40" rx="8" class="k ky" opacity=".6"/>'
            '<path d="M100 80V64" class="k kg" stroke-width="2"/><path d="M100 68C92 66 88 60 90 54C96 56 100 60 100 66" class="fg" opacity=".85"/><path d="M100 64C108 60 112 54 110 48C104 50 100 54 100 62" class="fg" opacity=".7"/>'
            '<circle cx="84" cy="56" r="2.4" class="k kc" opacity=".8"/><circle cx="114" cy="72" r="2" class="k kc" opacity=".7"/><circle cx="118" cy="56" r="1.6" class="k kc" opacity=".6"/>'
            '<path d="M64 30C70 20 84 14 100 14S130 20 136 30" class="k ks" opacity=".5"/><path d="M50 104H150" class="k ka" stroke-width="2.4"/>')


SCENES = {
    "launch": (s_launch, "A rocket lifting off its pad, with the launch tower beside it and a glowing plume"),
    "apollo": (s_apollo, "A lunar lander standing on the Moon with Earth rising in the dark sky"),
    "today": (s_today, "Two rockets of different sizes standing side by side"),
    "basics": (s_basics, "A planet with a satellite travelling along its orbit"),
    "stars": (s_stars, "A bright star with glowing clouds of gas and a field of stars"),
    "howrockets": (s_howrockets, "A cutaway of a rocket engine with fire leaving its nozzle"),
    "history": (s_history, "Three rockets growing taller along a timeline"),
    "spacex": (s_spacex, "A booster stage held between the arms of a tall catch tower"),
    "mars": (s_mars, "A rover on red Martian ground under a small distant sun"),
    "scopes": (s_scopes, "A space telescope with a mirror made of hexagon segments"),
    "careers": (s_careers, "An astronaut helmet in front of a planet"),
    "orbits": (s_orbits, "A bright sun with two planets on elliptical orbits"),
    "weather": (s_weather, "Glowing solar wind reaching Earth and lighting green auroras"),
    "iss": (s_iss, "A space station with long solar panels above Earth"),
    "sats": (s_sats, "A satellite above Earth sending signals to the ground"),
    "watch": (s_watch, "Two people on a hill watching a distant rocket launch"),
    "sites": (s_sites, "A globe with launch sites marked along the equator and a rocket path"),
    "countdown": (s_countdown, "A countdown dial beside go and hold lights and a rocket"),
    "moon": (s_moon, "A crew capsule flying out from Earth toward a cratered Moon"),
    "stations": (s_stations, "A modular space station with four solar panels above Earth"),
    "astronaut": (s_astronaut, "An astronaut on a tether floating above Earth"),
    "comets": (s_comets, "A comet with a long glowing tail and a small rocky asteroid"),
    "agencies": (s_agencies, "Three rockets standing on a planet, joined by a dotted line of connections"),
    "skywatch": (s_skywatch, "A person on a hill watching a bright satellite cross the night sky beside a crescent Moon"),
    "eclipses": (s_eclipses, "The Moon passing in front of the Sun, with a glowing ring of light around it"),
    "spacewalks": (s_spacewalks, "An astronaut outside a space station, tied to it by a tether, above Earth"),
    "engines": (s_engines, "A rocket engine with a bright flame beneath it and rows of small glowing dots on both sides"),
    "debris": (s_debris, "A satellite in orbit with scattered pieces of debris drifting around it above Earth"),
    "marsmissions": (s_marsmissions, "A small rover on the surface of Mars with an orbiter passing high above it"),
    "issparts": (s_issparts, "A space station seen from the side: a long truss with solar panels on each end, modules in the middle and a robot arm, above Earth"),
    "eyes": (s_eyes, "A satellite above Earth looking down with a cone of view, and a second satellite circling over the poles"),
    "landings": (s_landings, "A rocket stage coming down on legs to a landing pad, with a parachute drifting above"),
    "exoworlds": (s_exoworlds, "A planet crossing the face of a distant star, with a dip in its brightness below"),
    "jwst": (s_jwst, "A space telescope with a gold mirror of hexagon segments standing on a wide layered sunshield"),
    "sun": (s_sun, "The Sun with dark spots and a loop of flame, sending a cloud of gas toward a small Earth"),
    "blackholes": (s_blackholes, "A black hole wrapped in a bright glowing disk, with a spinning star sending out two beams"),
    "rovers": (s_rovers, "A lander on legs and a small rover on rocky ground, with a ringed planet in the sky"),
    "pioneers": (s_pioneers, "An astronaut helmet and a small capsule circling above a planet"),
    "fuels": (s_fuels, "Three rocket tanks of different sizes feeding one engine with a bright flame"),
    "transfer": (s_transfer, "A planet with a small orbit and a large one, joined by an oval transfer path and a satellite firing its engine"),
    "lifesupport": (s_lifesupport, "A capsule with a small window and a green plant growing inside, with bubbles of air"),
}
ALT = {k: v[1] for k, v in SCENES.items()}
ES = {'launch': 'Un cohete despegando de su plataforma, con la torre de lanzamiento al lado y una estela brillante',
      'apollo': 'Un módulo lunar sobre la Luna con la Tierra saliendo en el cielo oscuro',
      'today': 'Dos cohetes de distinto tamaño, uno junto al otro',
      'basics': 'Un planeta con un satélite que recorre su órbita',
      'stars': 'Una estrella brillante con nubes de gas luminosas y un campo de estrellas',
      'howrockets': 'El corte de un motor de cohete con fuego saliendo de su tobera',
      'history': 'Tres cohetes cada vez más altos a lo largo de una línea de tiempo',
      'spacex': 'Una etapa propulsora sujeta entre los brazos de una torre de captura alta',
      'mars': 'Un rover sobre el suelo rojo de Marte bajo un pequeño sol lejano',
      'scopes': 'Un telescopio espacial con un espejo hecho de segmentos hexagonales',
      'careers': 'Un casco de astronauta frente a un planeta',
      'orbits': 'Un sol brillante con dos planetas en órbitas elípticas',
      'weather': 'Viento solar brillante que llega a la Tierra y enciende auroras verdes',
      'iss': 'Una estación espacial con largos paneles solares sobre la Tierra',
      'sats': 'Un satélite sobre la Tierra que envía señales al suelo',
      'watch': 'Dos personas en una colina viendo despegar un cohete a lo lejos',
      'sites': 'Un globo terráqueo con sitios de lanzamiento a lo largo del ecuador y la trayectoria de un cohete',
      'countdown': 'Un reloj de cuenta regresiva junto a luces de adelante y de espera y un cohete',
      'moon': 'Una cápsula con tripulación que vuela desde la Tierra hacia una Luna con cráteres',
      'stations': 'Una estación espacial modular con cuatro paneles solares sobre la Tierra',
      'astronaut': 'Un astronauta sujeto a una cuerda flotando sobre la Tierra',
      'comets': 'Un cometa con una larga cola brillante y un pequeño asteroide rocoso',
      'agencies': 'Tres cohetes sobre un planeta, unidos por una línea de puntos de conexiones',
      'skywatch': 'Una persona en una colina mirando un satélite brillante que cruza el cielo nocturno junto a una luna creciente',
      'eclipses': 'La Luna pasando frente al Sol, con un anillo de luz brillante alrededor',
      'eyes': 'Un satélite sobre la Tierra mirando hacia abajo con un cono de visión, y un segundo satélite que gira sobre los polos',
      'spacewalks': 'Un astronauta fuera de una estación espacial, sujeto a ella por una cuerda, sobre la Tierra',
      'engines': 'Un motor de cohete con una llama brillante debajo y filas de pequeños puntos luminosos a los lados',
      'debris': 'Un satélite en órbita con pedazos de desechos dispersos a su alrededor sobre la Tierra',
      'marsmissions': 'Un pequeño rover sobre la superficie de Marte con un orbitador que pasa muy arriba',
      'issparts': 'Una estación espacial vista de lado: una armadura larga con paneles solares en cada extremo, módulos en el centro y un brazo robótico, sobre la Tierra',
      'landings': 'Una etapa de cohete bajando sobre patas hacia una plataforma de aterrizaje, con un paracaídas flotando arriba',
      'exoworlds': 'Un planeta que cruza el disco de una estrella lejana, con una caída de su brillo abajo',
      'jwst': 'Un telescopio espacial con un espejo dorado de segmentos hexagonales sobre un amplio parasol de capas',
      'sun': 'El Sol con manchas oscuras y un arco de fuego, enviando una nube de gas hacia una pequeña Tierra',
      'blackholes': 'Un agujero negro rodeado por un disco brillante, con una estrella que gira y lanza dos haces',
      'rovers': 'Un módulo de aterrizaje sobre patas y un pequeño rover en un suelo rocoso, con un planeta con anillos en el cielo',
      'pioneers': 'Un casco de astronauta y una pequeña cápsula dando vueltas sobre un planeta',
      'fuels': 'Tres tanques de cohete de distintos tamaños que alimentan un motor con una llama brillante',
      'transfer': 'Un planeta con una órbita pequeña y una grande, unidas por una trayectoria ovalada de transferencia y un satélite encendiendo su motor',
      'lifesupport': 'Una cápsula con una ventana pequeña y una planta verde creciendo adentro, con burbujas de aire'}


def es_table():
    return {"_note": "Alt texts of the Academy pictures (academy_art.py --es makes this file).", "exact": {}, "static": {ALT[k]: ES[k] for k in ALT}}


def scene(key, rich=False, alt=True):
    """the picture for a course: key is the topic key in academy_pages.COVERS; rich is the larger one for a course page"""
    fn, text = SCENES[key]
    p = ("r" if rich else "c") + key[:6]
    nebula = (f'<ellipse cx="60" cy="40" rx="90" ry="40" fill="url(#{p}c)" opacity=".55"/><ellipse cx="190" cy="100" rx="80" ry="34" fill="url(#{p}g)" opacity=".35"/>') if rich else ""
    body = f'<rect width="240" height="128" fill="url(#{p}k)"/>' + nebula + stars(rich) + fn(p)
    return f'<svg class="ar" viewBox="{VB}" preserveAspectRatio="xMidYMid slice" role="img" aria-label="{html.escape(text)}" focusable="false">' + defs(p, body) + body + "</svg>"


if __name__ == "__main__":
    for k in SCENES:
        print(k, len(scene(k)), len(scene(k, True)))

    import json, pathlib, sys
    if "--es" in sys.argv:
        (pathlib.Path(__file__).resolve().parent / "data/es/66-art.json").write_text(json.dumps(es_table(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
