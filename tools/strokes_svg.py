"""Stroke-order diagrams and glyph images from Hanzi Writer stroke data.

strokes_grid(c, data)  -> SVG: one numbered panel per stroke, wrapped in rows (for character pages / image search)
strokes_row(c, data)   -> SVG: the same panels in a single row (for worksheets)
glyph(data)            -> SVG: the whole character (for worksheet model and trace boxes)
"""
from xml.sax.saxutils import escape

P = 100      # panel size
GAP = 6
G = 0.084    # glyph scale: 1024 units -> ~86 px
OFF = (P - 1024 * G) / 2


def _defs(strokes):
    paths = ''.join(f'<path id="s{i}" d="{d}"/>' for i, d in enumerate(strokes))
    grid = (f'<g id="grid"><rect x="0.5" y="0.5" width="{P-1}" height="{P-1}" fill="#fff" stroke="#c9c9c9"/>'
            f'<path d="M0 {P/2}H{P}M{P/2} 0V{P}M0 0L{P} {P}M{P} 0L0 {P}" stroke="#e3e3e3" stroke-dasharray="3 3"/></g>')
    return f'<defs>{paths}{grid}</defs>'


def _panel(i, n, medians, x, y):
    done = ''.join(f'<use xlink:href="#s{k}"/>' for k in range(i))
    todo = ''.join(f'<use xlink:href="#s{k}"/>' for k in range(i + 1, n))
    mx, my = medians[i][0]
    return (f'<g transform="translate({x},{y})"><use xlink:href="#grid"/>'
            f'<g transform="translate({OFF:.2f},{OFF:.2f}) scale({G}) translate(0,900) scale(1,-1)">'
            f'<g fill="#e6e6e6">{todo}</g><g fill="#2b2b2b">{done}</g>'
            f'<use xlink:href="#s{i}" fill="#d62828"/><circle cx="{mx}" cy="{my}" r="38" fill="#d62828" stroke="#fff" stroke-width="14"/></g>'
            f'<text x="5" y="15" font-family="sans-serif" font-size="12" fill="#999">{i + 1}</text></g>')


def _svg(c, data, cols):
    strokes, medians = data['strokes'], data['medians']
    n = len(strokes)
    cols = max(1, min(cols, n))
    rows = (n + cols - 1) // cols
    W = cols * (P + GAP) + GAP
    H = rows * (P + GAP) + GAP
    panels = ''.join(_panel(i, n, medians, GAP + (i % cols) * (P + GAP), GAP + (i // cols) * (P + GAP)) for i in range(n))
    title = escape(f'{c} stroke order: {n} strokes')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img"><title>{title}</title>'
            f'{_defs(strokes)}<rect width="{W}" height="{H}" fill="#fafafa"/>{panels}</svg>\n'), W, H


def strokes_grid(c, data, cols=8):
    return _svg(c, data, cols)


def strokes_row(c, data):
    return _svg(c, data, len(data['strokes']))


def glyph(data):
    paths = ''.join(f'<path d="{d}"/>' for d in data['strokes'])
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="1024" height="1024">'
            f'<g transform="translate(0,900) scale(1,-1)">{paths}</g></svg>\n')
