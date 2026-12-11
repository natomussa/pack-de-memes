#!/usr/bin/env python3
"""Pack de memes: monta carrossel 1080x1350 com memes em imagem e em vídeo (com o áudio original).

Comandos (rodar de qualquer pasta; <pasta> é a pasta do pack):
  python pack.py checar                         confere se as ferramentas estão instaladas
  python pack.py buscar "faustão errou meme"    lista vídeos do YouTube (id, duração, título)
  python pack.py baixar <pasta> <nome> <url>    baixa o clipe, transcreve com tempo e faz tira de quadros
  python pack.py imagem <pasta> <nome> <url>    baixa a imagem de um template (imgflip etc.)
  python pack.py render <pasta> [n ...]         monta os slides do pack.json (sem n = todos)
  python pack.py conferir <pasta>               folha com todos os slides + fala e volume de cada vídeo
  python pack.py enviar <pasta>                 versões leves pra subir no Instagram (pasta enviar/)

Funciona em Mac, Windows e Linux. Precisa de: python 3.9+, ffmpeg, yt-dlp, node (npx playwright)
e um whisper (mlx_whisper no Mac Apple Silicon, ou `pip install openai-whisper`).
"""
import html, json, os, shutil, subprocess, sys, urllib.request
from pathlib import Path

W, H = 1080, 1350
FONTES = '<link href="https://fonts.googleapis.com/css2?family=Anton&family=Spline+Sans:wght@500;700&display=swap" rel="stylesheet">'
NPX = "npx.cmd" if os.name == "nt" else "npx"


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)


def sai(msg):
    print(msg); sys.exit(1)


# ---------- ferramentas ----------

def whisper_cmd():
    if shutil.which("mlx_whisper"):
        return "mlx"
    if shutil.which("whisper"):
        return "openai"
    return None


def checar():
    faltam = []
    for b in ("ffmpeg", "ffprobe", "yt-dlp", NPX):
        print(("ok    " if shutil.which(b) else "FALTA ") + b)
        if not shutil.which(b):
            faltam.append(b)
    w = whisper_cmd()
    print(("ok    whisper (" + w + ")") if w else "FALTA whisper (pip install openai-whisper)")
    if shutil.which(NPX):
        r = subprocess.run([NPX, "--yes", "playwright", "--version"], capture_output=True, text=True)
        print(("ok    playwright " + r.stdout.strip()) if r.returncode == 0 else "FALTA playwright (npx playwright install chromium)")
    if faltam or not w:
        sai("\nInstale o que falta antes de seguir.")
    print("\nTudo pronto.")


def transcrever(arquivo: Path):
    """Devolve [(inicio, fim, texto)] do áudio, em português."""
    w = whisper_cmd()
    if not w:
        return []
    tmp = arquivo.with_suffix(".wav")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(arquivo), "-ac", "1", "-ar", "16000", str(tmp)])
    out = arquivo.parent
    if w == "mlx":
        cmd = ["mlx_whisper", str(tmp), "--model", "mlx-community/whisper-large-v3-turbo", "--language", "pt",
               "--output-format", "json", "--output-dir", str(out), "--verbose", "False"]
    else:
        cmd = ["whisper", str(tmp), "--model", "small", "--language", "pt", "--output_format", "json",
               "--output_dir", str(out), "--verbose", "False"]
    subprocess.run(cmd, capture_output=True)
    js = tmp.with_suffix(".json")
    tmp.unlink(missing_ok=True)
    if not js.exists():
        return []
    segs = json.loads(js.read_text(encoding="utf-8")).get("segments", [])
    js.unlink()
    return [(s["start"], s["end"], s["text"].strip()) for s in segs]


def probe(f: Path):
    o = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height:format=duration", "-of", "json", str(f)],
                                  capture_output=True, text=True).stdout)
    s = o["streams"][0]
    return s["width"], s["height"], float(o.get("format", {}).get("duration", 0) or 0)


