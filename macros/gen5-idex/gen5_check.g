; Only for the commissioned GEN5 Griffin Y/U carriage layout.
if global.generation != 5 || global.idex != 1 || global.ultraprimary != 0 || global.ultrasecondary != 0
    abort "GEN5 IDEX requires two standard Griffin heads"
if #move.axes != 4 || move.axes[0].letter != "X" || move.axes[1].letter != "Y" || move.axes[2].letter != "Z" || move.axes[3].letter != "U"
    abort "Expected X Y Z U"
if #tools != 2 || tools[0].axes[1][0] != 1 || tools[1].axes[1][0] != 3
    abort "Expected T0 on Y and T1 on U"
if #move.axes[2].drivers != 4 || sensors.probes[0].type != 9 || move.axes[3].max <= move.axes[1].max
    abort "Check Z drives, BLTouch and rear carriage"
if state.currentTool = 1
    abort "Park T1 before starting primary tool calibration or printing"
