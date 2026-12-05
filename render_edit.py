"""Render the edited 9:16 1080x1920 vertical video using FFmpeg."""

import subprocess
from pathlib import Path

FFMPEG = "/home/angkur490/.gemini/antigravity-cli/scratch/video_edit/.venv/lib/python3.12/site-packages/static_ffmpeg/bin/linux/ffmpeg"
SRC = "/home/angkur490/.gemini/antigravity-cli/brain/411d2893-7cf5-4e86-9000-a0b2f879075b/.user_uploaded/media_1796506426938_34e40bf1.mp4"
WORKDIR = Path("/home/angkur490/.gemini/antigravity-cli/scratch/video_edit")
BGM = WORKDIR / "bgm_master.wav"
SUBS = WORKDIR / "subtitles.ass"
OUT = WORKDIR / "output" / "slime_mart_final_9x16.mp4"

# (start, duration, z_start, z_end, y_anchor, xfade_to_next)
CLIPS = [
    (0.00, 1.10, 1.00, 1.06, 0.50, "smoothleft"),   # 1. Hook whip-in
    (2.95, 2.60, 1.00, 1.10, 0.42, "wipeup"),       # 2. Gasp & "Oh yeah!"
    (5.55, 2.30, 1.02, 1.09, 0.44, "smoothleft"),   # 3. First grab
    (10.15, 2.00, 1.03, 1.10, 0.38, "fade"),        # 4. High shelf raid
    (13.20, 2.40, 1.00, 1.07, 0.44, "zoomin"),      # 5. Mega stack hug
    (17.15, 1.70, 1.00, 1.09, 0.46, "smoothright"), # 6. Close-up reaction
    (20.60, 2.30, 1.10, 1.00, 0.46, "smoothup"),    # 7. Full haul pull-back
    (24.45, 2.90, 1.00, 1.06, 0.50, "fade"),        # 8. POV aisle walk
    (29.10, 1.00, 1.05, 1.00, 0.50, None),          # 9. Loop whip-out
]

XFADE_DUR = 0.20
FPS = 30


def build_filter_complex() -> str:
    parts = []
    for idx, (start, dur, z0, z1, y_anc, _) in enumerate(CLIPS):
        n_frames = max(1, round(dur * FPS) - 1)
        z_delta = z1 - z0
        v_chain = (
            f"[0:v]trim=start={start:.2f}:duration={dur:.2f},setpts=PTS-STARTPTS,"
            f"fps={FPS},scale=1440:2560:flags=lanczos,"
            f"zoompan=z='{z0:.3f}+({z_delta:.3f})*(in/{n_frames})':"
            f"x='iw/2-(iw/zoom/2)':y='ih*{y_anc:.2f}-(ih/zoom/2)':"
            f"d=1:s=1080x1920:fps={FPS},"
            f"setsar=1,format=yuv420p[v{idx}]"
        )
        a_chain = (
            f"[0:a]atrim=start={start:.2f}:duration={dur:.2f},asetpts=PTS-STARTPTS,"
            f"aformat=sample_rates=44100:channel_layouts=stereo[a{idx}]"
        )
        parts.append(v_chain)
        parts.append(a_chain)

    cur_v = "v0"
    cur_a = "a0"
    timeline_len = CLIPS[0][1]
    for idx in range(len(CLIPS) - 1):
        trans = CLIPS[idx][5]
        offset = timeline_len - XFADE_DUR
        next_v = f"vx{idx}"
        next_a = f"ax{idx}"
        parts.append(
            f"[{cur_v}][v{idx+1}]xfade=transition={trans}:duration={XFADE_DUR:.2f}:offset={offset:.2f}[{next_v}]"
        )
        parts.append(
            f"[{cur_a}][a{idx+1}]acrossfade=d={XFADE_DUR:.2f}:c1=tri:c2=tri[{next_a}]"
        )
        cur_v = next_v
        cur_a = next_a
        timeline_len = offset + CLIPS[idx + 1][1]

    final_dur = timeline_len  # 16.65s

    subs_escaped = str(SUBS).replace(":", r"\:")
    parts.append(
        f"[{cur_v}]unsharp=5:5:0.45:5:5:0.0,"
        f"eq=contrast=1.06:brightness=0.015:saturation=1.14,"
        f"vignette=angle=PI/7,"
        f"ass=filename='{subs_escaped}',"
        f"format=yuv420p[vout]"
    )

    parts.append(
        f"[{cur_a}]highpass=f=90,equalizer=f=2400:t=q:w=1.2:g=2.5,"
        f"acompressor=threshold=-20dB:ratio=2.5:attack=10:release=120,"
        f"volume='if(between(t,1.15,2.25),1.35,0.80)':eval=frame,"
        f"asplit=2[nat_mix][nat_sc]"
    )
    parts.append(
        f"[1:a]atrim=start=0:duration={final_dur:.2f},asetpts=PTS-STARTPTS,"
        f"aformat=sample_rates=44100:channel_layouts=stereo,"
        f"afade=t=in:st=0:d=0.35,afade=t=out:st={final_dur - 0.85:.2f}:d=0.85,"
        f"volume=0.58[bgm_bed]"
    )
    parts.append(
        f"[bgm_bed][nat_sc]sidechaincompress=threshold=0.07:ratio=2.2:attack=15:release=180[bgm_ducked]"
    )
    parts.append(
        f"[nat_mix][bgm_ducked]amix=inputs=2:duration=first:normalize=0,"
        f"loudnorm=I=-14:TP=-1.5:LRA=8,aresample=44100[aout]"
    )
    return ";\n".join(parts)


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fc = build_filter_complex()
    fc_path = WORKDIR / "filter_complex.txt"
    fc_path.write_text(fc)
    print(f"Wrote {fc_path} ({len(fc)} bytes)")

    cmd = [
        FFMPEG,
        "-y",
        "-i", SRC,
        "-i", str(BGM),
        "-/filter_complex", str(fc_path),
        "-map", "[vout]",
        "-map", "[aout]",
        "-c:v", "libx264",
        "-profile:v", "high",
        "-level:v", "4.1",
        "-pix_fmt", "yuv420p",
        "-crf", "17",
        "-preset", "medium",
        "-r", str(FPS),
        "-c:a", "aac",
        "-b:a", "192k",
        "-ar", "44100",
        "-movflags", "+faststart",
        str(OUT),
    ]
    print("Running FFmpeg render...")
    subprocess.run(cmd, check=True)
    print(f"Successfully rendered: {OUT}")


if __name__ == "__main__":
    main()