def bordas(f: Path):
    """Sugere corte das tarjas pretas (formato do ffmpeg crop=w:h:x:y)."""
    r = subprocess.run(["ffmpeg", "-i", str(f), "-t", "8", "-vf", "cropdetect=30:2:0", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    achados = [p.split("crop=")[1].split()[0] for p in r.splitlines() if "crop=" in p]
    return max(set(achados), key=achados.count) if achados else None


def screenshot(htm: Path, png: Path):
    run([NPX, "--yes", "playwright", "screenshot", f"--viewport-size={W},{H}", "--wait-for-timeout=1500",
         htm.resolve().as_uri(), str(png)], capture_output=True)


# ---------- busca e download ----------

def buscar(termo):
    run(["yt-dlp", "--no-warnings", "--flat-playlist", "--print", "%(id)s  %(duration)ss  %(title)s", f"ytsearch10:{termo}"])


def baixar(pasta: Path, nome, url):
    d = pasta / "clipes"; d.mkdir(parents=True, exist_ok=True)
    alvo = d / f"{nome}.mp4"
    r = subprocess.run(["yt-dlp", "-q", "--no-warnings", "--no-playlist", "-f",
                        "b[height<=720][ext=mp4]/bv*[height<=720]+ba/b", "--merge-output-format", "mp4",
                        "-o", str(d / f"{nome}.%(ext)s"), url])
    if r.returncode != 0:
        sai("Download falhou. Se deu 403, atualize o yt-dlp (brew upgrade yt-dlp / pip install -U yt-dlp) e tente de novo.")
    w, h, dur = probe(alvo)
    print(f"{alvo.name}: {w}x{h}, {dur:.1f}s")
    tira = d / f"{nome}-quadros.png"
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(alvo), "-vf",
         f"fps={min(2, 12 / max(dur, 1)):.3f},scale=240:-1,tile=12x1", "-frames:v", "1", str(tira)])
    print(f"quadros: {tira}  (olhe antes de usar: marca d'água, letreiro, cena certa)")
    c = bordas(alvo)
    if c and c != f"{w}:{h}:0:0":
        print(f"tarja preta detectada, use \"corte\": \"{c}\"")
    segs = transcrever(alvo)
    linhas = [f"{a:6.2f}-{b:6.2f}  {t}" for a, b, t in segs]
    (d / f"{nome}.txt").write_text("\n".join(linhas), encoding="utf-8")
    print("fala:\n  " + ("\n  ".join(linhas) if linhas else "(sem fala detectada)"))


def imagem(pasta: Path, nome, url):
    d = pasta / "imagens"; d.mkdir(parents=True, exist_ok=True)
    ext = Path(url.split("?")[0]).suffix or ".jpg"
    alvo = d / f"{nome}{ext}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    alvo.write_bytes(urllib.request.urlopen(req, timeout=30).read())
    w, h, _ = probe(alvo)
    print(f"{alvo.name}: {w}x{h}")


# ---------- montagem ----------

CSS = """*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1350px;background:FUNDO;font-family:'Spline Sans',sans-serif;overflow:hidden;position:relative}
.stage{position:absolute;inset:50px 40px;display:flex;align-items:center;justify-content:center}
.card{background:#fff;border-radius:28px;padding:34px;width:1000px}
.cap{color:#111;font-size:50px;line-height:1.2;font-weight:700;margin-bottom:26px}
.wrap{position:relative;margin:0 auto}
.wrap img{display:block;width:100%;border-radius:14px}
.solo .wrap img{border-radius:24px}
.lb{position:absolute;font-family:Anton,Impact,sans-serif;text-transform:uppercase;text-align:center;color:#fff;line-height:1.08;
 -webkit-text-stroke:2px #000;paint-order:stroke fill;text-shadow:0 0 6px #000,0 0 3px #000}
.lb.escuro{color:#111;-webkit-text-stroke:0;text-shadow:none}"""


def texto(t):
    cls = "lb escuro" if t.get("escuro") else "lb"
    return (f'<div class="{cls}" style="left:{t["x"]}%;top:{t["y"]}%;width:{t["w"]}%;font-size:{t.get("tam", 46)}px">'
            f'{html.escape(t["t"])}</div>')


