#!/usr/bin/env python3
"""Motore di montaggio comune dei caroselli motion Houze Radar (slide 1080x1350).

Ogni carosello ha una cartella di lavoro con `lavoro.json` e `sorgenti/`; il montaggio,
il volume (-14 LUFS), la codifica e la chiusura stanno qui, uguali per tutti.

Uso: python3 -I montaggio.py <cartella>/lavoro.json             tutte le slide
     python3 -I montaggio.py <cartella>/lavoro.json 3 6         solo quelle indicate
     python3 -I montaggio.py <cartella>/lavoro.json --provino   solo i ritagli, in anteprime/

lavoro.json:
{
  "prefix": "houzeradar-nome",
  "motion": "../mio-progetto-remotion",      cartella Remotion (oppure variabile HOUZE_MOTION)
  "entry": "src/nome.tsx",                  ingresso Remotion, dentro quella cartella
  "slides": [
    {"comp": "NomeScan"},                   composizione intera, resa da Remotion
    {"comp": "NomeChapter", "shots": [{"file": "a.mkv", "at": 12.0, "dur": 2.4, "fx": 0.5}],
     "audio": {"file": "a.mkv", "at": 60.0}, "props": {}},
    {"comp": "NomeFlyer", "still": true},   slide fissa, PNG
    {"comp": "Closing", "entry": "src/index.ts"}
  ]
}

Il numero della slide è la sua posizione nell'elenco. Nei `shots`: `fx` è il centro del ritaglio
(0 sinistra, 1 destra); una coppia [da, a] fa la panoramica. `fy` è il ritaglio verticale (0 alto, 0.5 centro,
predefinito) e `zoom` > 1 stringe: con `fy: 0` restano fuori le scritte in basso dei video verticali. `"square": true` sulla slide tiene il
quadrato in alto e riempie di nero (`pad_top` lo abbassa). `lift` (slide o ripresa, in pixel) alza
l'immagine e lascia nero in basso, per non coprire il soggetto con i titoli. `filtro` (slide o ripresa)
è una catena ffmpeg di colore e nitidezza, per esempio "eq=contrast=1.05,unsharp=5:5:0.5". Senza `audio`, ogni ripresa porta il proprio. Con `comp` e `shots`
Remotion rende la sola grafica trasparente e riceve le props `frames` (durata) e `cuts` (stacchi);
senza `comp` esce il solo montaggio. I file sono cercati in `sorgenti/`.
"""
import json, os, re, shutil, subprocess, sys
from pathlib import Path

FFMPEG = shutil.which("ffmpeg") or "ffmpeg"
FPS, W, H = 30, 1080, 1350
ENC = ["-c:v", "libx264", "-preset", "slow", "-crf", "18", "-maxrate", "12M", "-bufsize", "24M",
       "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
       "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart"]


def run(cmd, **kw):
    subprocess.run([str(c) for c in cmd], check=True, **kw)


def ritaglio(square, fx, d=1.0, alto=0, fy=0.5, zoom=1.0):
    if square:
        return f"scale=1080:1080:flags=lanczos,setsar=1,pad=1080:1350:0:{alto}:black"
    if isinstance(fx, list):  # panoramica: il ritaglio segue il soggetto
        fx = f"({fx[0]}+({fx[1]}-{fx[0]})*min(t/{d},1))"
    # il riquadro 4:5 più grande possibile, centrato su fx
    return (f"crop=w='min(iw,ih*4/5)/{zoom}':h='min(ih,iw*5/4)/{zoom}':x='max(0,min(iw-ow,iw*{fx}-ow/2))':y='(ih-oh)*{fy}',"
            f"scale={W}:{H}:flags=lanczos,setsar=1")


