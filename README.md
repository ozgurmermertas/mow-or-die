# Mow or Die 🌱💀

**Nail Clipper Garden** — a first-person browser game where you start out cutting a huge, hilly garden with a *nail clipper*… and end up defending it from monsters at night.

![screenshot](screenshot.png)

## How it plays

- **Day:** cut grass, fill your bag, sell it to Old Man Moe at the shop in the middle of the garden.
- **Upgrade:** nail clipper → scissors → shears → sickle → push mower → gas mower → lawn tractor, plus bigger bags.
- **Night:** the shopkeeper vanishes and monsters rise from the ground — walkers, skull‑throwing mimics, dashing and slime‑spitting flyers.
- **Fight back:** melee weapons, guns with magazines, eight laser guns, grenades, molotovs and landmines.
- **Physics:** pushable crates, explosions that throw monsters (and you) around, tractor with real steering — front wheels turn first, the back follows.

## Controls

| Key | Action |
|---|---|
| W A S D | Move / steer |
| Shift | Run |
| Space | Jump |
| Left click | Cut / attack / shoot |
| Right click | Aim / zoom |
| F | Reload |
| Hold G / C, release | Aim & throw grenade / molotov |
| B | Place landmine |
| 1–7 | Pick a cutting tool |
| Q | Swap between tool and weapon |
| Mouse wheel | Cycle weapons |
| E | Shop (near the shop, daytime) |
| Esc | Settings (language, sound, creative mode) |

## Run it

No build step. It's plain HTML + WebGL2:

```bash
# any static server works
python -m http.server 8000
# then open http://localhost:8000
```

Opening `index.html` directly may also work, but a local server is safer.

## Project layout

- `index.html` — the whole game (rendering, physics, monsters, UI)
- `assets.js` — baked 3D models, textures and animations (base64)
- `sounds.js`, `music_day.js`, `music_night.js` — sound effects and music (base64)
- `tools/` — Python scripts used to bake GLB models into `assets.js`

## Status

Work in progress. There's a **creative mode** in settings (everything free) for development.

Made by Özgür Mermertaş. Inspired by *Moon Sweepers*.
