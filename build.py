"""Builds pak01_dir.vpk, a Deadlock mod with CS2 sounds for hero guns, bombs, melee and game events, and the zip to upload.
targets.json lists which clip goes on which Deadlock file, and its longest safe length in seconds. Reads both installed games, changes neither.
Run: python build.py   (needs numpy)"""
import collections, fnmatch, functools, hashlib, json, os, posixpath, struct, wave, zipfile, zlib
import numpy as np

STEAM = 'C:/Program Files (x86)/Steam/steamapps/common/'
DL = STEAM + 'Deadlock/game/citadel/pak01_dir.vpk'
CS = STEAM + 'Counter-Strike Global Offensive/game/csgo/pak01_dir.vpk'
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'pak01_dir.vpk')
RATE = 44100

# ---------- VPK ----------
def index(path):
    d = open(path, 'rb').read()
    sig, ver, tree = struct.unpack_from('<III', d)
    assert sig == 0x55aa1234
    p = 28 if ver == 2 else 12
    base, out = p + tree, {}
    def s():
        nonlocal p
        e = d.index(b'\0', p); r = d[p:e].decode('utf8', 'replace'); p = e + 1
        return r
    while ext := s():
        while folder := s():
            while name := s():
                crc, pre, arc, off, ln, _ = struct.unpack_from('<IHHIIH', d, p); p += 18
                out[f'{folder}/{name}.{ext}'] = (arc, off + (base if arc == 0x7fff else 0), ln, d[p:p+pre], crc); p += pre
    return out

def read(path, e):
    arc, off, ln, pre, crc = e
    with open(path if arc == 0x7fff else path.replace('_dir.vpk', '_%03d.vpk' % arc), 'rb') as f:
        f.seek(off); b = pre + f.read(ln)
    assert zlib.crc32(b) == crc, 'damaged game file'
    return b

def write_vpk(path, files):
    tree, data, size, folders = b'', [], 0, {}
    for k, b in sorted(files.items()):
        folder, name = k.rsplit('/', 1); folders.setdefault(folder, []).append((name[:-len('.vsnd_c')], b))
    tree += b'vsnd_c\0'
    for folder, items in folders.items():
        tree += folder.encode() + b'\0'
        for name, b in items:
            tree += name.encode() + b'\0' + struct.pack('<IHHIIH', zlib.crc32(b), 0, 0x7fff, size, len(b), 0xffff)
            data.append(b); size += len(b)
        tree += b'\0'
    tree += b'\0\0'
    data = b''.join(data)
    body = struct.pack('<7I', 0x55aa1234, 2, len(tree), len(data), 0, 48, 0) + tree + data
    body += hashlib.md5(tree).digest() + hashlib.md5(b'').digest()
    open(path, 'wb').write(body + hashlib.md5(body).digest())

# ---------- vsnd_c (v5, PCM16 stereo) ----------
def lz4_literals(s):
    n, o = len(s), bytearray()
    assert n >= 15
    o.append(0xf0); r = n - 15
    while r >= 255: o.append(255); r -= 255
    o.append(r)
    return bytes(o) + s

KEYS = (b'_class\0CVoiceContainerDefault\0m_vSound\0m_nRate\0m_nFormat\0PCM16\0m_nChannels\0m_nLoopStart\0m_nSampleCount\0'
        b'm_flDuration\0m_Sentences\0m_nStreamingSize\0m_nSeekTable\0m_nLoopEnd\0m_encodedHeader\0m_pEnvelopeAnalyzer\0'
        b'\0\0\0\x10\0\0\0')
GUID = bytes.fromhex('7c161274e9069846aff2e63eb59037e7')

