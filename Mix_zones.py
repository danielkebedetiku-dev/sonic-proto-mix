import os, shutil, struct

print("=== SONIC 1-3 ULTIMATE PROTOTYPE MIXER (MED ALL PROTOTYPMUSIK) ===")

# 1. Konvertera Simon Wai okomprimerade layouter (128x128) till S3K-format
def convert_s2_layout_to_s3(fg_path, bg_path, out_path):
    if not os.path.exists(fg_path):
        return False
    with open(fg_path, "rb") as f:
        fg_data = f.read()
    bg_data = b"\x00" * len(fg_data)
    if os.path.exists(bg_path):
        with open(bg_path, "rb") as f:
            bg_data = f.read()

    header = struct.pack(">HHHH", 0x0080, 0x0010, 0x0080, 0x0010)
    row_pointers = bytearray()
    body = bytearray()
    base_offset = 8 + (16 * 4)

    for row in range(16):
        fg_row = fg_data[row*128 : (row+1)*128].ljust(128, b"\x00")
        bg_row = bg_data[row*128 : (row+1)*128].ljust(128, b"\x00")
        fg_ptr = base_offset + len(body)
        body.extend(fg_row)
        bg_ptr = base_offset + len(body)
        body.extend(bg_row)
        row_pointers.extend(struct.pack(">HH", fg_ptr, bg_ptr))

    with open(out_path, "wb") as f:
        f.write(header + row_pointers + body)
    return True

# 2. Konvertera Sonic 1 Proto 256x256-layouter -> Sonic 3 128x128-format
def convert_s1_layout_to_s3(s1_fg_path, out_path):
    if not os.path.exists(s1_fg_path):
        return False
    with open(s1_fg_path, "rb") as f:
        raw = f.read()
    if len(raw) < 3:
        return False
    w, h = raw[0], raw[1]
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
                fg_rows[r256*2][c256*2 + 1] = (base_c + 1) & 0xFF
                fg_rows[r256*2 + 1][c256*2] = (base_c + 2) & 0xFF
                fg_rows[r256*2 + 1][c256*2 + 1] = (base_c + 3) & 0xFF

    header = struct.pack(">HHHH", s3_w, s3_h, s3_w, s3_h)
    row_pointers = bytearray()
    body = bytearray()
    base_offset = 8 + (s3_h * 4)

    for row in range(s3_h):
        fg_ptr = base_offset + len(body)
        body.extend(fg_rows[row])
        bg_ptr = base_offset + len(body)
        body.extend(bg_rows[row])
        row_pointers.extend(struct.pack(">HH", fg_ptr, bg_ptr))

    with open(out_path, "wb") as f:
        f.write(header + row_pointers + body)
    return True

# 3. Lägg in ALL PROTOTYPMUSIK (Sonic 3 1103 + Simon Wai + Sonic 1 Proto)
# A) Byt ut S3-musikfilerna mot de autentiska 1103-prototyplåtarna (inkl. tidiga IceCap, CNZ & LBZ)
s3_sound_src = "s3_proto/Sound"
s3_sound_dst = "base/Sound"
if os.path.exists(s3_sound_src) and os.path.exists(s3_sound_dst):
    for root, dirs, files in os.walk(s3_sound_src):
        rel = os.path.relpath(root, s3_sound_src)
        target_dir = os.path.join(s3_sound_dst, rel) if rel != "." else s3_sound_dst
        for f in files:
            s_f = os.path.join(root, f)
            d_f = os.path.join(target_dir, f)
            if os.path.exists(d_f):
                shutil.copy2(s_f, d_f)
    print("[OK] Sonic 3 1103 Prototyp-musik inlagd!")

# B) Kopiera in samtliga SMPS-musikfiler från Simon Wai & Sonic 1 Proto till base/Sound/Music/
os.makedirs("base/Sound/Music/Proto_Extra", exist_ok=True)
for extra_src, prefix in [("s2_wai/sound/music", "s2_"), ("s1_proto/sound/music", "s1_")]:
    if not os.path.exists(extra_src):
        extra_src = extra_src.replace("sound/music", "Sound/Music")
    if os.path.exists(extra_src):
        for f in os.listdir(extra_src):
            s_f = os.path.join(extra_src, f)
            if os.path.isfile(s_f):
                shutil.copy2(s_f, f"base/Sound/Music/Proto_Extra/{prefix}{f}")
        print(f"[OK] Extra prototypmusik kopierad från {extra_src}!")

