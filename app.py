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