def slide_imagem(pasta: Path, s, fundo):
    img = pasta / "imagens" / s["img"]
    if not img.exists():
        sai(f"imagem não encontrada: {img}")
    iw, ih, _ = probe(img)
    over = "".join(texto(t) for t in s.get("textos", []))
    src = img.resolve().as_uri()
    if s.get("legenda"):
        cap_h = (len(s["legenda"]) // 35 + 1) * 60 + 26
        larg = int(min(932, (1250 - 68 - cap_h) * iw / ih))
        inner = (f'<div class="card"><div class="cap">{html.escape(s["legenda"])}</div>'
                 f'<div class="wrap" style="width:{larg}px"><img src="{src}">{over}</div></div>')
    else:
        larg = int(min(s.get("largura", 1000), 1250 * iw / ih))
        inner = f'<div class="solo"><div class="wrap" style="width:{larg}px"><img src="{src}">{over}</div></div>'
    return f'<!doctype html><html><head><meta charset="utf-8">{FONTES}<style>{CSS.replace("FUNDO", fundo)}</style></head><body><div class="stage">{inner}</div></body></html>'


def slide_video(pasta: Path, s, n, fundo, saida: Path):
    src = pasta / "clipes" / f"{s['clipe']}.mp4"
    if not src.exists():
        sai(f"clipe não encontrado: {src}")
    vw, vh, _ = probe(src)
    corte = s.get("corte")
    if corte:
        c = corte.replace("iw", str(vw)).replace("ih", str(vh)).split(":")
        vw, vh = int(eval(c[0], {})), int(eval(c[1], {}))  # só aritmética de iw/ih vinda do pack.json
    HC, PAD, GAP = 250, 34, 24
    w = 932; h = int(w * vh / vw) // 2 * 2
    if h > 900:
        h = 900; w = int(h * vw / vh) // 2 * 2
    card_h = PAD + HC + GAP + h + PAD; top = (H - card_h) // 2
    vx = 40 + (1000 - w) // 2; vy = top + PAD + HC + GAP
    page = (f'<!doctype html><html><head><meta charset="utf-8">{FONTES}<style>*{{margin:0;padding:0;box-sizing:border-box}}'
            f'body{{width:{W}px;height:{H}px;background:{fundo};position:relative;font-family:"Spline Sans",sans-serif}}'
            f'.card{{position:absolute;left:40px;top:{top}px;width:1000px;height:{card_h}px;background:#fff;border-radius:28px;padding:{PAD}px}}'
            f'.cap{{height:{HC}px;display:flex;align-items:flex-end;color:#111;font-size:50px;line-height:1.2;font-weight:700}}'
            f'.hole{{position:absolute;left:{vx - 40}px;top:{PAD + HC + GAP}px;width:{w}px;height:{h}px;background:#000;border-radius:14px}}'
            f'</style></head><body><div class="card"><div class="cap">{html.escape(s.get("legenda", ""))}</div>'
            f'<div class="hole"></div></div></body></html>')
    base = saida / f"slide-{n:02d}-base"
    base.with_suffix(".html").write_text(page, encoding="utf-8")
    screenshot(base.with_suffix(".html"), base.with_suffix(".png"))
    clip = saida / f"slide-{n:02d}-clip.mp4"
    vf = (f"crop={corte}," if corte else "") + f"scale={w}:{h},fps=30,format=yuv420p"
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    if "de" in s: cmd += ["-ss", str(s["de"])]
    if "ate" in s: cmd += ["-to", str(s["ate"])]
    run(cmd + ["-i", str(src), "-vf", vf, "-af", "loudnorm=I=-16:TP=-1.5,aresample=44100",
               "-c:v", "libx264", "-crf", "16", "-c:a", "aac", "-b:a", "160k", str(clip)])
    lst = saida / f"slide-{n:02d}.txt"
    lst.write_text("".join(f"file '{clip.name}'\n" for _ in range(int(s.get("repetir", 1)))), encoding="utf-8")
    run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(base.with_suffix(".png")),
         "-f", "concat", "-safe", "0", "-i", str(lst),
         "-filter_complex", f"[0:v][1:v]overlay={vx}:{vy}:shortest=1,format=yuv420p[v]", "-map", "[v]", "-map", "1:a",
         "-r", "30", "-c:v", "libx264", "-crf", "18", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
         str(saida / f"slide-{n:02d}.mp4")])
    for f in (clip, lst, base.with_suffix(".png"), base.with_suffix(".html")):
        f.unlink(missing_ok=True)
    print(f"{n:02d} vídeo  {s['clipe']}  {probe(saida / f'slide-{n:02d}.mp4')[2]:.1f}s")


