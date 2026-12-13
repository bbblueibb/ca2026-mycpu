# SPDX-License-Identifier: MIT
from pathlib import Path

source = Path("build/logs/t5-q2-w4-window.vcd")
target = Path("build/logs/t5-q2-w4-signals.vcd")
text = source.read_text()
header, body = text.split("$enddefinitions $end", 1)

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
    "I_ARVALID": "TOP.SimTop.i_master.io_axi_ar_valid",
    "I_ARREADY": "TOP.SimTop.i_master.io_axi_ar_ready",
    "I_ARADDR": "TOP.SimTop.i_master.io_axi_ar_bits_addr",
    "I_RVALID": "TOP.SimTop.i_master.io_axi_r_valid",
    "I_RDATA": "TOP.SimTop.i_master.io_axi_r_bits_data",
    "D_ARVALID": "TOP.SimTop.d_master.io_axi_ar_valid",
    "D_ARREADY": "TOP.SimTop.d_master.io_axi_ar_ready",
    "D_ARADDR": "TOP.SimTop.d_master.io_axi_ar_bits_addr",
    "D_RVALID": "TOP.SimTop.d_master.io_axi_r_valid",
    "D_RDATA": "TOP.SimTop.d_master.io_axi_r_bits_data",
    "RREADY_both": "TOP.SimTop.checker_0.io_axi_r_ready",
}

selected = []
for label, path in wanted.items():
    assert path in declarations, f"Missing: {path}"
    width, code = declarations[path]
    selected.append((label, width, code))

# Preserve the original date, run stamp and timescale.
prefix = header.split("$scope", 1)[0]
output = [prefix, "$scope module selected $end\n"]
for label, width, code in selected:
    output.append(f"$var wire {width} {code} {label} $end\n")
output.append("$upscope $end\n$enddefinitions $end\n")

codes = {code for _, _, code in selected}
for raw in body.splitlines():
    line = raw.strip()
    if not line:
        continue
    if line.startswith(("#", "$")):
        output.append(raw + "\n")
    elif line[0] in "bBrR":
        if line.split()[-1] in codes:
            output.append(raw + "\n")
    elif line[0] in "01xXzZ":
        if line[1:] in codes:
            output.append(raw + "\n")

target.write_text("".join(output))
print("Created:", target)
print("Signals:", ", ".join(wanted))
