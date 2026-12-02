"""Белес — бел жарығы, кинолук монтаж. python3 build.py SCRATCH"""
import json, os, subprocess, sys

S = sys.argv[1]
CL, B, A = f"{S}/clips", f"{S}/build", f"{S}/assets"
SEG = f"{B}/seg"
os.makedirs(SEG, exist_ok=True)
FPS = 25
END = 4.0  # финал ұзақтығы


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(" ".join(cmd)); print(r.stderr[-3000:]); sys.exit(1)


def fr(x):  # кадрға дөңгелектеу
    return round(x * FPS) / FPS

# in/out — бастапқы видеодағы уақыт. fx — эффектілер (жергілікті уақыт).
# cx, cy — зум орталығы (кадр үлесі). grade: cool / dark / warm
CLIPS = [
    dict(n="01", i=2.60, o=10.70, cx=.55, cy=.62, z0=1.0, z1=1.10, punch=4.05, red=[4.05], grade="cool"),
    dict(n="02", i=3.60, o=6.55, z0=1.04, z1=1.10, grade="cool"),
    dict(n="03", i=1.05, o=7.95, z0=1.00, z1=1.08, grade="cool"),
    dict(n="04", i=1.20, o=4.85, z0=1.04, z1=1.10, grade="cool"),
    dict(n="05", i=1.00, o=5.00, cx=.5, cy=.6, z0=1.00, z1=1.10, red=[2.85, 3.55], grade="cool"),
    dict(n="06", i=0.15, o=3.10, cy=.35, z0=1.06, z1=1.22, grade="cool"),
    dict(n="07", i=1.00, o=4.30, cy=.3, z0=1.05, z1=1.22, dark=True, grade="dark"),
    dict(n="08", i=0.50, o=6.65, z0=1.02, z1=1.10, grade="cool"),
    dict(n="09", i=0.95, o=4.30, z0=1.02, z1=1.10, grade="cool"),
    dict(n="10", i=1.65, o=9.60, z0=1.00, z1=1.10, gold=2.35, grade="warm"),
    dict(n="11", i=0.80, o=4.60, cy=.4, z0=1.04, z1=1.12, gold=0.0, grade="warm"),
]

GRADE = {
    "cool": "eq=contrast=1.07:saturation=0.86:gamma=0.97,colorbalance=rs=-0.03:gs=0.0:bs=0.05:rh=0.04:bh=-0.04",
    "dark": "eq=contrast=1.12:saturation=0.55:gamma=0.88:brightness=-0.03,colorbalance=rs=-0.04:bs=0.07:rh=0.0:bh=0.02",
    "warm": "eq=contrast=1.06:saturation=0.95:gamma=1.0,colorbalance=rs=0.01:bs=-0.01:rm=0.04:bm=-0.03:rh=0.06:gh=0.02:bh=-0.05",
}
FILM = "curves=all='0/0.035 0.25/0.225 0.6/0.63 1/0.965',vignette=angle=PI/4.6,noise=alls=5:allf=t"

timeline, t = [], 0.0
for c in CLIPS:
    D = fr(c["o"] - c["i"])
    c["D"], c["start"] = D, t
    t = fr(t + D)
    timeline.append(dict(n=c["n"], start=c["start"], D=D, i=c["i"]))
TOTAL_CLIPS = t