def ctrl(n, pack=lz4_literals):
    """Control block, field for field what Valve's compiler wrote for CS2's stereo sounds/ui/achievement_earned."""
    v = struct.pack('<11Ii11I', 3, 11, 0, 1, 2, 3, RATE, 4, 5, 6, 2, -1, 8, n, 9, 10, 0, 11, n * 4, 12, 0, 13, 14)
    v = v[:40] + struct.pack('<II', 2, 7) + v[44:]          # channels value, then the m_nLoopStart key
    v += struct.pack('<IId', 15, 0, np.float32(n / RATE)) + bytes.fromhex('0906090b060c0b0c05080c080f070100000000 00ddeeff'.replace(' ', ''))
    a, b = pack(KEYS), pack(v)
    head = b'\x053VK' + GUID + struct.pack('<IHHIIIIHHIIIIIIIIIIIIIIIIII', 1, 0, 16384, len(KEYS) - 7, 1, 0, 15, 2, 2,
        len(KEYS) + len(v), len(a) + len(b), 1, 0, 0, 0, len(KEYS), len(a), len(v), len(b), 0, 0, 23, 1, 15, 2, 2, 2)
    return head + a + b + bytes.fromhex('00ddeeff'), KEYS, v

def vsnd(original, x):
    """Haze's own compiled file with its control block and audio swapped for x (samples, 2)."""
    b = bytearray(original); bo, bc = struct.unpack_from('<II', b, 8)
    c = ctrl(len(x))[0]
    q = 8 + bo + (bc - 1) * 12
    assert b[q:q+4] == b'CTRL' and struct.unpack_from('<H', b, 6)[0] == 5, 'Deadlock changed its sound format'
    start = q + 4 + struct.unpack_from('<I', b, q + 4)[0]
    struct.pack_into('<I', b, q + 8, len(c)); struct.pack_into('<I', b, 0, start + len(c))
    return bytes(b[:start]) + c + (np.clip(x, -1, 1) * 32767).astype('<i2').tobytes()

# ---------- audio ----------
def cs2(ix, name):
    decoded = os.path.join('cs2-decoded', os.path.basename(name) + '.wav')   # clips CS2 stores as MP3
    if os.path.exists(os.path.join(HERE, decoded)): return wav(decoded)
    b = read(CS, ix[f'sounds/{name}.vsnd_c'])
    head, _, ver = struct.unpack_from('<IHH', b)
    if ver == 5:   # AK-47: PCM16 44.1 kHz stereo
        assert b'PCM16' in b[:head], f'{name}: CS2 changed this sound'
        rate, ch = RATE, 2
    else:
        bo, bc = struct.unpack_from('<II', b, 8)
        for i in range(bc):
            q = 8 + bo + i * 12
            if b[q:q+4] == b'DATA': d = q + 4 + struct.unpack_from('<I', b, q + 4)[0]
        rate, fmt, ch = struct.unpack_from('<HBB', b, d)
        assert ver == 4 and fmt == 0, f'{name}: CS2 changed this sound'
    return resample(np.frombuffer(b[head:], '<i2').reshape(-1, ch) / 32768, rate)

def resample(x, r):   # to 44.1 kHz stereo
    if r == RATE and x.shape[1] == 2: return x
    at = np.arange(int(len(x) * RATE / r)) * r / RATE
    return np.stack([np.interp(at, np.arange(len(x)), x[:, c]) for c in (0, -1)], 1)

def cut(x, sec, fade=.15):
    x = x[:int(sec * RATE)].copy(); n = min(len(x), int(fade * RATE))
    x[len(x)-n:] *= np.linspace(1, 0, n)[:, None]
    return x

def loudness(x):   # loudest 50 ms, dB
    w = RATE // 20
    c = np.cumsum(np.concatenate([np.zeros(w), (x ** 2).mean(1), np.zeros(w)]))
    return 10 * np.log10((c[w:] - c[:-w]).max() / w)

def level(x, db):  # set loudness, rounding off peaks instead of clipping
    gain = 0
    for _ in range(12): gain += db - loudness(np.tanh(x * 10 ** (gain / 20)))
    return np.tanh(x * 10 ** (gain / 20))

def wav(name):
    w = wave.open(os.path.join(HERE, name))
    return resample(np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, w.getnchannels()) / 32768, w.getframerate())

def burst(shots, sec, rpm=800):   # 800 rpm = the Negev's CS2 fire rate
    out = np.zeros((int((sec + 5) * RATE), 2)); step = 60 / rpm
    for i in range(int(sec / step)):
        s, p = shots[i % len(shots)], int(i * step * RATE); out[p:p+len(s)] += s
    return out[:int(sec * RATE)]