def carregar(pasta: Path):
    f = pasta / "pack.json"
    if not f.exists():
        sai(f"falta {f}. Copie o exemplo/pack.json e edite.")
    return json.loads(f.read_text(encoding="utf-8"))


def render(pasta: Path, quais):
    p = carregar(pasta); fundo = p.get("fundo", "#121212")
    saida = pasta / "slides"; saida.mkdir(exist_ok=True)
    for n, s in enumerate(p["slides"], 1):
        if quais and str(n) not in quais:
            continue
        for velho in saida.glob(f"slide-{n:02d}.*"):
            velho.unlink()
        if s["tipo"] == "video":
            slide_video(pasta, s, n, fundo, saida)
        else:
            htm = saida / f"slide-{n:02d}.html"
            htm.write_text(slide_imagem(pasta, s, fundo), encoding="utf-8")
            screenshot(htm, saida / f"slide-{n:02d}.png"); htm.unlink()
            print(f"{n:02d} imagem {s['img']}")


def conferir(pasta: Path):
    saida = pasta / "slides"; tmp = saida / "_conferir"; tmp.mkdir(exist_ok=True)
    slides = sorted(x for x in saida.glob("slide-*.*") if x.suffix in (".png", ".mp4"))
    if not slides:
        sai("nenhum slide em slides/. Rode render antes.")
    quadros = []
    for f in slides:
        q = tmp / (f.stem + ".png")
        if f.suffix == ".mp4":
            run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "1.5", "-i", str(f), "-frames:v", "1", str(q)])
            fala = " | ".join(t for _, _, t in transcrever(f)) or "(sem fala)"
            r = subprocess.run(["ffmpeg", "-i", str(f), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
            lufs = [l.strip() for l in r.splitlines() if l.strip().startswith("I:")]
            print(f"{f.name}: {probe(f)[2]:.1f}s  volume {lufs[-1] if lufs else '?'}  fala: {fala}")
        else:
            shutil.copy(f, q); print(f"{f.name}: imagem")
        quadros.append(q)
    for i, q in enumerate(quadros):
        q.rename(tmp / f"q{i:03d}.png")
    cols = min(5, len(quadros))
    folha = pasta / "folha.png"
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp / "q%03d.png"),
         "-vf", f"scale=432:540,tile={cols}x{(len(quadros) + cols - 1) // cols}", "-frames:v", "1", str(folha)])
    shutil.rmtree(tmp)
    print(f"\nfolha: {folha}. Olhe com os próprios olhos antes de mostrar.")


def enviar(pasta: Path):
    saida = pasta / "slides"; env = pasta / "enviar"
    shutil.rmtree(env, ignore_errors=True); env.mkdir()
    for f in sorted(saida.glob("slide-*.*")):
        if f.suffix == ".png":
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(f), "-q:v", "3", str(env / (f.stem + ".jpg"))])
        elif f.suffix == ".mp4":
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(f), "-c:v", "libx264", "-crf", "25", "-preset", "slow",
                 "-maxrate", "1.2M", "-bufsize", "2.4M", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
                 str(env / f.name)])
    total = sum(x.stat().st_size for x in env.iterdir())
    print(f"{len(list(env.iterdir()))} arquivos em {env}, {total / 1e6:.1f} MB no total")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sai(__doc__)
    cmd = a[0]
    if cmd == "checar": checar()
    elif cmd == "buscar" and len(a) == 2: buscar(a[1])
    elif cmd == "baixar" and len(a) == 4: baixar(Path(a[1]), a[2], a[3])
    elif cmd == "imagem" and len(a) == 4: imagem(Path(a[1]), a[2], a[3])
    elif cmd == "render" and len(a) >= 2: render(Path(a[1]), a[2:])
    elif cmd == "conferir" and len(a) == 2: conferir(Path(a[1]))
    elif cmd == "enviar" and len(a) == 2: enviar(Path(a[1]))
    else: sai(__doc__)
