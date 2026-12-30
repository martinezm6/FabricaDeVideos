"""
Biblioteca de Satira y Elementos Graficos Mexicanos Originales v4.0 para "El Brian".
Genera graficos dinamicos en espanol mexicano (PNG con transparencia o textura 3D)
sin usar logotipos ni partidos reales:
  - Partidos politicos ficticios (MPT: Movimiento Progreso Total, PBC: Partido Bache Continuo)
  - Lonas vecinales / propaganda / anuncios de obra publica ("SEGUNDA ETAPA DEL BACHE")
  - Periodicos ficticios ("EL CHISMOSO DEL SUR") y portadas
  - Redes sociales ficticias, comentarios en vivo, chats vecinales
  - Encuestas y graficas manipuladas de satira
  - Documentos burocraticos, recibos, boletas de calificaciones y diplomas ridiculos
  - Helper 3D `crear_lona_3d()` para colgar cualquier grafico en la colonia o templete

Compatible tanto con Python con Pillow como dentro de Blender 5.3.1 (via puente ComfyUI).
"""

from __future__ import annotations
import json
import subprocess
import tempfile
from pathlib import Path

PYTHON_PIL = r"C:\Users\jaque\.gemini\antigravity\scratch\ComfyUI_windows_portable\python_embeded\python.exe"
FONT_BOLD = r"C:\Windows\Fonts\arialbd.ttf"
FONT_REG  = r"C:\Windows\Fonts\arial.ttf"

PARTIDOS_FICTICIOS = {
    "MPT": {"nombre": "MOVIMIENTO PROGRESO TOTAL", "siglas": "MPT", "color": "#6B21A8", "acento": "#FACC15", "lema": "Prometemos Prometer Mas"},
    "PBC": {"nombre": "PARTIDO DEL BACHE CONTINUO", "siglas": "PBC", "color": "#0F766E", "acento": "#F97316", "lema": "Obras Eternas, Resultados Luego"},
    "PFA": {"nombre": "FRENTE DE APLAUSOS",         "siglas": "PFA", "color": "#B91C1C", "acento": "#FDE047", "lema": "Primero la Foto, Luego Vemos"},
}


def _run_pil_script(spec: dict, out_png: str) -> str:
    """Genera el grafico PNG usando Pillow (directo o via subprocess puente desde Blender)."""
    try:
        from PIL import Image, ImageDraw, ImageFont
        _render_graphic_pil(spec, out_png)
        return str(out_png)
    except ImportError:
        tmp = Path(tempfile.gettempdir()) / "satira_v4_spec.json"
        tmp.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
        cmd = [
            PYTHON_PIL, "-c",
            f"import sys; sys.path.insert(0, r'{Path(__file__).parent}'); "
            f"import satira_grafica as sg, json; "
            f"sg._render_graphic_pil(json.loads(open(r'{tmp}', encoding='utf-8').read()), r'{out_png}')"
        ]
        subprocess.run(cmd, check=True)
        return str(out_png)


def _font(size: int, bold: bool = True):
    from PIL import ImageFont
    p = FONT_BOLD if bold else FONT_REG
    try:
        return ImageFont.truetype(p, size)
    except Exception:
        return ImageFont.load_default()