def sounds(ix):
    A = 'sounds/abilities/haze/haze_'
    neg = [cs2(ix, f'weapons/negev/negev_0{i}') for i in (1, 2)]
    windup = np.concatenate([cs2(ix, 'weapons/negev/negev_chain'), cs2(ix, 'weapons/negev/negev_pump')])
    out = {
        A + 'sleep_dagger_cast': level(cs2(ix, 'weapons/flashbang/flashbang_throw_03'), -11),
        A + 'sleep_dagger_hit': cut(cs2(ix, 'weapons/flashbang/flashbang_explode1'), 2.4),
        A + 'smoke_bomb_cast': cut(cs2(ix, 'weapons/smokegrenade/smoke_emit'), 4.0, 1.5),
        A + 'bullet_flurry_cast_delay': level(cut(windup, 1.8), -11),
        A + 'bullet_flurry_cast_start': cut(neg[0], 2.9, .5),
        A + 'bullet_flurry_cast_lp': level(cut(burst(neg, 12.0), 12.0, .02), -7),
        A + 'bullet_flurry_cast_end': cut(neg[1], 1.55, .5),
    }
    return out | guns(ix)

# fire: one clip per shot, in turn. Others: clips played back to back.
GUNS = {
    'r8': dict(dir='revolver', fire='revolver-1_01', start='revolver_sideback revolver_clipout', mid='revolver_clipin', end='revolver_siderelease', round='revolver_prepare'),
    'karambit': dict(dir='knife', db=-11, fire='knife_slash1 knife_slash2', start='knife_deploy1', mid='knife_draw_med_clean_05', end='knife_draw_med_clean_02'),
    'ak47': dict(fire='ak47_01 ak47_02 ak47_04', start='ak47_clipout_01', mid='../magazine_slide_01', end='ak47_boltpull_01'),
    'glock': dict(dir='glock18', fire='glock_02', start='glock_clipout', mid='glock_clipin', end='glock_slideback glock_sliderelease', mid1='glock_clipin', mid2='glock_slideback'),
    'mp5': dict(fire='mp5_01', start='mp5_clipout', mid='mp5_clipin', end='mp5_slideback mp5_slideforward'),
    'p90': dict(fire='p90_01 p90_02', start='p90_cliprelease p90_clipout', mid='p90_clipin', end='p90_boltback p90_boltforward'),
    'famas': dict(fire='famas_01 famas_02 famas_03', start='famas_clipout', mid='famas_clipin', end='famas_boltback famas_boltforward'),
    'm249': dict(fire='m249_01 m249_02 m249_03', start='m249_coverup m249_boxout', mid='m249_boxin m249_chain', end='m249_coverdown m249_pump',
                 start_wraith='m249_coverup m249_boxout m249_boxin m249_chain', end_wraith='m249_coverdown m249_pump'),   # Wraith has no middle cue
    'p250': dict(fire='p250_01', start='p250_clipout', mid='p250_clipin', end='p250_slideback p250_sliderelease'),
    'fiveseven': dict(fire='fiveseven_01', start='fiveseven_clipout', mid='fiveseven_clipin_02', end='fiveseven_slideback fiveseven_sliderelease'),
    'xm1014': dict(fire='xm1014-1', start='xm1014_insertshell_01', mid='xm1014_insertshell_02', end='xm1014_catch_03'),
    'usp': dict(fire='usp_01 usp_02 usp_03', start='usp_clipout', mid='usp_clipin', end='usp_slideback usp_sliderelease'),
    'sg553': dict(dir='sg556', fire='sg556_01 sg556_02 sg556_03 sg556_04', start='sg556_clipout', mid='sg556_clipin', end='sg556_boltback sg556_boltforward'),
    'nova': dict(fire='nova-1', start='nova_pump', round='nova_insertshell_01 nova_insertshell_02 nova_insertshell_03', end='nova_pump'),
    'm4a4': dict(dir='m4a1', fire='m4a1_01 m4a1_02 m4a1_03 m4a1_04', start='m4a1_clipout', mid='m4a1_clipin', end='m4a1_boltback m4a1_boltforward'),
    'g3sg1': dict(fire='g3sg1_01 g3sg1_02 g3sg1_03', start='g3sg1_clipout', mid='g3sg1_clipin', end='g3sg1_slideback g3sg1_slideforward'),
    'scar20': dict(fire='scar20_01 scar20_02 scar20_03', start='scar20_clipout', mid='scar20_clipin', end='scar20_boltback scar20_boltforward'),
    'awp': dict(fire='awp_01 awp_02', start='awp_boltback', mid='awp_clipin', end='awp_boltforward', zoom_in='zoom', zoom_out='awp_zoom_out'),
    'ssg08': dict(fire='ssg08_01', start='ssg08_boltback ssg08_clipout', end='ssg08_clipin ssg08_boltforward'),
    'sawedoff': dict(fire='sawedoff-1', pump='sawedoff_pump'),
}
VOLUME = collections.defaultdict(lambda: -12, fire=-6.5, mid=-14, round=-16)   # Haze's own levels