def volume(src):
    """Filtro loudnorm a due passate, -14 LUFS."""
    log = subprocess.run([FFMPEG, "-hide_banner", "-nostats", "-i", str(src), "-vn", "-af",
                          "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                         capture_output=True, text=True, check=True).stderr
    m = json.loads(re.findall(r"\{[^{}]*\}", log)[-1])
    return ("loudnorm=I=-14:TP=-1.5:LRA=11:linear=true:"
            f"measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
            f"measured_thresh={m['input_thresh']}:offset={m['target_offset']},aresample=48000")


class Lavoro:
    def __init__(self, path):
        self.dir = Path(path).resolve().parent
        self.cfg = json.loads(Path(path).read_text())
        self.src = self.dir / "sorgenti"
        motion = os.environ.get("HOUZE_MOTION") or self.cfg.get("motion")
        self.motion = (self.dir / motion).resolve() if motion else None
        self.export, self.anteprime, self.tmp = (self.dir / n for n in ("export", "anteprime", "tmp"))
        for d in (self.export, self.anteprime, self.tmp):
            d.mkdir(exist_ok=True)

    def provino(self, n, s):
        """Tre fotogrammi per ripresa, già ritagliati: per vedere che il DJ resti al centro."""
        args, k = [FFMPEG, "-v", "error", "-y"], 0
        for i, sh in enumerate(s.get("shots", [])):
            fx = sh.get("fx", 0.5)
            for j, at in enumerate((sh["at"] + .1, sh["at"] + sh["dur"] / 2, sh["at"] + sh["dur"] - .15)):
                out = self.tmp / f"pv{n}-{i}-{j}.png"
                run([FFMPEG, "-v", "error", "-y", "-ss", f"{at:.3f}", "-i", self.src / sh["file"], "-frames:v", "1",
                     "-vf", ritaglio(s.get("square"), fx[j // 2] if isinstance(fx, list) else fx,
                             fy=sh.get("fy", 0.5), zoom=sh.get("zoom", 1))
                     + "".join(f",{f}" for f in [sh.get("filtro", s.get("filtro"))] if f) + ",scale=324:405", out])
                args += ["-i", out]
                k += 1
        if not k:
            return
        righe = k // 3
        graph = "".join(f"[{3*r}][{3*r+1}][{3*r+2}]hstack=3[r{r}];" for r in range(righe))
        graph += "".join(f"[r{r}]" for r in range(righe)) + (f"vstack={righe}" if righe > 1 else "null")
        run(args + ["-filter_complex", graph, "-frames:v", "1", self.anteprime / f"ritagli-{n}.jpg"])

    def base(self, nome, s):
        """Clip intermedia quasi senza perdita: riprese tagliate, ritagliate, con l'audio."""
        shots, audio = s["shots"], s.get("audio")
        args, v, a, stacchi, total = [FFMPEG, "-v", "error", "-y"], [], [], [], 0.0
        for i, sh in enumerate(shots):
            d = sh["dur"]
            frames = round((total + d) * FPS) - round(total * FPS)
            args += ["-ss", f"{sh['at']:.3f}", "-t", f"{d + .2:.3f}", "-i", self.src / sh["file"]]
            taglio = ritaglio(s.get('square'), sh.get('fx', 0.5), d, s.get('pad_top', 0), sh.get('fy', 0.5), sh.get('zoom', 1))
            su = sh.get("lift", s.get("lift", 0))  # alza l'immagine e lascia nero in basso, sotto i titoli
            if su:
                sfuma = "".join(f",drawbox=x=0:y={H - su - 200 + k * 5}:w={W}:h=5:color=black@{(k + 1) / 40:.3f}:t=fill"
                                for k in range(40))  # il bordo sfuma nel nero invece di tagliare i titoli
                taglio += f",crop={W}:{H - su}:0:{su}{sfuma},pad={W}:{H}:0:0:black"
            if filtro := sh.get("filtro", s.get("filtro")):  # colore e nitidezza, solo sull'immagine
                taglio += f",{filtro}"
            v.append(f"[{i}:v]{taglio},fps={FPS},"
                     f"trim=end_frame={frames},setpts=PTS-STARTPTS,format=yuv420p[v{i}];")
            if not audio:
                sec = frames / FPS
                a.append(f"[{i}:a]atrim=0:{sec:.4f},asetpts=PTS-STARTPTS,aresample=48000,"
                         f"afade=t=in:d=0.03,afade=t=out:st={sec - .06:.4f}:d=0.06[a{i}];")
            total += d
            stacchi.append(round(total * FPS))
        k, frames = len(shots), stacchi[-1]
        graph = "".join(v) + "".join(f"[v{i}]" for i in range(k)) + f"concat=n={k}:v=1:a=0[vout];"
        if audio:
            sec = frames / FPS
            args += ["-ss", f"{audio['at']:.3f}", "-t", f"{sec + .2:.3f}", "-i", self.src / audio["file"]]
            graph += (f"[{k}:a]atrim=0:{sec:.4f},asetpts=PTS-STARTPTS,aresample=48000,"
                      f"afade=t=in:d=0.02,afade=t=out:st={sec - .35:.4f}:d=0.35[aout]")
        else:
            graph += "".join(a) + "".join(f"[a{i}]" for i in range(k)) + f"concat=n={k}:v=0:a=1[aout]"
        out = self.tmp / f"{nome}-base.mp4"
        run(args + ["-filter_complex", graph, "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264",
                    "-preset", "medium", "-crf", "10", "-c:a", "pcm_s16le", "-f", "mov", out])
        return out, frames, stacchi[:-1]

    def remotion(self, s, out, props=None, alpha=False):
        if not self.motion:
            sys.exit("manca il progetto Remotion: chiave «motion» in lavoro.json o variabile HOUZE_MOTION")
        cmd = ["npx", "remotion", "still" if s.get("still") else "render",
               s.get("entry") or self.cfg["entry"], s["comp"], out, "--log=error"]
        if alpha:
            cmd += ["--codec=prores", "--prores-profile=4444", "--image-format=png",
                    "--pixel-format=yuva444p10le", "--muted"]
        elif not s.get("still"):
            cmd += ["--codec=h264", "--crf=16", "--audio-bitrate=256k"]
        if props:
            cmd.append("--props=" + json.dumps(props))
        run(cmd, cwd=self.motion)

    def monta(self, n, s):
        nome = f"{self.cfg['prefix']}-{n:02d}"
        if s.get("still"):
            self.remotion(s, self.export / f"{nome}.png", s.get("props"))
        elif s.get("shots"):
            base, frames, stacchi = self.base(nome, s)
            inputs, video = ["-i", base], ["-map", "0:v"]
            if s.get("comp"):
                grafica = self.tmp / f"{nome}-grafica.mov"
                self.remotion(s, grafica, {**s.get("props", {}), "frames": frames, "cuts": stacchi}, alpha=True)
                inputs += ["-i", grafica]
                video = ["-filter_complex", "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]", "-map", "[v]"]
            run([FFMPEG, "-v", "error", "-y", *inputs, *video, "-map", "0:a", "-af", volume(base), *ENC,
                 "-frames:v", str(frames), self.export / f"{nome}.mp4"])
        else:
            raw = self.tmp / f"{nome}-raw.mp4"
            self.remotion(s, raw, s.get("props"))
            run([FFMPEG, "-v", "error", "-y", "-i", raw, "-af", volume(raw), *ENC, self.export / f"{nome}.mp4"])
        print(f"fatta la slide {n}", flush=True)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    lavoro = Lavoro(sys.argv[1])
    slides = lavoro.cfg["slides"]
    provino = "--provino" in sys.argv
    scelte = [int(x) for x in sys.argv[2:] if x.isdigit()] or range(1, len(slides) + 1)
    for n in scelte:
        if provino:
            lavoro.provino(n, slides[n - 1])
        else:
            lavoro.monta(n, slides[n - 1])


if __name__ == "__main__":
    main()
