; Nozzle and carriage clearance must be commissioned before use.
M98 P"gen5_check.g"
if exists(param.D)
    if param.D = 1
        echo "Re-reference X/Y/U. Z reference required:", !move.axes[2].homed
        M99
M400
T-1 P0
G29 S2
M98 P"config_probe_secondary.g"
M98 P"config_probe_offset_U.g"
M98 P"config_probe_offset_X.g"
if !move.axes[2].homed
    if exists(global.bigUTiltValid)
        set global.bigUTiltValid = false
; Use local homing directions, current reduction and two endstop passes.
M98 P"gen5_xyu.g"
M400
if !move.axes[0].homed || !move.axes[1].homed || !move.axes[3].homed
    abort "X/Y/U homing failed"
if !move.axes[2].homed
    G28 Z
    G29 S2
M400
if !move.axes[2].homed || abs(move.axes[3].machinePosition - move.axes[3].max) > 1
    abort "Check Z reference and rear carriage park"
