"""Synthesize a warm, upbeat, royalty-free pop/marimba instrumental backing track."""

import wave
import numpy as np


SR = 44100
BPM = 116.0
BEAT_SEC = 60.0 / BPM


def midi_to_hz(midi: float) -> float:
    return 440.0 * (2.0 ** ((midi - 69.0) / 12.0))


def envelope(length: int, attack: float, decay: float, sr: int = SR) -> np.ndarray:
    a_n = max(1, int(attack * sr))
    d_n = max(1, int(decay * sr))
    env = np.ones(length, dtype=np.float64)
    if a_n < length:
        env[:a_n] = np.linspace(0.0, 1.0, a_n)
    if d_n < length:
        env[-d_n:] = np.linspace(1.0, 0.0, d_n) ** 1.5
    return env


def synth_warm_pad_chord(freqs: list[float], dur: float) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    sig = np.zeros(n, dtype=np.float64)
    for f in freqs:
        # Warm electric-piano / Rhodes-like harmonic mix
        sig += 0.65 * np.sin(2 * np.pi * f * t)
        sig += 0.22 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-3.0 * t)
        sig += 0.08 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-5.0 * t)
    sig /= max(1, len(freqs))
    env = envelope(n, 0.03, min(0.45, dur * 0.6))
    return sig * env * np.exp(-1.1 * t)


def synth_marimba_pluck(freq: float, dur: float) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    sig = (
        0.75 * np.sin(2 * np.pi * freq * t)
        + 0.20 * np.sin(2 * np.pi * 4.0 * freq * t) * np.exp(-28.0 * t)
        + 0.10 * np.sin(2 * np.pi * 2.0 * freq * t) * np.exp(-12.0 * t)
    )
    env = envelope(n, 0.004, dur * 0.85)
    return sig * env * np.exp(-7.5 * t)


def synth_bass(freq: float, dur: float) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    sig = 0.80 * np.sin(2 * np.pi * freq * t) + 0.20 * np.sin(2 * np.pi * 2 * freq * t)
    env = envelope(n, 0.01, min(0.18, dur * 0.4))
    return sig * env * np.exp(-1.8 * t)


def synth_kick(dur: float = 0.18) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    freq = 125.0 * np.exp(-28.0 * t) + 46.0
    phase = 2 * np.pi * np.cumsum(freq) / SR
    sig = np.sin(phase) * np.exp(-14.0 * t)
    return sig * envelope(n, 0.002, dur * 0.6)


def synth_shaker(rng: np.random.Generator, dur: float = 0.06, accent: float = 1.0) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    noise = rng.normal(0.0, 1.0, n)
    # Simple 1st-order high-pass to make crisp shaker / hi-hat
    hp = np.diff(noise, prepend=noise[0])
    return hp * np.exp(-45.0 * t) * 0.18 * accent


def synth_clap(rng: np.random.Generator, dur: float = 0.14) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    noise = rng.normal(0.0, 1.0, n)
    bp = np.diff(noise, prepend=noise[0])
    # Multi-burst handclap feel
    burst = np.exp(-26.0 * t) * (1.0 + 0.4 * np.exp(-200.0 * np.abs(t - 0.012)))
    return bp * burst * 0.25


def place(buf: np.ndarray, sample: np.ndarray, start_sec: float, gain: float, pan: float = 0.0) -> None:
    idx = int(start_sec * SR)
    if idx >= buf.shape[0]:
        return
    end = min(buf.shape[0], idx + len(sample))
    chunk = sample[: end - idx] * gain
    left_g = np.cos((pan + 1.0) * np.pi / 4.0)
    right_g = np.sin((pan + 1.0) * np.pi / 4.0)
    buf[idx:end, 0] += chunk * left_g
    buf[idx:end, 1] += chunk * right_g