def trim(x):   # drop silence before the sound starts
    loud = np.abs(x).max(1)
    return x[max(0, np.argmax(loud > loud.max() * .02) - 40):]

def guns(ix):
    targets = json.load(open(os.path.join(HERE, 'targets.json')))

    @functools.lru_cache(None)
    def clip(gun, part, turn, longest):
        g = GUNS[gun]; names = g[part].split()
        if part in ('fire', 'round'): names = [names[turn % len(names)]]
        x = np.concatenate([trim(cs2(ix, posixpath.normpath(f"weapons/{g.get('dir', gun)}/{n}"))) for n in names])
        x = cut(x, longest, min(.4, longest / 3) if part == 'fire' else .05)
        db = g.get('db', VOLUME[part]) if part == 'fire' else VOLUME[part]
        gap = db - loudness(x)
        return level(x, db) if gap > 1 else x * 10 ** (min(gap, 0) / 20)

    out, turns = {}, collections.Counter()
    for k, v in sorted(targets.items()):
        if v['clip'] == 'mute': out[k] = np.zeros((RATE // 20, 2)); continue
        gun, part = v['clip'].split('_', 1)
        out[k] = clip(gun, part, turns[v['hero'], part], v['max']); turns[v['hero'], part] += 1
    return out

# Deadlock files (* = any ending): CS2 clips used in turn, longest length in seconds, loudness in dB.
# Sounds that come in bursts (gloom bombs, rockets) are short and quiet so they don't pile up.
HE = 'weapons/hegrenade/hegrenade_detonate_02 weapons/hegrenade/hegrenade_detonate_03'
THROW, KNIFE = 'items/weapon_hegrenade_throw', 'weapons/knife/knife_'
GAME = {
    # bomb and grenade abilities
    'abilities/inferno/a1_incendiary_grenade/inferno_grenade_cast_01': ('weapons/molotov/molotov_detonate_1', 2.3, -7),   # Napalm
    'abilities/inferno/a4_stun_bomb/inferno_firebomb_explo': (HE, 4.8, -5),              # Concussive Combustion
    'abilities/astro/a1_exp_barrels/holliday_a1_barrel_explode_0*': (HE, 2.3, -4),       # Powder Keg
    'abilities/astro/a1_exp_barrels/holliday_a1_barrel_cast': (THROW, 1, -11),
    'abilities/astro/a1_exp_barrels/holliday_a1_barrel_armed': ('weapons/hegrenade/pinpull', 1, -11),
    'abilities/astro/a1_exp_barrels/holliday_a1_barrel_melee': ('weapons/hegrenade/he_bounce-1', .8, -9),
    'abilities/astro/a3_target_practice/holliday_a3_crackshot_headshot_confirmation_*': ('player/headshot_armor_e1', 1, -9),   # Crackshot: the dink
    # Bounce Pad: CS:GO's bump mine. CS2 has no copy, so these only exist in cs2-decoded
    'abilities/astro/a2_bounce_pad/holliday_a2_bounce_pad_cast_delay': ('survival/breach_activate_01', 1, -10),
    'abilities/astro/a2_bounce_pad/holliday_a2_bounce_pad_launch_*': ('survival/bumpmine_launch_01', 1.9, -7),
    'abilities/astro/a2_bounce_pad/holliday_a2_jump_pad_barrel_launch_0*': ('survival/bumpmine_launch_01', 1.9, -7),
    'abilities/bebop/bebop_stickybomb_attach': ('weapons/hegrenade/pinpull', .85, -11),  # Sticky Bomb
    'abilities/bebop/a2_sticky_bomb/explode_0*': (HE, 1.9, -6),
    'abilities/nano/nano_gloombomb_cast_0*': (THROW, 1, -12),                            # Calico
    'abilities/nano/nano_gloombomb_explode_0*': (HE, 1.2, -10),
    'abilities/priest/priest_shredding_flames_cast_0*': (' '.join(f'weapons/molotov/molotov_throw_fire_0{i}' for i in (1, 2, 3)), 1.6, -10),   # Venator
    'abilities/priest/priest_shredding_flames_bounce_0*': (' '.join(f'physics/weapons/weapon_incendiary_impact_0{i}' for i in (1, 2, 3, 4)), .9, -11),
    'abilities/priest/priest_shredding_flames_explode_0*': ('weapons/molotov/molotov_detonate_1', 2.4, -6),
    'abilities/ratking/ratking_scrap_grenade_cast_0*': (THROW, 1, -11),
    'abilities/ratking/ratking_scrap_grenade_bounce_0*': ('weapons/hegrenade/he_bounce-1', .5, -10),
    'abilities/ratking/ratking_scrap_grenade_explode_0*': (HE, 1.6, -7),
    'abilities/ratking/ratking_scrap_grenade_explosion_big': (HE, 2.3, -6),
    'abilities/forge/forge_rocket_barrage_explo_0*': (HE, 1.2, -9),                      # McGinnis
    # melee, every hero
    'player/melee/shared/swing_light_0*': (f'{KNIFE}slash1 {KNIFE}slash2', 1, -11),
    'player/melee/shared/swing_charged_0*': (f'{KNIFE}swish_heavy_01 {KNIFE}swish_heavy_02 {KNIFE}swish_heavy_03', 1, -11),
    'hit_indicators/melee_impact_light_0*': (f'{KNIFE}hit1 {KNIFE}hit2', .9, -8),
    'hit_indicators/melee_impact_heavy_*': (f'{KNIFE}stab', 1.1, -6),                    # the right-click stab
    'player/melee/shared/melee_impact_default_0*': (f'{KNIFE}hit_01 {KNIFE}hit_02 {KNIFE}hit_03', .9, -9),   # walls
    # everyone hears these
    'ui/ui_shop_autobuy_01': ('ui/panorama/radial_menu_buy_03', 1, -9),
    'music/music_stinger_player_death': ('music/valve_cs2_01/lostround', 10, -9),
}

def game(ix, dl):
    out = {}
    for pattern, (names, sec, db) in GAME.items():
        found = sorted(fnmatch.filter(dl, f'sounds/{pattern}.vsnd_c'))
        assert found, f'{pattern}: not in Deadlock any more'
        for i, k in enumerate(found):
            name = names.split()[i % len(names.split())]
            x = trim(cs2(ix, name))
            if name == 'survival/bumpmine_launch_01':   # the mine's warning: three beeps, .12 s apart, then the launch
                x = np.concatenate([level(cut(cs2(ix, 'survival/breach_warning_beep_01'), .36, .01), db - 7), level(x, db)])
            if name == 'survival/breach_activate_01':   # the mine's click, held back until the pad hits the ground
                x = np.concatenate([np.zeros((int(.15 * RATE), 2)), x])
            out[k[:-7]] = level(cut(x, sec), db)
    return out

if __name__ == '__main__':
    dl = index(DL)
    cs = index(CS); heroes, rest = sounds(cs), game(cs, dl)
    assert not heroes.keys() & rest.keys()
    files = {k + '.vsnd_c': vsnd(read(DL, dl[k + '.vsnd_c']), x) for k, x in (heroes | rest).items()}
    write_vpk(OUT, files)
    assert {k: read(OUT, e) for k, e in index(OUT).items()} == files
    with zipfile.ZipFile(os.path.join(HERE, 'cs2-hero-sounds.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
        z.write(OUT, os.path.basename(OUT))
    print(f'{OUT}: {len(files)} sounds, {os.path.getsize(OUT) / 1e6:.1f} MB')
