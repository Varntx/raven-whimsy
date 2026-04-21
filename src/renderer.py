from __future__ import annotations

from src.models import RoundState, TileSpec


# ---------------------------------------------------------------------------
# Tile SVG rendering
# ---------------------------------------------------------------------------

def _draw_shape(shape: str, count: int, line_style: str, cx: float, cy: float, size: float) -> str:
    parts: list[str] = []
    color = "#e8e0cc"
    stroke = "#c8c0a8"
    spacing = size * 0.28
    offsets = {1: [0.0], 2: [-spacing * 0.5, spacing * 0.5], 3: [-spacing, 0.0, spacing]}[count]

    for ox in offsets:
        x = cx + ox
        y = cy

        if shape == "dot":
            r = size * 0.12
            parts.append(f"<circle cx='{x:.1f}' cy='{y:.1f}' r='{r:.1f}' fill='{color}' stroke='{stroke}' stroke-width='1'/>")

        elif shape == "line":
            hw = size * 0.14
            if line_style == "wavy":
                x0, x1 = x - hw, x + hw
                parts.append(
                    f"<path d='M{x0:.1f} {y:.1f} C{x0+hw*0.5:.1f} {y-hw*0.6:.1f} "
                    f"{x1-hw*0.5:.1f} {y+hw*0.6:.1f} {x1:.1f} {y:.1f}' "
                    f"stroke='{color}' stroke-width='2.5' fill='none' stroke-linecap='round'/>"
                )
            else:
                parts.append(
                    f"<line x1='{x-hw:.1f}' y1='{y:.1f}' x2='{x+hw:.1f}' y2='{y:.1f}' "
                    f"stroke='{color}' stroke-width='2.5' stroke-linecap='round'/>"
                )

        elif shape == "triangle":
            h = size * 0.15
            w = size * 0.14
            if line_style == "wavy":
                pts = (f"{x:.1f},{y-h:.1f} {x-w:.1f},{y+h*0.5:.1f} "
                       f"{x+w*0.3:.1f},{y+h:.1f} {x+w:.1f},{y+h*0.3:.1f}")
                parts.append(f"<polygon points='{pts}' fill='{color}' stroke='{stroke}' stroke-width='1'/>")
            else:
                pts = f"{x:.1f},{y-h:.1f} {x-w:.1f},{y+h:.1f} {x+w:.1f},{y+h:.1f}"
                parts.append(f"<polygon points='{pts}' fill='{color}' stroke='{stroke}' stroke-width='1'/>")

    return "\n".join(parts)


def _draw_border(border: str, cx: float, cy: float, size: float) -> str:
    if border == "none":
        return ""
    pad = size * 0.36
    color = "#7a9abf"
    sw = 1.8
    if border == "square":
        x, y = cx - pad, cy - pad
        w = pad * 2
        return f"<rect x='{x:.1f}' y='{y:.1f}' width='{w:.1f}' height='{w:.1f}' fill='none' stroke='{color}' stroke-width='{sw}' rx='2'/>"
    elif border == "circle":
        return f"<circle cx='{cx:.1f}' cy='{cy:.1f}' r='{pad:.1f}' fill='none' stroke='{color}' stroke-width='{sw}'/>"
    return ""


def render_tile_svg(tile: TileSpec | None, x: float, y: float, size: float, is_missing: bool = False) -> str:
    bg = "#1a2035" if not is_missing else "#12182a"
    border_stroke = "#3a4460" if not is_missing else "#ffd978"
    border_width = 1 if not is_missing else 2.5

    cell = (
        f"<rect x='{x:.1f}' y='{y:.1f}' width='{size:.1f}' height='{size:.1f}' "
        f"rx='6' fill='{bg}' stroke='{border_stroke}' stroke-width='{border_width}'/>"
    )

    if is_missing:
        qx, qy = x + size * 0.5, y + size * 0.55
        return cell + f"<text x='{qx:.1f}' y='{qy:.1f}' text-anchor='middle' font-size='{size*0.4:.0f}' fill='#ffd978' font-family='sans-serif' font-weight='bold'>?</text>"

    if tile is None:
        return cell

    cx, cy = x + size * 0.5, y + size * 0.5
    return "\n".join([cell, _draw_border(tile.border, cx, cy, size), _draw_shape(tile.shape, tile.count, tile.line_style, cx, cy, size)])


