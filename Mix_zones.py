import os, shutil, struct

print("=== SONIC 1-3 PROTOTYPE MIXER ===")

# 1. Konvertera Simon Wai okomprimerade banlayouter (2050 bytes) till S3K-layoutformat
def convert_s2_layout_to_s3(fg_path, bg_path, out_path):
    if not os.path.exists(fg_path):
        return False
    with open(fg_path, "rb") as f:
        fg_data = f.read()
    bg_data = b"\x00" * len(fg_data)
    if os.path.exists(bg_path):
        with open(bg_path, "rb") as f:
            bg_data = f.read()

    # S3K Layout Header (8 bytes): FG bredd/höjd ($0080 x $0010), BG bredd/höjd ($0080 x $0010)
    header = struct.pack(">HHHH", 0x0080, 0x0010, 0x0080, 0x0010)
    # Pekartabell för 16 rader (FG + BG)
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

# 2. Ersätt Sonic 3-zonerna med 1103-prototypversionerna
s3_proto_zones = ["AIZ", "HCZ", "MGZ", "CNZ", "ICZ", "LBZ"]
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

# 3. Lägg in Simon Wai-layouter på sina zon-platser (CNZ, OOZ -> SOZ-plats, NGHZ -> MHZ-plats)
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
        print(f"[OK] Simon Wai {fg} konverterad -> {dst}!")

# 4. Sätt Random Zone-ordning och kapa bort oönskade S3K-slutbanor i sonic3k.asm
asm_path = "base/sonic3k.asm"
if os.path.exists(asm_path):
    with open(asm_path, "r", encoding="latin-1") as f:
        code = f.read()

    # Starta New Game direkt i Casino Night Zone (Simon Wai Proto) ($0400)
    code = code.replace("move.w\t#0,(Current_zone_and_act).w", "move.w\t#$0400,(Current_zone_and_act).w")

    # Kapa bort S3K-slutbanorna efter Launch Base Act 2 ($0601) så spelet går direkt till slutsekvensen
    code = code.replace("move.w\t#$0700,(Current_zone_and_act).w", "move.w\t#$0D00,(Current_zone_and_act).w")

    with open(asm_path, "w", encoding="latin-1") as f:
        f.write(code)
    print("[OK] Startzon satt till Casino Night (Simon Wai Proto) och S3K-slutbanor kapade!")
