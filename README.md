# Counter-Strike 2 Sounds for Deadlock

A sound mod for Deadlock. It replaces hero guns, reloads, bomb abilities, melee and some game event sounds with Counter-Strike sounds. Sounds only, no gameplay changes.

**[Download the latest version](https://github.com/frankhyun/deadlock-cs2-sounds/releases/latest)**

You don't need Counter-Strike installed to use it.

## Install

1. Set up Deadlock for mods. Deadlock Mod Manager can do this for you.
2. Download `cs2-hero-sounds.zip` and unzip it.
3. With Deadlock closed, put `pak01_dir.vpk` in `Deadlock/game/citadel/addons`. If a file with that name is already there, rename this one to a free number, such as `pak02_dir.vpk`.

To remove the mod, delete that file.

## What changes

| Hero | CS2 sounds |
|---|---|
| Abrams, The Doorman, Holliday, Lady Geist | R8 Revolver |
| Apollo | Karambit |
| Billy | AK-47 |
| Dynamo, Victor | Glock-18 |
| Grey Talon | SSG 08 (Scout), including Charged Shot |
| Haze | MP5-SD. Sleep Dagger: flashbang. Smoke Bomb: smoke grenade. Bullet Dance: Negev |
| Ivy, Vyper | P90 |
| Lash, Seven | FAMAS (burst) |
| McGinnis, Wraith | M249 |
| Mina | P250 |
| Mirage | Five-SeveN |
| Mo & Krill, Pocket, Shiv | XM1014 |
| Nurse Harrow | USP-S |
| Paradox | FAMAS (burst). Kinetic Carbine: AWP |
| Rat King | SG 553 |
| Silver | Nova |
| Venator | M4A4. Gutshot: Sawed-Off. Ultimate: AWP |
| Vindicta | G3SG1. Ultimate: AWP |
| Viscous, Warden | SCAR-20 |

| Everything else | CS2 sounds |
|---|---|
| Holliday's Crackshot | Headshot dink when it lands |
| Holliday's Bounce Pad | Bump mine click, beeps and launch (from CS:GO) |
| Bombs and grenades | Bebop's Sticky Bomb, Holliday's Powder Keg, Rat King's Scrap Grenade, Calico's Gloom Bombs, McGinnis's Heavy Barrage and Infernus's ultimate: HE grenade. Infernus's Napalm and Venator's Consecrating Grenade: Molotov |
| Melee (all heroes) | Knife slashes. Heavy melee hits: right-click stab |
| Shop | Buy menu sound |
| Your death | Round lost music |

## Build it yourself

You need Windows, Python 3.9 or newer, numpy, and both Deadlock and Counter-Strike 2 installed. If Steam isn't in its default folder, change `STEAM` at the top of `build.py`.

    pip install numpy
    python build.py

- `build.py` makes the mod and the zip. It only reads the game files.
- `targets.json` lists which gun sound goes on which Deadlock file.
- `cs2-decoded` holds clips that Counter-Strike 2 stores as MP3, plus bump mine clips from CS:GO.
- `INSTRUCTIONS.md` is the guide for uploading to GameBanana.

## Credits

All sounds are by Valve, from Counter-Strike 2 and Counter-Strike: Global Offensive, and belong to Valve. This is a fan project, not affiliated with or endorsed by Valve.
