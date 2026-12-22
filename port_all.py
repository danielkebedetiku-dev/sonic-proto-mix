# 6. Tvinga startzon till Casino Night ($0400), hoppa över Data Select & byt titellåt!
import re

# Byt ut titelskärmsmusiken mot prototypens Competition Menu-låt så man hör skillnad direkt
title_mus_src = "s3_proto/Sound/Music/Competition Menu.bin"
title_mus_dst = "base/Sound/Music/Title.bin"
if os.path.exists(title_mus_src) and os.path.exists(title_mus_dst):
    shutil.copy2(title_mus_src, title_mus_dst)
    print("[OK] Titelskärmsmusik utbytt till Proto!")

for root, dirs, files in os.walk("base"):
    for fname in files:
        if fname.endswith(".asm"):
            fpath = os.path.join(root, fname)
            with open(fpath, "r", encoding="latin-1") as f:
                code = f.read()
            orig = code

            # 1) Byt ALLA startzon-nollställningar till #$0400 (Casino Night)
            code = re.sub(
                r"clr\.w\s+\(Current_zone_and_act\)\.w",
                "move.w\t#$0400,(Current_zone_and_act).w",
                code
            )
            code = re.sub(
                r"move\.w\s+#(?:\$0+|\b0\b),\(Current_zone_and_act\)\.w",
                "move.w\t#$0400,(Current_zone_and_act).w",
                code
            )
            # 2) Hoppa över Data Select-menyn (#$2C) och gå direkt till Level (#$0C) vid Start!
            code = code.replace(
                "move.b\t#$2C,(Game_mode).w",
                "move.w\t#$0400,(Current_zone_and_act).w\n\tmove.b\t#$0C,(Game_mode).w"
            )
            # 3) Lås upp Level Select
            code = re.sub(
                r"tst\.b\s+\(Level_select_flag\)\.w",
                "move.b\t#1,(Level_select_flag).w\n\ttst.b\t(Level_select_flag).w",
                code
            )

            if code != orig:
                with open(fpath, "w", encoding="latin-1") as f:
                    f.write(code)
                print(f"[OK] Uppdaterade kod i {fpath}")

print("=== ALLT KLART! ===")
