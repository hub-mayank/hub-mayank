"""Deterministic, standalone SVGs. Geometry shared across both palettes."""

from html import escape

mono = "Menlo,Consolas,monospace"
sans = "Helvetica Neue,Arial,sans-serif"
SHAPES = {
    "return": "M42 -98H129V-6Q129 54 63 54H-26V108L-150 8L-26 -92V-36H35Q42 -36 42 -45Z",
    "semi": "M-73 -116H62V-55H-73Z M-73 -34H62V42L-1 105H-78L-31 45H-73Z",
    "quote": "M-139 -59L-89 -110H-20L-64 -52H-19V68H-139Z M0 -59L50 -110H119L75 -52H120V68H0Z",
    "apostrophe": "M-78 -113H53V17L-18 90H-93L-40 14H-78Z",
    "hash": "M-72 -110H-26L-36 -58H14L24 -110H70L60 -58H106V-17H52L44 26H93V67H36L27 113H-19L-10 67H-60L-69 113H-115L-106 67H-145V26H-98L-90 -17H-133V-58H-82Z M-44 -17L-52 26H-2L6 -17Z",
    "s": "M88 -83C20 -128 -124 -104 -124 -33C-124 35 5 15 5 49C5 70 -48 63 -98 28L-132 79C-40 141 91 112 91 41C91 -34 -42 -19 -42 -47C-42 -69 16 -59 60 -35Z",
    "dash": "M-157 -38H-31V35H-157Z M-10 -38H116V35H-10Z",
    "star": "M-46 -110H18L10 -42L70 -83L102 -26L35 -3L102 22L70 78L10 35L18 106H-46L-38 35L-98 78L-130 22L-63 -3L-130 -26L-98 -83L-38 -42Z",
}


def render(
    record: dict, position: int, total: int, *, dark: bool, mobile: bool
) -> bytes:
    """Draw one plate. A and B remain selectable text in the adjacent README."""
    parts = []
    put = parts.append

    def text(x, y, t, size, col, font=mono, w=500, a="start", ls=0, it=False):
        put(
            f'<text xml:space="preserve" x="{x}" y="{y}" fill="{col}" font-family="{font}" font-weight="{w}" font-size="{size}" letter-spacing="{ls}" font-style="{"italic" if it else "normal"}" text-anchor="{a}">{escape(str(t))}</text>'
        )

    def path(d, f="none", c="none", w=1, ex=""):
        put(f'<path d="{d}" fill="{f}" stroke="{c}" stroke-width="{w}" {ex}/>')

    def rect(x, y, w, h, f):
        put(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}"/>')

    def line(x, y, X, Y, c, w=1, ex=""):
        path(f"M{x} {y}L{X} {Y}", "none", c, w, ex)

    def group(t):
        put(f'<g transform="{t}">')

    def close():
        put("</g>")

    def glyph(mark, x, y, scale, shadow, paper, red):
        group(f"translate({x} {y}) scale({scale})")
        d = SHAPES[mark]
        for j in range(30, -1, -1):
            path(
                d,
                red if not j else (shadow if j % 4 else paper),
                shadow if not j else "none",
                1.2,
                f'fill-rule="evenodd" transform="translate({j} {j * 0.63})"',
            )
        if mark == "return":
            path("M-150 8L-26 -92V-36Z", "#ff986f")
            path("M-26 -36V54H19Z", "#ad2118")
            path("M42 -98H129L42 -45Z", "#ff8463")
        if mark == "quote":
            for X in [-139, 0]:
                path(f"M{X} -59l50 -51h69l-44 58Z", "#ff9761")
                path(f"M{X} -59l75 7h45v120Z", "#d93120")
        if mark == "semi":
            path("M-73 -34L53 14L-39 14Z", "#ff9562")
        if mark == "apostrophe":
            path("M-78 -113H53L-78 14Z", "#ff9562")
        close()

    def label(r):
        return (
            r["source"]["repo"].split("/")[1].upper() + "  #" + str(r["source"]["pr"])
        )

    def compose(r, j, dark, m, total):
        bg, fg, red = (
            ("#1d1c20", "#fff4d9", "#ff5943")
            if dark
            else ("#f8efd9", "#1e1c19", "#ed3922")
        )
        W, H = (440, 438) if m else (840, 360)
        rect(0, 0, W, H, bg)
        for x in [15, W - 15]:
            for y in [15, H - 15]:
                line(x - 6, y, x + 6, y, fg)
                line(x, y - 6, x, y + 6, fg)
        text(26, 40, f"MR   /   {j + 1:02} — {total:02}", 14, fg, w=700)
        text(W - 26, 40, label(r), 14, fg, w=700, a="end")
        line(26, 56, W - 26, 56, fg, 2)
        if m:
            text(218, 104, "The last character.", 41, fg, sans, 750, "middle", -2)
            glyph(r["id"], 215, 215, 0.82, fg, bg, red)
        else:
            text(25, 148, "The last", 96, fg, sans, 750, ls=-5)
            text(25, 229, "character.", 90, fg, sans, 750, ls=-5)
            glyph(r["id"], 639, 183, 0.975, fg, bg, red)
        y = 324 if m else 260
        line(28, y, 411 if m else 464, y, fg)
        for z, t in enumerate(r["pair"]):
            text(28, y + 30 + z * 32, "AB"[z], 16, fg, w=700)
            text(
                60,
                y + 30 + z * 32,
                t.replace(chr(10), "↵"),
                min(21, (344 if m else 400) / (len(t) * 0.609)),
                fg,
                w=500,
            )
        if m:
            text(28, 411, r["topic"].upper(), 14, fg, w=700, ls=1)
        else:
            text(809, 331, r["topic"].upper(), 14, fg, w=700, a="end", ls=1)
        return W, H

    width, height = compose(record, position, dark, mobile, total)
    title = escape("The last character. " + record["topic"])
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}"><title>{title}</title>'
        + "".join(parts)
        + "</svg>\n"
    )
    return svg.encode("utf-8")
