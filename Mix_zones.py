import os, shutil

print("=== STARTAR SONIC PROTO MIX ===")

# 1. Byt ut Sonic 3-zoner + paletter mot 1103-prototypen
s3_zones = ["AIZ", "HCZ", "MGZ", "CNZ", "ICZ", "LBZ", "FBZ", "LRZ"]
for z in s3_zones:
    src = f"s3_proto/Levels/{z}"
    dst = f"base/Levels/{z}"
    if os.path.exists(src) and os.path.exists(dst):
        for root, dirs, files in os.walk(src):
            rel = os.path.relpath(root, src)
            target_dir = os.path.join(dst, rel) if rel != "." else dst
            for f in files:
                s_file = os.path.join(root, f)
                d_file = os.path.join(target_dir, f)
                if os.path.exists(d_file):
                    shutil.copy2(s_file, d_file)
        print(f"[OK] {z} (layout, collision & paletter) utbytt mot 1103-proto!")

# 2. Ändra startzon till IceCap Zone (Proto) i sonic3k.asm
asm_path = "base/sonic3k.asm"
if os.path.exists(asm_path):
    with open(asm_path, "r", encoding="latin-1") as f:
        code = f.read()

    # Byt New Game startzon från $0000 (Angel Island) till $0500 (IceCap)
    code = code.replace("move.w\t#0,(Current_zone_and_act).w", "move.w\t#$0500,(Current_zone_and_act).w")
    
    with open(asm_path, "w", encoding="latin-1") as f:
        f.write(code)
    print("[OK] Startzon uppdaterad till IceCap Zone (Proto)!")