def _hex(h: str, a: int = 255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def _render_graphic_pil(spec: dict, out_png: str):
    from PIL import Image, ImageDraw
    tipo = spec["tipo"]
    W = int(spec.get("w", 1080))
    H = int(spec.get("h", 520))
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)

    if tipo == "lona_obra":
        partido = PARTIDOS_FICTICIOS.get(spec.get("partido", "MPT"), PARTIDOS_FICTICIOS["MPT"])
        c1 = _hex(partido["color"])
        c2 = _hex(partido["acento"])
        dr.rounded_rectangle([12, 12, W - 12, H - 12], radius=22, fill=(248, 248, 244, 255), outline=c1, width=14)
        dr.rectangle([12, 12, W - 12, 120], fill=c1)
        dr.text((48, 36), f"[{partido['siglas']}]  {partido['nombre']}", fill=c2, font=_font(38, True))
        dr.text((48, 150), spec.get("titulo", "GRAN INAUGURACION DE OBRA"), fill=(20, 22, 30, 255), font=_font(54, True))
        dr.text((48, 232), spec.get("subtitulo", "REPARACION HISTORICA DEL BACHE #42"), fill=c1, font=_font(36, True))
        dr.rounded_rectangle([48, 315, W - 48, 415], radius=14, fill=c2)
        dr.text((72, 342), spec.get("pie", "INVERSION: $4,800,000 MXN  |  PROXIMAMENTE: SEGUNDA ETAPA"), fill=(20, 20, 24, 255), font=_font(30, True))
        dr.text((48, 442), f"Lema oficial: \"{partido['lema']}\"", fill=(90, 95, 105, 255), font=_font(26, False))

    elif tipo == "periodico":
        dr.rectangle([0, 0, W, H], fill=(238, 232, 214, 255), outline=(35, 32, 28, 255), width=10)
        dr.rectangle([16, 16, W - 16, 118], fill=(28, 26, 24, 255))
        dr.text((42, 36), spec.get("cabecera", "EL CHISMOSO DEL SUR  |  EDICION EXTRA"), fill=(250, 214, 51, 255), font=_font(44, True))
        dr.text((42, 152), spec.get("titular", "INAUGURAN BACHE CON CIRCULO DE GIS"), fill=(180, 20, 24, 255), font=_font(48, True))
        dr.text((42, 232), spec.get("bajada", "Lic. Trujillo promete 'Segunda Etapa' mientras cae otro coche."), fill=(30, 30, 34, 255), font=_font(30, False))
        dr.line([42, 290, W - 42, 290], fill=(40, 40, 40, 255), width=4)
        dr.text((42, 315), spec.get("nota", "Colonia San Judas del Sur — Vecinos aplauden confundidos.\nOficial Ramirez llego 45 minutos tarde a tomar nota."), fill=(45, 45, 50, 255), font=_font(28, False))

    elif tipo == "grafica_manipulada":
        dr.rounded_rectangle([16, 16, W - 16, H - 16], radius=24, fill=(18, 22, 34, 238), outline=(250, 204, 21, 255), width=5)
        dr.text((48, 36), spec.get("titulo", "APROBACION DEL LIC. TRUJILLO (ENCUESTA PROPIA)"), fill=(250, 204, 21, 255), font=_font(32, True))
        barras = spec.get("barras", [("NOSOTROS", 99.8, "#22C55E"), ("LOS OTROS", 0.2, "#EF4444"), ("NO SABE", 0.0, "#64748B")])
        bx = 120
        for nombre, val, col in barras:
            bh = max(14, int((min(100, val) / 100.0) * 260))
            dr.rectangle([bx, 390 - bh, bx + 180, 390], fill=_hex(col))
            dr.text((bx + 20, 350 - bh), f"{val}%", fill=(255, 255, 255, 255), font=_font(30, True))
            dr.text((bx, 406), nombre, fill=(226, 232, 240, 255), font=_font(24, True))
            bx += 290
        dr.text((48, H - 58), spec.get("nota_pie", "*Encuesta realizada exclusivamente a 3 primos del candidato."), fill=(148, 163, 184, 255), font=_font(22, False))

    elif tipo == "red_social":
        dr.rounded_rectangle([24, 24, W - 24, H - 24], radius=28, fill=(24, 26, 32, 242), outline=(236, 72, 153, 255), width=5)
        dr.text((56, 48), f"@{spec.get('usuario', 'valeria_aesthetic_cdmx')}  [EN VIVO - {spec.get('viewers', '14')} viendo]", fill=(244, 114, 182, 255), font=_font(30, True))
        dr.text((56, 108), spec.get("texto", "Super aesthetic mi colonia hoy, cero estres!"), fill=(255, 255, 255, 255), font=_font(34, True))
        y = 186
        for com in spec.get("comentarios", ["@dona_conchita: ¡Quiten ese bache!", "@kevin_ok: Se ve el tambo atras", "@brian_oficial: Paguenme la coca"]):
            dr.rounded_rectangle([56, y, W - 56, y + 66], radius=14, fill=(38, 42, 54, 235))
            dr.text((76, y + 16), com, fill=(226, 232, 240, 255), font=_font(26, False))
            y += 80

    elif tipo == "boleta_diploma":
        dr.rectangle([14, 14, W - 14, H - 14], fill=(252, 248, 236, 255), outline=(180, 130, 30, 255), width=12)
        dr.text((56, 44), spec.get("titulo", "BOLETA OFICIAL — PRIMARIA ROSARIO CASTELLANOS"), fill=(22, 48, 92, 255), font=_font(34, True))
        dr.text((56, 102), f"Alumno: {spec.get('alumno', 'Brian Ramirez Lopez')}   |   Grado: 6o Primaria", fill=(30, 30, 35, 255), font=_font(28, True))
        y = 166
        for mat, cal in spec.get("materias", [("Matematicas", "5.0"), ("Civismo", "4.0"), ("Excusas Improvisadas", "10.0")]):
            dr.text((72, y), f"{mat}:", fill=(40, 40, 45, 255), font=_font(30, False))
            c = (200, 30, 30, 255) if float(cal) < 6 else (20, 130, 50, 255)
            dr.text((W - 220, y), str(cal), fill=c, font=_font(34, True))
            y += 58
        dr.text((56, H - 72), spec.get("sello", "OBSERVACION: 'Traer a Dona Rosaura de inmediato'"), fill=(180, 24, 28, 255), font=_font(26, True))

    Path(out_png).parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)


