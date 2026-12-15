# GEN5 IDEX commissioning overlay

Experimental. Requires RepRapFirmware 3.6.3, Cartesian X/Y/Z/U, X-min, Y-min and U-max,
two standard Griffin tools (T0 on Y, T1 on U), blower fans 0/2, four independent Z drives,
commissioned M671, BLTouch 0/servo 0 and the GEN5 offset files. Verify parked U clears
the entire T0 envelope, bed clearance and idle Z holding before reuse. No motor tuning.
This is a T0 printing workflow, not dual extrusion, tool alignment or a replacement for the vendor configuration.

Back up sys first. Build from the repository with Python 3.12:
`python tools/build.py --all` creates the reusable overlay and PrusaSlicer bundle.
`python tools/gen5_idex.py --backup PATH_TO_ORIGINAL_SYS --output NEW_PRIVATE_FOLDER`
adds the required local XYU sequence and full/Z homing hooks. Review the local output against the
commissioned printer before installing the entire private set while idle. Do not install the shared
ZIP alone. Do not redistribute local homing sources, calibration or customer files.
Keep the original stop, cancel, bed and homing files together for rollback.

With the cube docked and bed clear, preview each routine with M98 and D1 first.
Use these calls only after confirming the installed file versions.

```gcode
M98 P"gen5_home.g" D1
M98 P"bed.g" D1
M98 P"adaptive_mesh.g" X175 Y250 A425 B350 L2 F2 R2 E2 D1
M98 P"stop.g" D1
M98 P"cancel.g" D1
```

Observe the initial cold home, G32 S1, mesh, normal stop, restart and paused cancellation on site.
Home X/Y/U at each print start. Home Z if unknown. G32 reuses alignment only after success
with Z still homed and a matching head. Full and Z homing invalidate it. Force G32 S1 after
mechanical work, lost holding torque or any suspected bed displacement. Never force a homed flag.
Stop and cancel cool both heads and retain Z. The adaptive grid is job-specific.
Restore the full grid with M98 P"0:/sys/setup/mesh.g" before manual full probing.
Use the separate BIG-60 positive envelope only after checking local travel. Import the INI as a config bundle.
Griffin T0 0.4 mm, 0.2 mm layers, FormFutura ePETG 245/235 C, 15 mm3/s. Bed heat is external.
Reslice old jobs. Offline checks do not qualify physical motion or print quality.

## Optional filament monitors

The GEN5 ZIP includes two opt-in files under `optional/`. Use them only with
P7 pulsed sensors on the matching tool boards. The T0 print profile remains
single-tool. Neither the slicer nor the homing generator installs these files.

| Tool | File | Drive | Input |
|---|---|---|---|
| T0 | `clog_primary.g` | D0 | `20.io2.in` |
| T1 | `clog_secondary.g` | D1 | `21.io2.in` |

Both use `S1 L2.345 E15 R10:2000`. Monitoring is enabled during SD printing.
The 2.345 mm/pulse value is provisional. The nominal comparison length is
15 mm of commanded filament. The 10–2000% window prioritizes loss of feed.
It tolerates large pulse spikes and can miss partial clogs or excess movement.
Extra pulses can also mask a stall. Do not rely on a fixed stopping distance.

Back up both original files. Verify the input pins, drive mapping, pause handler
and existing `config.g` calls before copying the selected files into `0:/sys/`
while idle. After restart query `M591 D0` and `M591 D1` separately. Check
the reported limits, then verify normal feed and fault detection under
supervision for each tool. Restore the original files and restart to roll back.

T0 completed the remaining 2.2 m of one print without another monitor pause
after the limits changed. Pulse readings varied substantially. T1 uses the
same settings and still needs a print test. A real feed failure remains
untested on both tools.

## Validation

Run `python tools/check.py`, `python tools/build.py --all` and
`python tools/check_gen5.py PATH_TO_PRUSA_SLICER_CONSOLE`.
The native test loads the presets in temporary storage and checks compatibility, T0 startup,
flow, temperatures and completion. Review both end paths on hardware.
The local generator keeps the two-pass X/Y/U sequence and uses a bounded lift when Z is known.
It also generates forwarding macros for existing hc_home, hc_tilt and hc_mesh installations.
Run the generator only on a trusted backup. It preserves the vendor homing bodies.
