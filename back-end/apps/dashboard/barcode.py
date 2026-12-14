"""Pure-Python QR Code SVG generator (Byte mode, ECC Level M, zero external dependencies)."""

from django.utils.safestring import mark_safe

# GF(256) log/antilog tables for Reed-Solomon (primitive poly 0x11d)
_GF_EXP = [0] * 512
_GF_LOG = [0] * 256
_x = 1
for _i in range(255):
    _GF_EXP[_i] = _x
    _GF_LOG[_x] = _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D
for _i in range(255, 512):
    _GF_EXP[_i] = _GF_EXP[_i - 255]


def _gf_mul(a: int, b: int) -> int:
    if a == 0 or b == 0:
        return 0
    return _GF_EXP[_GF_LOG[a] + _GF_LOG[b]]


def _rs_generator_poly(deg: int) -> list[int]:
    poly = [1]
    for i in range(deg):
        next_poly = [0] * (len(poly) + 1)
        g = _GF_EXP[i]
        for j, c in enumerate(poly):
            next_poly[j] ^= c
            next_poly[j + 1] ^= _gf_mul(c, g)
        poly = next_poly
    return poly


def _rs_encode(data: list[int], ec_count: int) -> list[int]:
    gen = _rs_generator_poly(ec_count)
    res = list(data) + [0] * ec_count
    for i in range(len(data)):
        coef = res[i]
        if coef != 0:
            for j in range(1, len(gen)):
                res[i + j] ^= _gf_mul(gen[j], coef)
    return res[len(data):]


# Version specs for ECC Level M: (version, total_data_cw, ec_cw_per_block, alignment_centers)
_VERSION_M = [
    (1, 16, 10, []),
    (2, 28, 16, [6, 18]),
    (3, 44, 26, [6, 22]),
    (4, 64, 18, [6, 26]),  # 2 blocks of 32 data + 18 ec
]


