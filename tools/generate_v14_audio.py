#!/usr/bin/env python3
"""Create original, lightweight COREBALL V14 WAV effects and a loopable music bed."""
import math
import random
import struct
import wave
from pathlib import Path

RATE = 22050
OUT = Path("assets/audio")
OUT.mkdir(parents=True, exist_ok=True)

def write_wav(name, samples):
    path = OUT / name
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(RATE)
        packed = bytearray()
        for value in samples:
            value = max(-.98, min(.98, value))
            packed.extend(struct.pack("<h", int(value * 32767)))
        wav.writeframes(packed)
    return path

def gem_impact(duration=.22):
    """A clear ceramic/glass impact for a gem that survives the ball hit."""
    out = []
    for i in range(int(RATE * duration)):
        t = i / RATE
        knock = math.sin(2 * math.pi * 238 * t) * math.exp(-t / .042)
        body = math.sin(2 * math.pi * 705 * t) * math.exp(-t / .085)
        chime = math.sin(2 * math.pi * 2940 * t) * math.exp(-t / .05)
        chime += .28 * math.sin(2 * math.pi * 4580 * t) * math.exp(-t / .027)
        out.append(math.tanh(knock * .37 + body * .22 + chime * .16))
    return out

def gem_shatter(duration=.72):
    rng = random.Random(87)
    impacts = [(0, 1.0, 3220), (.018, .82, 5050), (.052, .7, 2160), (.091, .52, 4300), (.145, .38, 1710), (.215, .24, 2980)]
    crackles = [(rng.uniform(.012, .46), rng.uniform(2400, 8400), rng.uniform(.008, .025), rng.uniform(.08, .22)) for _ in range(34)]
    out = []
    for i in range(int(RATE * duration)):
        t = i / RATE
        value = 0.0
        for start, level, freq in impacts:
            u = t - start
            if u < 0:
                continue
            n = math.sin(2 * math.pi * freq * u) + .34 * math.sin(2 * math.pi * freq * 1.81 * u)
            hiss = math.sin(2 * math.pi * (7400 + freq * .18) * u)
            value += level * (n * .22 + hiss * .035) * math.exp(-u / (.042 + start * .11))
        # Fine falling shards.
        for n in range(9):
            start = .04 + n * .052
            u = t - start
            if u >= 0:
                value += math.sin(2 * math.pi * (6100 - n * 310) * u) * .026 * math.exp(-u / .06)
        # Tiny high-frequency crackles, clustered immediately after impact.
        for start, freq, decay, level in crackles:
            u = t - start
            if u >= 0:
                value += (math.sin(2 * math.pi * freq * u) + .32 * math.sin(2 * math.pi * freq * 1.7 * u)) * level * math.exp(-u / decay)
        out.append(math.tanh(value * 1.25))
    return out

def bomb_ring(duration=1.1):
    rng = random.Random(103)
    crackles = [(rng.uniform(.10, .86), rng.uniform(2600, 6200), rng.uniform(.015, .042)) for _ in range(42)]
    out = []
    for i in range(int(RATE * duration)):
        t = i / RATE
        boom = (math.sin(2 * math.pi * 66 * t) + .22 * math.sin(2 * math.pi * 132 * t)) * math.exp(-t / .19)
        whoosh = (rng.uniform(-1, 1) * .05) * math.exp(-t / .48)
        ring = math.sin(2 * math.pi * (170 - 80 * min(1, t / .8)) * t) * .12 * math.exp(-t / .52)
        fire = 0.0
        for start, freq, decay in crackles:
            u = t - start
            if u >= 0:
                fire += (math.sin(2 * math.pi * freq * u) * .17 + rng.uniform(-1, 1) * .10) * math.exp(-u / decay)
        out.append(math.tanh(boom * .62 + whoosh + ring + fire))
    return out

def upgrade(duration=1.42):
    notes = [(0, 523.25), (.095, 659.25), (.19, 783.99), (.285, 1046.5), (.38, 1318.51), (.49, 1567.98)]
    out = []
    for i in range(int(RATE * duration)):
        t = i / RATE
        value = 0.0
        for start, freq in notes:
            u = t - start
            if u < 0:
                continue
            env = (1 - math.exp(-u / .004)) * math.exp(-u / .34)
            value += (math.sin(2 * math.pi * freq * u) + .21 * math.sin(2 * math.pi * freq * 2.02 * u)) * env * .13
        pad = (math.sin(2 * math.pi * 261.63 * t) + .56 * math.sin(2 * math.pi * 329.63 * t) + .42 * math.sin(2 * math.pi * 392 * t)) * math.exp(-t / .58) * .07
        out.append(math.tanh((value + pad) * 1.45))
    return out

