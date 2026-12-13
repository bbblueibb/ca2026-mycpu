# SPDX-License-Identifier: MIT
import csv
from collections import Counter
from pathlib import Path

source = Path("build/logs/t5-q3-retire.log")
records = []
cycle = gap = 0
end = None

with source.open() as stream:
    for raw in stream:
        if raw.startswith("idle "):
            count = int(raw.split()[1])
            cycle += count
            gap += count
        elif raw.startswith("pc="):
            fields = dict(item.split("=", 1) for item in raw.split())
            assert fields["trap"] == "-", "Unexpected trap"
            records.append((cycle, gap, fields))
            cycle += 1
            gap = 0
        elif raw.startswith("end "):
            end = dict(item.split("=", 1) for item in raw.split()[1:])

assert end is not None and end["exit"] == "0"
assert cycle == int(end["cycles"])
assert len(records) == int(end["instret"])

symbols = Path("notes/t5-q3-symbols.txt").read_text().splitlines()
ram_address = next(
    int(line.split()[0], 16)
    for line in symbols
    if line.split() and line.split()[-1] == "ram_word"
)

summaries = []
evidence = []

for name, begin, first_store, finish, address, predicted, interval in (
    ("RAM", 0x80000064, 0x80000068, 0x80000098,
     ram_address, 182, 2),
    ("Palette", 0x800000c0, 0x800000c4, 0x800000f4,
     0x2000007c, 246, 3),
):
    starts = [
        i for i, record in enumerate(records)
        if int(record[2]["pc"], 16) == begin
    ]
    ends = [
        i for i, record in enumerate(records)
        if int(record[2]["pc"], 16) == finish
    ]
    assert len(starts) == len(ends) == 1
    assert starts[0] < ends[0]

    region = records[starts[0]:ends[0]]
    expected_path = [begin] + [
        first_store + 4 * i for i in range(12)
    ] * 8
    assert [int(r[2]["pc"], 16) for r in region] == expected_path

    stores = [r for r in region if r[2]["mem"] != "-"]
    assert len(region) == 97 and len(stores) == 64

    for _, _, fields in stores:
        kind, addr, size, value = fields["mem"].split(":")
        assert kind == "w"
        assert int(addr, 16) == address
        assert int(size) == 4
        assert int(value, 16) == 0x00123456

    branches = [
        r for r in region
        if int(r[2]["pc"], 16) == first_store + 44
    ]
    assert len(branches) == 8
    assert [
        int(r[2]["next"], 16) == first_store for r in branches
    ] == [True] * 7 + [False]

    intervals = [
        stores[base + i + 1][0] - stores[base + i][0]
        for base in range(0, 64, 8)
        for i in range(7)
    ]
    distribution = Counter(intervals)
    span = region[-1][0] - region[0][0] + 1
    idle = sum(r[1] for r in region[1:])
    assert span == len(region) + idle

    print(f"\n{name}:")
    print(f"store address: 0x{address:08x}")
    print(f"window: {region[0][0]}..{region[-1][0]} inclusive")
    print(f"instructions={len(region)}, stores={len(stores)}")
    print(f"cycles={span}, predicted={predicted}")
    print(f"window cycles/store={span / len(stores):.5f}")
    print("within-burst completion intervals:", dict(sorted(distribution.items())))
    print("timing prediction matches:",
          span == predicted and intervals == [interval] * 56)
    print("first store retirement cycle:", stores[0][0])
    print("suggested waveform window:",
          max(0, stores[0][0] - 8), "..", stores[0][0] + 28)

    summaries.append({
        "destination": name,
        "address": f"0x{address:08x}",
        "first_cycle": region[0][0],
        "last_cycle": region[-1][0],
        "instructions": len(region),
        "stores": len(stores),
        "cycles": span,
        "predicted_cycles": predicted,
        "cycles_per_store": f"{span / len(stores):.5f}",
        "first_store_cycle": stores[0][0],
        "within_burst_intervals": "; ".join(
            f"{delta}:{count}" for delta, count in sorted(distribution.items())
        ),
    })

    evidence.append(f"\n{name}: first iteration, zero-based cycles")
    for current, waiting, fields in region[:13]:
        evidence.append(
            f'cycle={current} idle_before={waiting} '
            f'pc={fields["pc"]} inst={fields["inst"]} '
            f'next={fields["next"]} mem={fields["mem"]}'
        )

with Path("notes/t5-q3-cycles.csv").open("w", newline="") as stream:
    writer = csv.DictWriter(
        stream, fieldnames=list(summaries[0]), lineterminator="\n"
    )
    writer.writeheader()
    writer.writerows(summaries)

Path("notes/t5-q3-evidence.txt").write_text(
    "\n".join(evidence).lstrip("\n") + "\n"
)
print(f"\nWhole run: cycles={cycle}, instret={len(records)}, exit=0")
print("Saved cycle summary and first-iteration evidence.")
