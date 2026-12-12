# SPDX-License-Identifier: MIT
import csv
import re
from pathlib import Path

signals = {
    "clock": "clock",
    "io_obs_pipe_decode_valid": "ID_valid",
    "io_obs_pipe_decode_pc": "ID_pc",
    "io_obs_pipe_decode_stall": "ID_stall",
    "io_obs_pipe_loadUseStall": "loadUseStall",
    "io_obs_pipe_execute_valid": "EX_valid",
    "io_obs_pipe_execute_pc": "EX_pc",
    "io_obs_pipe_execute_bubble": "EX_next_bubble",
    "io_obs_pipe_memory_valid": "MEM_valid",
    "io_obs_pipe_memory_pc": "MEM_pc",
    "io_obs_pipe_memory_bubble": "MEM_next_bubble",
    "io_obs_pipe_writeback_valid": "WB_valid",
}

def number(value):
    if value is None:
        return None
    bits = value.split()[0][1:] if value[0] in "bB" else value[0]
    return int(bits, 2) if all(c in "01" for c in bits) else None

rows = list(csv.DictReader(Path("notes/t4-q2-cycles.csv").open()))

for row in rows:
    variant = row["variant"]
    source = Path(f"build/logs/t4-q2-{variant}-full.vcd")
    text = source.read_text()
    header, body = re.split(r"\$enddefinitions\s+\$end", text, maxsplit=1)

    scope = []
    declarations = []
    for line in header.splitlines():
        parts = line.split()
        if not parts:
            continue
        if parts[0] == "$scope":
            scope.append(parts[2])
        elif parts[0] == "$upscope":
            scope.pop()
        elif parts[0] == "$var":
            declarations.append((
                ".".join(scope + [parts[4]]),
                int(parts[2]), parts[3], parts[4]
            ))

    selected = []
    for original, label in signals.items():
        matches = [d for d in declarations if d[3] == original]
        assert matches, f"{variant}: missing {original}"
        item = min(matches, key=lambda d: len(d[0]))
        selected.append((label, item[1], item[2]))

    counters = [
        d for d in declarations
        if d[3] in ("cycle", "cycles", "mcycle") and d[1] == 64
    ]
    assert counters, "No cycle counter found; inspect VCD declarations"
    counter = min(counters, key=lambda d: (
        "simctrl" not in d[0].lower(), len(d[0])
    ))
    selected.insert(1, ("cycle", counter[1], counter[2]))

    ids = {code for _, _, code in selected}
    by_name = {name: code for name, _, code in selected}
    start = int(row["wave_from_cycle"])
    stop = int(row["wave_to_cycle"])
    first = int(row["first_cycle"])
    values = {}
    started = anchor = False
    stalled = set()

    output = re.findall(
        r"\$(?:date|version|timescale|comment)\b.*?\$end",
        header, re.S
    )
    output.append(
        f"$comment Selected from {source}; cycle source: {counter[0]} $end"
    )
    output.append("$scope module TOP $end")
    for name, width, code in selected:
        extent = f" [{width - 1}:0]" if width > 1 else ""
        output.append(f"$var wire {width} {code} {name}{extent} $end")
    output += ["$upscope $end", "$enddefinitions $end"]

    for event in re.finditer(
        r"^#(\d+)[ \t]*\r?\n(.*?)(?=^#\d+[ \t]*\r?$|\Z)",
        "#0\n" + body,
        re.MULTILINE | re.DOTALL,
    ):
        timestamp, chunk = event.groups()
        changes = {}
        for line in chunk.splitlines():
            line = line.strip()
            if not line:
                continue
            if line[0] in "bB":
                parts = line.split()
                if len(parts) == 2 and parts[1] in ids:
                    changes[parts[1]] = line
            elif line[0] in "01xXzZ" and line[1:] in ids:
                changes[line[1:]] = line
        values.update(changes)

        cycle = number(values.get(counter[2]))
        if cycle is None or cycle < start:
            continue
        if cycle > stop:
            if started:
                break
            continue

        def get(name):
            return number(values.get(by_name[name]))

        if cycle == first and get("MEM_valid") == 1:
            anchor |= get("MEM_pc") == 0x80000068
        if (get("clock") == 0 and get("ID_valid") == 1
                and get("ID_pc") == 0x8000006c
                and get("loadUseStall") == 1):
            stalled.add(cycle)

        output.append("#" + timestamp)
        if not started:
            missing = [
                name for name, _, code in selected if code not in values
            ]
            assert not missing, f"{variant}: missing initial values for {missing}"
            output.append("$dumpvars")
            output.extend(values[code] for code in sorted(ids))
            output.append("$end")
            started = True
        else:
            output.extend(changes.values())

    assert started and anchor, f"{variant}: cycle alignment check failed"
    target = Path(f"build/logs/t4-q2-{variant}-window.vcd")
    target.write_text("\n".join(output) + "\n")
    print(f"{variant}: {target}")
    print(f"  cycle source: {counter[0]}")
    print(f"  window: {start}..{stop}; stalled ID cycles: {sorted(stalled)}")
