"""Po úpravě souborů aplikace spusť: python nastroje/verze.py
Přepočítá značku v sw.js, podle které telefon pozná novou verzi."""
import hashlib, json, pathlib, re

koren = pathlib.Path(__file__).resolve().parent.parent
sw = koren / "sw.js"
text = sw.read_text(encoding="utf-8")
soubory = ["index.html"] + [f for f in json.loads(re.search(r"F=(\[.*?\]);", text).group(1)) if f != "./"]
otisk = hashlib.sha1(b"".join((koren / f).read_bytes() for f in soubory)).hexdigest()[:10]
sw.write_text(re.sub(r'V="cviceni-[0-9a-f]+"', f'V="cviceni-{otisk}"', text), encoding="utf-8")
print("sw.js:", otisk, "souborů:", len(soubory))
