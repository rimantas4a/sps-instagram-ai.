"""SPS konkurentų TikTok apžvalga be mokamų įrankių.

python3 konkurentai.py kanalai.json OUT [--dienos 7] [--top 3]
Kiekvienam kanalui paima naujausius viešus video, palygina peržiūras su to kanalo mediana
ir iš geriausių kiekvienos kalbos video padaro pirmų 3 s bei viso video kadrų lapus.
Rezultatas: OUT/konkurentai.json, OUT/<kalba>_<id>_hook.jpg, OUT/<kalba>_<id>_visas.jpg
"""
import argparse, json, re, statistics, subprocess, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")


def curl(url, *extra):
    return subprocess.run(["curl", "-sL", "--compressed", "-m", "40", "-A", UA, *extra, url],
                          capture_output=True).stdout.decode("utf-8", "replace")


def scripts(html):
    for body in re.findall(r"<script[^>]*application/json[^>]*>(.*?)</script>", html, re.S):
        try:
            yield json.loads(body)
        except ValueError:
            pass


def find(node, key):
    if isinstance(node, dict):
        if key in node:
            yield node[key]
        for v in node.values():
            yield from find(v, key)
    elif isinstance(node, list):
        for v in node:
            yield from find(v, key)


def channel(lang, handle):
    for attempt in range(3):
        videos = {}
        for data in scripts(curl(f"https://www.tiktok.com/embed/@{handle}")):
            for lst in find(data, "videoList"):
                for v in lst or []:
                    if v.get("id") and v.get("playCount") is not None:
                        videos[v["id"]] = v
        if videos:
            break
        time.sleep(2 * (attempt + 1))
    # Vaizdo įrašo ID viršutiniai bitai yra jo sukūrimo laikas.
    rows = [dict(kalba=lang, kanalas=handle, id=i, url=f"https://www.tiktok.com/@{handle}/video/{i}",
                 paskelbta=int(i) >> 32, perziuros=int(v["playCount"]), aprasymas=v.get("desc", ""))
            for i, v in videos.items()]
    if rows:
        med = statistics.median(r["perziuros"] for r in rows)
        for r in rows:
            r["mediana"] = med
            r["kartai"] = round(r["perziuros"] / med, 2) if med else None
    return rows


def details(row, out):
    jar = out / f"{row['id']}.jar"
    mp4 = out / f"{row['id']}.mp4"
    try:
        html = curl(row["url"], "-c", str(jar))
        m = re.search(r'id="__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>(.*?)</script>', html, re.S)
        item = json.loads(m[1])["__DEFAULT_SCOPE__"]["webapp.video-detail"]["itemInfo"]["itemStruct"]
        row["trukme_s"] = item["video"].get("duration")
        row["statistika"] = item.get("stats")
        curl(item["video"]["playAddr"], "-b", str(jar), "-e", "https://www.tiktok.com/", "-o", str(mp4))
        base = out / f"{row['kalba']}_{row['id']}"
        n = max(row["trukme_s"] or 12, 1)
        for name, vf, extra in [("hook", "fps=2,scale=300:-2,tile=6x1", ["-t", "3"]),
                                ("visas", f"fps=12/{n},scale=300:-2,tile=6x2", [])]:
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *extra, "-i", str(mp4), "-vf", vf,
                            "-frames:v", "1", f"{base}_{name}.jpg"], check=True)
            row[f"kadrai_{name}"] = f"{base}_{name}.jpg"
    except Exception as e:
        row["klaida"] = f"{type(e).__name__}: {e}"[:200]
    finally:
        jar.unlink(missing_ok=True)
        mp4.unlink(missing_ok=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("kanalai"); p.add_argument("out", type=Path)
    p.add_argument("--dienos", type=float, default=7)
    p.add_argument("--top", type=int, default=3)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    chans = [(l, h) for l, hs in json.load(open(a.kanalai)).items() for h in hs]
    with ThreadPoolExecutor(4) as ex:
        got = list(ex.map(lambda c: channel(*c), chans))
    empty = [f"{l}:{h}" for (l, h), r in zip(chans, got) if not r]
    now = time.time()
    fresh = [r for rows in got for r in rows if now - r["paskelbta"] <= a.dienos * 86400]
    for r in fresh:
        r["amzius_val"] = round((now - r["paskelbta"]) / 3600)
        r["paskelbta"] = time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime(r["paskelbta"]))
    fresh.sort(key=lambda r: -(r["kartai"] or 0))
    top = []
    for lang in dict.fromkeys(l for l, _ in chans):
        used = {}
        for r in (x for x in fresh if x["kalba"] == lang):
            if used.get(r["kanalas"], 0) < 2 and sum(used.values()) < a.top:
                used[r["kanalas"]] = used.get(r["kanalas"], 0) + 1
                top.append(r)
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(lambda r: details(r, a.out), top))
    json.dump(dict(top=top, visi=fresh, be_duomenu=empty), open(a.out / "konkurentai.json", "w"),
              ensure_ascii=False, indent=1)
    print("kanalai", len(chans), "| be duomenų", empty)
    for r in top:
        print(r["kalba"], r["kanalas"], r["perziuros"], f"{r['kartai']}x", f"{r['amzius_val']}h",
              r.get("klaida", "ok"), "|", r["aprasymas"][:90])


if __name__ == "__main__":
    main()
