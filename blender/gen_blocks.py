# Splits each episode script into ~10 s voice-over blocks (18-24 words, cut at sentence ends) and designs
# 5 shots per block (3 for the Part 2 recap). Writes ..\epN\blocks_epN.json - the voices are generated from vo_line.
# Run with any Python 3 (or Blender's):  python gen_blocks.py
import json, os, re
from guiones import SCRIPTS, TITLES, RECAP, DUR, shot_frames

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# keyword -> scene, first match wins; with no match the block keeps the previous scene
RULES = {
    "ep2": [(r"trineo|vela|esquís|granero|Carrera|salida|Disparo|giré|gemelos|cadena de treinta|Lola delante", "race"),
            (r"grieta|crujió|ojo|agua negra|hundió|orilla|abrió|mitad del lago|nota|Grité", "lake"),
            (r"patines|ayuntamiento|termómetro|escuela", "school"),
            (r"Ernesto|abuela|Remedios|alcalde|entradas|Lola dice|Lola nunca", "town"),
            (r"lago|canta|congela|sonar|naves|hielo|nana|miedo|ánimo|cable|láser|Suecia", "lake")],
    "ep3": [(r"teteras|pájaros|árbitro|campanita|Perdemos|perros|aullaron", "props"),
            (r"órgano|caña|fuelle|melodía|Concurso|Medianoche|escenario|mesas|plaza|jurado|premio|Pasos|Capa|Sombrero|concursantes|inscribió|Silbó|clases|ventana", "plaza"),
            (r"montaña|contesta|cerca|ensayando|oigo|oír|cama|cien años", "mountain"),
            (r"abuela|Remedios|aire frío|Lola no sabe", "town")],
    "ep4": [(r"casas|mano azul|seis dedos|Había dos|nuestra|Mojada|Del lado", "doors"),
            (r"abuela|Remedios|pez|algas|alarma|avisar", "town"),
            (r"playa|cadena|barc|perro|Bombilla|cristal|ducha|remos|alquiló|palo|remover|sombras|olas|mar|agua|luz|brill|orilla|arena|aplaud|mano", "beach")],
    "ep5": [(r"grúa|monumento|Piedra Viajera|alcalde|Empujamos|mangueras|pista|hielo fino|doscientas|deslizó|apuesta\. Tres|pagó", "plaza5"),
            (r"muro|línea curva|llover|agua bajó|hueco donde|barranco|Siglo|colocando|Encajó|chocó|Directa", "aerial"),
            (r"escondite|palets|cámara|fotos|noches dentro|Cientos", "hideout"),
            (r"abuela Remedios|América|hiela|bar desde|bote", "town"),
            (r"llano|piedras|rastro|tirón|imán|Abuela|enormes", "plain")],
}
DEFAULT = {"ep2": "town", "ep3": "town", "ep4": "beach", "ep5": "plain"}

CHARS = [(r"\babuela\b|Remedios", "Abuela"), (r"\bLola\b", "Lola"), (r"alcalde|jurado", "Alcalde"),
         (r"alcalde", "Fermin"), (r"Ernesto|Bombilla", "DonErnesto"), (r"Bombilla|perro", "Bombilla"),
         (r"gemelos", "Gemelos"), (r"constru|torre|trineo con vela|órgano|caseta|mangueras", "Nico"),
         (r"Silbón|Tres metros|Capa negra|se inscribió", "Silbon")]
EXPR = [(r"Grité|miedo|crujió|grieta|sombras|seis dedos|Pasos|horrible|esconderse|tarde|terrible|aullaron", "scared"),
        (r"ojo|enorme|Tres metros|entendí|lo vi|Un muro|Había dos|Directa", "surprised"),
        (r"premio|euros|risa|salvaron|nombre|aplaudía|Con viento|clases|ganar|tres mil", "happy"),
        (r"prohibido|Nadie le cree|no le hace gracia", "angry")]

# 5 sizes per block, rotating so two adjacent shots never share a size (also across blocks)
PATTERNS = [["WS", "MCU", "POV", "LOW", "CU"], ["OTS", "CU", "WS", "MS", "POV"],
            ["HIGH", "MS", "INSERT", "CU", "OTS"], ["LOW", "WS", "MCU", "POV", "MS"]]
