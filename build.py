"""Build the original Across Display headline face. Run with Python 3 and
fonttools 4.38.0, skia-pathops 0.7.4 and brotli 1.2.1 in an isolated environment.
The drawings below are the complete source. No other font is used as input.
"""

import math
import string
from io import BytesIO
from pathlib import Path

import pathops
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.ttLib import TTFont
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path

OUTPUT = Path(__file__).resolve().parent / 'fonts'
FAMILY = 'Across Display'
CAP = 740
SCALE = CAP / 100
LEAN = .119


def outline(commands):
    """Absolute paths start at the cap line and descend to 100. Separate counters with |."""
    parts = []
    for part in commands.split('|'):
        path = pathops.Path()
        parse_path(part, path.getPen())
        path.simplify()
        parts.append(path)
    face = parts[0]
    for hole in parts[1:]:
        face = pathops.op(face, hole, pathops.PathOp.DIFFERENCE)
    return face


def polygon(*points, radius=3.0):
    """Round each corner of an angular silhouette, retaining its flat terminals."""
    points = list(zip(points[::2], points[1::2]))
    segments = []
    for index, (x, y) in enumerate(points):
        adjacent = [points[index-1], points[(index+1) % len(points)]]
        ends = []
        for a, b in adjacent:
            t = min(.43, radius / math.hypot(a-x, b-y))
            ends.append((x+(a-x)*t, y+(b-y)*t))
        segments.append('L%g %gQ%g %g %g %g' % (*ends[0], x, y, *ends[1]))
    return 'M' + ''.join(segments)[1:] + 'Z'


def oval(x, y, w, h):
    # Slightly fuller shoulders than the mathematical ellipse.
    return (f'M{x-w} {y} C{x-w} {y-.59*h} {x-.59*w} {y-h} {x} {y-h} '
            f'S{x+w} {y-.59*h} {x+w} {y} S{x+.59*w} {y+h} {x} {y+h} '
            f'S{x-w} {y+.59*h} {x-w} {y}Z')


def bar(x1, y1, x2, y2, r=3):
    return polygon(x1, y1, x2, y1, x2, y2, x1, y2, radius=r)


# Broad shoulders, a high crossbar on H, and wedge-shaped cuts on open curves.
round_o = oval(50, 50, 50, 51.3) + '|' + oval(50, 50, 24.7, 28.1)
p_bowl = 'M0 3Q0 0 3 0H43C67 0 81 13 81 35C81 57 67 70 43 70H25V97Q25 100 22 100H3Q0 100 0 97Z'
p_eye = 'M25 21H40C50 21 56 26 56 35S50 49 40 49H25Z'
s_shape = ('M2 74Q1 71 4 70L22 65Q25 64 26 67C28 76 35 81 47 81C57 81 62 78 62 72'
           'C62 66 57 64 40 61C14 56 3 48 3 30C3 10 20 -1.3 44 -1.3C66 -1.3 80 7 85 25'
           'Q86 28 83 29L65 34Q62 35 61 32C59 24 53 19 43 19C34 19 29 22 29 27'
           'C29 33 34 35 50 38C75 43 88 50 88 70C88 90 72 101.3 46 101.3C21 101.3 6 92 2 74Z')
