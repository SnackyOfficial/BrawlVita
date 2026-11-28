"""BrawlVita Performance mode: bake the animated "clip textures" of 3D scenes into still pictures.

Some scene materials (.scw, SC3D) use an animated 2D clip as their texture, written as "sc/effects.sc#128,128,tex_sign_glow_red". The game
rebuilds and redraws every one of them every frame, which costs the Vita most of its frame time on some maps (the arcade Gem Grab map: 5-6 fps,
57-62 fps with still textures). This module draws frame 0 of each such clip once, with the clip's own bitmap, matrix and colour transform,
into a PNG of the requested size, and writes a copy of the scene ("<name>_bvperf.scw") whose materials use those PNGs. The loader picks the
copy when graphics=performance. Everything is read from the user's own game files; nothing of the game is stored in BrawlVita.

Our own reader of the observed file formats: .sc = 'SC' header + LZMA (4-byte size); tags (u8 type, u32 length). .scw = SC3D chunks
(u32 big-endian length, 4-char type, data, CRC32 of type + data).
"""
import lzma
import os
import re
import struct
import zlib

from PIL import Image, ImageDraw

CLIP_REF = re.compile(rb"sc/[\w/]+\.sc#\d+,\d+,\w+")


# ---------------------------------------------------------------- .sc reading
def sc_decompress(b):
    if b[:2] != b"SC":
        raise ValueError("not an .sc file")
    ver = struct.unpack_from(">I", b, 2)[0]
    o = 6
    if ver >= 4:
        o += 4
    hl = struct.unpack_from(">I", b, o)[0]
    d = b[o + 4 + hl:]
    if d[:4] == b"SCLZ":
        raise ValueError("unsupported .sc compression")
    return lzma.decompress(d[:9] + b"\x00\x00\x00\x00" + d[9:], format=lzma.FORMAT_ALONE)


class ScFile:
    """Shapes, clips, matrices, colour transforms and export names of one .sc file (and its _tex.sc textures)."""

    def __init__(self, path):
        raw = sc_decompress(open(path, "rb").read())
        o = 12 + 5
        n = struct.unpack_from("<H", raw, o)[0]
        o += 2
        ids = struct.unpack_from("<%dH" % n, raw, o)
        o += 2 * n
        self.exports = {}
        for i in range(n):
            ln = raw[o]
            self.exports[raw[o + 1:o + 1 + ln].decode("utf-8", "replace")] = ids[i]
            o += 1 + ln
        self.shapes, self.clips, self.matrices, self.colors = {}, {}, [], []
        while o + 5 <= len(raw):
            tag = raw[o]
            ln = struct.unpack_from("<I", raw, o + 1)[0]
            d = raw[o + 5:o + 5 + ln]
            o += 5 + ln
            if tag == 0:
                break
            if tag in (2, 18):
                self._shape(tag, d)
            elif tag in (3, 10, 12, 14, 35, 49):
                self._clip(tag, d)
            elif tag == 8:
                a, b_, c, d_, tx, ty = struct.unpack_from("<6i", d, 0)
                self.matrices.append((a / 1024.0, b_ / 1024.0, c / 1024.0, d_ / 1024.0, tx / 20.0, ty / 20.0))
            elif tag == 9:
                ra, ga, ba, am, rm, gm, bm = d[:7]
                self.colors.append((rm / 255.0, gm / 255.0, bm / 255.0, am / 255.0, ra, ga, ba))
        self.textures = []
        tex = path[:-3] + "_tex.sc"
        if os.path.isfile(tex):
            self._textures(sc_decompress(open(tex, "rb").read()))

    def _shape(self, tag, d):
        sid = struct.unpack_from("<H", d, 0)[0]
        p = 4 + (2 if tag == 18 else 0)
        cmds = []
        while p + 5 <= len(d):
            st = d[p]
            sl = struct.unpack_from("<I", d, p + 1)[0]
            sd = d[p + 5:p + 5 + sl]
            p += 5 + sl
            if st == 0:
                break
            if st in (17, 22):
                tex, n = sd[0], sd[1]
                xy = struct.unpack_from("<%di" % (2 * n), sd, 2)
                uv = struct.unpack_from("<%dH" % (2 * n), sd, 2 + 8 * n)
                pts = [(xy[2 * k] / 20.0, xy[2 * k + 1] / 20.0) for k in range(n)]
                uvs = [(uv[2 * k] / 65535.0, uv[2 * k + 1] / 65535.0) for k in range(n)]
                cmds.append((tex, pts, uvs))
        self.shapes[sid] = cmds

    def _clip(self, tag, d):
        cid, fps, nfr = struct.unpack_from("<HBH", d, 0)
        p = 5
        nel = struct.unpack_from("<I", d, p)[0]
        p += 4
        elems = struct.unpack_from("<%dH" % (3 * nel), d, p)
        p += 6 * nel
        nb = struct.unpack_from("<H", d, p)[0]
        p += 2
        binds = list(struct.unpack_from("<%dH" % nb, d, p))
        p += 2 * nb
        if tag in (12, 35):
            p += nb   # blend modes
        for _ in range(nb):
            ln = d[p]
            p += 1
            if ln != 255:
                p += ln
        frames = []
        while p + 5 <= len(d):
            st = d[p]
            sl = struct.unpack_from("<I", d, p + 1)[0]
            sd = d[p + 5:p + 5 + sl]
            p += 5 + sl
            if st == 0:
                break
            if st == 11:
                frames.append(struct.unpack_from("<H", sd, 0)[0])
        first = [elems[3 * k:3 * k + 3] for k in range(frames[0] if frames else 0)]
        self.clips[cid] = (binds, first)

    def _textures(self, raw):
        o = 0
        while o + 5 <= len(raw):
            tag = raw[o]
            ln = struct.unpack_from("<I", raw, o + 1)[0]
            d = raw[o + 5:o + 5 + ln]
            o += 5 + ln
            if tag == 0:
                break
            if tag not in (1, 16, 19, 24, 27, 28, 29, 34):
                continue
            fmt = d[0]
            w, h = struct.unpack_from("<HH", d, 1)
            px = d[5:]
            self.textures.append(_decode_texture(fmt, w, h, px, tag in (27, 28, 29)))


