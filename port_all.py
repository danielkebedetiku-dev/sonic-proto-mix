# 4. Byt ut ALL zonmusik mot 1103-prototyplåtar (endast .bin-filer så .asm inte kraschar!)
music_dir = "base/Sound/Music"
proto_music_dir = "s3_proto/Sound/Music"
if os.path.exists(music_dir) and os.path.exists(proto_music_dir):
    for f in os.listdir(proto_music_dir):
        if f.endswith(".bin"):
            src_m = os.path.join(proto_music_dir, f)
            dst_m = os.path.join(music_dir, f)
            if os.path.isfile(src_m) and os.path.exists(dst_m):
                shutil.copy2(src_m, dst_m)
    print("[OK] Sonic 3 1103 Prototypmusik (.bin) inlagd!")

    music_swaps = (
        ("2P Azure Lake.bin", "SOZ1.bin"),
        ("2P Balloon Park.bin", "SOZ2.bin"),
        ("2P Chrome Gadget.bin", "MHZ1.bin"),
        ("2P Desert Palace.bin", "MHZ2.bin"),
        ("2P Endless Mine.bin", "FBZ1.bin"),
        ("Competition Menu.bin", "FBZ2.bin"),
        ("Bonus Stage.bin", "LRZ1.bin"),
        ("Special Stage.bin", "LRZ2.bin"),
        ("Data Select.bin", "SSZ.bin"),
        ("Credits.bin", "DEZ1.bin"),
    )
    for proto_song, target_song in music_swaps:
        s_song = os.path.join(proto_music_dir, proto_song)
        d_song = os.path.join(music_dir, target_song)
        if os.path.exists(s_song) and os.path.exists(d_song):
            shutil.copy2(s_song, d_song)
            print(f"[OK] Musik utbytt: {target_song} -> {proto_song} (Proto)")
