# SPDX-License-Identifier: MIT
import csv
from collections import Counter
from pathlib import Path

rows = []
expected = {"Stall": 449587, "Forward": 341587}

for variant in ("Stall", "Forward"):
    source = Path(f"build/logs/t5-q1-t4-{variant}-retire.log")
    counts = Counter()
    active = False
    windows = 0

    with source.open() as stream:
        for raw in stream:
            if raw.startswith("idle "):
                if active:
                    counts["hpm_cycles"] += int(raw.split()[1])
                continue
            if not raw.startswith("pc="):
                continue

            f = dict(item.split("=", 1) for item in raw.split())
            csr = f["csr"]

            if active:
                assert f["trap"] == "-", "Unexpected trap"
                counts["hpm_cycles"] += 1
                counts["hpm_instret"] += 1

                if f["mem"] != "-":
                    kind, address, size, value = f["mem"].split(":")
                    address = int(address, 16)
                    assert 0x80000000 <= address < 0x80400000, f
                    assert kind in ("r", "w"), f
                    key = "ram_reads" if kind == "r" else "ram_writes"
                    counts[key] += 1

                opcode = int(f["inst"], 16) & 0x7f
                if opcode in (0x6f, 0x67):
                    counts["jumps"] += 1
                elif opcode == 0x63:
                    pc4 = (int(f["pc"], 16) + 4) & 0xffffffff
                    if int(f["next"], 16) != pc4:
                        counts["taken_branches"] += 1

                if csr == "320:000007fd":
                    active = False
                    windows += 1

            if csr == "320:00000000":
                assert not active and windows == 0
                active = True

    assert windows == 1 and not active
    assert counts["hpm_cycles"] == expected[variant], counts
    assert counts["hpm_instret"] == 243041, counts

    counts["ram_accesses"] = counts["ram_reads"] + counts["ram_writes"]
    counts["redirects"] = counts["taken_branches"] + counts["jumps"]
    assert counts["redirects"] == 43509, counts

    keys = (
        "hpm_cycles", "hpm_instret", "ram_reads", "ram_writes",
        "ram_accesses", "taken_branches", "jumps", "redirects",
    )
    row = {"variant": variant, **{key: counts[key] for key in keys}}
    rows.append(row)

    print(f"\n{variant}: {source}")
    for key in keys:
        print(f"{key}: {row[key]}")

output = Path("notes/t5-q1-t4-counts.csv")
with output.open("w", newline="") as stream:
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]),
                            lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)

print("\nSaved:", output)
