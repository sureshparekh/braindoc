"""Use case: measure the redshift of a spectrum with BRAIN's stellar fit.

A mock old galaxy at z = 0.03 (stellar velocity 150 km/s on top of it),
observed behind Milky Way dust, is fitted twice: first as if it were at rest
with a wide velocity range, which finds the redshift to within the grid,
then in its rest frame, which refines it. Data: brainsp.mock (no real data).
"""
import json
import brainsp

C = 299792.458
folder = brainsp.mock.write_examples(cube=False)
spec = f"{folder}/spectra/mock_observed_frame.spec"
truth = json.load(open(spec.replace(".spec", ".truth.json")))

# 1. Treat the observed spectrum as if it were at rest: the whole redshift
#    becomes a stellar velocity. The velocity grid scans the range in
#    150 km/s steps, so it must contain c*z (here ~9000 km/s).
first = brainsp.fit_spectrum(spec, output_dir="fits/z_first", quiet=True,
                             nebular_mode="spop",
                             velocity_range=[-1000.0, 20000.0],
                             wavelength_min=3810.0, wavelength_max=7100.0)
z1 = first.v0 / C                          # BRAIN shifts lambda by (1 + v/c)
print(f"step 1: v* = {first.v0:8.1f} km/s  ->  z = {z1:.5f}")

# 2. Remove z1 (and the Galactic dust), and fit in the rest frame. The
#    velocity left is the correction to z1; the default range is enough.
second = brainsp.fit_spectrum(spec, output_dir="fits/z_second", quiet=True,
                              nebular_mode="spop",
                              spectrum_in_rest_frame=False, spectrum_redshift=z1,
                              galactic_ebv=truth["galactic_ebv"])
z = (1 + z1) * (1 + second.v0 / C) - 1
dz = (1 + z1) * second.v0_err / C
print(f"step 2: v* = {second.v0:8.1f} +- {second.v0_err:.1f} km/s  ->  z = {z:.6f} +- {dz:.6f}")

z_true = (1 + truth["redshift"]) * (1 + truth["v"] / C) - 1
print(f"truth : z = {truth['redshift']} with v* = {truth['v']} km/s  ->  z = {z_true:.6f}")
print(f"sigma* = {second.sigma:.1f} km/s (truth {truth['sigma']}), "
      f"A_V = {second.av:.3f} (truth {truth['av']})")