def _decode_texture(fmt, w, h, px, tiled):
    if fmt == 0:
        bpp, img = 4, lambda b, ww, hh: Image.frombytes("RGBA", (ww, hh), b)
    elif fmt == 2:
        bpp, img = 2, lambda b, ww, hh: _from16(b, ww, hh, "4444")
    elif fmt == 3:
        bpp, img = 2, lambda b, ww, hh: _from16(b, ww, hh, "5551")
    elif fmt == 4:
        bpp, img = 2, lambda b, ww, hh: Image.frombytes("RGB", (ww, hh), b, "raw", "BGR;16").convert("RGBA")
    elif fmt == 6:
        bpp, img = 2, lambda b, ww, hh: Image.frombytes("LA", (ww, hh), b).convert("RGBA")
    elif fmt == 10:
        bpp, img = 1, lambda b, ww, hh: Image.frombytes("L", (ww, hh), b).convert("RGBA")
    else:
        return Image.new("RGBA", (max(1, w), max(1, h)))
    if not tiled:
        return img(px[:w * h * bpp], w, h)
    lin = bytearray(w * h * bpp)
    k = 0
    for ty in range(0, h, 32):
        for tx in range(0, w, 32):
            bw, bh = min(32, w - tx), min(32, h - ty)
            for y in range(bh):
                row = px[k:k + bw * bpp]
                k += bw * bpp
                s = ((ty + y) * w + tx) * bpp
                lin[s:s + bw * bpp] = row
    return img(bytes(lin), w, h)


def _from16(b, w, h, kind):
    out = bytearray(w * h * 4)
    for i in range(w * h):
        v = b[2 * i] | (b[2 * i + 1] << 8)
        if kind == "4444":
            r, g, bb, a = (v >> 12) * 17, ((v >> 8) & 15) * 17, ((v >> 4) & 15) * 17, (v & 15) * 17
        else:
            r, g, bb, a = ((v >> 11) & 31) * 255 // 31, ((v >> 6) & 31) * 255 // 31, ((v >> 1) & 31) * 255 // 31, 255 if v & 1 else 0
        out[4 * i:4 * i + 4] = bytes((r, g, bb, a))
    return Image.frombytes("RGBA", (w, h), bytes(out))


