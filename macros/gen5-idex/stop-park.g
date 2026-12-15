; Keep both carriages separated before releasing X, Y, U and both extruders.
if move.axes[2].homed && move.axes[1].homed && move.axes[3].homed
    G90
    G53 G1 U{move.axes[3].max} F5000
    M400
    if move.axes[0].homed
        G53 G1 X1 Y1 F6000
        M400
else
    echo "GEN5 park skipped: unknown axis position"
M84 X Y U E0:1