dot = oval(14, 87.5, 14, 13.8)
drawings = {
    'A': polygon(0,100,28,0,64,0,92,100,66,100,61,80,31,80,26,100)
         + '|' + polygon(35,59,46,21,57,59,radius=.9),
    'B': ('M0 3Q0 0 3 0H46C69 0 81 10 81 27Q81 42 68 48C79 51 86 59 86 72'
          'C86 90 73 100 50 100H3Q0 100 0 97Z|M25 20H43C59 20 59 39 43 39H25Z'
          '|M25 59H46C65 59 65 80 46 80H25Z'),
    'C': ('M95 32Q96 35 93 36L74 41Q71 42 70 39C67 28 60 22 49 22C34 22 25 32 25 50'
          'S34 78 49 78C60 78 67 72 70 61Q71 58 74 59L93 64Q96 65 95 68'
          'C89 90 73 101.3 49 101.3C19 101.3 0 81 0 50S19 -1.3 49 -1.3C73 -1.3 89 10 95 32Z'),
    'D': ('M0 3Q0 0 3 0H39C73 0 92 19 92 50S73 100 39 100H3Q0 100 0 97Z'
          '|M25 22H38C57 22 66 31 66 50S57 78 38 78H25Z'),
    'E': polygon(0,0,73,0,73,22,25,22,25,39,66,39,66,60,25,60,25,78,74,78,74,100,0,100),
    'F': polygon(0,0,73,0,73,22,25,22,25,41,66,41,66,63,25,63,25,100,0,100),
    'G': ('M95 29Q96 32 93 33L75 38Q72 39 70 36C66 27 60 21 49 21C34 21 25 32 25 50'
          'S34 79 50 79C62 79 69 74 71 65H51Q48 65 48 62V48Q48 45 51 45H95Q98 45 98 48V53'
          'C98 84 80 101.3 49 101.3C19 101.3 0 81 0 50S19 -1.3 49 -1.3C73 -1.3 89 10 95 29Z'),
    'H': polygon(0,0,25,0,25,37,62,37,62,0,87,0,87,100,62,100,62,60,25,60,25,100,0,100),
    'I': bar(0,0,25,100),
    'J': ('M53 3Q53 0 56 0H75Q78 0 78 3V63C78 88 64 101.3 39 101.3'
          'C16 101.3 2 89 0 69Q0 66 3 65L21 60Q24 59 25 62C26 74 31 79 39 79Q53 79 53 63Z'),
    'K': polygon(0,0,25,0,25,39,57,0,88,0,51,44,90,100,59,100,34,63,25,73,25,100,0,100),
    'L': polygon(0,0,25,0,25,77,69,77,69,100,0,100),
    'M': polygon(0,0,32,0,54,55,76,0,108,0,108,100,84,100,84,41,64,89,44,89,24,41,24,100,0,100),
    'N': polygon(0,0,25,0,64,58,64,0,88,0,88,100,63,100,24,42,24,100,0,100),
    'O': round_o,
    'P': p_bowl + '|' + p_eye,
    'Q': round_o,
    'R': ('M0 3Q0 0 3 0H44C69 0 83 12 83 34C83 49 76 59 64 64L86 97Q88 100 84 100H61'
          'Q58 100 56 97L38 68H25V97Q25 100 22 100H3Q0 100 0 97Z'
          '|M25 21H41C52 21 57 26 57 34S52 47 41 47H25Z'),
    'S': s_shape,
    'T': polygon(0,0,83,0,83,23,54,23,54,100,29,100,29,23,0,23),
    'U': ('M0 3Q0 0 3 0H22Q25 0 25 3V56C25 72 31 78 44 78S63 72 63 56V3Q63 0 66 0H85'
          'Q88 0 88 3V57C88 86 73 101.3 44 101.3S0 86 0 57Z'),
    'V': polygon(0,0,27,0,46,71,65,0,92,0,62,100,30,100),
    'W': polygon(0,0,26,0,38,64,53,0,76,0,91,64,103,0,129,0,106,100,78,100,64.5,43,51,100,23,100),
    'X': polygon(0,0,30,0,46,29,62,0,92,0,61,49,93,100,63,100,46,70,29,100,-1,100,31,49),
    'Y': polygon(0,0,28,0,46,38,64,0,92,0,58.5,62,58.5,100,33.5,100,33.5,62),
    'Z': polygon(0,0,80,0,80,20,35,78,81,78,81,100,0,100,0,80,45,22,0,22),
    '0': oval(43,50,43,51.3) + '|' + oval(43,50,18.3,29),
    '1': polygon(0,16,27,0,47,0,47,79,63,79,63,100,3,100,3,79,22,79,22,29,6,38),
    '2': ('M1 31C4 11 19 -1.3 42 -1.3C65 -1.3 79 11 79 30C79 46 70 55 55 65L35 78H76'
          'Q79 78 79 81V97Q79 100 76 100H4Q1 100 1 97V82Q1 78 5 75L39 49C49 42 54 38 54 31'
          'Q54 20 42 20Q29 20 26 35Q25 38 22 37L4 34Q1 34 1 31Z'),
    '3': ('M1 26C6 8 20 -1.3 42 -1.3C65 -1.3 79 9 79 26Q79 42 65 48Q82 53 82 71'
          'C82 90 67 101.3 41 101.3C18 101.3 4 91 0 74Q-1 71 2 70L20 65Q23 64 24 67'
          'Q28 80 42 80Q57 80 57 69Q57 59 42 59H34Q31 59 31 56V42Q31 39 34 39H41Q54 39 54 30'
          'Q54 20 42 20Q29 20 25 32Q24 35 21 34L3 29Q0 29 1 26Z'),
    '4': polygon(0,60,39,0,72,0,72,60,84,60,84,80,72,80,72,100,48,100,48,80,0,80)
         + '|' + polygon(23,60,48,22,48,60,radius=.75),
    '5': ('M7 3Q7 0 10 0H74Q77 0 77 3V18Q77 21 74 21H28L26 39Q32 33 47 33'
          'C68 33 82 46 82 66C82 88 66 101.3 42 101.3C20 101.3 5 92 1 75Q0 72 3 71L20 66'
          'Q23 65 24 68Q29 80 42 80Q57 80 57 66Q57 53 42 53Q33 53 27 60L5 56Q2 56 2 53Z'),
    '6': ('M79 21Q81 24 78 25L60 31Q58 32 56 29Q52 19 43 19C31 19 25 27 24 45'
          'Q31 35 49 35C68 35 82 47 82 66C82 87 66 101.3 43 101.3C16 101.3 0 84 0 52'
          'C0 18 15 -1.3 43 -1.3Q70 -1.3 79 21Z|' + oval(42,68,15.7,13.4)),
    '7': polygon(0,0,79,0,79,19,43,100,15,100,52,22,0,22),
    '8': ('M15 47Q3 41 3 26C3 9 17 -1.3 41 -1.3S79 9 79 26Q79 41 67 47'
          'Q82 53 82 70C82 90 66 101.3 41 101.3S0 90 0 70Q0 53 15 47Z|'
          + oval(41,29,13.5,10.5) + '|' + oval(41,69,16,11.8)),
    '!': polygon(0,0,27,0,25,68,2,68) + dot,
    '?': ('M0 29C4 10 18 -1.3 40 -1.3C64 -1.3 78 10 78 28C78 45 67 51 57 56Q49 60 49 66'
          'Q49 68 47 68H27Q25 68 25 65C25 51 32 45 42 40Q53 35 53 29Q53 19 40 19'
          'Q28 19 25 33Q24 36 21 35L3 32Q0 32 0 29Z' + oval(37,87.5,14,13.8)),
    '.': dot,
    ':': dot + oval(14,40,14,13.8),
    ',': 'M0 86C0 68 28 68 28 87Q28 111 4 118L1 109Q13 105 13 100Q0 99 0 86Z',
    "'": polygon(0,0,24,0,18,37,1,37),
    '"': polygon(0,0,22,0,18,37,1,37) + polygon(28,0,50,0,46,37,29,37),
    '-': bar(0,45,47,65),
    '+': polygon(0,42,23,42,23,19,43,19,43,42,66,42,66,62,43,62,43,85,23,85,23,62,0,62),
    '/': polygon(0,108,37,-4,57,-4,20,108),
    '(': 'M37 -8H55Q33 17 33 50T55 108H37C-9 85 -9 15 37 -8Z',
    '&': ('M62 90C55 97 44 101 32 101C12 101 0 90 0 72Q0 55 17 45Q7 36 7 24C7 8 21 -1 39 -1'
          'S70 8 70 23Q70 39 50 49L62 61L72 45H95L77 74L100 100H72Z'
          '|M37 36Q48 31 48 24C48 13 29 13 29 24Q29 29 37 36Z|M31 59Q23 64 23 71C23 82 38 85 49 77Z'),
}