def generate_track(total_sec: float = 19.0, out_path: str = "bgm.wav") -> None:
    rng = np.random.default_rng(42)
    n_samples = int(total_sec * SR)
    mix = np.zeros((n_samples, 2), dtype=np.float64)

    # Bright pop progression in F major / C feel: Fmaj7 -> G6 -> Em7 -> Am7
    chords = [
        ([65, 69, 72, 76], 41),  # Fmaj7, bass F2
        ([67, 71, 74, 79], 43),  # G6, bass G2
        ([64, 67, 71, 74], 40),  # Em7, bass E2
        ([69, 72, 76, 79], 45),  # Am7, bass A2
    ]

    # Cheerful syncopated marimba hook (MIDI notes) per bar (16th/8th grid)
    melody_patterns = [
        [(0.0, 77), (0.75, 81), (1.5, 79), (2.0, 77), (2.75, 76), (3.5, 72)],
        [(0.0, 79), (0.75, 83), (1.5, 81), (2.0, 79), (2.75, 74), (3.5, 76)],
        [(0.0, 76), (0.75, 79), (1.5, 83), (2.0, 81), (2.75, 79), (3.5, 76)],
        [(0.0, 81), (0.75, 84), (1.5, 83), (2.0, 81), (2.75, 79), (3.5, 76)],
    ]

    total_beats = int(np.ceil(total_sec / BEAT_SEC))
    for bar in range(total_beats // 4 + 1):
        bar_start_beat = bar * 4
        chord_notes, bass_note = chords[bar % len(chords)]
        chord_freqs = [midi_to_hz(m) for m in chord_notes]

        # Rhodes chord hits on beat 1 and syncopated "and" of 2
        for beat_off, dur_beats, gain in [(0.0, 1.5, 0.36), (1.5, 2.2, 0.28)]:
            t_sec = (bar_start_beat + beat_off) * BEAT_SEC
            if t_sec < total_sec:
                place(mix, synth_warm_pad_chord(chord_freqs, dur_beats * BEAT_SEC), t_sec, gain, pan=-0.12)

        # Warm bass groove
        for beat_off, dur_beats, gain in [(0.0, 1.2, 0.35), (1.5, 1.0, 0.28), (3.0, 0.8, 0.25)]:
            t_sec = (bar_start_beat + beat_off) * BEAT_SEC
            if t_sec < total_sec:
                place(mix, synth_bass(midi_to_hz(bass_note), dur_beats * BEAT_SEC), t_sec, gain, pan=0.0)

        # Bright marimba melody
        pattern = melody_patterns[bar % len(melody_patterns)]
        for beat_off, midi_n in pattern:
            t_sec = (bar_start_beat + beat_off) * BEAT_SEC
            if t_sec < total_sec:
                pan = 0.22 if (int(beat_off * 2) % 2 == 0) else -0.18
                place(mix, synth_marimba_pluck(midi_to_hz(midi_n), 0.36), t_sec, 0.30, pan=pan)

        # Light 4-on-the-floor kick + clap on 2 & 4 + 8th shakers
        for b in range(4):
            t_beat = (bar_start_beat + b) * BEAT_SEC
            if t_beat >= total_sec:
                break
            place(mix, synth_kick(), t_beat, 0.42, pan=0.0)
            if b in (1, 3):
                place(mix, synth_clap(rng), t_beat, 0.30, pan=0.08)
            place(mix, synth_shaker(rng, accent=0.7), t_beat, 0.22, pan=-0.25)
            t_half = t_beat + 0.5 * BEAT_SEC
            if t_half < total_sec:
                place(mix, synth_shaker(rng, accent=1.1), t_half, 0.28, pan=0.25)

    # Soft limiting and normalization
    mix = np.tanh(mix * 1.1)
    peak = np.max(np.abs(mix))
    if peak > 0:
        mix = mix / peak * 0.82

    # Smooth fade-in and fade-out
    fade_in = int(0.35 * SR)
    fade_out = int(0.8 * SR)
    mix[:fade_in] *= np.linspace(0.0, 1.0, fade_in)[:, None]
    mix[-fade_out:] *= np.linspace(1.0, 0.0, fade_out)[:, None]

    pcm = (mix * 32767.0).astype(np.int16)
    with wave.open(out_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


if __name__ == "__main__":
    generate_track()
    print("Generated bgm.wav")