def _encode_qr_matrix(text: str) -> list[list[int]]:
    raw = text.encode("utf-8")
    # Pick smallest version (1..4) in ECC Level M
    ver, data_cw, ec_cw, align_pos = _VERSION_M[0]
    for v, dc, ec, ap in _VERSION_M:
        # 4 bits mode + 8 bits len + 8*len(raw) bits <= dc*8
        if 12 + 8 * len(raw) <= dc * 8:
            ver, data_cw, ec_cw, align_pos = v, dc, ec, ap
            break
    else:
        raw = raw[:60]
        ver, data_cw, ec_cw, align_pos = _VERSION_M[-1]

    # Build bit stream (Byte mode: 0100)
    bits: list[int] = [0, 1, 0, 0]
    n = len(raw)
    for b in range(7, -1, -1):
        bits.append((n >> b) & 1)
    for byte in raw:
        for b in range(7, -1, -1):
            bits.append((byte >> b) & 1)

    max_bits = data_cw * 8
    terminator = min(4, max_bits - len(bits))
    bits.extend([0] * terminator)
    while len(bits) % 8 != 0:
        bits.append(0)

    codewords = []
    for i in range(0, len(bits), 8):
        val = 0
        for j in range(8):
            val = (val << 1) | bits[i + j]
        codewords.append(val)

    pad_bytes = [0xEC, 0x11]
    idx = 0
    while len(codewords) < data_cw:
        codewords.append(pad_bytes[idx % 2])
        idx += 1

    # Split into blocks (version 4 M has 2 blocks, versions 1..3 M have 1 block)
    if ver == 4:
        b1, b2 = codewords[:32], codewords[32:]
        ec1, ec2 = _rs_encode(b1, ec_cw), _rs_encode(b2, ec_cw)
        final_cw = []
        for i in range(32):
            final_cw.append(b1[i])
            final_cw.append(b2[i])
        for i in range(ec_cw):
            final_cw.append(ec1[i])
            final_cw.append(ec2[i])
    else:
        ec = _rs_encode(codewords, ec_cw)
        final_cw = codewords + ec

    size = 17 + 4 * ver
    grid = [[-1] * size for _ in range(size)]
    is_func = [[False] * size for _ in range(size)]

    def set_func(r: int, c: int, val: int) -> None:
        if 0 <= r < size and 0 <= c < size:
            grid[r][c] = val
            is_func[r][c] = True

    def draw_finder(top: int, left: int) -> None:
        for dr in range(-1, 8):
            for dc in range(-1, 8):
                r, c = top + dr, left + dc
                if 0 <= r < size and 0 <= c < size:
                    if 0 <= dr <= 6 and 0 <= dc <= 6:
                        on = dr in (0, 6) or dc in (0, 6) or (2 <= dr <= 4 and 2 <= dc <= 4)
                        set_func(r, c, 1 if on else 0)
                    else:
                        set_func(r, c, 0)

    draw_finder(0, 0)
    draw_finder(0, size - 7)
    draw_finder(size - 7, 0)

    # Alignment patterns
    for r0 in align_pos:
        for c0 in align_pos:
            if is_func[r0][c0]:
                continue
            for dr in range(-2, 3):
                for dc in range(-2, 3):
                    on = max(abs(dr), abs(dc)) != 1
                    set_func(r0 + dr, c0 + dc, 1 if on else 0)

    # Timing patterns
    for i in range(8, size - 8):
        val = 1 if i % 2 == 0 else 0
        if not is_func[6][i]:
            set_func(6, i, val)
        if not is_func[i][6]:
            set_func(i, 6, val)

    # Dark module & reserve format info
    set_func(size - 8, 8, 1)
    for i in range(9):
        if not is_func[8][i]:
            set_func(8, i, 0)
        if not is_func[i][8]:
            set_func(i, 8, 0)
    for i in range(8):
        if not is_func[8][size - 1 - i]:
            set_func(8, size - 1 - i, 0)
        if not is_func[size - 1 - i][8]:
            set_func(size - 1 - i, 8, 0)

    # Place data bits
    data_bits = []
    for cw in final_cw:
        for b in range(7, -1, -1):
            data_bits.append((cw >> b) & 1)

    bit_idx = 0
    up = True
    col = size - 1
    while col > 0:
        if col == 6:
            col -= 1
        rows = range(size - 1, -1, -1) if up else range(size)
        for row in rows:
            for dc in (0, -1):
                c = col + dc
                if not is_func[row][c]:
                    grid[row][c] = data_bits[bit_idx] if bit_idx < len(data_bits) else 0
                    bit_idx += 1
        up = not up
        col -= 2

    # Format info (ECC Level M = 00, mask 0..7)
    def write_format(m: list[list[int]], mask_id: int) -> None:
        fmt_data = (0b00 << 3) | mask_id
        rem = fmt_data << 10
        for i in range(4, -1, -1):
            if (rem >> (i + 10)) & 1:
                rem ^= 0b10100110111 << i
        bits15 = ((fmt_data << 10) | rem) ^ 0b101010000010010
        for i in range(6):
            val = (bits15 >> i) & 1
            m[8][size - 1 - i if i < 8 else 0] = val
        # Standard placement around top-left and edges
        coords1 = [(8, 0), (8, 1), (8, 2), (8, 3), (8, 4), (8, 5), (8, 7), (8, 8),
                   (7, 8), (5, 8), (4, 8), (3, 8), (2, 8), (1, 8), (0, 8)]
        coords2 = [(size - 1, 8), (size - 2, 8), (size - 3, 8), (size - 4, 8),
                   (size - 5, 8), (size - 6, 8), (size - 7, 8),
                   (8, size - 8), (8, size - 7), (8, size - 6), (8, size - 5),
                   (8, size - 4), (8, size - 3), (8, size - 2), (8, size - 1)]
        for idx_b in range(15):
            bit = (bits15 >> (14 - idx_b)) & 1
            r1, c1 = coords1[idx_b]
            r2, c2 = coords2[idx_b]
            m[r1][c1] = bit
            m[r2][c2] = bit

    masks = [
        lambda r, c: (r + c) % 2 == 0,
        lambda r, c: r % 2 == 0,
        lambda r, c: c % 3 == 0,
        lambda r, c: (r + c) % 3 == 0,
        lambda r, c: ((r // 2) + (c // 3)) % 2 == 0,
        lambda r, c: ((r * c) % 2 + (r * c) % 3) == 0,
        lambda r, c: (((r * c) % 2 + (r * c) % 3) % 2) == 0,
        lambda r, c: (((r + c) % 2 + (r * c) % 3) % 2) == 0,
    ]

    best_mask = 0
    best_score = 10**9
    best_grid = grid
    for m_id, m_fn in enumerate(masks):
        cand = [row[:] for row in grid]
        for r in range(size):
            for c in range(size):
                if not is_func[r][c] and m_fn(r, c):
                    cand[r][c] ^= 1
        write_format(cand, m_id)
        # Simple balance + run-length penalty
        dark = sum(sum(row) for row in cand)
        pct = abs(dark * 100 / (size * size) - 50)
        score = int(pct * 2)
        for r in range(size):
            run = 1
            for c in range(1, size):
                if cand[r][c] == cand[r][c - 1]:
                    run += 1
                    if run == 5:
                        score += 3
                    elif run > 5:
                        score += 1
                else:
                    run = 1
        if score < best_score:
            best_score = score
            best_mask = m_id
            best_grid = cand

    return best_grid


def render_qr_svg(value: str, size_px: int = 84, show_text: bool = False) -> str:
    """Render a crisp, scannable square QR Code as an inline SVG."""
    text = str(value or "").strip()
    if not text:
        return ""

    matrix = _encode_qr_matrix(text)
    n = len(matrix)
    quiet = 2
    total = n + quiet * 2

    rects = []
    for r, row in enumerate(matrix):
        for c, val in enumerate(row):
            if val:
                rects.append(f'<rect x="{c + quiet}" y="{r + quiet}" width="1" height="1"/>')

    text_html = ""
    if show_text:
        safe_text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        text_html = (
            f'<div style="margin-top:4px;font-family:monospace;font-size:11px;'
            f'font-weight:700;letter-spacing:0.04em;color:var(--db-text, #181022);">{safe_text}</div>'
        )

    svg = (
        f'<div style="display:inline-flex;flex-direction:column;align-items:center;line-height:1;">'
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total} {total}" '
        f'width="{size_px}" height="{size_px}" shape-rendering="crispEdges" role="img" aria-label="QR Code {text}" '
        f'style="display:block;background:#ffffff;border-radius:6px;padding:3px;border:1px solid var(--db-border, #e7e0ee);">'
        f'<rect width="{total}" height="{total}" fill="#ffffff"/>'
        f'<g fill="#181022">{"".join(rects)}</g>'
        f'</svg>{text_html}</div>'
    )
    return mark_safe(svg)


def render_code128_svg(value: str, height: int = 38, bar_width: float = 1.4, show_text: bool = False) -> str:
    """Backwards-compatible alias that renders the square QR code."""
    return render_qr_svg(value, size_px=max(44, height * 2), show_text=show_text)
