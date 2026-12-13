"""Use case: are the emission lines made by young stars or by an AGN?

nespop ties the H-alpha and H-beta of the stars' ionising photons to the
measured lines (full consistency, FC) only where the [N II] BPT diagram says
the gas is ionised by stars. Where it is not, the tie would invent young
stars to make the lines, so the spectrum is fitted with the nebular
continuum alone (NC), and tau = H-beta predicted by the stars / H-beta
measured tells how much of the line the stars could have made: ~1 for a
star-forming galaxy, << 1 when something else ionises the gas.
Data: brainsp.mock and demo_starburst.py (no real data).
"""
import numpy as np
import brainsp
from brainsp.megacube import bpt_nii_class
from demo_starburst import starburst

brainsp.set_device("cpu")
folder = brainsp.mock.write_examples(cube=False)
cases = {"starburst": starburst("demo/starburst.spec", young=0.12)[0],
         "Seyfert 2": f"{folder}/spectra/mock_seyfert_agn.spec"}

print(f"{'galaxy':10s} {'log NII/Ha':>10s} {'log OIII/Hb':>11s} {'BPT':>5s}  treatment  "
      f"{'tau':>5s}  {'<20 Myr':>7s}  {'AGN light':>9s}")
for label, path in cases.items():
    r = brainsp.fit_spectrum(path, output_dir=f"fits/{label.replace(' ', '_')}", quiet=True,
                             nebular_mode="nespop", wavelength_scale="vacuum",
                             base_folder="BC03", include_power_law=True,
                             # the AGN continua stop above 912 A: they emit no
                             # stellar ionising photons, which is what this says
                             allow_partial_ionising_coverage=True)
    f = {k: v[0] for k, v in r.line_fluxes().items()}   # {name: (flux, error)}
    x = np.log10(f["[N II]_6583"] / f["Halpha_6563"])
    y = np.log10(f["[O III]_5007"] / f["Hbeta_4861"])
    cls = {1: "SF", 2: "comp", 3: "LINER", 4: "Sy"}[int(bpt_nii_class(x, y))]
    neb = r.nebular
    pops = r.populations
    young = pops[(pops["age"] < 2e7) & pops["stellar"]]["x"].sum()
    print(f"{label:10s} {x:10.2f} {y:11.2f} {cls:>5s}  {str(neb.get('treatment')):9s}  "
          f"{neb.get('tau', float('nan')):5.2f}  {young:6.1f}%  {r.agn_fraction:8.1f}%")