for c in CLIPS:
    n, D = c["n"], c["D"]
    cx, cy, z0, z1 = c.get("cx", .5), c.get("cy", .45), c["z0"], c["z1"]
    tt = f"(on/{FPS})"
    z = f"({z0}+({z1}-{z0})*{tt}/{D})"
    if "punch" in c:
        P = c["punch"]
        z = f"{z}*(1+if(gte({tt},{P}),0.32*exp(-({tt}-{P})*1.1),0))"
        shake = f"if(between({tt},{P},{P}+0.7),26*sin(on*2.3)*exp(-({tt}-{P})*4),0)"
        shakey = f"if(between({tt},{P},{P}+0.7),20*cos(on*1.9)*exp(-({tt}-{P})*4),0)"
    else:
        shake = shakey = "0"
    x = f"max(0,min(iw-iw/zoom,iw*{cx}-iw/zoom/2+{shake}))"
    y = f"max(0,min(ih-ih/zoom,ih*{cy}-ih/zoom/2+{shakey}))"
    vf = (f"fps={FPS},scale=1620:2880:flags=lanczos,"
          f"zoompan=z='{z}':x='{x}':y='{y}':d=1:s=1080x1920:fps={FPS},"
          f"{GRADE[c['grade']]},{FILM},format=yuv420p")
    inputs = ["-ss", str(c["i"]), "-t", str(D), "-i", f"{CL}/{n}.MOV"]
    chain = [f"[0:v]{vf}[base]"]
    last, k = "base", 1
    for j, P in enumerate(c.get("red", [])):  # қызыл жарқыл
        inputs += ["-loop", "1", "-t", str(D), "-i", f"{B}/red_vig.png"]
        chain.append(f"[{k}:v]format=rgba,fade=t=in:st={max(0,P-0.05)}:d=0.08:alpha=1,"
                     f"fade=t=out:st={P+0.1}:d=0.9:alpha=1[r{j}]")
        chain.append(f"[{last}][r{j}]overlay=format=auto[v{k}]"); last = f"v{k}"; k += 1
    if c.get("dark"):  # қараңғылық біртіндеп жабылады
        inputs += ["-loop", "1", "-t", str(D), "-i", f"{B}/dark_vig.png"]
        chain.append(f"[{k}:v]format=rgba,fade=t=in:st=0.2:d=2.2:alpha=1[dk]")
        chain.append(f"[{last}][dk]overlay=format=auto[v{k}]"); last = f"v{k}"; k += 1
    if "gold" in c:  # алтын сәуле
        G = c["gold"]
        inputs += ["-loop", "1", "-t", str(D), "-i", f"{B}/gold_glow.png"]
        fade = f"fade=t=in:st={G}:d=1.2:alpha=1" if G > 0 else "fade=t=in:st=0:d=0.5:alpha=1"
        chain.append(f"[{k}:v]format=rgba,{fade}[gd]")
        chain.append(f"[{last}][gd]overlay=format=auto[v{k}]"); last = f"v{k}"; k += 1
    chain.append(f"[{last}]format=yuv420p[out]")
    run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(chain),
         "-map", "[out]", "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "14",
         "-r", str(FPS), "-frames:v", str(round(D * FPS)), f"{SEG}/{n}.mp4"])
    # Дыбыс: тазалау, теңестіру
    run(["ffmpeg", "-v", "error", "-y", "-ss", str(c["i"]), "-t", str(D), "-i", f"{CL}/{n}.MOV",
         "-vn", "-af", "highpass=f=85,lowpass=f=13000,afftdn=nf=-30,"
         "acompressor=threshold=-22dB:ratio=3:attack=5:release=90:makeup=2,"
         "loudnorm=I=-17:TP=-2:LRA=7,"
         f"afade=t=in:d=0.04,afade=t=out:st={D-0.06}:d=0.06,aresample=48000",
         "-ac", "2", "-ar", "48000", f"{SEG}/{n}.wav"])
    print("seg", n, D, flush=True)

# Финал: қою фон, логотип баяу шығады
run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", str(END), "-i", f"{B}/end_bg.png",
     "-loop", "1", "-t", str(END), "-i", f"{A}/logo_white.png",
     "-filter_complex",
     f"[1:v]scale=560:-1,format=rgba,fade=t=in:st=0.35:d=1.0:alpha=1[lg];"
     f"[0:v][lg]overlay=x='(W-w)/2':y='560-30*min(1,max(0,(t-0.35)/1.2))'[a];"
     f"[a]noise=alls=4:allf=t,fade=t=in:st=0:d=0.3,fade=t=out:st={END-0.5}:d=0.5,format=yuv420p[out]",
     "-map", "[out]", "-c:v", "libx264", "-crf", "14", "-r", str(FPS),
     "-frames:v", str(round(END * FPS)), f"{SEG}/99_end.mp4"])

json.dump(dict(clips=timeline, total_clips=TOTAL_CLIPS, end=END, fps=FPS),
          open(f"{B}/timeline.json", "w"), indent=1)
print("total", TOTAL_CLIPS + END)