def render_grid_svg(round_state: RoundState) -> str:
    cell_size = 110
    gap = 8
    pad = 16
    total = 3 * cell_size + 2 * gap + 2 * pad
    parts = [
        f'<svg width="{total}" height="{total}" viewBox="0 0 {total} {total}" xmlns="http://www.w3.org/2000/svg">',
        f'<rect width="{total}" height="{total}" rx="12" fill="#111827"/>',
    ]
    for r in range(3):
        for c in range(3):
            x = pad + c * (cell_size + gap)
            y = pad + r * (cell_size + gap)
            tile = round_state.grid[r][c]
            is_missing = (r == 2 and c == 2 and tile is None)
            parts.append(render_tile_svg(tile, x, y, cell_size, is_missing))
    parts.append("</svg>")
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# Mascot SVG rendering
# ---------------------------------------------------------------------------

def render_mascot_svg(
    mood: str = "sly",
    pose: str = "perch",
    reaction: str = "idle",
    force_hatch_peek: bool = False,
) -> str:
    accent = {"sly": "#ffd978", "suspicious": "#ff9f6e", "thinking": "#b6d1ff"}.get(mood, "#ffd978")
    reaction_color = {"idle": "#d5deff", "success": "#89f7a1", "fail": "#ffadad"}.get(reaction, "#d5deff")
    reaction_text = {"idle": "On patrol.", "success": "Case cracked!", "fail": "Re-check witness logic."}.get(reaction, "On patrol.")

    # --- PROFESSOR LIONEL ---
    lx, ly = 90, 88

    mane = (
        f"<ellipse cx='{lx}' cy='{ly+4}' rx='46' ry='42' fill='#8b5e1a'/>"
        f"<ellipse cx='{lx}' cy='{ly+2}' rx='38' ry='34' fill='#b07a28'/>"
        f"<ellipse cx='{lx}' cy='{ly}' rx='28' ry='26' fill='#d4a04a'/>"
        f"<ellipse cx='{lx-18}' cy='{ly-28}' rx='12' ry='9' fill='#8b5e1a' transform='rotate(-20,{lx-18},{ly-28})'/>"
        f"<ellipse cx='{lx}' cy='{ly-32}' rx='13' ry='8' fill='#8b5e1a'/>"
        f"<ellipse cx='{lx+18}' cy='{ly-28}' rx='12' ry='9' fill='#8b5e1a' transform='rotate(20,{lx+18},{ly-28})'/>"
        f"<ellipse cx='{lx-38}' cy='{ly}' rx='10' ry='14' fill='#8b5e1a'/>"
        f"<ellipse cx='{lx+38}' cy='{ly}' rx='10' ry='14' fill='#8b5e1a'/>"
    )

    specs = (
        f"<circle cx='{lx-11}' cy='{ly-2}' r='9' fill='none' stroke='#c8c080' stroke-width='2'/>"
        f"<circle cx='{lx+11}' cy='{ly-2}' r='9' fill='none' stroke='#c8c080' stroke-width='2'/>"
        f"<circle cx='{lx-11}' cy='{ly-2}' r='8' fill='rgba(160,200,255,0.15)'/>"
        f"<circle cx='{lx+11}' cy='{ly-2}' r='8' fill='rgba(160,200,255,0.15)'/>"
        f"<line x1='{lx-2}' y1='{ly-2}' x2='{lx+2}' y2='{ly-2}' stroke='#c8c080' stroke-width='2'/>"
        f"<line x1='{lx-20}' y1='{ly-4}' x2='{lx-36}' y2='{ly-8}' stroke='#c8c080' stroke-width='1.5'/>"
        f"<line x1='{lx+20}' y1='{ly-4}' x2='{lx+36}' y2='{ly-8}' stroke='#c8c080' stroke-width='1.5'/>"
    )

    lion_eyes = (
        f"<circle cx='{lx-11}' cy='{ly-2}' r='4' fill='#3a2800'/>"
        f"<circle cx='{lx+11}' cy='{ly-2}' r='4' fill='#3a2800'/>"
        f"<circle cx='{lx-9}' cy='{ly-3}' r='1.2' fill='#ffffff'/>"
        f"<circle cx='{lx+13}' cy='{ly-3}' r='1.2' fill='#ffffff'/>"
    )

    lion_mouth_path = {
        "sly": f"M{lx-7} {ly+12} C{lx} {ly+8} {lx+7} {ly+12} {lx+7} {ly+12}",
        "suspicious": f"M{lx-7} {ly+12} C{lx-2} {ly+14} {lx+2} {ly+14} {lx+7} {ly+12}",
        "thinking": f"M{lx-5} {ly+13} Q{lx} {ly+10} {lx+5} {ly+13}",
    }.get(mood, f"M{lx-7} {ly+12} C{lx} {ly+8} {lx+7} {ly+12} {lx+7} {ly+12}")

    lion_face = (
        f"<ellipse cx='{lx}' cy='{ly+8}' rx='10' ry='7' fill='#e8c070'/>"
        f"<circle cx='{lx}' cy='{ly+6}' r='3' fill='#8b4a2a'/>"
        f"<path d='{lion_mouth_path}' stroke='#5a2a10' fill='none' stroke-width='2' stroke-linecap='round'/>"
        f"<circle cx='{lx-14}' cy='{ly+9}' r='1.2' fill='#7a5020'/>"
        f"<circle cx='{lx-14}' cy='{ly+12}' r='1.2' fill='#7a5020'/>"
        f"<circle cx='{lx+14}' cy='{ly+9}' r='1.2' fill='#7a5020'/>"
        f"<circle cx='{lx+14}' cy='{ly+12}' r='1.2' fill='#7a5020'/>"
    )

    quill = (
        f"<path d='M{lx+30} {ly-40} C{lx+50} {ly-20} {lx+44} {ly+10} {lx+36} {ly+30}' fill='#f5f0dc' stroke='#c8c090' stroke-width='1'/>"
        f"<path d='M{lx+30} {ly-40} C{lx+18} {ly-20} {lx+26} {ly+10} {lx+36} {ly+30}' fill='#ede8d0' stroke='#c8c090' stroke-width='1'/>"
        f"<line x1='{lx+30}' y1='{ly-40}' x2='{lx+36}' y2='{ly+30}' stroke='#b0a870' stroke-width='1'/>"
        f"<path d='M{lx+35} {ly+26} L{lx+40} {ly+36} L{lx+30} {ly+32} Z' fill='#222'/>"
        f"<ellipse cx='{lx+38}' cy='{ly+38}' rx='2' ry='3' fill='#334499' opacity='0.7'/>"
    )

    rose_cx, rose_cy = lx - 32, ly + 28
    rose = (
        f"<ellipse cx='{rose_cx}' cy='{rose_cy-6}' rx='5' ry='4' fill='#c0304a' transform='rotate(-20,{rose_cx},{rose_cy-6})'/>"
        f"<ellipse cx='{rose_cx+5}' cy='{rose_cy-3}' rx='5' ry='4' fill='#d04060' transform='rotate(30,{rose_cx+5},{rose_cy-3})'/>"
        f"<ellipse cx='{rose_cx+4}' cy='{rose_cy+3}' rx='5' ry='4' fill='#b02838' transform='rotate(60,{rose_cx+4},{rose_cy+3})'/>"
        f"<ellipse cx='{rose_cx-3}' cy='{rose_cy+4}' rx='5' ry='4' fill='#c83050' transform='rotate(-40,{rose_cx-3},{rose_cy+4})'/>"
        f"<ellipse cx='{rose_cx-5}' cy='{rose_cy-2}' rx='4' ry='4' fill='#c03048'/>"
        f"<circle cx='{rose_cx}' cy='{rose_cy}' r='3.5' fill='#8a1828'/>"
        f"<path d='M{rose_cx} {rose_cy+4} Q{rose_cx-2} {rose_cy+14} {rose_cx} {rose_cy+22}' stroke='#4a8a3a' fill='none' stroke-width='1.5'/>"
        f"<ellipse cx='{rose_cx+5}' cy='{rose_cy+14}' rx='5' ry='3' fill='#4a8a3a' transform='rotate(30,{rose_cx+5},{rose_cy+14})'/>"
    )

    # --- INSPECTOR RAVEN ---
    rx_base = {"perch": 290, "charge": 305, "pounce": 275}.get(pose, 290)
    ry_base = {"perch": 75, "charge": 65, "pounce": 82}.get(pose, 75)

    wing_path = {
        "perch": f"M{rx_base-10} {ry_base+10} Q{rx_base-40} {ry_base+30} {rx_base-30} {ry_base+55}",
        "charge": f"M{rx_base-8} {ry_base+8} Q{rx_base-50} {ry_base+10} {rx_base-45} {ry_base+40}",
        "pounce": f"M{rx_base-12} {ry_base+12} Q{rx_base-30} {ry_base+50} {rx_base-15} {ry_base+70}",
    }.get(pose, f"M{rx_base-10} {ry_base+10} Q{rx_base-40} {ry_base+30} {rx_base-30} {ry_base+55}")

    tail_path = {
        "perch": f"M{rx_base+10} {ry_base+18} Q{rx_base+30} {ry_base+40} {rx_base+25} {ry_base+65}",
        "charge": f"M{rx_base+12} {ry_base+14} Q{rx_base+45} {ry_base+30} {rx_base+50} {ry_base+55}",
        "pounce": f"M{rx_base+8} {ry_base+22} Q{rx_base+20} {ry_base+55} {rx_base+10} {ry_base+75}",
    }.get(pose, f"M{rx_base+10} {ry_base+18} Q{rx_base+30} {ry_base+40} {rx_base+25} {ry_base+65}")

    brow_path = {
        "sly": f"M{rx_base-8} {ry_base-14} Q{rx_base} {ry_base-18} {rx_base+8} {ry_base-14}",
        "suspicious": f"M{rx_base-9} {ry_base-17} Q{rx_base} {ry_base-22} {rx_base+9} {ry_base-17}",
        "thinking": f"M{rx_base-7} {ry_base-15} Q{rx_base} {ry_base-19} {rx_base+7} {ry_base-15}",
    }.get(mood, f"M{rx_base-8} {ry_base-14} Q{rx_base} {ry_base-18} {rx_base+8} {ry_base-14}")

    eye_r = {"sly": 3.2, "suspicious": 2.0, "thinking": 2.6}.get(mood, 3.2)

    raven = (
        f"<ellipse cx='{rx_base}' cy='{ry_base+20}' rx='22' ry='28' fill='#1a1a1a'/>"
        f"<path d='{wing_path}' stroke='#282828' fill='none' stroke-width='8' stroke-linecap='round'/>"
        f"<path d='{wing_path}' stroke='#383838' fill='none' stroke-width='4' stroke-linecap='round'/>"
        f"<path d='{tail_path}' stroke='#141414' fill='none' stroke-width='6' stroke-linecap='round'/>"
        f"<circle cx='{rx_base}' cy='{ry_base}' r='18' fill='#1c1c1c'/>"
        f"<path d='{brow_path}' stroke='{accent}' fill='none' stroke-width='2.5' stroke-linecap='round'/>"
        f"<circle cx='{rx_base+6}' cy='{ry_base}' r='{eye_r+2}' fill='#f0ead8'/>"
        f"<circle cx='{rx_base+6}' cy='{ry_base}' r='{eye_r}' fill='#111'/>"
        f"<circle cx='{rx_base+7}' cy='{ry_base-1}' r='0.9' fill='#ffffff'/>"
        f"<polygon points='{rx_base+16},{ry_base-2} {rx_base+34},{ry_base+4} {rx_base+15},{ry_base+10}' fill='#e8b030'/>"
        f"<line x1='{rx_base+16}' y1='{ry_base+4}' x2='{rx_base+32}' y2='{ry_base+5}' stroke='#c09020' stroke-width='1'/>"
        f"<line x1='{rx_base-8}' y1='{ry_base+46}' x2='{rx_base-14}' y2='{ry_base+62}' stroke='#e8b030' stroke-width='2'/>"
        f"<line x1='{rx_base+2}' y1='{ry_base+48}' x2='{rx_base-2}' y2='{ry_base+62}' stroke='#e8b030' stroke-width='2'/>"
        f"<line x1='{rx_base-14}' y1='{ry_base+62}' x2='{rx_base-20}' y2='{ry_base+66}' stroke='#e8b030' stroke-width='1.5'/>"
        f"<line x1='{rx_base-14}' y1='{ry_base+62}' x2='{rx_base-14}' y2='{ry_base+68}' stroke='#e8b030' stroke-width='1.5'/>"
        f"<line x1='{rx_base-14}' y1='{ry_base+62}' x2='{rx_base-8}' y2='{ry_base+67}' stroke='#e8b030' stroke-width='1.5'/>"
    )

    # Hat with hatch
    hat_x, hat_y = 185, 22
    hat = (
        f"<rect x='{hat_x}' y='{hat_y}' width='70' height='22' rx='4' fill='#0e1520' stroke='#2a3550'/>"
        f"<ellipse cx='{hat_x+35}' cy='{hat_y+22}' rx='44' ry='7' fill='#0e1520' stroke='#2a3550'/>"
    )
    if force_hatch_peek or mood == "suspicious" or pose == "pounce" or reaction == "success":
        hat += (
            f"<path d='M{hat_x+10} {hat_y} L{hat_x+60} {hat_y} L{hat_x+55} {hat_y-10} L{hat_x+15} {hat_y-10} Z' fill='#1e2d44' stroke='#3a4f6a'/>"
            f"<ellipse cx='{hat_x+35}' cy='{hat_y-8}' rx='10' ry='7' fill='#1a1a1a'/>"
            f"<circle cx='{hat_x+40}' cy='{hat_y-10}' r='2.5' fill='#f0ead8'/>"
            f"<circle cx='{hat_x+40}' cy='{hat_y-10}' r='1.5' fill='#111'/>"
            f"<polygon points='{hat_x+44},{hat_y-9} {hat_x+50},{hat_y-7} {hat_x+43},{hat_y-6}' fill='#e8b030'/>"
        )

    badge = (
        f"<rect x='320' y='12' width='130' height='24' rx='10' fill='#12192e' stroke='{reaction_color}' stroke-width='1.5'/>"
        f"<text x='385' y='28' text-anchor='middle' fill='{reaction_color}' font-size='11' font-family='sans-serif'>{reaction_text}</text>"
    )

    title = (
        f"<text x='20' y='32' fill='{accent}' font-size='15' font-family='sans-serif' font-weight='bold'>Inspector Raven &amp; Professor Lionel</text>"
        f"<text x='20' y='50' fill='#9aaccc' font-size='11' font-family='sans-serif'>A tribute to J.C. Raven &amp; Lionel Penrose</text>"
    )

    return f"""
    <svg width="460" height="180" viewBox="0 0 460 180" xmlns="http://www.w3.org/2000/svg">
      <rect width="460" height="180" rx="16" fill="#181f30" stroke="{accent}" stroke-width="1.5"/>
      {mane}
      {lion_eyes}
      {specs}
      {lion_face}
      {quill}
      {rose}
      {hat}
      {raven}
      {title}
      {badge}
    </svg>
    """
