"""Build the isolated GEN5 Y/U integration. Never contacts a printer."""
import argparse
import json
from pathlib import Path
from build import (archive, bed_wrapper, component, licensing_files, read,
                   starter_filament, template, text)

PREFIX = 'macros/gen5-idex/'
HOOK = 'if exists(global.bigUTiltValid)\n    set global.bigUTiltValid = false\n'


def replace(source, old, new, count=1):
    if source.count(old) != count:
        raise ValueError(f'Unexpected source structure: {old}')
    return source.replace(old, new)


def overlay():
    """Specialize shared sources without changing legacy builds."""
    head = component('config/toolheads', 'griffin')
    bed = text(PREFIX+'bed-prefix.g') + bed_wrapper(head, head['nozzle_insets_mm']).decode()
    tilt = replace(text('macros/g32_u.g'), 'M203 Z600', 'M203 Z{var.saved_z_feed}', 3)
    tilt = replace(tilt, 'F600:180', 'F400:180', 3)
    stop = text('macros/stop.g')
    stop = replace(stop, 'cool T0 heaters; park X1 Y1 only if X/Y homed',
                   'cool T0/T1 and park only referenced carriages')
    stop = stop[:stop.index('if exists(global.printheads)')] + 'M568 P1 R0 S0 A0\nM106 P2 S0\n' + stop[stop.index('M106 P0 S0'):]
    stop = stop[:stop.index('if move.axes[0].homed')] + text(PREFIX+'stop-park.g')
    stop = replace(stop, 'G29 S2 ; Park', 'G29 S2\nM98 P"0:/sys/setup/mesh.g" ; Restore the manual full grid\n; Park')
    mesh = replace(text('macros/adaptive_mesh.g'), 'G29 S0 ;', 'G29 S0 P"gen5_mesh.csv" ;')
    mesh = replace(mesh, 'if !move.axes[0].homed', '''if !move.axes[3].homed || abs(move.axes[3].machinePosition - move.axes[3].max) > 1
    abort "Park U before probing"
if !move.axes[0].homed''')
    return {'bed.g':bed, 'g32_u.g':tilt, 'stop.g':stop, 'cancel.g':text('macros/cancel.g'),
            'adaptive_mesh.g':'M98 P"gen5_check.g"\n'+mesh,
            **{name:text(PREFIX+name) for name in ['gen5_check.g','gen5_home.g']}}


def local_files(folder):
    """Use a private, unmodified vendor backup. Never package these files."""
    files = {}
    for name in ['homeall.g','homez.g']:
        data = (folder/name).read_text(encoding='utf-8-sig')
        if 'bigUTiltValid' in data or 'G30' not in data or 'config_probe.g' not in data:
            raise ValueError('Expected original GEN5 homing files')
        files[name] = HOOK + data
    home = files['homeall.g']
    steps = [line.partition(';')[0].strip() for line in home.split('elif global.idex = 1',1)[1].split('M913 X100',1)[0].splitlines()]
    steps = [line for line in steps if line]
    if len(steps) != 4 or 'M913 X50' not in home or 'M913 X100' not in home:
        raise ValueError('Review local homing sequence')
    for index,line in enumerate(steps):
        if index % 2:
            if len(line.split()) != 6 or not line.startswith('G1 H1 X{(move.axes[0].max+5)*-1} Y{(move.axes[1].max+5)*-1} U{(move.axes[3].max+5)} F'):
                raise ValueError('Check Y-min U-max directions')
            if line.split()[-1] != ('F5000' if index == 1 else 'F600'):
                raise ValueError('Check homing speeds')
        elif line.split() not in (['G1','H2','X0.5','Y0.5','U-0.5'],
                                  ['G1','H2','X0.5','Y0.5','U-0.5','F600']):
            raise ValueError('Check carriage backoff')
    # Y-min may be negative. Cover the full travel, not just the maximum.
    steps = [line.replace('move.axes[1].max+5','move.axes[1].max-move.axes[1].min+5') for line in steps]
    steps[0] = 'G1 H2 X0.5 Y0.5 U-0.5 F600'
    files['gen5_xyu.g'] = """; Local commissioning output only
G91
if !move.axes[2].homed
    G1 H2 Z5 F400
elif move.axes[2].machinePosition < 5
    G1 Z{5-move.axes[2].machinePosition} F400
M400
M913 X50
""" + '\n'.join(steps) + '\nM400\nM913 X100\nG90\n'
    # Keep already sliced primary-tool jobs on the same implementation.
    aliases = {'hc_home.g':'M98 P"gen5_home.g"', 'hc_tilt.g':'G32',
               'hc_mesh.g':'M98 P"adaptive_mesh.g" X{param.X} Y{param.Y} A{param.A} B{param.B} L2 F2 R2 E2'}
    for name,call in aliases.items():
        if (folder/name).exists():
            preview = 'M98 P"bed.g"' if call == 'G32' else call
            files[name] = ('; Legacy T0 entry point\nif exists(param.D)\n'
                           '    if param.D = 1\n        '+preview+' D1\n        M99\n'+call+'\n')
    return files


