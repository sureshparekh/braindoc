"""Use case: does a galaxy contain young, ionising stars?

In nespop every population carries the nebular continuum and the Case B
Balmer lines its own ionising photons would make. Young stars (< ~20 Myr)
are the only ones with many such photons, so a fit that needs them leaves a
signature: a nebular fraction of the light, and an H-beta predicted from the
stars' photons that matches the measured one (tau ~ 1). A galaxy without
young stars gets neither. Data: demo_starburst.py (BC03 + PyNeb, no real data).
"""
import brainsp
from demo_starburst import starburst

brainsp.set_device("cpu")
opts = dict(nebular_mode="nespop", wavelength_scale="vacuum", base_folder="BC03",
            wavelength_min=3450.0, quiet=True)

print(f"{'galaxy':16s} {'young light':>11s} {'fitted <20 Myr':>14s} {'f_neb':>6s} "
      f"{'(truth)':>7s} {'tau':>5s}  treatment  BPT")
for label, young in (("starburst", 0.12), ("small burst", 0.03), ("no young stars", 0.0)):
    path, truth = starburst(f"demo/{label.replace(' ', '_')}.spec", young=young)
    r = brainsp.fit_spectrum(path, output_dir=f"fits/{label.replace(' ', '_')}", **opts)
    pops = r.populations
    fitted_young = pops[(pops["age"] < 2e7) & pops["stellar"]]["x"].sum()
    neb = r.nebular
    print(f"{label:16s} {100 * young:10.0f}% {fitted_young:13.1f}% "
          f"{100 * neb.get('f_neb', 0.0):5.1f}% {100 * truth['nebular_fraction_5500']:6.1f}% "
          f"{neb.get('tau', float('nan')):5.2f}  "
          f"{str(neb.get('treatment', '-')):9s}  {neb.get('bpt_class', '-')}")

# For comparison: espop, which has no nebular continuum, on the starburst.
r = brainsp.fit_spectrum("demo/starburst.spec", output_dir="fits/starburst_espop",
                         **{**opts, "nebular_mode": "espop"})
pops = r.populations
print(f"\nespop on the starburst: {pops[(pops['age'] < 2e7) & pops['stellar']]['x'].sum():.1f}% "
      f"of the light in stars < 20 Myr, A_V = {r.av:.3f} (truth 0.30)")
