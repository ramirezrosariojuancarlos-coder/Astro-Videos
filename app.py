import os, re, asyncio, subprocess, textwrap
from flask import Flask, render_template, request, send_file
import edge_tts

app = Flask(__name__)
os.makedirs("trabajo", exist_ok=True)

VOCES = {
    "HUMANO": ("es-MX-JorgeNeural", "+0Hz", "+0%", "aresample=44100"),
    "CLAUDE": ("es-MX-JorgeNeural", "-40Hz", "-15%",
               "asetrate=44100*0.88,aresample=44100,aecho=0.8:0.6:40:0.25"),
    "ASTRO": ("es-MX-DaliaNeural", "+60Hz", "+5%",
              "asetrate=44100*1.35,aresample=44100,aecho=0.8:0.7:30:0.3"),
}

async def hacer_voz(texto, personaje, salida):
    voz, tono, velocidad, _ = VOCES[personaje]
    tts = edge_tts.Communicate(texto, voz, pitch=tono, rate=velocidad)
    await tts.save(salida)

def duracion(archivo):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", archivo],
        capture_output=True, text=True)
    return float(r.stdout.strip() or 2)

def correr(comando):
    subprocess.run(comando, check=True, capture_output=True)

import os, re, asyncio, subprocess, textwrap
from flask import Flask, render_template, request, send_file
import edge_tts

app = Flask(__name__)
os.makedirs("trabajo", exist_ok=True)

VOCES = {
    "HUMANO": ("es-MX-JorgeNeural", "+0Hz", "+0%", "aresample=44100"),
    "CLAUDE": ("es-MX-JorgeNeural", "-40Hz", "-15%",
               "asetrate=44100*0.88,aresample=44100,aecho=0.8:0.6:40:0.25"),
    "ASTRO": ("es-MX-DaliaNeural", "+60Hz", "+5%",
              "asetrate=44100*1.35,aresample=44100,aecho=0.8:0.7:30:0.3"),
}

async def hacer_voz(texto, personaje, salida):
    voz, tono, velocidad, _ = VOCES[personaje]
    tts = edge_tts.Communicate(texto, voz, pitch=tono, rate=velocidad)
    await tts.save(salida)

def duracion(archivo):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", archivo],
        capture_output=True, text=True)
    return float(r.stdout.strip() or 2)

def correr(comando):
    subprocess.run(comando, check=True, capture_output=True)
    @app.route("/")
def inicio():
    return render_template("index.html")

@app.route("/generar", methods=["POST"])
def generar():
    dialogo = request.form.get("dialogo", "")
    imagenes = {}
    for i in range(1, 6):
        f = request.files.get(f"imagen{i}")
        if f and f.filename:
            ruta = f"trabajo/imagen{i}.jpg"
            f.save(ruta)
            imagenes[i] = ruta
    if not imagenes:
        return "Sube al menos una imagen", 400
    lineas = []
    clip = 1
    for linea in dialogo.splitlines():
        linea = linea.strip()
        m = re.match(r"(?i)clip\s*(\d)", linea)
        if m:
            clip = int(m.group(1))
            continue
        m = re.match(r"(?i)(HUMANO|CLAUDE|ASTRO)\s*:\s*(.+)", linea)
        if m:
            lineas.append((clip, m.group(1).upper(), m.group(2)))
    if not lineas:
        return "No encontré líneas HUMANO:, CLAUDE: o ASTRO:", 400
    segmentos = []
    for n, (clip, personaje, texto) in enumerate(lineas):
        voz_cruda = f"trabajo/voz{n}.mp3"
        voz = f"trabajo/voz{n}.wav"
        asyncio.run(hacer_voz(texto, personaje, voz_cruda))
        correr(["ffmpeg", "-y", "-i", voz_cruda, "-af", VOCES[personaje][3], voz])
        seg = duracion(voz) + 0.25
        with open(f"trabajo/texto{n}.txt", "w") as t:
            t.write("\n".join(textwrap.wrap(texto, 22)))
        imagen = imagenes.get(clip, list(imagenes.values())[0])
        salida = f"trabajo/parte{n}.mp4"
        filtro = ("scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
                  "drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:"
                  f"textfile=trabajo/texto{n}.txt:fontsize=58:fontcolor=white:"
                  "borderw=4:bordercolor=black:x=(w-text_w)/2:y=h-420:line_spacing=12")
        correr(["ffmpeg", "-y", "-loop", "1", "-i", imagen, "-i", voz,
                "-vf", filtro, "-t", str(seg), "-r", "30",
                "-c:v", "libx264", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-shortest", salida])
        segmentos.append(salida)
    with open("trabajo/lista.txt", "w") as lista:
        for s in segmentos:
            lista.write(f"file '{os.path.abspath(s)}'\n")
    correr(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "trabajo/lista.txt",
            "-c:v", "libx264", "-c:a", "aac", "trabajo/video.mp4"])
    return send_file("trabajo/video.mp4", as_attachment=True, download_name="astro-video.mp4")