# ---------------------------------------------------------------- drawing frame 0
def _mul(m, n):
    """m applied after n (both (a, b, c, d, tx, ty) with x' = a x + c y + tx, y' = b x + d y + ty)."""
    a, b, c, d, tx, ty = m
    a2, b2, c2, d2, tx2, ty2 = n
    return (a * a2 + c * b2, b * a2 + d * b2, a * c2 + c * d2, b * c2 + d * d2, a * tx2 + c * ty2 + tx, b * tx2 + d * ty2 + ty)


def _cmul(c, k):
    return (c[0] * k[0], c[1] * k[1], c[2] * k[2], c[3] * k[3], c[4] * k[0] + k[4], c[5] * k[1] + k[5], c[6] * k[2] + k[6])


def _collect(sc, cid, m, col, out, depth=0):
    if depth > 12:
        return
    if cid in sc.shapes:
        for tex, pts, uvs in sc.shapes[cid]:
            tp = [(m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]) for x, y in pts]
            out.append((tex, tp, uvs, col))
        return
    clip = sc.clips.get(cid)
    if not clip:
        return
    binds, first = clip
    for bi, mi, ci in first:
        if bi >= len(binds):
            continue
        m2 = _mul(m, sc.matrices[mi]) if mi != 0xffff and mi < len(sc.matrices) else m
        c2 = _cmul(sc.colors[ci], col) if ci != 0xffff and ci < len(sc.colors) else col
        _collect(sc, binds[bi], m2, c2, out, depth + 1)


def bake_clip(sc, export, w, h, ss=4):
    """Frame 0 of the clip `export`, fitted to a w x h picture (the clip's bounds fill the picture). Returns an RGBA image."""
    cid = sc.exports.get(export)
    if cid is None:
        return None
    polys = []
    _collect(sc, cid, (1, 0, 0, 1, 0, 0), (1, 1, 1, 1, 0, 0, 0), polys)
    if not polys:
        return Image.new("RGBA", (w, h))
    xs = [x for p in polys for x, _ in p[1]]
    ys = [y for p in polys for _, y in p[1]]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    W, H = w * ss, h * ss
    sx, sy = W / max(1e-6, x1 - x0), H / max(1e-6, y1 - y0)
    canvas = Image.new("RGBA", (W, H))
    for tex, pts, uvs, col in polys:
        if tex >= len(sc.textures):
            continue
        t = sc.textures[tex]
        cp = [((x - x0) * sx, (y - y0) * sy) for x, y in pts]
        tp = [(u * t.width, v * t.height) for u, v in uvs]
        for k in range(1, len(cp) - 1):
            tri_c = (cp[0], cp[k], cp[k + 1])
            tri_t = (tp[0], tp[k], tp[k + 1])
            aff = _affine(tri_c, tri_t)
            if aff is None:
                continue
            layer = t.transform((W, H), Image.AFFINE, aff, resample=Image.BILINEAR)
            layer = _colour(layer, col)
            mask = Image.new("L", (W, H), 0)
            ImageDraw.Draw(mask).polygon([tuple(p) for p in tri_c], fill=255)
            a = layer.getchannel("A")
            layer.putalpha(Image.composite(a, Image.new("L", (W, H), 0), mask))
            canvas = Image.alpha_composite(canvas, layer)
    return canvas.resize((w, h), Image.LANCZOS) if ss > 1 else canvas


def _affine(dst, src):
    """Coefficients (a, b, c, d, e, f) with src = (a x + b y + c, d x + e y + f) for the 3 point pairs."""
    (x0, y0), (x1, y1), (x2, y2) = dst
    det = x0 * (y1 - y2) - y0 * (x1 - x2) + (x1 * y2 - x2 * y1)
    if abs(det) < 1e-9:
        return None
    res = []
    for idx in (0, 1):
        s0, s1, s2 = src[0][idx], src[1][idx], src[2][idx]
        a = (s0 * (y1 - y2) + s1 * (y2 - y0) + s2 * (y0 - y1)) / det
        b = (s0 * (x2 - x1) + s1 * (x0 - x2) + s2 * (x1 - x0)) / det
        c = (s0 * (x1 * y2 - x2 * y1) + s1 * (x2 * y0 - x0 * y2) + s2 * (x0 * y1 - x1 * y0)) / det
        res += [a, b, c]
    return tuple(res)