def generar_lona_obra(out_png, titulo="GRAN INAUGURACION", subtitulo="REPARACION DEL BACHE #42", pie="INVERSION: $4.8M  |  PROXIMAMENTE: SEGUNDA ETAPA", partido="MPT"):
    return _run_pil_script({"tipo": "lona_obra", "titulo": titulo, "subtitulo": subtitulo, "pie": pie, "partido": partido}, str(out_png))


def generar_periodico(out_png, titular="INAUGURAN BACHE CON CIRCULO DE GIS", bajada="Funcionarios aplauden; cae primer coche en 4 segundos"):
    return _run_pil_script({"tipo": "periodico", "titular": titular, "bajada": bajada}, str(out_png))


def generar_grafica_manipulada(out_png, titulo="APROBACION EN SAN JUDAS (ENCUESTA PROPIA)", barras=None):
    return _run_pil_script({"tipo": "grafica_manipulada", "titulo": titulo, "barras": barras or [("LIC. TRUJILLO", 99.4, "#22C55E"), ("EL BACHE", 0.6, "#EF4444")]}, str(out_png))


def generar_red_social(out_png, usuario="valeria_aesthetic", texto="Grabando en la colonia!", comentarios=None):
    return _run_pil_script({"tipo": "red_social", "usuario": usuario, "texto": texto, "comentarios": comentarios or ["@dona_conchita: Al grupo!", "@kevin_ok: Ya valio"]}, str(out_png))


def generar_boleta(out_png, alumno="Brian Ramirez Lopez", materias=None):
    return _run_pil_script({"tipo": "boleta_diploma", "alumno": alumno, "materias": materias or [("Matematicas", "5.2"), ("Historia", "5.8"), ("Improvisar Excusas", "10.0")]}, str(out_png))


def crear_lona_3d(name: str, png_path: str, width=3.8, height=1.8, loc=(0, 0, 2.2), rot=(0, 0, 0), parent=None):
    """Crea una lona o cartel 3D con la imagen generada en Blender (siempre >= 8 cm frente a muros)."""
    import bpy, bmesh
    bm = bmesh.new()
    hw, hh = width * 0.5, height * 0.5
    v0 = bm.verts.new((-hw, 0, -hh))
    v1 = bm.verts.new(( hw, 0, -hh))
    v2 = bm.verts.new(( hw, 0,  hh))
    v3 = bm.verts.new((-hw, 0,  hh))
    f = bm.faces.new((v0, v1, v2, v3))
    uv = bm.loops.layers.uv.new("UVMap")
    coords = [(0, 0), (1, 0), (1, 1), (0, 1)]
    for loop, c in zip(f.loops, coords):
        loop[uv].uv = c
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    if parent:
        ob.parent = parent
    mat = bpy.data.materials.new(f"Mat_{name}")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(png_path), check_existing=True)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.78
    ob.data.materials.append(mat)
    return ob
