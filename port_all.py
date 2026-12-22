import os, shutil, struct, subprocess

print("=== STARTAR KOMPLETT PORTNING (S1 PROTO + S2 WAI + S3 PROTO) ===")

# Hjälpfunktion: Komprimera binärdata till Kosinski / KosM med skdisasm:s egna verktyg
def compress_kos(in_path, out_path, moduled=False):
    tool = "base/build_tools/Linux-x86_64/koscmp"
    if os.path.exists(tool) and os.path.exists(in_path):
        args = [tool]
        if moduled:
            args.append("-m")
        args.extend([in_path, out_path])
        subprocess.run(args, check=False)

# 1. Konvertera Simon Wai okomprimerade layouter (128x128) + paletter -> S3K
def port_s2_wai_zone(wai_code, s3_target_code):
    for act in:
        fg = f"s2_wai/level/layout/{wai_code}_{act}.bin"
        bg = f"s2_wai/level/layout/{wai_code}_{act}_BG.bin"
        out = f"base/Levels/{s3_target_code}/Level Layout - Act {act}.bin"
        if os.path.exists(fg) and os.path.exists(out):
            with open(fg, "rb") as f:
                fg_data = f.read()
            bg_data = b"\x00" * len(fg_data)
            if os.path.exists(bg):
                with open(bg, "rb") as f:
                    bg_data = f.read()
            header = struct.pack(">HHHH", 0x0080, 0x0010, 0x0080, 0x0010)
            row_ptrs = bytearray()
            body = bytearray()
            base_off = 8 + (16 * 4)
            for row in range(16):
                f_row = fg_data[row*128:(row+1)*128].ljust(128, b"\x00")
                b_row = bg_data[row*128:(row+1)*128].ljust(128, b"\x00")
                fp = base_off + len(body)
                body.extend(f_row)
                bp = base_off + len(body)
                body.extend(b_row)
                row_ptrs.extend(struct.pack(">HH", fp, bp))
            with open(out, "wb") as f:
                f.write(header + row_ptrs + body)
            print(f"[OK] S2 Wai {wai_code} Act {act} -> {s3_target_code}")

    # Kopiera Simon Wai-paletten (96 bytes -> S3K 96 bytes)
    pal_src = f"s2_wai/art/palettes/{wai_code}.bin"
    if not os.path.exists(pal_src):
        pal_src = f"s2_wai/palette/{wai_code}.bin"
    pal_dst = f"base/Levels/{s3_target_code}/Palettes/1.bin"
    if os.path.exists(pal_src) and os.path.exists(pal_dst):
        with open(pal_src, "rb") as f:
            pdata = f.read()
        if len(pdata) >= 96:
            with open(pal_dst, "wb") as f:
                f.write(pdata[:96])
            print(f"[OK] S2 Wai palett för {wai_code} inlagd!")

# 2. Konvertera Sonic 1 Proto (Enigma/256x256 + Paletter) -> S3K (128x128)
def port_s1_proto_zone(s1_prefix, s1_pal_name, s3_target_code):
    # Leta upp layoutmapp i s1_proto oavsett versaler
    lvl_dir = next((d for d in ["s1_proto/levels", "s1_proto/Levels", "s1_proto/level"] if os.path.exists(d)), None)
    pal_dir = next((d for d in ["s1_proto/palette", "s1_proto/Palette", "s1_proto/Palettes"] if os.path.exists(d)), None)

    if lvl_dir:
        for act in:
            src_lvl = f"{lvl_dir}/{s1_prefix}{act}.bin"
            dst_lvl = f"base/Levels/{s3_target_code}/Level Layout - Act {act}.bin"
            if os.path.exists(src_lvl) and os.path.exists(dst_lvl):
                with open(src_lvl, "rb") as f:
                    raw = f.read()
                w = raw[0] if len(raw) > 2 else 64
                h = raw[1] if len(raw) > 2 else 8
                if w == 0 or w > 128: w = 64
                if h == 0 or h > 16: h = 8
                grid = raw[2:]
                s3_w, s3_h = 128, 16
                fg_rows = [bytearray(s3_w) for _ in range(s3_h)]
                bg_rows = [bytearray(s3_w) for _ in range(s3_h)]
                for r256 in range(min(h, 8)):
                    for c256 in range(min(w, 64)):
                        idx = r256 * w + c256
                        if idx < len(grid):
                            val = grid[idx] & 0x7F
                            base_c = (val * 4) & 0xFF
                            fg_rows[r256*2][c256*2] = base_c
                            fg_rows[r256*2][c256*2+1] = (base_c+1) & 0xFF
                            fg_rows[r256*2+1][c256*2] = (base_c+2) & 0xFF
                            fg_rows[r256*2+1][c256*2+1] = (base_c+3) & 0xFF
                header = struct.pack(">HHHH", s3_w, s3_h, s3_w, s3_h)
                row_ptrs = bytearray()
                body = bytearray()
                base_off = 8 + (s3_h * 4)
                for row in range(s3_h):
                    fp = base_off + len(body)
                    body.extend(fg_rows[row])
                    bp = base_off + len(body)
                    body.extend(bg_rows[row])
                    row_ptrs.extend(struct.pack(">HH", fp, bp))
                with open(dst_lvl, "wb") as f:
                    f.write(header + row_ptrs + body)
                print(f"[OK] S1 Proto {s1_prefix}{act} -> {s3_target_code} Act {act}")

    # Konvertera S1 palett (96 bytes) -> S3K palett (96 bytes)
    if pal_dir:
        for cand in [f"{pal_dir}/{s1_pal_name}.bin", f"{pal_dir}/{s1_prefix.upper()}.bin"]:
            dst_pal = f"base/Levels/{s3_target_code}/Palettes/1.bin"
            if os.path.exists(cand) and os.path.exists(dst_pal):
                with open(cand, "rb") as f:
                    pdata = f.read()
                if len(pdata) >= 96:
                    with open(dst_pal, "wb") as f:
                        f.write(pdata[:96])
                    print(f"[OK] S1 Proto palett ({s1_pal_name}) -> {s3_target_code}")
                break

