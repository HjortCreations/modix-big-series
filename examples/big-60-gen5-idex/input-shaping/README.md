# BIG-60 GEN5 IDEX input shaping measurements

For X and Y, 40 Hz gave the lowest measured vibration of the three runs. U changed little and measured slightly lower at 53 Hz. Use these traces to compare results from your own machine. The example contains no installable settings.

| Motion | Sensor channel | Shaping off | ZVDDD 53 Hz | ZVDDD 40 Hz |
| --- | --- | ---: | ---: | ---: |
| X | Front X | 63.6 | 45.8 | 39.8 |
| Y | Front Y | 57.5 | 45.6 | 40.8 |
| U | Rear Z | 155.7 | 151.2 | 153.6 |

Values are RMS acceleration in mg (0.001 g) from 15 Hz up to 150 Hz. Compare within each row. The sensor mounting and measurement channel differ for U.

![Acceleration spectra for X, Y and U with shaping off and at 53 and 40 Hz](spectrum.svg)

## How the traces were recorded

Each run used six 12 mm moves without extrusion, one out-and-back pair at each of 40, 50 and 60 mm/s, with 350 ms pauses and 800 mm/s² travel acceleration. Both shaped runs used a damping ratio of 0.05. Each combination was measured once. These short moves cannot establish a maximum print acceleration or predict surface quality.

## Reproduce the table

The [nine CSV files](samples/) each contain 4,200 samples. The filename identifies motion and shaping. The columns give the zero-based sample number, effective sample rate in Hz and three sensor channels in g. X and Y were sampled at 804 Hz and U at 796 Hz.

1. Select the channel in the table and subtract the mean of its first 90 samples from the full trace.
2. Use 512-sample symmetric Hann windows with a 128-sample step. Zero-pad each window to 1,024 samples and compute the unnormalized FFT.
3. Average the squared magnitudes across windows for each bin. Multiply by two and divide by 1,024 times the sum of squared window weights.
4. Sum bins with 15 ≤ frequency < 150 Hz, take the square root and multiply by 1,000. The chart shows each bin separately with a different vertical scale for each axis.
