#!/usr/bin/env python3
"""Controlli sulle slide di un carosello Houze Radar.

Uso: python3 -I controlla.py <cartella o file...> [--tavola tavola.jpg]
Esce con 1 se qualcosa non va. Non giudica la grafica: la tavola va guardata.
"""
import argparse, json, re, shutil, subprocess, sys, tempfile
from pathlib import Path

VIDEO, FOTO = {".mp4", ".mov"}, {".png", ".jpg", ".jpeg"}


def tool(name):
    path = shutil.which(name) or str(Path.home() / ".local/bin" / name)
    if not Path(path).exists():
        sys.exit(f"{name} non trovato")
    return path


def run(*cmd):
    return subprocess.run([str(c) for c in cmd], capture_output=True, text=True)


def volume(ffmpeg, f, filtro, chiave, durata=None):
    cmd = [ffmpeg, "-hide_banner", "-nostats"] + (["-t", str(durata)] if durata else [])
    log = run(*cmd, "-i", f, "-vn", "-af", filtro, "-f", "null", "-").stderr
    trovati = re.findall(chiave + r":\s*(-?[\d.]+|-inf)", log)
    return float(trovati[-1]) if trovati else None


def moov_davanti(f):
    """True se l'indice dell'MP4 precede i dati (richiesto da Meta)."""
    with open(f, "rb") as h:
        while True:
            head = h.read(8)
            if len(head) < 8:
                return False
            size, kind, used = int.from_bytes(head[:4], "big"), head[4:8], 8
            if size == 1:
                size, used = int.from_bytes(h.read(8), "big"), 16
            if kind == b"moov":
                return True
            if kind == b"mdat" or size < used:
                return False
            h.seek(size - used, 1)


def controlla(ffmpeg, ffprobe, f):
    r = run(ffprobe, "-v", "error", "-show_streams", "-show_format", "-of", "json", f)
    info = json.loads(r.stdout or "{}")
    streams = info.get("streams", [])
    v = next((s for s in streams if s["codec_type"] == "video"), None)
    if not v:
        return "illeggibile", ["il file non si apre"]
    errori, misure = [], f"{v['width']}x{v['height']}"
    if (v["width"], v["height"]) != (1080, 1350):
        errori.append(f"misure {misure}, servono 1080x1350")
    if f.suffix.lower() in FOTO:
        return misure, errori
    nota = f"{misure} {float(info['format']['duration']):.1f}s"
    if v["codec_name"] != "h264" or v.get("codec_tag_string") != "avc1":
        errori.append(f"codec {v['codec_name']}/{v.get('codec_tag_string')}, serve H.264 avc1")
    if not moov_davanti(f):
        errori.append("manca faststart (indice in coda)")
    if not any(s["codec_type"] == "audio" for s in streams):
        return nota, errori + ["senza audio"]
    inizio = volume(ffmpeg, f, "volumedetect", "max_volume", 0.5)
    if inizio is None or inizio < -40:
        errori.append(f"muto nel primo mezzo secondo (picco {inizio} dB)")
    lufs = volume(ffmpeg, f, "ebur128", r"\bI")
    if lufs is None or abs(lufs + 14) > 1:
        errori.append(f"volume {lufs} LUFS, serve -14 (±1)")
    return f"{nota} {lufs} LUFS", errori


def tavola(ffmpeg, files, out):
    """Primo fotogramma di ogni slide, cinque per riga: sono le anteprime che vede chi scorre."""
    with tempfile.TemporaryDirectory() as tmp:
        for i, f in enumerate(files):
            run(ffmpeg, "-v", "error", "-y", "-i", f, "-frames:v", "1", "-vf",
                "scale=360:450:force_original_aspect_ratio=decrease,pad=360:450:(ow-iw)/2:(oh-ih)/2:gray",
                Path(tmp) / f"{i:03d}.png")
        righe = (len(files) + 4) // 5
        r = run(ffmpeg, "-v", "error", "-y", "-framerate", "1", "-i", Path(tmp) / "%03d.png", "-vf",
                f"tile={min(5, len(files))}x{righe}:padding=8:color=gray", "-frames:v", "1", out)
    print(f"tavola: {out}" if r.returncode == 0 else f"tavola non creata: {r.stderr.strip()}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("percorsi", nargs="+", type=Path)
    p.add_argument("--tavola", type=Path)
    a = p.parse_args()
    files, guasti = [], 0
    for x in a.percorsi:
        files += sorted(x.iterdir()) if x.is_dir() else [x]
    files = [f for f in files if f.suffix.lower() in VIDEO | FOTO and not f.name.startswith(".")]
    if not files:
        sys.exit("nessuna slide trovata")
    ffmpeg, ffprobe = tool("ffmpeg"), tool("ffprobe")
    for n, f in enumerate(files, 1):
        nota, errori = controlla(ffmpeg, ffprobe, f)
        guasti += len(errori)
        print(f"{n:2} {f.name}  {nota}  {'ok' if not errori else 'DA SISTEMARE: ' + '; '.join(errori)}")
    if len(files) > 10:
        guasti += 1
        print(f"DA SISTEMARE: {len(files)} slide, oltre le 10 pubblicabili via API (se la cartella ha doppie versioni, passare solo i file giusti)")
    if a.tavola:
        tavola(ffmpeg, files, a.tavola)
    sys.exit(1 if guasti else 0)


if __name__ == "__main__":
    main()