RECAP_PATTERN = ["WS", "POV", "CU"]
ES = {"WS": "Plano general", "MS": "Plano medio", "MCU": "Plano medio corto", "CU": "Primer plano",
      "POV": "Plano subjetivo (lo que ve Teo)", "LOW": "Contrapicado", "HIGH": "Picado", "OTS": "Por encima del hombro",
      "INSERT": "Plano detalle"}


def split(text, lo=18, hi=24):
    sents = re.findall(r'[^.!?…]+(?:[.!?…]+["»”]?|$)', text.replace("\n", " "))
    blocks, cur = [], []
    for s in (x.strip() for x in sents if x.strip()):
        n = len(" ".join(cur).split())
        m = n + len(s.split())
        if cur and ((n >= lo and m > hi) or (n >= 8 and m > hi + 6)):  # a long sentence starts its own block
            blocks.append(" ".join(cur))
            cur = []
        cur.append(s)
    if cur:
        if blocks and len(" ".join(cur).split()) < 8:  # tiny tail joins the previous block
            blocks[-1] += " " + " ".join(cur)
        else:
            blocks.append(" ".join(cur))
    return blocks


def design(ep):
    p1, p2 = SCRIPTS[ep].split("[END PART 1]")
    lines = [(1, b) for b in split(p1)] + [(2, RECAP[ep])] + [(2, b) for b in split(p2)]
    scene, out, cat_done = DEFAULT[ep], [], set()
    for i, (part, vo) in enumerate(lines, 1):
        recap = vo is RECAP[ep]
        for rx, sc in RULES[ep]:
            if re.search(rx, vo):
                scene = sc
                break
        chars = ["Teo"] + [c for rx, c in CHARS if re.search(rx, vo) and c not in ("Teo",)]
        chars = list(dict.fromkeys(chars))
        if scene == "town" and "Olmedo" not in chars and i % 4 == 0:
            chars.append("Olmedo")  # the sisters comment from their bench
        if part not in cat_done and i % 3 == 2:
            chars.append("Polvora")  # hidden once per part
            cat_done.add(part)
        expr = next((e for rx, e in EXPR if re.search(rx, vo)), "neutral")
        pat = RECAP_PATTERN if recap else PATTERNS[(i - 1) % len(PATTERNS)]
        last_p1 = part == 1 and (i == len(lines) or lines[i][0] == 2)
        shots = []
        for k, size in enumerate(pat, 1):
            subj = "Teo"
            if last_p1 and k in (2, 4):
                subj = "Abuela"  # cliffhanger: close on grandma's question, then Teo
            elif k == 2 and len(chars) > 1 and chars[1] not in ("Polvora", "Olmedo"):
                subj = chars[1]
            if last_p1 and k == 5:
                size = "CU"
            shots.append({"shot": f"b{i:02d}_s{k}", "size": size, "subject": subj,
                          "desc": f"{ES[size]} · {subj} · {scene}"})
        assert len(DUR[ep]) == len(lines), (ep, len(DUR[ep]), len(lines))
        for sh, n in zip(shots, shot_frames(ep, i, len(shots))):
            sh["frames"] = n
        out.append({"block": i, "part": part, "vo_line": vo, "words": len(vo.split()), "dur_s": DUR[ep][i - 1], "scene": scene,
                    "chars": chars, "expr": expr, "recap": recap, "cliffhanger": last_p1, "shots": shots})
    return {"episode": ep, "title": TITLES[ep], "blocks": out}


if __name__ == "__main__":
    for ep in SCRIPTS:
        d = design(ep)
        os.makedirs(os.path.join(ROOT, ep), exist_ok=True)
        path = os.path.join(ROOT, ep, f"blocks_{ep}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
        n = len(d["blocks"])
        print(f"{ep}: {n} blocks, {sum(len(b['shots']) for b in d['blocks'])} shots, "
              f"part1 {sum(b['part'] == 1 for b in d['blocks'])} blocks -> {path}")