def music_loop(seconds=24):
    count = int(RATE * seconds)
    out = [0.0] * count
    beat = 60 / 78
    chords = [(146.83, 220.0, 293.66), (130.81, 196.0, 261.63), (174.61, 220.0, 293.66), (123.47, 185.0, 246.94)]
    melody = [659.25, 783.99, 880.0, 783.99, 659.25, 587.33, 659.25, 523.25, 587.33, 659.25, 783.99, 1046.5]
    for i in range(count):
        t = i / RATE
        bar = int(t / (beat * 4)) % 4
        value = 0.0
        # Soft crystal pad.
        for f in chords[bar]:
            value += (math.sin(2 * math.pi * f * t) + .08 * math.sin(2 * math.pi * f * 2 * t)) * .023
        # Slow bass pulse.
        bass = chords[bar][0] / 2
        local = t % beat
        value += math.sin(2 * math.pi * bass * t) * .09 * math.exp(-local / .28)
        # Clean kick, arpeggio and a sparse glass melody — no noise bed.
        if local < .12:
            value += math.sin(2 * math.pi * (86 - 43 * min(1, local / .11)) * local) * .15 * math.exp(-local / .055)
        step = int(t / (beat / 2))
        onset = step * beat / 2
        u = t - onset
        if 0 <= u < .42:
            arpeggio = chords[bar][step % 3] * (2 if step % 4 else 4)
            value += (math.sin(2 * math.pi * arpeggio * u) + .18 * math.sin(2 * math.pi * arpeggio * 2 * u)) * .035 * math.exp(-u / .18)
        melody_step = int(t / (beat * .5))
        melody_u = t - melody_step * beat * .5
        if melody_u < .38 and melody_step % 8 not in (6, 7):
            note = melody[(melody_step + bar * 2) % len(melody)]
            value += (math.sin(2 * math.pi * note * melody_u) + .12 * math.sin(2 * math.pi * note * 2 * melody_u)) * .028 * math.exp(-melody_u / .16)
        out[i] = math.tanh(value * 1.22) * .72
    # Short equal-power style crossfade makes looping less abrupt.
    cross = int(RATE * .07)
    for i in range(cross):
        u = i / cross
        out[i] = out[i] * u + out[-cross + i] * (1 - u)
    return out

def cosmic_drone_loop(seconds=36):
    """A clean, beatless deep-space drone for the game background."""
    count = int(RATE * seconds)
    out = [0.0] * count
    for i in range(count):
        t = i / RATE
        phase = 2 * math.pi * t / seconds
        root = 73.416 + math.sin(phase) * 1.1
        swell = .64 + .36 * math.sin(phase - math.pi / 2)
        low = math.sin(2 * math.pi * root * t) * .105
        sub = math.sin(2 * math.pi * root * .5 * t) * .048
        fifth = math.sin(2 * math.pi * (root * 1.498 + math.sin(phase * 2) * .28) * t) * .036
        shimmer = math.sin(2 * math.pi * (root * 4.01 + math.sin(phase * 3) * .6) * t) * .014
        beacon = math.sin(2 * math.pi * (220 + math.sin(phase * 4) * 12) * t) * (.006 + .012 * max(0, math.sin(phase * 2)))
        out[i] = math.tanh((low + sub + fifth + shimmer + beacon) * swell) * .72
    cross = int(RATE * .08)
    for i in range(cross):
        u = i / cross
        out[i] = out[i] * u + out[-cross + i] * (1 - u)
    return out

def mix_preview(music, effects):
    length = int(RATE * 12)
    out = [music[i % len(music)] * .72 for i in range(length)]
    placements = [("hit", .8, .72), ("shatter", 2.0, .9), ("bomb", 4.25, .92), ("upgrade", 7.0, .85), ("shatter", 10.0, .8)]
    for name, start, level in placements:
        source = effects[name]
        offset = int(start * RATE)
        for i, value in enumerate(source):
            if offset + i < length:
                out[offset + i] += value * level
    return [math.tanh(value) * .9 for value in out]

hit = gem_impact()
shatter = gem_shatter()
bomb = bomb_ring()
reward = upgrade()
music = music_loop()
drone = cosmic_drone_loop()
write_wav("gem-impact-v14.wav", hit)
write_wav("gem-shatter-v14.wav", shatter)
write_wav("bomb-ring-v14.wav", bomb)
write_wav("upgrade-v14.wav", reward)
write_wav("crystal-storm-loop-v14.wav", music)
write_wav("cosmic-drone-v14.wav", drone)
write_wav("coreball-v14-audio-preview.wav", mix_preview(music, {"hit": hit, "shatter": shatter, "bomb": bomb, "upgrade": reward}))
print("Generated original V14 audio into", OUT)