def bundle():
    machine = read('slicer/gen5-idex-machine.json')
    tool = component('slicer/toolheads','griffin-0.4')
    process = component('slicer/processes','griffin-0.4-layer-0.2')
    material = component('slicer/materials','formfutura-epetg-griffin')
    head = component('config/toolheads',tool['head'])
    x,y,z = machine['axis_max']
    name = 'Hjort Creations - '+machine['name']+' - Griffin T0 '+tool['settings']['nozzle_diameter']
    printing = {**read('slicer/common/print.json'), **process['settings'],
                'print_settings_id':process['name'],
                'compatible_printers_condition':'printer_notes=~/.*HC_GEN5_IDEX_T0;.*/'}
    printer = read('slicer/common/printer.json')
    printer.update(component('config/motion','griffin-200-print250')['slicer_time_estimates'])
    printer.update(host_type='duet',print_host='',printhost_apikey='',
                   end_gcode=text('slicer/gcode/end.gcode').rstrip().replace('\n',r'\n'),
                   before_layer_gcode=text('slicer/gcode/before-layer.gcode').rstrip().replace('\n',r'\n'),
                   machine_max_feedrate_z='6.6667,6.6667')
    printer.update(tool['settings'])
    left,front,right,rear = head['nozzle_insets_mm']
    start = template('slicer/gcode/gen5-idex-start.gcode',
                     dict(LEFT=left,FRONT=front,RIGHT=right,REAR=rear,PRINT_ACCEL=process['print_acceleration'],
                          TRAVEL_ACCEL=read('slicer/common/startup.json')['travel_acceleration']))
    printer.update(printer_settings_id=name,printer_model=machine['name'],printer_variant=tool['settings']['nozzle_diameter'],
                   printer_vendor='', bed_shape=f'0x0,{x}x0,{x}x{y},0x{y}', max_print_height=str(z),
                   default_print_profile=process['name'],default_filament_profile=json.dumps(material['name']),
                   printer_notes='"HC_PROFILE_FAMILY=MODIX_BIG; HC_TOOLHEAD=griffin; HC_GEN5_IDEX_T0; Requires GEN5 IDEX overlay."',
                   use_relative_e_distances='1', silent_mode='0', variable_layer_height='1',
                   machine_max_feedrate_x='150,150',machine_max_feedrate_y='150,150',
                   start_gcode=start.rstrip().replace('\n',r'\n'))
    groups = {'print:'+process['name']:printing,'printer:'+name:printer,
              'filament:'+material['name']:starter_filament(material,head,tool['head']),
              'presets':{'print':process['name'],'printer':name,'filament':material['name']}}
    return ''.join('['+key+']\n'+''.join(f'{k} = {v}\n' for k,v in sorted(values.items()))+'\n'
                   for key,values in groups.items())


def optional_monitors():
    return {name: text(PREFIX+'optional/'+name)
            for name in ('clog_primary.g', 'clog_secondary.g')}


def package():
    files = {'sys/'+k:v.encode() for k,v in overlay().items()}
    files.update({'optional/'+k:v.encode() for k,v in optional_monitors().items()})
    files.update(licensing_files())
    files['BIG60-Griffin-PETG.ini'] = bundle().encode()
    files['README.md'] = text('docs/gen5-idex.md').encode()
    archive('gen5-idex',files)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--backup', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    for name,data in {**overlay(), **local_files(args.backup)}.items():
        (args.output/name).write_bytes(data.encode())
