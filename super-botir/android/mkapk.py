"""Minimal APK packer: binary AndroidManifest (AXML), resources.arsc for one icon, aligned zip."""
import struct, sys, zipfile, pathlib

NS = "http://schemas.android.com/apk/res/android"
ATTR = {"label": 0x01010001, "icon": 0x01010002, "name": 0x01010003, "exported": 0x01010010, "screenOrientation": 0x0101001e,
        "configChanges": 0x0101001f, "minSdkVersion": 0x0101020c, "versionCode": 0x0101021b, "versionName": 0x0101021c,
        "targetSdkVersion": 0x01010270, "allowBackup": 0x01010280, "hardwareAccelerated": 0x010102d3}
T_REF, T_STR, T_DEC, T_HEX, T_BOOL = 0x01, 0x03, 0x10, 0x11, 0x12
NONE = 0xFFFFFFFF


def string_pool(strings):
    data, offs = b"", []
    for s in strings:
        offs.append(len(data))
        u = s.encode("utf-16-le")
        assert len(u) // 2 < 0x8000
        data += struct.pack("<H", len(u) // 2) + u + b"\0\0"
    while len(data) % 4:
        data += b"\0"
    start = 28 + 4 * len(strings)
    return struct.pack("<HHIIIIII", 1, 28, start + len(data), len(strings), 0, 0, start, 0) + b"".join(struct.pack("<I", o) for o in offs) + data


def axml(root):
    """root = (tag, [(android_attr_or_plain_name, type, value)], [children])"""
    attr_names, other = [], []
    def walk(el):
        tag, attrs, kids = el
        for n, _, v in attrs:
            if n in ATTR:
                if n not in attr_names: attr_names.append(n)
            elif n not in other: other.append(n)
            if isinstance(v, str) and v not in other: other.append(v)
        if tag not in other: other.append(tag)
        for k in kids: walk(k)
    walk(root)
    for s in ["android", NS]:
        if s not in other: other.append(s)
    pool = attr_names + [s for s in other if s not in attr_names]
    idx = {s: i for i, s in enumerate(pool)}
    out = [string_pool(pool)]
    rmap = b"".join(struct.pack("<I", ATTR[n]) for n in attr_names)
    out.append(struct.pack("<HHI", 0x0180, 8, 8 + len(rmap)) + rmap)
    ns_node = lambda t: struct.pack("<HHIIIII", t, 16, 24, 1, NONE, idx["android"], idx[NS])
    out.append(ns_node(0x0100))
    line = [1]
    def emit(el):
        tag, attrs, kids = el
        def key(a):
            n = a[0]
            return (0, ATTR[n], "") if n in ATTR else (1, 0, n)
        recs = b""
        for n, t, v in sorted(attrs, key=key):
            ns = idx[NS] if n in ATTR else NONE
            if t == T_STR:
                raw, data = idx[v], idx[v]
            else:
                raw, data = NONE, (0xFFFFFFFF if v is True else 0 if v is False else v)
            recs += struct.pack("<IIIHBBI", ns, idx[n], raw, 8, 0, t, data)
        body = struct.pack("<IIHHHHHH", NONE, idx[tag], 20, 20, len(attrs), 0, 0, 0) + recs
        out.append(struct.pack("<HHIII", 0x0102, 16, 16 + len(body), line[0], NONE) + body)
        line[0] += 1
        for k in kids: emit(k)
        out.append(struct.pack("<HHIIIII", 0x0103, 16, 24, line[0], NONE, NONE, idx[tag]))
        line[0] += 1
    emit(root)
    out.append(ns_node(0x0101))
    body = b"".join(out)
    return struct.pack("<HHI", 0x0003, 8, 8 + len(body)) + body


def arsc(package, icon_path):
    gpool = string_pool([icon_path])
    tpool, kpool = string_pool(["mipmap"]), string_pool(["ic_launcher"])
    spec = struct.pack("<HHIBBHI", 0x0202, 16, 16 + 4, 1, 0, 0, 1) + struct.pack("<I", 0x100)
    config = bytearray(64)
    struct.pack_into("<I", config, 0, 64)
    struct.pack_into("<H", config, 14, 640)   # density xxxhdpi
    struct.pack_into("<H", config, 24, 4)     # sdkVersion v4
    head = 20 + 64
    entry = struct.pack("<HHI", 8, 0, 0) + struct.pack("<HBBI", 8, 0, T_STR, 0)
    typ = struct.pack("<HHIBBHII", 0x0201, head, head + 4 + len(entry), 1, 0, 0, 1, head + 4) + bytes(config) + struct.pack("<I", 0) + entry
    name = package.encode("utf-16-le").ljust(256, b"\0")
    pkg_head = 288
    pkg_body = tpool + kpool + spec + typ
    pkg = struct.pack("<HHII", 0x0200, pkg_head, pkg_head + len(pkg_body), 0x7f) + name + struct.pack("<IIIII", pkg_head, 1, pkg_head + len(tpool), 1, 0) + pkg_body
    body = gpool + pkg
    return struct.pack("<HHII", 0x0002, 12, 12 + len(body), 1) + body


def write_zip(path, entries):
    """entries: list of (name, bytes, stored)"""
    with zipfile.ZipFile(path, "w") as z:
        for name, data, stored in entries:
            zi = zipfile.ZipInfo(name, date_time=(2026, 12, 13, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_STORED if stored else zipfile.ZIP_DEFLATED
            zi.create_system = 0
            if stored:
                off = z.fp.tell()
                base = off + 30 + len(name.encode()) + 6
                pad = (-base) % 4
                zi.extra = struct.pack("<HHH", 0xD935, 2 + pad, 4) + b"\0" * pad
            z.writestr(zi, data)


if __name__ == "__main__":
    out, dex, html, icon, fonts = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:]
    PKG, ICON = "uz.superbotir.oyin", "res/mipmap-xxxhdpi-v4/ic_launcher.png"
    A = lambda n, t, v: (n, t, v)
    manifest = ("manifest", [A("versionCode", T_DEC, 1), A("versionName", T_STR, "1.0"), A("package", T_STR, PKG)], [
        ("uses-sdk", [A("minSdkVersion", T_DEC, 24), A("targetSdkVersion", T_DEC, 34)], []),
        ("uses-permission", [A("name", T_STR, "android.permission.INTERNET")], []),
        ("application", [A("label", T_STR, "Super Botir"), A("icon", T_REF, 0x7f010000), A("allowBackup", T_BOOL, True), A("hardwareAccelerated", T_BOOL, True)], [
            ("activity", [A("name", T_STR, PKG + ".MainActivity"), A("exported", T_BOOL, True), A("screenOrientation", T_DEC, 1), A("configChanges", T_HEX, 0x40001FB0)], [
                ("intent-filter", [], [
                    ("action", [A("name", T_STR, "android.intent.action.MAIN")], []),
                    ("category", [A("name", T_STR, "android.intent.category.LAUNCHER")], []),
                ]),
            ]),
        ]),
    ])
    entries = [("AndroidManifest.xml", axml(manifest), False), ("classes.dex", pathlib.Path(dex).read_bytes(), False),
               ("resources.arsc", arsc(PKG, ICON), True), (ICON, pathlib.Path(icon).read_bytes(), True),
               ("assets/index.html", pathlib.Path(html).read_bytes(), False)]
    entries += [("assets/fonts/" + pathlib.Path(f).name, pathlib.Path(f).read_bytes(), True) for f in fonts]
    write_zip(out, entries)
    print("unsigned apk:", out, pathlib.Path(out).stat().st_size, "bytes")
