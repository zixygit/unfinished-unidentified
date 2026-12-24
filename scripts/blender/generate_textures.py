"""Generate seamless tileable dark-gothic PBR texture sets (Albedo, Roughness, Normal).

Uses pure numpy + Pillow with periodic fBM, ridged noise, and cellular crack fields
so every texture tiles seamlessly and exports cleanly inside glTF 2.0 (.glb) assets.
"""

import os
import struct
import zlib
import numpy as np

OUT_DIR = "C:/Users/CLICK/Desktop/project work/anti/assets/models/textures"
SIZE = 512


def _write_png(path: str, arr: np.ndarray) -> None:
    """Minimal PNG writer using stdlib zlib/struct (supports RGB and L uint8 arrays)."""
    h, w = arr.shape[:2]
    if arr.ndim == 2:
        color_type = 0
        raw_rows = [b"\x00" + arr[y].tobytes() for y in range(h)]
    else:
        color_type = 2
        raw_rows = [b"\x00" + arr[y].tobytes() for y in range(h)]
    raw = b"".join(raw_rows)

    def chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, color_type, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def _periodic_noise(h: int, w: int, freq: int, rng: np.random.Generator) -> np.ndarray:
    grid = rng.random((freq, freq), dtype=np.float32)
    yy = np.linspace(0, freq, h, endpoint=False, dtype=np.float32)
    xx = np.linspace(0, freq, w, endpoint=False, dtype=np.float32)
    yi = np.floor(yy).astype(np.int32)
    xi = np.floor(xx).astype(np.int32)
    yf = yy - yi
    xf = xx - xi
    # Smoothstep
    yf = yf * yf * (3.0 - 2.0 * yf)
    xf = xf * xf * (3.0 - 2.0 * xf)
    y0 = yi % freq
    y1 = (yi + 1) % freq
    x0 = xi % freq
    x1 = (xi + 1) % freq
    v00 = grid[np.ix_(y0, x0)]
    v10 = grid[np.ix_(y0, x1)]
    v01 = grid[np.ix_(y1, x0)]
    v11 = grid[np.ix_(y1, x1)]
    top = v00 * (1.0 - xf[None, :]) + v10 * xf[None, :]
    bot = v01 * (1.0 - xf[None, :]) + v11 * xf[None, :]
    return top * (1.0 - yf[:, None]) + bot * yf[:, None]


