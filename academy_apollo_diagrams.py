"""Diagrams for the Apollo and the Moon topic: SVG attributes only (the pages allow no inline style); data-from="k" appears from step k on."""
S = 'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'


def timeline(points):
    """a vertical line with one dot per step; each label is a year or a number, so it needs no translation"""
    out = '<path d="M120 30 V330" stroke="currentColor" stroke-width="2" opacity=".35"/>'
    n = len(points)
    for i, t in enumerate(points):
        y = 50 + i * (260 / max(1, n - 1))
        out += f'<g data-from="{i + 1}"><circle cx="120" cy="{y:.0f}" r="7" class="dot"/><text x="140" y="{y + 5:.0f}" class="lbl">{t}</text></g>'
    return out


def trip(stages):
    """Earth on the left, the Moon on the right; the path grows with the steps (stages: how many steps draw each leg)"""
    return ('<circle cx="70" cy="200" r="42" fill="currentColor" opacity=".18"/><circle cx="70" cy="200" r="42" ' + S + '/>'
            '<circle cx="290" cy="200" r="16" fill="currentColor" opacity=".3"/><circle cx="290" cy="200" r="16" ' + S + '/>'
            '<path d="M104 176 C170 90 250 120 276 186" class="arc" data-from="2" ' + S + '/>'
            '<path d="M276 214 C250 280 170 310 104 224" class="arc dash" data-from="4" ' + S + '/>'
            '<circle cx="276" cy="200" r="5" class="dot" data-from="3"/>')
