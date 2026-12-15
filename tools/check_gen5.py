"""Regression tests for the GEN5 IDEX T0 overlay and optional native slice."""
import configparser
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from gen5_idex import overlay, bundle, optional_monitors
from validate_slicer import box, commands, flow


def check():
    files = overlay()
    monitors = optional_monitors()
    assert files.keys().isdisjoint(monitors)
    for i, name in enumerate(('clog_primary.g', 'clog_secondary.g')):
        commands = [s.strip() for s in monitors[name].splitlines() if s.strip() and not s.startswith(';')]
        assert commands == [f'M591 D{i} P7 C"{20+i}.io2.in" S1 L2.345 E15 R10:2000']
    tilt, stop = files['g32_u.g'], files['stop.g']
    assert 'M203 Z600' not in tilt and 'F600:180' not in tilt
    assert re.findall(r'G30 P(\d)', tilt) == list('01233210')
    assert 'global.bigUTiltValid && move.axes[2].homed' in tilt
    assert 'G28 Z' in tilt and 'T-1 P0' in tilt
    assert 'if !var.preview' in files['bed.g']
    assert 'M98 P"gen5_home.g"' in files['bed.g']
    assert 'M98 P"stop.g"' in files['cancel.g']
    assert all(f'M568 P{i} R0 S0 A0' in stop for i in [0,1])
    assert all(f'M106 P{i} S0' in stop for i in [0,2])
    assert stop.index('G53 G1 U') < stop.index('G53 G1 X1 Y1') < stop.index('M84 X Y U E0:1')
    assert 'M18 ' not in stop
    assert 'G29 S0 P"gen5_mesh.csv"' in files['adaptive_mesh.g']
    assert 'if !move.axes[2].homed\n    G28 Z' in files['gen5_home.g']
    cfg = configparser.ConfigParser(interpolation=None)
    cfg.read_string(bundle())
    printer = cfg['printer:'+cfg['presets']['printer']]
    assert printer['nozzle_diameter']=='0.4' and printer['max_print_height']=='600'
    assert printer['bed_shape']=='0x0,600x0,600x590,0x590'
    assert 'G32' in printer['start_gcode'] and 'hc_tilt' not in printer['start_gcode']
    return cfg


def slice_test(slicer, work):
    cfg = check()
    for key in cfg.sections():
        if key == 'presets':
            continue
        group, name = key.split(':',1)
        directory = work/group
        directory.mkdir(exist_ok=True)
        (directory/(name+'.ini')).write_text(''.join(f'{k} = {v}\n' for k,v in cfg[key].items()), encoding='utf-8')
    preset = cfg['presets']
    (work/'PrusaSlicer.ini').write_text('version = 2.9.8\n[presets]\n'+''.join(f'{k} = {v}\n' for k,v in preset.items()))
    args = [slicer,'--datadir',str(work),'--printer-profile',preset['printer']]
    query = work/'compatible.json'
    subprocess.run(args+['--query-print-filament-profiles','--output',str(query)],capture_output=True)
    matches = json.loads(query.read_text())['user_print_profiles']
    assert len(matches)==1 and preset['filament'] in matches[0]['user_filament_profiles']
    stl, out = work/'box.stl', work/'box.gcode'
    box(stl)
    subprocess.run(args+['--print-profile',preset['print'],'--material-profile',preset['filament'],
                         '--export-gcode','--center','300,300','--output',str(out),str(stl)],check=True)
    data = out.read_text(encoding='utf-8')
    code = commands(data)
    sequence = ['M104 S245 T0','M98 P"gen5_home.g"','G32','M98 P"adaptive_mesh.g"','M109 S245 T0','M572 S0.015','M104 S235']
    indices = [next(i for i,c in enumerate(code) if c.startswith(key)) for key in sequence]
    assert indices == sorted(indices)
    assert code[-3:] == ['M400','M300 S222 P1111','M0']
    assert not any(re.match(r'(T1|M140|M190|M203)\b',c) for c in code)
    assert not any(re.search(r'[{}\[\]]',c) for c in code)
    assert '; nozzle_diameter = 0.4' in data and '; layer_height = 0.2' in data
    paths,peak = flow(data,'1.75',0.05)
    assert paths > 100 and 0 < peak <= 15*1.01
    print(code[indices[3]],paths,peak)


if __name__ == '__main__':
    check()
    if len(sys.argv)>1:
        with tempfile.TemporaryDirectory() as work:
            slice_test(sys.argv[1],Path(work))