def _colour(img, col):
    rm, gm, bm, am, ra, ga, ba = col
    if col == (1, 1, 1, 1, 0, 0, 0):
        return img
    r, g, b, a = img.split()
    r = r.point(lambda v: max(0, min(255, int(v * rm + ra))))
    g = g.point(lambda v: max(0, min(255, int(v * gm + ga))))
    b = b.point(lambda v: max(0, min(255, int(v * bm + ba))))
    a = a.point(lambda v: max(0, min(255, int(v * am))))
    return Image.merge("RGBA", (r, g, b, a))


# ---------------------------------------------------------------- scenes
def scene_clip_refs(scw_bytes):
    return sorted(set(m.decode() for m in CLIP_REF.findall(scw_bytes)))


def rewrite_scene(scw_bytes, mapping):
    """Copy of an SC3D scene with each clip reference in MATE chunks replaced by mapping[ref] (u16-length-prefixed strings)."""
    out = bytearray(scw_bytes[:4])
    o = 4
    while o + 8 <= len(scw_bytes):
        ln = struct.unpack_from(">I", scw_bytes, o)[0]
        tag = scw_bytes[o + 4:o + 8]
        d = scw_bytes[o + 8:o + 8 + ln]
        o += 12 + ln
        if tag == b"MATE":
            nd = bytearray()
            i = 0
            while i < len(d):
                if i + 2 <= len(d):
                    n = struct.unpack_from(">H", d, i)[0]
                    s = bytes(d[i + 2:i + 2 + n])
                    if 6 < n < 160 and s.decode("latin1") in mapping and CLIP_REF.fullmatch(s):
                        rep = mapping[s.decode("latin1")].encode()
                        nd += struct.pack(">H", len(rep)) + rep
                        i += 2 + n
                        continue
                nd.append(d[i])
                i += 1
            d = bytes(nd)
        out += struct.pack(">I", len(d)) + tag + d + struct.pack(">I", zlib.crc32(tag + d) & 0xffffffff)
        if tag == b"WEND":
            break
    return bytes(out)


def bake_assets(assets_dir, log=print):
    """For every sc3d/*.scw with clip textures: PNGs sc3d/bv_clip_<export>_<w>x<h>.png and the copy sc3d/<name>_bvperf.scw. Returns counts."""
    sc3d = os.path.join(assets_dir, "sc3d")
    scenes = [f for f in sorted(os.listdir(sc3d)) if f.endswith(".scw") and not f.endswith("_bvperf.scw")]
    cache, done, pics = {}, 0, 0
    for f in scenes:
        b = open(os.path.join(sc3d, f), "rb").read()
        if b[:4] != b"SC3D":
            continue
        refs = scene_clip_refs(b)
        if not refs:
            continue
        mapping = {}
        for ref in refs:
            path, rest = ref.split("#", 1)
            w, h, export = rest.split(",", 2)
            out = "sc3d/bv_clip_%s_%sx%s.png" % (export, w, h)
            dst = os.path.join(assets_dir, out.replace("/", os.sep))
            if not os.path.isfile(dst):
                if path not in cache:
                    try:
                        cache[path] = ScFile(os.path.join(assets_dir, path.replace("/", os.sep)))
                    except Exception as e:   # a missing / unreadable .sc: keep the animated clip for this material
                        log("  %s: cannot read %s (%s)" % (f, path, e))
                        cache[path] = None
                if cache[path] is None:
                    continue
                img = bake_clip(cache[path], export, int(w), int(h))
                if img is None:
                    continue
                img.save(dst)
                pics += 1
            mapping[ref] = out
        if mapping:
            open(os.path.join(sc3d, f[:-4] + "_bvperf.scw"), "wb").write(rewrite_scene(b, mapping))
            done += 1
    log("Performance mode: %d scenes with still clip textures, %d pictures drawn" % (done, pics))
    return done, pics
