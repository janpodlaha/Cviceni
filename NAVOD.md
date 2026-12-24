# Jak aplikaci upravit

Aplikace běží na https://janpodlaha.github.io/Cviceni/. Po každém nahrání do větve `main` se web nasadí sám.

## Postup

1. Uprav `index.html`.
2. Zvyš `VER` v `index.html` a dopiš změnu do `ZMENY.md`.
3. Spusť `python nastroje/verze.py`. Bez toho telefon novou verzi nepozná.
4. Nahraj do větve `main`.
5. Telefon novou verzi stáhne na pozadí a ukáže ji při dalším otevření. Číslo verze je v aplikaci dole v Historii.

## Co kde najdeš v `index.html`

| Konstanta | Obsah |
|---|---|
| `MOVES` | cviky: název, svaly, technika, dýchání, tempo, pohled kamery |
| `PLAN` | tréninky Po, St, Pá: cviky, série, opakování, pauzy |
| `BARS` | váhy os a kotoučů, z nich se počítají možné váhy (nejvýš 3 páry kotoučů) |
| `MEALS` | jídelníček |
| `POSE` | polohy těla na začátku a na konci každého cviku |
| `VER` | číslo verze |

- U cviku `ph` určuje fáze pohybu: cílová poloha (0 nebo 1), trvání v sekundách a `in` (nádech), `out` (výdech) nebo `hold` (výdrž).
- **ID cviků v `PLAN` neměň** (například `po_bench`). Váže se na ně uložená historie.
- Neměň ani názvy úložišť `cviceni_…`, jinak aplikace nenajde data v telefonu.

## Soubory

| Soubor | K čemu je |
|---|---|
| `index.html` | celá aplikace |
| `postava.js` | 3D postava, vygenerovaná, ručně se neupravuje |
| `three.min.js` | knihovna pro 3D |
| `sw.js` | provoz bez internetu |
| `manifest.webmanifest`, `ikona-*.png` | ikona na ploše telefonu |
| `pismo/` | písmo |
| `nastroje/verze.py` | označí novou verzi |
| `nastroje/postava/` | skripty, kterými vznikla 3D postava |

## Data a záloha

Zápisy jsou v telefonu. Když je v Historii zapnutá záloha, ukládají se i do souboru `zaloha.json` v samostatném **soukromém** repozitáři `cviceni-zaloha`. Klíč k němu zadáváš jen v aplikaci. Do kódu ani do tohoto repozitáře nikdy nepatří.
