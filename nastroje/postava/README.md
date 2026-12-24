# Jak vznikla 3D postava

Tyhle skripty vyrobí soubor `postava.js`. Pro běžné úpravy aplikace nejsou potřeba, jen když chceš změnit tvar těla nebo svalů.

## Příprava

- Python 3.13 a knihovny v těchto verzích: `pip install bpy==5.3.1 numpy==2.5.3 scipy==1.18.1 scikit-image==0.26.0 trimesh==5.2.6 matplotlib==3.11.2 pillow xatlas==0.0.11` (`bpy` je Blender jako knihovna)
- Základní tělo z projektu MakeHuman, stažené do této složky:

```
git clone https://github.com/makehumancommunity/makehuman
git -C makehuman checkout a8bc2d54ff0ac92e78ff71431b1023eda42bf482
```

## Spuštění

V této složce postupně:

```
python s0.py       # hladké tělo
python sculpt.py   # svaly
python bake.py     # textury a kosti, přepíše postava.js
```

Potom zvyš verzi a spusť `python nastroje/verze.py` podle [návodu](../../NAVOD.md).

## Co kde měnit

- Typ postavy (svalnatost, proporce): `MIX` v `base.py`
- Poloha, šířka a výška svalů: `muscles` a `POLY` v `mus.py`
- Délka a volnost kraťas: `cutf` a část „kratasy“ v `bake.py`
- Náhled těla bez aplikace: `python show.py full` (po `sculpt.py`), výsledek je `show.png`

## Licence

Z MakeHuman se používají jen data postavy (`data/`), která jsou pod CC0. Kód programu MakeHuman se nepoužívá.
