"""Субтитр + дыбыс миксі + соңғы рендер. final.py SCRATCH OUT.mp4"""
import json, subprocess, sys, wave
import numpy as np

S, OUT = sys.argv[1], sys.argv[2]
B, A, SEG = f"{S}/build", f"{S}/assets", f"{S}/build/seg"
TL = json.load(open(f"{B}/timeline.json"))
C = {c["n"]: c for c in TL["clips"]}
TOTAL = TL["total_clips"] + TL["end"]
SR = 48000


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print(r.stderr[-3000:]); sys.exit(1)

# (кадр, басы, соңы — бастапқы видео уақыты, мәтін)
SUBS = [
    ("01", 3.30, 4.55, "О, пульт!"),
    ("01", 4.60, 6.20, "Кім тастап кеткен екен жерге?"),
    ("01", 6.85, 8.70, "Ой, белім ұстап қалды-ау…"),
    ("01", 8.70, 10.60, "Тағы да мына бәле басталды-ау"),
    ("02", 3.90, 4.70, "Ой, бауырым,"),
    ("02", 4.70, 6.50, "тағы сол белің ауырып жүр ме?"),
    ("03", 1.15, 3.50, "Е-е, күнделікті үйреншікті зат болып кетті ғой."),
    ("03", 4.05, 5.95, "Жарты жыл болды, мазь жағам."),
    ("03", 6.30, 7.90, "Өзі жазылып кетеді."),
    ("04", 1.25, 2.95, "Жарты жыл бойы ауырған нәрсе"),
    ("04", 2.95, 4.80, "енді жазылып кетеді дейсің бе?"),
    ("05", 1.05, 2.85, "Енді аяғым да ауырып жүр,"),
    ("05", 2.86, 4.95, "кейде ұйып қалады."),
    ("06", 0.30, 1.50, "Бұл жай шаршау емес,"),
    ("06", 1.50, 3.05, "бел жарығы болуы мүмкін."),
    ("07", 1.10, 2.85, "Операция жасау керек десе ше?"),
    ("07", 2.86, 4.25, "Мен қорқам."),
    ("08", 0.60, 1.98, "Бауырым, бел жарығының"),
    ("08", 1.98, 3.65, "бәріне операция жасалмайды."),
    ("08", 3.68, 6.60, "Алдымен тексеріліп, дәрігерге көріну керек."),
    ("09", 1.00, 2.45, "Мен қайда барам, бауырым?"),
    ("09", 2.45, 4.25, "Бұл аурудың өз емі бар ма?"),
    ("10", 1.70, 3.52, "Бауырым, Ақтөбе қаласында"),
    ("10", 3.52, 5.90, "«Белес» клиникасы ашылғанын білесің бе?"),
    ("10", 5.90, 8.20, "Ол грыжаны операциясыз,"),
    ("10", 8.20, 9.55, "резорбция әдісімен емдейді."),
    ("11", 0.85, 2.27, "Ой, рахмет, бауырым!"),
    ("11", 2.27, 4.55, "Бұйырса, ертеңнен қалдырмай барам."),
]


def ts(x):
    x = max(0, x); h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60
    return f"{h}:{m:02d}:{s:05.2f}"


ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 0", "",
       "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
       "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       "Style: Sub,Montserrat,50,&H00FFFFFF,&H00FFFFFF,&H60000000,&H8C000000,-1,0,0,0,100,100,0,0,1,1.6,2.5,2,110,110,430,1",
       "Style: End,Montserrat,58,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,1,0,1,0,0,8,80,80,1135,1",
       "Style: End2,Montserrat,40,&H00C4BF00,&H00C4BF00,&H00000000,&H00000000,-1,0,0,0,100,100,4,0,1,0,0,8,80,80,1225,1",
       "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for n, a, b, txt in SUBS:
    c = C[n]
    s0 = c["start"] + max(0, a - c["i"]); s1 = min(c["start"] + c["D"], c["start"] + (b - c["i"]))
    ass.append(f"Dialogue: 0,{ts(s0)},{ts(s1)},Sub,,0,0,0,,{{\\fad(90,90)}}{txt}")
