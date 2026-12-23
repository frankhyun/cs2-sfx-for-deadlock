# CS2 Sounds: upload guide

One mod: guns for 29 heroes, bombs, melee and game events. It is installed in Deadlock for testing as `pak01_dir.vpk`.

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

## 1. Upload it to GameBanana

1. Create an account or log in at https://gamebanana.com
2. Open https://gamebanana.com/games/20948 and add a new **Sound** (not a "Mod").
3. Upload this file: `cs2-hero-sounds.zip` (about 82 MB)
4. Category: **Weapons**
5. Paste in the title and description below. If it asks for a picture, use a screenshot from your game.
6. Check GameBanana's submission rules, then publish.

### Title

Counter-Strike 2 Sounds for Deadlock

### Description

Replaces hero guns, reloads, bomb abilities, melee and game event sounds with Counter-Strike 2 sounds.

- Abrams, The Doorman, Holliday, Lady Geist: R8 Revolver
- Apollo: Karambit
- Billy: AK-47
- Dynamo, Victor: Glock-18
- Grey Talon: SSG 08 (Scout), including Charged Shot
- Haze: MP5-SD. Sleep Dagger: flashbang. Smoke Bomb: smoke grenade. Bullet Dance: Negev
- Ivy, Vyper: P90
- Lash, Seven: FAMAS (burst)
- McGinnis, Wraith: M249
- Mina: P250
- Mirage: Five-SeveN
- Mo & Krill, Pocket, Shiv: XM1014
- Nurse Harrow: USP-S
- Paradox: FAMAS (burst). Kinetic Carbine: AWP
- Rat King: SG 553
- Silver: Nova
- Venator: M4A4. Gutshot: Sawed-Off. Ultimate: AWP
- Vindicta: G3SG1. Ultimate: AWP
- Viscous, Warden: SCAR-20

Also changed:

- Holliday's Crackshot: headshot dink when it lands
- Holliday's Bounce Pad: bump mine click, beeps and launch (from CS:GO)
- Bombs and grenades: Bebop's Sticky Bomb, Holliday's Powder Keg, Rat King's Scrap Grenade, Calico's Gloom Bombs, McGinnis's Heavy Barrage and Infernus's ultimate: HE grenade. Infernus's Napalm and Venator's Consecrating Grenade: Molotov
- Melee (all heroes): Knife slashes. Heavy melee hits: right-click stab
- Shop: Buy menu sound
- Your death: Round lost music

Sounds only, no gameplay changes. May conflict with other mods that replace the same sounds.

Credits: original sounds by Valve (Counter-Strike 2 and CS:GO).

## 2. Check that other people can get it

1. Delete your test copy so you aren't hearing that one:
   `C:\Program Files (x86)\Steam\steamapps\common\Deadlock\game\citadel\addons\pak01_dir.vpk`
2. Search for the mod in Deadlock Mod Manager and install it from there.
3. Play a few heroes and check the sounds.

Deadlock Mod Manager's listings appear to come from GameBanana. How quickly new uploads show up is not confirmed.

## If something breaks

- **The mod stops working after a Deadlock update:** the update may have undone the edit to `gameinfo.gi` that lets mods load. Deadlock Mod Manager can set that up again.
- **A game update changes the sounds:** run `python build.py` in this folder. That remakes the mod and the zip.
- **Undo everything:** delete the test copy above, then in Steam right-click Deadlock > Properties > Installed Files > Verify integrity of game files.
