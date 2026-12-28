"""Rechnet die Tabellen zu Teil B (Leduc: Zusammenfassungen) neu und schreibt data/tables.json samt Erzeuger-Hash.

Aufruf (im Demo-Ordner, mit dem Test-venv, ein Prozess):  python tools/make_grid.py
Ändert sich eine Quelldatei aus hbd_evaluation.TABLE_SOURCES, stimmt der Hash nicht mehr (tests/test_measurements.py schlägt an, die App zeigt dann eine Warnung);
danach diesen Aufruf wiederholen. Zufall nur für die Rundungsprobe (SplitMix64, Zufalls-Seeds in NOISE_SEEDS)."""

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import hbd_abstraktion as AB  # noqa: E402
import hbd_constants as C  # noqa: E402
import hbd_evaluation as ev  # noqa: E402


def main():
    start = time.time()

    def log(msg):
        print(f"{msg}  ({time.time() - start:.0f} s)", flush=True)

    T, _, v0 = AB.full_game()
    payload = {
        "hash": ev.tables_hash(),
        "steps": C.CFR_STEPS,
        "noise_amplitude": C.NOISE_AMPLITUDE,
        "noise_seeds": list(C.NOISE_SEEDS),
        "game_value": v0,
        "nodes": T.n,
        "info_full": list(T.ninfo),
    }
    full = AB.cfr_gaps(None, C.CFR_STEPS)
    payload["full_cfr"] = list(full[C.CFR_STEPS])
    log(f"volles Spiel CFR+: {payload['full_cfr']}")
    groups = {}
    for name in AB.GRUPPEN:
        row = {"info": AB.info_sets(name)}
        row["best"] = [AB.best_equilibrium_gap(name, p) for p in (0, 1)]
        row["einseitig"] = [AB.one_sided_gap(name, p) for p in (0, 1)]
        log(f"{name}: bestes {row['best']}  einseitig {row['einseitig']}")
        cfr = AB.cfr_gaps(name, C.CFR_STEPS, C.CFR_CHECKPOINTS)
        row["cfr"] = {str(t): list(v) for t, v in cfr.items()}
        log(f"{name}: CFR+ {row['cfr']}")
        row["cfr_noise"] = []
        for seed in C.NOISE_SEEDS:
            noisy = AB.cfr_gaps(name, C.CFR_STEPS, noise_seed=seed, amplitude=C.NOISE_AMPLITUDE)
            row["cfr_noise"].append(list(noisy[C.CFR_STEPS]))
            log(f"{name}: Störung Seed {seed}: {row['cfr_noise'][-1]}")
        groups[name] = row
    payload["groups"] = groups
    ev.TABLES_FILE.parent.mkdir(exist_ok=True)
    ev.TABLES_FILE.write_text(json.dumps(payload, indent=1) + "\n", encoding="utf-8", newline="\n")
    log(f"geschrieben: {ev.TABLES_FILE}")


if __name__ == "__main__":
    main()
