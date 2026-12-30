"""
Clonación y generación de voz local en español MEXICANO (es-MX / es-419)
usando Chatterbox-Multilingual + checkpoint oficial ResembleAI/Chatterbox-Multilingual-es-mx-latam (MIT)
corriendo en tu RTX 4070 con el Python embebido de ComfyUI.

Uso:
    python_embeded\python.exe generar_voz_chatterbox.py "Texto del guion" --ref assets/mi_voz.wav --salida assets/prueba_voz_mx.wav
"""

import argparse
import sys
from pathlib import Path


def load_chatterbox_mx(device="cuda", use_mx=True):
    import perth
    if getattr(perth, "PerthImplicitWatermarker", None) is None:
        class _NoOpWatermarker:
            def apply_watermark(self, wav, sample_rate):
                return wav
        perth.PerthImplicitWatermarker = _NoOpWatermarker

    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    model = ChatterboxMultilingualTTS.from_pretrained(device=device)

    if use_mx:
        from huggingface_hub import hf_hub_download
        from safetensors.torch import load_file
        print("Cargando pesos oficiales es-MX (ResembleAI/Chatterbox-Multilingual-es-mx-latam)...")
        ckpt_path = hf_hub_download(
            repo_id="ResembleAI/Chatterbox-Multilingual-es-mx-latam",
            filename="t3_es_mx_latam.safetensors",
        )
        state = load_file(ckpt_path, device=device)
        model.t3.load_state_dict(state)
        print("Checkpoint es-MX cargado correctamente.")

    return model


def main() -> None:
    parser = argparse.ArgumentParser(description="Genera voz clonada en español mexicano con Chatterbox es-MX (MIT).")
    parser.add_argument("texto", help="Texto del guion a narrar.")
    parser.add_argument("--ref", default="assets/mi_voz.wav", help="Audio de referencia (~10-15s limpio).")
    parser.add_argument("--idioma", default="es", help="Código de idioma (por defecto 'es').")
    parser.add_argument("--salida", default="assets/prueba_voz_mx.wav", help="Ruta del archivo WAV de salida.")
    parser.add_argument("--exaggeration", type=float, default=0.60, help="Expresividad (0.25 a 1.0).")
    parser.add_argument("--cfg-weight", type=float, default=0.65, help="Fidelidad al acento y voz de referencia.")
    parser.add_argument("--seed", type=int, default=42, help="Semilla reproducible.")
    parser.add_argument("--no-mx", action="store_true", help="Desactiva el checkpoint es-MX y usa el base.")
    args = parser.parse_args()

    ref_path = Path(args.ref)
    if not ref_path.exists():
        print(
            f"ERROR: No se encontró el audio de referencia en: {ref_path.resolve()}\n"
            "Guarda una grabación limpia (~10-15s) en assets/voces_ref/ y vuelve a intentarlo.",
            file=sys.stderr,
        )
        sys.exit(2)

    import torch
    import soundfile as sf

    torch.manual_seed(args.seed)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Inicializando Chatterbox en {device}...")
    model = load_chatterbox_mx(device=device, use_mx=not args.no_mx)

    print(f"Generando audio mexicano con referencia ({ref_path.name})...")
    wav = model.generate(
        args.texto,
        language_id=args.idioma,
        audio_prompt_path=str(ref_path),
        exaggeration=args.exaggeration,
        cfg_weight=args.cfg_weight,
    )

    out_path = Path(args.salida)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    audio_np = wav.squeeze(0).detach().cpu().numpy()
    sf.write(str(out_path), audio_np, model.sr)
    print(f"Voz generada en: {out_path.resolve()} ({len(audio_np) / model.sr:.2f}s)")


if __name__ == "__main__":
    main()