# 4. Kopiera in Sonic 3 1103 Prototype-sprites & färgpalett för Sonic (behåller skdisasm Insta-Shield!)
sonic_art_files = [
    ("s3_proto/General/Sprites/Sonic/Art - Sonic.bin", "base/General/Sprites/Sonic/Art - Sonic.bin"),
    ("s3_proto/General/Sprites/Sonic/Map - Sonic.bin", "base/General/Sprites/Sonic/Map - Sonic.bin"),
    ("s3_proto/General/Sprites/Sonic/DPLC - Sonic.bin", "base/General/Sprites/Sonic/DPLC - Sonic.bin"),
    ("s3_proto/General/Sprites/Sonic/Pal - Sonic.bin", "base/General/Sprites/Sonic/Pal - Sonic.bin"),
    ("s3_proto/Levels/AIZ/Palettes/Sonic.bin", "base/Levels/AIZ/Palettes/Sonic.bin"),
]
for s_art, d_art in sonic_art_files:
    if os.path.exists(s_art) and os.path.exists(d_art):
        shutil.copy2(s_art, d_art)
        print(f"[OK] S3 Proto sprite-fil kopierad -> {d_art}")

# 5. Lägg in Sonic 3 Prototype-zoner + paletter
s3_proto_zones = ["AIZ", "HCZ", "MGZ", "CNZ", "ICZ", "LBZ", "FBZ", "LRZ"]
for z in s3_proto_zones:
    src = f"s3_proto/Levels/{z}"
    dst = f"base/Levels/{z}"
    if os.path.exists(src) and os.path.exists(dst):
        for root, dirs, files in os.walk(src):
            rel = os.path.relpath(root, src)
            target_dir = os.path.join(dst, rel) if rel != "." else dst
            for f in files:
                s_f = os.path.join(root, f)
                d_f = os.path.join(target_dir, f)
                if os.path.exists(d_f):
                    shutil.copy2(s_f, d_f)
        print(f"[OK] S3 Proto {z} inlagd!")

# 6. Lägg in Simon Wai-zonerna (CNZ, SOZ=OOZ, MHZ=NGHZ)
wai_map = [
    ("CNZ_1.bin", "CNZ_1_BG.bin", "base/Levels/CNZ/Level Layout - Act 1.bin"),
    ("CNZ_2.bin", "CNZ_2_BG.bin", "base/Levels/CNZ/Level Layout - Act 2.bin"),
    ("OOZ_1.bin", "OOZ_1_BG.bin", "base/Levels/SOZ/Level Layout - Act 1.bin"),
    ("OOZ_2.bin", "OOZ_2_BG.bin", "base/Levels/SOZ/Level Layout - Act 2.bin"),
    ("NGHZ_1.bin", "NGHZ_1_BG.bin", "base/Levels/MHZ/Level Layout - Act 1.bin"),
    ("NGHZ_2.bin", "NGHZ_2_BG.bin", "base/Levels/MHZ/Level Layout - Act 2.bin"),
]
for fg, bg, dst in wai_map:
    if convert_s2_layout_to_s3(f"s2_wai/level/layout/{fg}", f"s2_wai/level/layout/{bg}", dst):
        print(f"[OK] Simon Wai {fg} -> {dst}")

# 7. Lägg in Sonic 1 Proto-zonerna (GHZ, MZ, SYZ/Sparkling, SLZ)
s1_base = "s1_proto/levels" if os.path.exists("s1_proto/levels") else "s1_proto/Levels"
s1_map = [
    ("ghz1.bin", "base/Levels/FBZ/Level Layout - Act 1.bin"),
    ("ghz2.bin", "base/Levels/FBZ/Level Layout - Act 2.bin"),
    ("mz1.bin",  "base/Levels/LRZ/Level Layout - Act 1.bin"),
    ("mz2.bin",  "base/Levels/LRZ/Level Layout - Act 2.bin"),
    ("syz1.bin", "base/Levels/SSZ/Level Layout - Act 1.bin"),
    ("syz2.bin", "base/Levels/SSZ/Level Layout - Act 2.bin"),
    ("slz1.bin", "base/Levels/DEZ/Level Layout - Act 1.bin"),
    ("slz2.bin", "base/Levels/DEZ/Level Layout - Act 2.bin"),
]
for src_name, dst in s1_map:
    if convert_s1_layout_to_s3(f"{s1_base}/{src_name}", dst):
        print(f"[OK] S1 Proto {src_name} -> {dst}")

# 8. Uppdatera sonic3k.asm: Starta i Casino Night (Simon Wai) + Lås upp Level Select direkt
asm_path = "base/sonic3k.asm"
if os.path.exists(asm_path):
    with open(asm_path, "r", encoding="latin-1") as f:
        code = f.read()

    code = code.replace("move.w\t#0,(Current_zone_and_act).w", "move.w\t#$0400,(Current_zone_and_act).w")
    code = code.replace("move.w\t#$0700,(Current_zone_and_act).w", "move.w\t#$0D00,(Current_zone_and_act).w")
    code = code.replace("tst.b\t(Level_select_flag).w", "move.b\t#1,(Level_select_flag).w\n\ttst.b\t(Level_select_flag).w")

    with open(asm_path, "w", encoding="latin-1") as f:
        f.write(code)
    print("[OK] All prototypmusik, S3 Proto-sprites, skdisasm Insta-Shield och zoner klara!")