# 3. Kör Sonic 3 1103 Proto-zoner, sprites & all prototypmusik
for z in ["AIZ", "HCZ", "MGZ", "CNZ", "ICZ", "LBZ"]:
    src, dst = f"s3_proto/Levels/{z}", f"base/Levels/{z}"
    if os.path.exists(src) and os.path.exists(dst):
        for root, dirs, files in os.walk(src):
            rel = os.path.relpath(root, src)
            tdir = os.path.join(dst, rel) if rel != "." else dst
            for f in files:
                sf, df = os.path.join(root, f), os.path.join(tdir, f)
                if os.path.exists(df):
                    shutil.copy2(sf, df)
        print(f"[OK] S3 Proto {z} inlagd!")

# Kopiera S3 Proto Sonic-sprites (behåller skdisasm Insta-Shield!)
for sa, da in [
    ("s3_proto/General/Sprites/Sonic/Art - Sonic.bin", "base/General/Sprites/Sonic/Art - Sonic.bin"),
    ("s3_proto/General/Sprites/Sonic/Map - Sonic.bin", "base/General/Sprites/Sonic/Map - Sonic.bin"),
    ("s3_proto/General/Sprites/Sonic/DPLC - Sonic.bin", "base/General/Sprites/Sonic/DPLC - Sonic.bin"),
    ("s3_proto/General/Sprites/Sonic/Pal - Sonic.bin", "base/General/Sprites/Sonic/Pal - Sonic.bin"),
]:
    if os.path.exists(sa) and os.path.exists(da):
        shutil.copy2(sa, da)

# Kopiera S3 1103 prototypmusik + extralåtar från S2 Wai & S1 Proto
if os.path.exists("s3_proto/Sound") and os.path.exists("base/Sound"):
    for root, dirs, files in os.walk("s3_proto/Sound"):
        rel = os.path.relpath(root, "s3_proto/Sound")
        tdir = os.path.join("base/Sound", rel) if rel != "." else "base/Sound"
        for f in files:
            sf, df = os.path.join(root, f), os.path.join(tdir, f)
            if os.path.exists(df):
                shutil.copy2(sf, df)
    print("[OK] S3 1103 Prototypmusik inlagd!")

# 4. Kör konverteringarna för S2 Simon Wai & S1 Proto-zonerna
port_s2_wai_zone("CNZ", "CNZ")   # Casino Night (Simon Wai)
port_s2_wai_zone("OOZ", "SOZ")   # Oil Ocean (Simon Wai)
port_s2_wai_zone("NGHZ", "MHZ")  # Neo Green Hill (Simon Wai)

port_s1_proto_zone("ghz", "Green Hill Zone", "FBZ")    # Green Hill (S1 Proto)
port_s1_proto_zone("mz",  "Marble Zone", "LRZ")        # Marble Zone UFO (S1 Proto)
port_s1_proto_zone("syz", "Spring Yard Zone", "SSZ")   # Sparkling Zone (S1 Proto)
port_s1_proto_zone("slz", "Star Light Zone", "DEZ")    # Star Light (S1 Proto)

# 5. Uppdatera sonic3k.asm (Starta i Casino Night + Lås upp Level Select)
asm_path = "base/sonic3k.asm"
if os.path.exists(asm_path):
    with open(asm_path, "r", encoding="latin-1") as f:
        code = f.read()
    code = code.replace("move.w\t#0,(Current_zone_and_act).w", "move.w\t#$0400,(Current_zone_and_act).w")
    code = code.replace("move.w\t#$0700,(Current_zone_and_act).w", "move.w\t#$0D00,(Current_zone_and_act).w")
    code = code.replace("tst.b\t(Level_select_flag).w", "move.b\t#1,(Level_select_flag).w\n\ttst.b\t(Level_select_flag).w")
    with open(asm_path, "w", encoding="latin-1") as f:
        f.write(code)
    print("[OK] Alla 3 prototyper konverterade och ihopbyggda!")
