"""Poly Haven models (CC0) used in the film: python3 fetch_assets.py"""
import json, os, urllib.request as u
H = {"User-Agent": "asset-fetch"}
get = lambda x: u.urlopen(u.Request(x, headers=H)).read()
for a, res in (("rubber_duck_toy", "2k"), ("flower_gazania", "1k"), ("periwinkle_plant", "1k"), ("grass_medium_01", "1k")):
    g = json.loads(get(f"https://api.polyhaven.com/files/{a}"))["gltf"][res]["gltf"]
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", a); os.makedirs(d + "/textures", exist_ok=True)
    open(f"{d}/{a}.gltf", "wb").write(get(g["url"]))
    for k, v in g["include"].items(): open(f"{d}/{k}", "wb").write(get(v["url"]))
    print(a, sum(v["size"] for v in g["include"].values()) // 1000, "kB")
