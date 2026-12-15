; GEN5 IDEX primary tool. Bed heating is external.
M98 P"gen5_check.g"
T0 P0
M104 S[first_layer_temperature] T0
M98 P"gen5_home.g"
G32
M98 P"adaptive_mesh.g" X{first_layer_print_min[0]} Y{first_layer_print_min[1]} A{first_layer_print_max[0]} B{first_layer_print_max[1]} L@LEFT@ F@FRONT@ R@RIGHT@ E@REAR@
T0 P0
M204 P@PRINT_ACCEL@ T@TRAVEL_ACCEL@
M109 S[first_layer_temperature] T0
