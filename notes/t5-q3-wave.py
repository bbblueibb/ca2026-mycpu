# SPDX-License-Identifier: MIT
import re
from pathlib import Path

source = Path("build/logs/t5-q3-full.vcd")
target = Path("build/logs/t5-q3-palette-window.vcd")
start, stop = 277, 313

text = source.read_text()
header, body = re.split(
    r"\$enddefinitions\s+\$end", text, maxsplit=1
)

scope = []
declarations = {}
for line in header.splitlines():
    parts = line.split()
    if not parts:
        continue
    if parts[0] == "$scope":
        scope.append(parts[2])
    elif parts[0] == "$upscope":
        scope.pop()
    elif parts[0] == "$var":
        path = ".".join(scope + [parts[4]])
        declarations[path] = (parts[2], parts[3])

wanted = {
    "clock": "TOP.clock",
    "cycle": "TOP.SimTop.simctrl.cycle",
    "AWVALID": "TOP.SimTop.d_master.io_axi_aw_valid",
    "AWREADY": "TOP.SimTop.d_master.io_axi_aw_ready",
    "AWADDR": "TOP.SimTop.d_master.io_axi_aw_bits_addr",
    "WVALID": "TOP.SimTop.d_master.io_axi_w_valid",
    "WREADY": "TOP.SimTop.d_master.io_axi_w_ready",
    "WDATA": "TOP.SimTop.d_master.io_axi_w_bits_data",
    "WSTRB": "TOP.SimTop.d_master.io_axi_w_bits_strb",
    "BVALID": "TOP.SimTop.d_master.io_axi_b_valid",
    "BREADY": "TOP.SimTop.checker_1.io_axi_b_ready",
    "BRESP": "TOP.SimTop.d_master.io_axi_b_bits_resp",
}

selected = []
for label, path in wanted.items():
    assert path in declarations, f"Missing: {path}"
    width, code = declarations[path]
    selected.append((label, width, code))

codes = {code for _, _, code in selected}
cycle_code = declarations[wanted["cycle"]][1]
values = {}
started = False

output = [
    header.split("$scope", 1)[0],
    "$scope module selected $end\n",
]
for label, width, code in selected:
    output.append(f"$var wire {width} {code} {label} $end\n")
output.append("$upscope $end\n$enddefinitions $end\n")

def number(raw):
    if raw is None:
        return None
    bits = raw.split()[0][1:] if raw[0] in "bB" else raw[0]
    if not bits or any(c not in "01" for c in bits):
        return None
    return int(bits, 2)

pattern = r"^#(\d+)[ \t]*\r?\n(.*?)(?=^#\d+[ \t]*\r?$|\Z)"
for event in re.finditer(
    pattern, "#0\n" + body, re.MULTILINE | re.DOTALL
):
    changes = []
    for raw in event[2].splitlines():
        line = raw.strip()
        if not line:
            continue
        if line[0] in "bBrR":
            code = line.split()[-1]
        elif line[0] in "01xXzZ":
            code = line[1:]
        else:
            continue
        if code in codes:
            values[code] = line
            changes.append(line)

    current = number(values.get(cycle_code))
    if current is None or current < start:
        continue
    if current > stop:
        break

    if not started:
        missing = [
            label for label, _, code in selected if code not in values
        ]
        assert not missing, f"Missing initial values: {missing}"
        output.append(f"#{event[1]}\n")
        output.extend(values[code] + "\n" for _, _, code in selected)
        started = True
    elif changes:
        output.append(f"#{event[1]}\n")
        output.extend(line + "\n" for line in changes)

assert started, "Requested cycle window was not found"
target.write_text("".join(output))
print("Created:", target)
print(f"Cycle window: {start}..{stop}")
print("Original run stamp, timescale and signal values preserved.")