E = TL["total_clips"]
ass.append(f"Dialogue: 0,{ts(E+0.9)},{ts(TOTAL-0.3)},End,,0,0,0,,{{\\fad(400,300)}}Белің ауырса — шыдама.")
ass.append(f"Dialogue: 0,{ts(E+1.4)},{ts(TOTAL-0.3)},End2,,0,0,0,,{{\\fad(400,300)}}ТЕКСЕРІЛ · АҚТӨБЕ")
open(f"{B}/subs.ass", "w", encoding="utf-8").write("\n".join(ass) + "\n")

# Дауыс жолы: әр сегмент өз орнына
N = int((TOTAL + 1.5) * SR)
voice = np.zeros((N, 2))
for n, c in C.items():
    with wave.open(f"{SEG}/{n}.wav") as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2) / 32768
    i = int(round(c["start"] * SR)); voice[i:i + len(x)] += x[:N - i]
with wave.open(f"{B}/voice.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(voice, -1, 1) * 32767).astype(np.int16).tobytes())

# Видео тізбегі
with open(f"{B}/concat.txt", "w") as f:
    for n in sorted(C): f.write(f"file '{SEG}/{n}.mp4'\n")
    f.write(f"file '{SEG}/99_end.mp4'\n")

# SFX уақыттары
punch = C["01"]["start"] + 4.05 - 0.05
beles = C["10"]["start"] + (4.02 - C["10"]["i"]) - 0.25
fear = C["07"]["start"]
riser_at = E - 2.4
sfx = [(f"{A}/impact-bass-1.mp3", punch, 0.9), (f"{A}/whoosh-short.mp3", C["02"]["start"] - 0.15, 0.35),
       (f"{A}/impact-bass-1.mp3", fear, 0.45), (f"{A}/whoosh-short.mp3", beles, 0.5),
       (f"{A}/riser.mp3", riser_at, 0.35), (f"{A}/impact-bass-1.mp3", E + 0.35, 0.7)]

inputs = ["-f", "concat", "-safe", "0", "-i", f"{B}/concat.txt", "-i", f"{B}/voice.wav", "-i", f"{B}/music.wav",
          "-loop", "1", "-i", f"{A}/logo_white.png"]
fc = []
for k, (p, at, g) in enumerate(sfx):
    inputs += ["-i", p]
    fc.append(f"[{4+k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={g},adelay={int(at*1000)}|{int(at*1000)}[s{k}]")
# музыка: дауыс шыққанда ақырын басылады (ducking), финалда көтеріледі
fc.append("[1:a]asplit=2[vo][vsc]")
fc.append(f"[2:a]volume='if(lt(t,{E}),0.30,0.55)':eval=frame[mu]")
fc.append("[mu][vsc]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=350[mud]")
fc.append("[vo][mud]" + "".join(f"[s{k}]" for k in range(len(sfx))) +
          f"amix=inputs={2+len(sfx)}:normalize=0:duration=first,"
          f"afade=t=out:st={TOTAL-0.8}:d=0.8,loudnorm=I=-14:TP=-1.5:LRA=9[aout]")
fc.append(f"[3:v]scale=150:-1,format=rgba,colorchannelmixer=aa=0.85[wm]")
fc.append(f"[0:v]fade=t=in:st=0:d=0.4[v0]")
fc.append(f"[v0][wm]overlay=x=W-w-46:y=70:enable='lt(t,{E})':shortest=1[v1]")
fc.append(f"[v1]subtitles={B}/subs.ass:fontsdir={A},format=yuv420p[vout]")
run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc),
     "-map", "[vout]", "-map", "[aout]", "-t", f"{TOTAL:.2f}",
     "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-maxrate", "9M", "-bufsize", "18M", "-profile:v", "high", "-pix_fmt", "yuv420p",
     "-r", "25", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", OUT])
print("done", OUT, TOTAL)
