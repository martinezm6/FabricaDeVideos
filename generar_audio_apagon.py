"""
Genera el audio completo + SFX + fonemas Rhubarb + timestamps exactos palabra por palabra con Faster-Whisper
para el Episodio Coral: "El Dia Que Se Fue la Luz en la Colonia" (TODOS los personajes de la serie).

Sin musica de fondo (a peticion del usuario: solo voces mexicanas, ambiente real y SFX sincronizados).
Salidas:
  - assets/apagon_master.wav
  - assets/apagon_tiempos.json
  - assets/apagon_lipsync.json
  - assets/apagon_whisper.json
"""

import json
import math
import random
import shutil
import struct
import subprocess
import sys
import wave
from pathlib import Path

PROJ = Path(__file__).parent
ASSETS = PROJ / "assets"
PERS = PROJ / "personajes"
TMP = ASSETS / "_tmp_apagon_audio"
TMP.mkdir(parents=True, exist_ok=True)
EDGE_TTS = r"C:\Users\jaque\AppData\Local\Python\pythoncore-3.15-64\Scripts\edge-tts.exe"

for p in (str(PROJ), str(PERS)):
    if p not in sys.path:
        sys.path.insert(0, p)

import generar_voz_chatterbox as gvc
import lipsync_rhubarb as lr
import subtitulos_whisper as sw

LINES = [
    {"id": "L01", "personaje": "BRIAN",    "texto": "Un día tranquilo en mi colonia... hasta que truena el transformador.", "pausa_post": 0.45, "hi": ["COLONIA", "TRANSFORMADOR"]},
    {"id": "L02", "personaje": "LETY",     "texto": "¡Se fue la luz, mijito! Mis refrescos se van a calentar, corran por el de la luz!", "pausa_post": 0.25, "hi": ["LUZ", "REFRESCOS"]},
    {"id": "L03", "personaje": "MAMA",     "texto": "¡Brian! Aunque no haya luz, no te escapas de ir por las tortillas.", "pausa_post": 0.30, "hi": ["BRIAN", "TORTILLAS"]},
    {"id": "L04", "personaje": "VALERIA",  "texto": "¡Ay no! El portón eléctrico se trabó y sin wifi cómo subo mi TikTok.", "pausa_post": 0.25, "hi": ["PORTÓN", "WIFI", "TIKTOK"]},
    {"id": "L05", "personaje": "SANTI",    "texto": "Tranquila, Vale, ahorita reinicio el módem con los datos.", "pausa_post": 0.30, "hi": ["MÓDEM", "DATOS"]},
    {"id": "L06", "personaje": "GUERO",    "texto": "¡No manches! En el norte nunca se va la luz así, compa.", "pausa_post": 0.25, "hi": ["NORTE", "LUZ"]},
    {"id": "L07", "personaje": "CHAYO",    "texto": "¡Ay ya, Güero, mejor ayúdale al señor de la luz!", "pausa_post": 0.30, "hi": ["GÜERO", "AYÚDALE"]},
    {"id": "L08", "personaje": "BRIAN",    "texto": "Tranquilos todos, yo ya le dije al de la luz qué cable jalar.", "pausa_post": 0.25, "hi": ["CABLE", "JALAR"]},
    {"id": "L09", "personaje": "MIKE",     "texto": "¡No te hagas, Brian, si tú nomás estabas viendo desde la banqueta!", "pausa_post": 0.35, "hi": ["BRIAN", "BANQUETA"]},
    {"id": "L10", "personaje": "DON_BETO", "texto": "Cinco minutos sin luz y ya sienten el fin del mundo... aquí tenemos calefacción propia, mijo.", "pausa_post": 0.45, "hi": ["FIN", "CALEFACCIÓN"]},
    {"id": "L11", "personaje": "KEVIN",    "texto": "¡Ya volvió la luz, Doña Lety! ¡Se salvaron las cocas!", "pausa_post": 0.30, "hi": ["VOLVIÓ", "COCAS"]},
    {"id": "L12", "personaje": "BRIAN",    "texto": "Un día normal en mi colonia... ni en la tele hay tanto drama.", "pausa_post": 1.15, "hi": ["COLONIA", "DRAMA"]},
]


def wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())


