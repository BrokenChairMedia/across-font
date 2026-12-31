"""Check the distributed faces, their glyphs and kerning, and optionally a clean rebuild."""

import argparse
import hashlib
from io import BytesIO
from pathlib import Path
from string import ascii_lowercase
from tempfile import TemporaryDirectory

from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
STEM = 'AcrossDisplay-Black'
FILES = HERE / 'fonts'


def require(valid, message):
    if not valid:
        raise ValueError(message)


def font(path):
    return TTFont(path, recalcTimestamp=False, checkChecksums=2)


def compare():
    desktop = font(FILES / (STEM + '.ttf'))
    web = font(FILES / (STEM + '.woff2'))
    require(desktop.flavor is None and web.flavor == 'woff2', 'Incorrect formats')
    cmap = desktop.getBestCmap()
    require(web.getBestCmap() == cmap and len(cmap) == 108, 'Character coverage changed')
    require(all(i in cmap for i in range(32, 127)), 'Missing printable ASCII')
    for ch in ascii_lowercase:
        require(cmap[ord(ch)] == cmap[ord(ch.upper())], 'Missing uppercase alias for ' + ch)
    require(desktop.getGlyphOrder() == web.getGlyphOrder(), 'Glyph order differs')
    for face in (desktop, web):
        require(face['name'].getDebugName(1) == 'Across Display', 'Unexpected family name')
        require(face['OS/2'].usWeightClass == 900, 'Expected Black weight')
        require(face['head'].unitsPerEm == 1000, 'Unexpected size grid')
        require(face['OS/2'].fsType == 0, 'Unexpected embedding restriction')
    for table in ('hmtx', 'GPOS', 'cmap', 'OS/2', 'name'):
        require(web.getTableData(table) == desktop.getTableData(table), table + ' differs')
    for name in desktop.getGlyphOrder():
        def contours(face):
            return face['glyf'][name].getCoordinates(face['glyf'])
        require(contours(web) == contours(desktop), 'Different outlines for ' + name)
    # The browser version should also be reproducible from the desktop file alone.
    source = font(FILES / (STEM + '.ttf'))
    source.flavor = 'woff2'
    stream = BytesIO()
    source.save(stream)
    require(stream.getvalue() == (FILES / (STEM + '.woff2')).read_bytes(),
            'WOFF2 round trip changed the file. Check the pinned tool versions.')
    print(f'{len(cmap)} code points, {len(desktop.getGlyphOrder())} glyphs. Outlines, metrics, '
          'kerning and WOFF2 round trip verified.')


def rebuild():
    from build import build
    with TemporaryDirectory() as output:
        build(Path(output))
        for suffix in ('.ttf', '.woff2'):
            name = STEM + suffix
            require((Path(output) / name).read_bytes() == (FILES / name).read_bytes(),
                    'Rebuild differs for ' + name)
    print('Both rebuilt fonts match the distributed files byte for byte.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rebuild', action='store_true', help='Build and compare in a temporary folder.')
    args = parser.parse_args()
    compare()
    if args.rebuild:
        rebuild()
    for extension in ('.ttf', '.woff2'):
        file = FILES / (STEM + extension)
        print(hashlib.sha256(file.read_bytes()).hexdigest(), file.name)
