# Atkinson Hyperlegible Next draws zero with a slash and has no plain
# alternate, so "2026" reads "2Ø26". This rewrites zero as the letter O
# narrowed to zero's width, keeping the weight axis, and writes the fonts the
# site serves to src/lib/fonts/. The font is OFL with no Reserved Font Name.
#
#   uv run --with fonttools --with brotli python -I scripts/plain-zero.py
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphComponent
from fontTools.ttLib.tables.TupleVariation import TupleVariation

PACKAGE = "node_modules/@fontsource-variable/atkinson-hyperlegible-next/files"
OUT = "src/lib/fonts"
NAME = "atkinson-hyperlegible-next-{}-wght-normal.woff2"

font = TTFont(f"{PACKAGE}/{NAME.format('latin')}")
glyf, gvar = font["glyf"], font["gvar"]
# Read zero's variations while it still has its own outline (they load lazily).
variations = gvar.variations["zero"]

# Fit O's horizontal extent onto zero's; the height already matches.
zero, o = glyf["zero"], glyf["O"]
zero.recalcBounds(glyf)
o.recalcBounds(glyf)
scale = (zero.xMax - zero.xMin) / (o.xMax - o.xMin)
component = GlyphComponent()
component.glyphName = "O"
component.x = round(zero.xMin - o.xMin * scale)
component.y = 0
component.transform = [[scale, 0], [0, 1]]
component.flags = 0x4  # ROUND_XY_TO_GRID
plain = Glyph()
plain.numberOfContours = -1
plain.components = [component]
glyf["zero"] = plain

# A composite varies only its offset (fixed here) and its phantom points,
# which keep zero's own advance width across weights.
gvar.variations["zero"] = [
    TupleVariation(v.axes, [(0, 0)] + list(v.coordinates[-4:]))
    for v in variations
]
font.save(f"{OUT}/{NAME.format('latin')}")

# Zero is in the latin subset only; latin-ext is served as published.
TTFont(f"{PACKAGE}/{NAME.format('latin-ext')}").save(
    f"{OUT}/{NAME.format('latin-ext')}"
)
