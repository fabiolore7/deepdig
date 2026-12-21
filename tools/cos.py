import re, json, time, sys, os, urllib.request, urllib.parse, html, hashlib
UA = {"User-Agent": "deepdig-research/0.1"}
CACHE = "/home/user/pipe/cache"; os.makedirs(CACHE, exist_ok=True)
def get(url, hdr=None):
    k = os.path.join(CACHE, hashlib.md5(url.encode()).hexdigest())
    if os.path.exists(k): return open(k, encoding="utf-8").read()
    req = urllib.request.Request(url, headers={**UA, **(hdr or {})})
    for a in range(3):
        try:
            with urllib.request.urlopen(req, timeout=40) as r: t = r.read().decode("utf-8", "replace")
            open(k, "w", encoding="utf-8").write(t); time.sleep(1.2); return t
        except Exception as e:
            err = e; time.sleep(5)
    raise err
def search(q):
    h = get("https://cosine.club/fragments/search-input?" + urllib.parse.urlencode({"q": q, "mode": "homepage"}), {"HX-Request": "true"})
    out = []
    for m in re.finditer(r'href="/track/(\d+)-([^"]+)"[^>]*>(.*?)</a>', h, re.S):
        out.append((m.group(1), m.group(2), html.unescape(re.sub(r"<[^>]+>", " ", m.group(3))).strip()))
    return out
def track(tid_slug):
    h = get("https://cosine.club/track/" + tid_slug)
    m = re.search(r'<script id="jsonld-schema" type="application/ld\+json">(.*?)</script>', h, re.S)
    g = json.loads(m.group(1))["@graph"]
    src = next(x for x in g if x.get("@id", "").endswith("#source-track"))
    sims = []
    for x in g:
        if x.get("@type") == "ItemList":
            for e in x["itemListElement"]:
                it = e["item"]; s = re.search(r"(\d+)%", e.get("description", ""))
                yt = re.search(r"/vi/([^/]+)/", it.get("image", ""))
                sims.append({"cid": it["url"].split("/track/")[1], "title": it["name"], "artist": it["byArtist"]["name"],
                             "yt": yt.group(1) if yt else None, "sim": int(s.group(1)) / 100 if s else None})
    dg = [u for u in (src.get("sameAs") or []) if "discogs" in u]
    syt = re.search(r"/vi/([^/]+)/", src.get("image", ""))
    return {"title": src["name"], "artist": src["byArtist"]["name"], "discogs": dg[0] if dg else None, "yt": syt.group(1) if syt else None, "similar": sims}
if __name__ == "__main__":
    print(search(sys.argv[1])[:5])