def build(output=OUTPUT):
    shapes = {key: outline(value) for key, value in drawings.items()}
    shapes['9'] = shapes['6'].transform(-1, 0, 0, -1, 82, 100)
    shapes[')'] = shapes['('].transform(-1, 0, 0, 1, 55, 0)
    shapes['Q'] = pathops.op(shapes['O'], outline(polygon(52,71,66,59,103,101,89,113)), pathops.PathOp.UNION)
    shapes[';'] = outline(drawings[','] + oval(14,40,14,13.8))
    shapes['…'] = outline(dot + oval(51,87.5,14,13.8) + oval(88,87.5,14,13.8))
    shapes['–'] = outline(bar(0,45,73,65))
    shapes['—'] = outline(bar(0,45,105,65))
    shapes['·'] = outline(oval(14,50,14,13.8))
    shapes['•'] = outline(oval(18,50,18,18))
    shapes['_'] = outline(bar(0,104,72,118))
    shapes['|'] = outline(bar(0,-5,18,111))
    shapes['*'] = outline(polygon(26,0,44,0,43,20,63,12,69,29,48,35,62,50,
                                 47,61,35,44,23,61,8,50,22,35,1,29,7,12,27,20,radius=2))
    shapes['€'] = outline('M92 25Q93 28 90 29L73 35Q70 36 69 33Q64 21 51 21Q37 21 33 36'
                          'H62L58 47H31V53H56L52 64H33Q37 79 51 79Q64 79 69 67Q70 64 73 65L90 71'
                          'Q93 72 92 75C84 94 71 101 50 101Q15 101 8 64H0V53H6V47H0V36H8'
                          'Q15 -1 50 -1C71 -1 84 6 92 25Z')
    shapes['$'] = pathops.op(shapes['S'], outline(bar(38,-10,52,110)), pathops.PathOp.UNION)
    shapes['<'] = outline(polygon(0,40,59,12,59,34,25,50,59,66,59,88,0,60))
    shapes['['] = outline(polygon(0,-8,40,-8,40,9,21,9,21,91,40,91,40,108,0,108))
    shapes['{'] = outline('M48 -8V9Q32 9 32 22V31Q32 46 21 50Q32 54 32 69V78Q32 91 48 91'
                          'V108Q11 108 11 80V71Q11 59 0 59V41Q11 41 11 29V20Q11 -8 48 -8Z')
    for key, mate in zip('<[{/', '>]}' + chr(92)):
        shapes[mate] = shapes[key].transform(-1, 0, 0, 1, shapes[key].bounds[2], 0)
    shapes['^'] = outline(polygon(0,47,24,0,46,0,70,47,49,47,35,20,21,47))
    shapes[chr(96)] = outline(polygon(0,0,23,0,28,26,13,26))
    shapes['~'] = outline('M0 50Q14 29 38 43Q57 54 69 37V59Q55 78 31 64Q12 53 0 71Z')
    shapes['@'] = outline('M89 94Q75 104 54 104C20 104 0 85 0 53C0 21 23 -2 57 -2'
                          'C91 -2 111 19 111 48C111 71 97 82 82 82Q69 82 66 74'
                          'Q60 82 49 82C35 82 26 70 26 54S36 25 51 25Q62 25 67 33V27H83V61'
                          'Q83 68 87 68Q97 68 97 48C97 25 81 12 57 12C31 12 15 28 15 53'
                          'C15 77 30 90 55 90Q70 90 83 82Z|' + oval(55,53,11,13))
    shapes['='] = outline(bar(0,29,60,46) + bar(0,57,60,74))
    shapes['#'] = outline(polygon(1,20,19,20,23,0,40,0,36,20,55,20,59,0,76,0,72,20,88,20,
        88,38,69,38,64,62,81,62,81,80,61,80,57,100,40,100,44,80,25,80,21,100,4,100,8,80,
        -6,80,-6,62,11,62,16,38,1,38,radius=1.5) + '|M32 38H51L47 62H28Z')
    shapes['%'] = outline(oval(22,23,22,24) + oval(83,77,22,24) + polygon(12,100,73,0,94,0,33,100)
                          + '|' + oval(22,23,8,10) + '|' + oval(83,77,8,10))

    order, glyphs, metrics = [], {}, {}
    cmap = {32: 'space', 160: 'space'}

    def add(name, path, advance):
        order.append(name)
        pen = TTGlyphPen(None)
        if path is not None:
            path.simplify(clockwise=True)
            path.draw(Cu2QuPen(pen, .6))
        glyphs[name] = pen.glyph()
        metrics[name] = round(advance), round(path.bounds[0]) if path is not None else 0

    add('.notdef', outline('M35 0H515V740H35Z|M115 80H435V660H115Z'), 550)
    add('space', None, 228)
    for char, path in shapes.items():
        name = f'uni{ord(char):04X}'
        cmap[ord(char)] = name
        left, _, right, _ = path.bounds
        pad = 3.3 if char in string.ascii_uppercase + string.digits else 6
        if char in 'OGCDQSUJ08':
            pad = 2.45
        if char in 'AVWTYX':
            pad = 1.8
        path = path.transform(SCALE, 0, -SCALE * LEAN, -SCALE, (pad-left+6)*SCALE, CAP)
        add(name, path, (right-left+2*pad)*SCALE)

    for char in string.ascii_lowercase:
        cmap[ord(char)] = cmap[ord(char.upper())]
    for char, normal in zip('‘’“”‑−', "''\"\"--"):
        cmap[ord(char)] = cmap[ord(normal)]

    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=870, descent=-170, lineGap=0)
    fb.setupNameTable({
        'familyName': FAMILY,
        'styleName': 'Black',
        'uniqueFontIdentifier': 'BrokenChairMedia Across Display Black 1.0',
        'fullName': FAMILY + ' Black',
        'psName': 'AcrossDisplay-Black',
        'version': 'Version 1.000',
        'designer': 'BrokenChairMedia',
        'description': 'Original all-caps display lettering for Across!',
    })
    fb.setupOS2(sTypoAscender=870, sTypoDescender=-170, sTypoLineGap=0, usWinAscent=870,
                usWinDescent=170, usWeightClass=900, sCapHeight=CAP, sxHeight=CAP, fsType=0)
    fb.setupPost()
    fb.setupMaxp()

    pairs = {}
    for first, second, amount in [
        ('A', 'VY', -15), ('A', 'WT', -12), ('A', 'OCGQ', -4), ('A', 'U', -2),
        ('L', 'TYV', -17), ('L', 'W', -12), ('L', 'OGQC', -6), ('L', 'U', -4),
        ('VWY', 'OGQC', -4), ('VWYT', 'A', -13), ('VWYT', '.,', -17),
        ('OGQC', 'AYXVW', -4), ('DPB', 'AYVX', -3), ('P', 'A', -10),
        ('P', '.,', -12), ('F', 'A', -6), ('KTXY', 'OGQC', -5), ('O', 'T', -4),
        ('W', 'T', 1), ('R', 'T', -2), ('Y', 'S', -7), ('T', 'T', 1),
        ('Y', 'OCGQA', -11), ('A', 'Y', -20), ('Y', 'A', -19), ('L', 'Y', -24),
        ('U', 'TVWY', 2), ('U', 'D', 1), ('Q', 'AX', 1), ('Q', 'Y', -7),
        ('DO', '.,', -7), ('R', 'Y', -10), ('R', 'O', -3), ('S', '!', -2),
        ('Y', 'J', -22), ('T', 'J', -20), ('FVP', 'J', -13), ('K', 'OGQC', -12),
        ('X', 'OGQC', -10), ('K', 'S', -5), ('T', 'S', -3), ('OD', 'XY', -9),
    ]:
        for a in first:
            for b in second:
                pairs[a, b] = round(amount*SCALE)
    rules = [f'pos {cmap[ord(a)]} {cmap[ord(b)]} {k};' for (a, b), k in pairs.items()]
    addOpenTypeFeaturesFromString(fb.font, 'feature kern {\n' + '\n'.join(rules) + '\n} kern;')
    fb.font.recalcTimestamp = False
    fb.font['head'].created = fb.font['head'].modified = 3850070400
    fb.font.flavor = 'woff2'
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    data = BytesIO()
    fb.save(data)
    (output / 'AcrossDisplay-Black.woff2').write_bytes(data.getvalue())
    # Expand the exact web outlines to avoid a second pass through the curve fitter.
    data.seek(0)
    desktop = TTFont(data, recalcTimestamp=False)
    desktop.flavor = None
    desktop['head'].flags &= ~0x800  # Remove the WOFF2 transform flag.
    desktop.save(output / 'AcrossDisplay-Black.ttf')


if __name__ == '__main__':
    build()
