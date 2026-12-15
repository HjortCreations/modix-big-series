; Inserted in the generated Griffin bed wrapper. D1 never initiates homing.
M98 P"gen5_check.g"
var preview = false
if exists(param.D)
    set var.preview = param.D = 1
if !var.preview
    if !move.axes[0].homed || !move.axes[1].homed || !move.axes[2].homed || !move.axes[3].homed || abs(move.axes[3].machinePosition - move.axes[3].max) > 1
        M98 P"gen5_home.g"
    T-1 P0
    G29 S2