def fbm(size: int, base_freq: int, octaves: int, seed: int, persistence: float = 0.52) -> np.ndarray:
    rng = np.random.default_rng(seed)
    acc = np.zeros((size, size), dtype=np.float32)
    amp = 1.0
    total = 0.0
    freq = base_freq
    for _ in range(octaves):
        acc += _periodic_noise(size, size, freq, rng) * amp
        total += amp
        amp *= persistence
        freq = min(size // 2, freq * 2)
    acc /= max(total, 1e-6)
    return (acc - acc.min()) / max(acc.max() - acc.min(), 1e-6)


def ridged(size: int, base_freq: int, octaves: int, seed: int) -> np.ndarray:
    n = fbm(size, base_freq, octaves, seed, 0.55)
    r = 1.0 - np.abs(n * 2.0 - 1.0)
    return np.power(np.clip(r, 0.0, 1.0), 2.4)


def cellular_cracks(size: int, num_pts: int, seed: int, sharpness: float = 36.0, warp_amp: float = 0.065) -> np.ndarray:
    """Domain-warped periodic Voronoi hairline cracks for organic stone, bone, and ember fissures."""
    rng = np.random.default_rng(seed)
    px = rng.random(num_pts, dtype=np.float32)
    py = rng.random(num_pts, dtype=np.float32)
    wx = (fbm(size, 5, 4, seed + 101) - 0.5) * warp_amp
    wy = (fbm(size, 5, 4, seed + 202) - 0.5) * warp_amp
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / float(size)
    xx = (xx + wx) % 1.0
    yy = (yy + wy) % 1.0
    d1 = np.full((size, size), 10.0, dtype=np.float32)
    d2 = np.full((size, size), 10.0, dtype=np.float32)
    for i in range(num_pts):
        dx = np.abs(xx - px[i])
        dx = np.minimum(dx, 1.0 - dx)
        dy = np.abs(yy - py[i])
        dy = np.minimum(dy, 1.0 - dy)
        dist = np.sqrt(dx * dx + dy * dy)
        m1 = dist < d1
        d2 = np.where(m1, d1, np.minimum(d2, dist))
        d1 = np.where(m1, dist, d1)
    edge = np.clip((d2 - d1) * sharpness, 0.0, 1.0)
    return 1.0 - np.power(edge, 0.55)


def height_to_normal(h: np.ndarray, strength: float = 3.2) -> np.ndarray:
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * strength
    dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * strength
    nx = -dx
    ny = dy  # OpenGL / glTF Y-up normal convention
    nz = np.ones_like(h)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-8
    rgb = np.stack([(nx / ln) * 0.5 + 0.5, (ny / ln) * 0.5 + 0.5, (nz / ln) * 0.5 + 0.5], axis=-1)
    return np.clip(rgb * 255.0, 0, 255).astype(np.uint8)


def lerp_rgb(c0, c1, t: np.ndarray) -> np.ndarray:
    t = np.clip(t, 0.0, 1.0)[..., None]
    a = np.array(c0, dtype=np.float32)
    b = np.array(c1, dtype=np.float32)
    return a * (1.0 - t) + b * t


def save_set(name: str, albedo: np.ndarray, rough: np.ndarray, height: np.ndarray, normal_strength: float = 3.0) -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    alb_u8 = np.clip(albedo * 255.0, 0, 255).astype(np.uint8)
    rgh_u8 = np.clip(rough * 255.0, 0, 255).astype(np.uint8)
    nrm_u8 = height_to_normal(height, normal_strength)
    _write_png(os.path.join(OUT_DIR, f"{name}_albedo.png"), alb_u8)
    _write_png(os.path.join(OUT_DIR, f"{name}_rough.png"), rgh_u8)
    _write_png(os.path.join(OUT_DIR, f"{name}_normal.png"), nrm_u8)
    print("Generated texture set:", name)


def build_all() -> None:
    # 1. Hammered rusted iron armor
    n1 = fbm(SIZE, 5, 5, 11)
    n2 = fbm(SIZE, 14, 4, 12)
    n3 = fbm(SIZE, 28, 3, 14)
    pit = np.clip((fbm(SIZE, 20, 3, 13) - 0.68) * 3.8, 0.0, 1.0)
    rust_mask = np.clip((n1 * 0.65 + n2 * 0.35 - 0.48) * 3.4, 0.0, 1.0)
    iron = lerp_rgb((0.17, 0.16, 0.15), (0.37, 0.33, 0.30), n2 * 0.7 + n3 * 0.3)
    iron = lerp_rgb(iron, (0.34, 0.145, 0.065), rust_mask * 0.88)
    iron *= (1.0 - pit[..., None] * 0.42)
    rough = np.clip(0.30 + rust_mask * 0.52 + n2 * 0.14, 0.18, 0.95)
    h = n2 * 0.55 + n3 * 0.25 - pit * 0.42 - rust_mask * 0.10
    save_set("rusted_iron", iron, rough, h, 3.8)

    # 2. Dark blackened iron / forged wrought iron
    d1 = fbm(SIZE, 8, 5, 21)
    d2 = ridged(SIZE, 6, 4, 22)
    col = lerp_rgb((0.06, 0.055, 0.055), (0.17, 0.155, 0.145), d1 * 0.75 + d2 * 0.25)
    rust_tiny = np.clip((d1 - 0.66) * 4.5, 0.0, 1.0)
    col = lerp_rgb(col, (0.24, 0.10, 0.05), rust_tiny * 0.6)
    save_set("dark_iron", col, np.clip(0.35 + d1 * 0.35 + rust_tiny * 0.28, 0.2, 0.92), d1 * 0.7 + d2 * 0.3, 3.2)

    # 3. Aged blade steel with scratches and dried gore flecks
    s1 = fbm(SIZE, 8, 5, 31)
    scratch = ridged(SIZE, 12, 4, 32)
    gore = np.clip((fbm(SIZE, 5, 4, 33) - 0.68) * 5.0, 0.0, 1.0)
    st = lerp_rgb((0.30, 0.29, 0.28), (0.56, 0.53, 0.50), s1 * 0.6 + scratch * 0.4)
    st = lerp_rgb(st, (0.24, 0.055, 0.045), gore * 0.72)
    save_set("blade_steel", st, np.clip(0.20 + s1 * 0.25 + gore * 0.42, 0.14, 0.88), s1 * 0.5 + scratch * 0.5, 2.8)

    # 4. Aged yellowed cracked bone / skull
    b1 = fbm(SIZE, 5, 5, 41)
    b_crk = cellular_cracks(SIZE, 12, 42, sharpness=58.0, warp_amp=0.09)
    b_mask = np.clip((fbm(SIZE, 3, 3, 44) - 0.38) * 3.0, 0.0, 1.0)
    b_crk = b_crk * b_mask
    b_pore = fbm(SIZE, 24, 3, 43)
    bone = lerp_rgb((0.54, 0.46, 0.35), (0.85, 0.79, 0.67), b1)
    bone = lerp_rgb(bone, (0.18, 0.13, 0.09), np.clip(b_crk * 0.92, 0.0, 0.88))
    bone *= (0.90 + b_pore[..., None] * 0.14)
    save_set("cracked_bone", bone, np.clip(0.42 + b_pore * 0.25 + b_crk * 0.35, 0.28, 0.95), b1 * 0.45 - b_crk * 0.7, 4.2)

    # 5. Weathered mossy gothic stone
    st1 = fbm(SIZE, 6, 5, 51)
    st2 = cellular_cracks(SIZE, 14, 52, sharpness=44.0, warp_amp=0.08)
    st_moss = np.clip((fbm(SIZE, 4, 4, 53) - 0.56) * 3.8, 0.0, 1.0)
    stone = lerp_rgb((0.18, 0.17, 0.16), (0.44, 0.41, 0.37), st1)
    stone = lerp_rgb(stone, (0.08, 0.075, 0.07), st2 * 0.75)
    stone = lerp_rgb(stone, (0.14, 0.23, 0.11), st_moss * 0.80)
    save_set("gothic_stone", stone, np.clip(0.68 + st1 * 0.22 + st_moss * 0.12, 0.52, 0.98), st1 * 0.55 - st2 * 0.52 + st_moss * 0.18, 4.5)

    # 6. Tattered crimson liturgical cloth
    yy, xx = np.mgrid[0:SIZE, 0:SIZE].astype(np.float32)
    weave = (np.sin(xx * 0.85) * 0.5 + 0.5) * 0.5 + (np.sin(yy * 0.85) * 0.5 + 0.5) * 0.5
    c1 = fbm(SIZE, 5, 5, 61)
    grime = np.clip((fbm(SIZE, 4, 4, 62) - 0.52) * 3.0, 0.0, 1.0)
    cloth = lerp_rgb((0.24, 0.045, 0.04), (0.50, 0.10, 0.08), c1)
    cloth = lerp_rgb(cloth, (0.09, 0.06, 0.05), grime * 0.65)
    cloth *= (0.86 + weave[..., None] * 0.22)
    save_set("crimson_cloth", cloth, np.clip(0.78 + grime * 0.18, 0.68, 0.98), weave * 0.4 + c1 * 0.6, 2.5)

    # 7. Ash-brown tattered cloak / grave shroud
    a1 = fbm(SIZE, 5, 5, 71)
    ag = np.clip((fbm(SIZE, 4, 4, 72) - 0.50) * 3.0, 0.0, 1.0)
    ash = lerp_rgb((0.14, 0.12, 0.10), (0.31, 0.26, 0.21), a1)
    ash = lerp_rgb(ash, (0.07, 0.06, 0.05), ag * 0.6)
    ash *= (0.85 + weave[..., None] * 0.24)
    save_set("ash_cloth", ash, np.clip(0.84 + a1 * 0.14, 0.72, 0.98), weave * 0.45 + a1 * 0.55, 2.8)

    # 8. Pale weathered ivory robe / priestly shroud
    i1 = fbm(SIZE, 5, 5, 81)
    istain = np.clip((fbm(SIZE, 4, 4, 82) - 0.54) * 3.2, 0.0, 1.0)
    ivory = lerp_rgb((0.52, 0.46, 0.37), (0.79, 0.73, 0.61), i1)
    ivory = lerp_rgb(ivory, (0.28, 0.22, 0.16), istain * 0.68)
    ivory *= (0.88 + weave[..., None] * 0.18)
    save_set("ivory_cloth", ivory, np.clip(0.78 + istain * 0.18, 0.65, 0.97), weave * 0.38 + i1 * 0.62, 2.4)

    # 9. Decayed bog / marsh stalker flesh
    m1 = fbm(SIZE, 6, 5, 91)
    m_vein = ridged(SIZE, 7, 4, 92)
    m_wet = np.clip((fbm(SIZE, 4, 4, 93) - 0.55) * 3.2, 0.0, 1.0)
    flesh = lerp_rgb((0.20, 0.20, 0.14), (0.48, 0.45, 0.33), m1)
    flesh = lerp_rgb(flesh, (0.14, 0.09, 0.07), m_vein * 0.72)
    flesh = lerp_rgb(flesh, (0.14, 0.20, 0.10), m_wet * 0.55)
    save_set("bog_flesh", flesh, np.clip(0.32 + (1.0 - m_wet) * 0.45 + m1 * 0.15, 0.18, 0.88), m1 * 0.6 - m_vein * 0.35, 3.8)

    # 10. Charred cinder martyr flesh (with organic glowing ember fissures)
    ch1 = fbm(SIZE, 7, 5, 101)
    ch_crk = cellular_cracks(SIZE, 16, 102, sharpness=48.0, warp_amp=0.10)
    ch_mask = np.clip((fbm(SIZE, 4, 3, 103) - 0.30) * 2.5, 0.0, 1.0)
    ember = np.power(np.clip(ch_crk * ch_mask * 1.25 - 0.12, 0.0, 1.0), 1.6)
    char = lerp_rgb((0.04, 0.035, 0.035), (0.18, 0.13, 0.11), ch1)
    char = lerp_rgb(char, (1.0, 0.38, 0.06), ember * 0.95)
    save_set("charred_flesh", char, np.clip(0.84 - ember * 0.48, 0.28, 0.96), ch1 * 0.55 - ch_crk * 0.55, 4.6)

    # 11. Aged dark oak wood
    wx = fbm(SIZE, 4, 5, 111)
    grain = np.sin((yy * 0.12 + wx * 10.0) * np.pi) * 0.5 + 0.5
    wood = lerp_rgb((0.11, 0.07, 0.045), (0.28, 0.18, 0.11), grain * 0.7 + wx * 0.3)
    save_set("dark_oak", wood, np.clip(0.66 + (1.0 - grain) * 0.24, 0.48, 0.94), grain * 0.6 + wx * 0.4, 3.2)

    # 12. Tarnished cathedral brass / gold
    g1 = fbm(SIZE, 7, 5, 121)
    patina = np.clip((fbm(SIZE, 5, 4, 122) - 0.62) * 3.8, 0.0, 1.0)
    gold = lerp_rgb((0.46, 0.34, 0.14), (0.82, 0.65, 0.28), g1)
    gold = lerp_rgb(gold, (0.18, 0.26, 0.20), patina * 0.52)
    save_set("tarnished_gold", gold, np.clip(0.24 + patina * 0.48 + g1 * 0.16, 0.16, 0.84), g1 * 0.7, 2.2)

    # 13. Pale spectral ectoplasm / drowned shroud
    sp1 = fbm(SIZE, 5, 5, 131)
    sp2 = ridged(SIZE, 6, 4, 132)
    spec = lerp_rgb((0.20, 0.36, 0.42), (0.68, 0.88, 0.94), sp1 * 0.65 + sp2 * 0.35)
    save_set("spectral_shroud", spec, np.clip(0.35 + sp1 * 0.35, 0.22, 0.80), sp1 * 0.6 + sp2 * 0.4, 2.6)

    # 14. Coagulated dried blood / crimson relic
    bl1 = fbm(SIZE, 6, 5, 141)
    bl2 = ridged(SIZE, 8, 4, 142)
    blood = lerp_rgb((0.18, 0.02, 0.02), (0.62, 0.06, 0.05), bl1 * 0.7 + bl2 * 0.3)
    save_set("crimson_blood", blood, np.clip(0.14 + (1.0 - bl1) * 0.25, 0.10, 0.50), bl1 * 0.5 + bl2 * 0.5, 2.8)

    # 15. Pale fungal spider chitin
    sk1 = fbm(SIZE, 6, 5, 151)
    sk_crk = cellular_cracks(SIZE, 20, 152)
    chitin = lerp_rgb((0.36, 0.34, 0.27), (0.74, 0.72, 0.58), sk1)
    chitin = lerp_rgb(chitin, (0.20, 0.24, 0.13), sk_crk * 0.72)
    save_set("pale_chitin", chitin, np.clip(0.28 + sk1 * 0.30, 0.20, 0.74), sk1 * 0.55 - sk_crk * 0.42, 3.8)

    # 16. Leather straps / dark hide
    l1 = fbm(SIZE, 10, 4, 161)
    l_crk = cellular_cracks(SIZE, 36, 162)
    leather = lerp_rgb((0.13, 0.075, 0.045), (0.28, 0.16, 0.09), l1)
    leather *= (1.0 - l_crk[..., None] * 0.28)
    save_set("aged_leather", leather, np.clip(0.55 + l1 * 0.25, 0.38, 0.88), l1 * 0.65 - l_crk * 0.30, 2.8)

    # 17. Dark gargoyle leathery wing membrane
    w1 = fbm(SIZE, 6, 5, 171)
    wv = ridged(SIZE, 9, 4, 172)
    wing = lerp_rgb((0.08, 0.06, 0.065), (0.26, 0.16, 0.15), w1 * 0.7 + wv * 0.3)
    save_set("bat_membrane", wing, np.clip(0.52 + w1 * 0.28, 0.35, 0.88), w1 * 0.45 + wv * 0.55, 3.4)


if __name__ == "__main__":
    build_all()
    print("ALL TEXTURES GENERATED:", OUT_DIR)