def trim_and_pitch(src: Path, dst: Path, pitch_factor: float = 1.0, rate: float = 1.0):
    sr_new = int(24000 * pitch_factor)
    atempo = max(0.5, min(2.0, rate / pitch_factor))
    af = (
        f"silenceremove=start_periods=1:start_silence=0.04:start_threshold=-40dB,"
        f"areverse,silenceremove=start_periods=1:start_silence=0.04:start_threshold=-40dB,areverse,"
        f"asetrate={sr_new},aresample=44100,atempo={atempo:.4f},"
        f"loudnorm=I=-15:TP=-1.5:LRA=11"
    )
    subprocess.run(["ffmpeg", "-y", "-i", str(src), "-ac", "1", "-ar", "44100", "-af", af, str(dst)],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def gen_chatterbox_validado(model, texto: str, ref_path: Path, out_raw: Path, seed_base=200):
    import torch
    import soundfile as sf
    expected = max(1.4, len(texto) / 13.0)
    best_path, best_err = None, 999.0
    for attempt in range(5):
        torch.manual_seed(seed_base + attempt * 19)
        wav = model.generate(
            texto, language_id="es", audio_prompt_path=str(ref_path),
            exaggeration=0.62, cfg_weight=0.65,
        )
        arr = wav.squeeze(0).detach().cpu().numpy()
        dur = len(arr) / float(model.sr)
        err = abs(dur - expected) / expected
        tmp_try = out_raw.with_suffix(f".try{attempt}.wav")
        sf.write(str(tmp_try), arr, model.sr)
        if err < best_err:
            best_err, best_path = err, tmp_try
        if 0.55 * expected <= dur <= 1.55 * expected:
            break
    best_path.replace(out_raw)
    for f in out_raw.parent.glob(out_raw.stem + ".try*.wav"):
        f.unlink(missing_ok=True)


def main():
    import torch
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = gvc.load_chatterbox_mx(device=device, use_mx=True)
    ref_wav = ASSETS / "mi_voz.wav"

    # Perfiles temporales de voz mexicana mientras graban familiares mañana
    edge_cfg = {
        "LETY":    ("es-MX-DaliaNeural", "-4%", "-14Hz"),
        "MAMA":    ("es-MX-DaliaNeural", "+0%", "-4Hz"),
        "VALERIA": ("es-MX-DaliaNeural", "+5%", "+14Hz"),
        "CHAYO":   ("es-MX-DaliaNeural", "+10%", "+22Hz"),
    }
    cb_cfg = {
        "BRIAN":    (1.06, 1.05),
        "KEVIN":    (1.22, 1.08),
        "MIKE":     (0.94, 1.02),
        "SANTI":    (1.12, 1.02),
        "GUERO":    (0.98, 1.04),
        "DON_BETO": (0.80, 0.92),
    }

    clips = []
    lipsync_map = {}
    whisper_words = []
    cur_t = 0.40

    # Cargar Faster-Whisper UNA sola vez en CPU int8 (ultra rapido, cero conflicto con cuBLAS/VRAM de Chatterbox)
    from faster_whisper import WhisperModel
    print("Cargando Faster-Whisper (small, int8 CPU) para sincronizacion palabra por palabra...")
    w_model = WhisperModel("small", device="cpu", compute_type="int8")

    for idx, item in enumerate(LINES):
        lid = item["id"]
        pers = item["personaje"]
        raw = TMP / f"{lid}_raw.wav"
        clean = TMP / f"{lid}.wav"
        if pers in edge_cfg:
            voice, rate, pitch = edge_cfg[pers]
            mp3 = TMP / f"{lid}.mp3"
            subprocess.run([EDGE_TTS, "--voice", voice, "--rate", rate, "--pitch", pitch, "--text", item["texto"], "--write-media", str(mp3)], check=True)
            trim_and_pitch(mp3, clean, 1.0, 1.0)
        else:
            gen_chatterbox_validado(model, item["texto"], ref_wav, raw, seed_base=300 + idx * 31)
            pf, rt = cb_cfg[pers]
            trim_and_pitch(raw, clean, pitch_factor=pf, rate=rt)

        dur = wav_duration(clean)
        st = round(cur_t, 3)
        en = round(cur_t + dur, 3)

        # 1. Rhubarb Lip Sync (fonemas 2D reales)
        cues = lr.analyze_wav(clean, recognizer="phonetic")
        lipsync_map[lid] = {"personaje": pers, "start": st, "end": en, "cues": cues}

        # 2. Faster-Whisper (timestamps exactos palabra por palabra via numpy 16kHz!)
        audio_16k = sw.load_wav_16k_float32(clean)
        segs, _ = w_model.transcribe(audio_16k, language="es", word_timestamps=True, vad_filter=False)
        line_words = []
        for sg in segs:
            if not sg.words:
                continue
            for wd in sg.words:
                wt = wd.word.strip()
                if wt:
                    line_words.append({
                        "word": wt,
                        "start": round(st + wd.start, 3),
                        "end": round(st + wd.end, 3),
                        "hi": wt.strip(".,¿?¡!...").upper() in {h.upper() for h in item["hi"]},
                    })
        whisper_words.append({"id": lid, "personaje": pers, "start": st, "end": en, "words": line_words})

        clips.append({**item, "file": str(clean), "start": st, "end": en, "dur": round(dur, 3)})
        print(f"  {lid} [{pers:8s}] {st:5.2f}s -> {en:5.2f}s | {len(cues):2d} fonemas | {len(line_words):2d} palabras Whisper")
        cur_t += dur + item["pausa_post"]

    total_dur = round(cur_t + 0.35, 3)

    # Mezcla de audio master: SIN musica (solo ambiente CDMX + SFX de chispazo, pop '!', fogata, encendido + voces)
    sr = 44100
    n_tot = int(total_dur * sr)
    mix = [0.0] * n_tot
    rng = random.Random(99)
    lp = 0.0

    t_spark = clips[0]["end"] - 0.15       # chispazo del transformador al final de L01
    t_pop   = clips[3]["start"]            # pop/ding cuando Valeria nota el porton trabado
    t_f_s, t_f_e = clips[9]["start"] - 0.2, clips[9]["end"] + 0.4  # fogata de Don Beto (L10)
    t_power = clips[10]["start"] - 0.18    # sonido de regreso de luz (L11)

    for i in range(n_tot):
        t = i / sr
        w = rng.uniform(-1.0, 1.0)
        lp = 0.96 * lp + 0.04 * w
        amb = lp * 0.065

        # Chispazo electrico + apagon (zumbido cayendo)
        spark = 0.0
        if t_spark <= t <= t_spark + 0.42:
            dt = t - t_spark
            spark = (w * 0.45 * math.exp(-dt * 9.0) + math.sin(2 * math.pi * (240 - dt * 360) * dt) * 0.25 * math.exp(-dt * 5.0))

        # Pop/ding comico en reaccion de Valeria
        pop = 0.0
        if t_pop <= t <= t_pop + 0.18:
            dt = t - t_pop
            pop = math.sin(2 * math.pi * (880 + dt * 420) * dt) * math.exp(-dt * 22.0) * 0.22

        # Crepitar de fogata en la esquina de Don Beto
        fire = (w * 0.14 if rng.random() < 0.010 else lp * 0.05) if (t_f_s <= t <= t_f_e) else 0.0

        # Sonido positivo de regreso de energia electrica (hum subiendo + ding)
        pwr = 0.0
        if t_power <= t <= t_power + 0.35:
            dt = t - t_power
            pwr = math.sin(2 * math.pi * (330 + dt * 780) * dt) * math.exp(-dt * 7.0) * 0.22

        mix[i] = amb + spark + pop + fire + pwr

    # Superponer voces limpias
    for c in clips:
        with wave.open(c["file"], "rb") as wf:
            raw_b = wf.readframes(wf.getnframes())
            samples = struct.unpack("<" + "h" * (len(raw_b) // 2), raw_b)
        off = int(c["start"] * sr)
        for k, s in enumerate(samples):
            if off + k < n_tot:
                mix[off + k] += (s / 32768.0) * 0.94

    out_wav = ASSETS / "apagon_master.wav"
    pcm = []
    for i, v in enumerate(mix):
        t = i / sr
        fade = min(1.0, t / 0.10) * min(1.0, (total_dur - t) / 0.28)
        pcm.append(int(max(-0.96, min(0.96, v * fade)) * 32767))
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(struct.pack("<" + "h" * len(pcm), *pcm))

    meta = {"total_dur": total_dur, "fps": 30, "total_frames": int(math.ceil(total_dur * 30)), "clips": clips}
    (ASSETS / "apagon_tiempos.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    (ASSETS / "apagon_lipsync.json").write_text(json.dumps(lipsync_map, indent=2, ensure_ascii=False), encoding="utf-8")
    (ASSETS / "apagon_whisper.json").write_text(json.dumps(whisper_words, indent=2, ensure_ascii=False), encoding="utf-8")
    shutil.rmtree(TMP, ignore_errors=True)
    print(f"\nOK! Audio coral: {out_wav} ({total_dur:.2f}s | {meta['total_frames']} frames)")


if __name__ == "__main__":
    main()
