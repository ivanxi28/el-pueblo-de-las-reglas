"""Recolector de virales. Uso: python3 -I recolector.py salida.json [URL de vídeos de TikTok...]
Lee TikTok (vídeos, perfiles propios), YouTube (más vistos de la semana por nicho),
Google Trends y kworb España. Solo lectura, pocas peticiones, sin iniciar sesión."""
import json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0 Safari/537.36"
PERFILES = ["curiosidades.en.bloques", "granadasincontar", "lagranadacuriosa", "larpniverse", "synelite1"]
NICHOS = ["historia animada ia", "historias roblox", "en este pueblo", "curiosidades", "historia de granada", "in this town roblox", "ai animation story"]
SEMANA = "CAMSBAgDEAE%3D"  # orden por vistas, última semana, vídeos

def baja(url):
    r = subprocess.run(["curl", "-sL", "-m", "30", "--compressed", "-A", UA, "-H", "Accept-Language: es-ES,es;q=0.9", url], capture_output=True)
    return r.stdout.decode("utf-8", "replace")

def tiktok(url):
    m = re.search(r'__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>(.*?)</script>', baja(url), re.S)
    return json.loads(m[1]).get("__DEFAULT_SCOPE__", {}) if m else {}

def perfil(u):
    d = tiktok("https://www.tiktok.com/@" + u).get("webapp.user-detail", {})
    i = d.get("userInfo", {})
    return {"usuario": u, "codigo": d.get("statusCode"), "stats": i.get("statsV2") or i.get("stats")}

def video(url):
    d = tiktok(url).get("webapp.video-detail", {})
    i = d.get("itemInfo", {}).get("itemStruct")
    if not i:
        return {"url": url, "error": d.get("statusMsg") or "sin datos"}
    v = i.get("video", {})
    out = {"url": url, "autor": i["author"]["uniqueId"], "texto": i.get("desc"), "creado": i.get("createTime"),
           "duracion": v.get("duration"), "stats": i.get("statsV2") or i.get("stats"),
           "sonido": i.get("music", {}).get("title"), "ia": i.get("aigcLabelType"),
           "herramientas": [a.get("keyword") for a in i.get("anchors") or []]}
    subs = v.get("subtitleInfos") or []
    out["idiomas_guion"] = [s.get("LanguageCodeName") for s in subs]
    return out

def recorre(o, clave):
    if isinstance(o, dict):
        if clave in o: yield o[clave]
        for x in o.values(): yield from recorre(x, clave)
    elif isinstance(o, list):
        for x in o: yield from recorre(x, clave)

def youtube(q):
    h = baja(f"https://www.youtube.com/results?search_query={quote(q)}&sp={SEMANA}")
    m = re.search(r"ytInitialData\s*=\s*(\{.*?\});</script>", h, re.S)
    if not m: return {"busqueda": q, "error": "sin datos"}
    txt = lambda o: (o or {}).get("simpleText") or "".join(r["text"] for r in (o or {}).get("runs", []))
    vs = [{"titulo": txt(v.get("title")), "canal": txt(v.get("ownerText")), "vistas": txt(v.get("viewCountText")),
           "publicado": txt(v.get("publishedTimeText")), "duracion": txt(v.get("lengthText")),
           "url": "https://www.youtube.com/watch?v=" + v["videoId"]} for v in recorre(json.loads(m[1]), "videoRenderer")]
    return {"busqueda": q, "videos": vs[:10]}

def google():
    x = baja("https://trends.google.com/trending/rss?geo=ES")
    return re.findall(r"<item>\s*<title>(.*?)</title>.*?<ht:approx_traffic>(.*?)</ht:approx_traffic>", x, re.S)

def kworb():
    x = baja("https://kworb.net/youtube/trending/es.html")
    return re.findall(r'youtu\.be/([\w-]{11})"[^>]*>(.*?)</a>', x)[:20]

if __name__ == "__main__":
    with ThreadPoolExecutor(4) as p:
        fs = {"perfiles": [p.submit(perfil, u) for u in PERFILES], "videos": [p.submit(video, u) for u in sys.argv[2:]],
              "youtube": [p.submit(youtube, q) for q in NICHOS], "google": [p.submit(google)], "kworb": [p.submit(kworb)]}
        res = {}
        for k, l in fs.items():
            res[k] = []
            for f in l:
                try: res[k].append(f.result())
                except Exception as ex: res[k].append({"error": repr(ex)})
    json.dump(res, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
