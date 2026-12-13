"""Use case: is there an outflow? Let BRAIN decide how many Gaussians each
line needs.

A mock Seyfert 2 whose lines have a narrow core and, in a second version, a
broad, blueshifted wing (an ionised outflow) carrying ~30 per cent of each
line's flux. With line_components="auto", BRAIN adds a second (third, ...)
Gaussian to a kinematic group only where it lowers the BIC by more than 10
and is detected at S/N >= 3. Data: brainsp.mock (no real data).
"""
import numpy as np
import brainsp
from brainsp import mock

brainsp.set_device("cpu")
pop = [(1.26e10, 0.019, 0.6), (5.0e9, 0.019, 0.4)]
kw = dict(av=0.3, v=0.0, sigma=150.0, seed=3, flag_fraction=0.0)

# narrow lines with noise, and the noiseless line-only spectrum of the wing
wave, flux, err, flag, truth = mock.make_spectrum(pop, sn=40.0, lines="seyfert",
                                                  halpha=20.0, v_gas=0.0, sigma_gas=90.0, **kw)
_, with_wing, *_ = mock.make_spectrum(pop, sn=1e12, lines="seyfert", halpha=8.5,
                                      v_gas=-400.0, sigma_gas=450.0, **kw)
_, no_lines, *_ = mock.make_spectrum(pop, sn=1e12, lines=None, **kw)
wing = with_wing - no_lines

spectra = {"narrow only": flux, "narrow + outflow": flux + wing}
for label, f in spectra.items():
    r = brainsp.fit_spectrum((wave, f, err, flag), output_dir=f"fits/{label.replace(' ', '_')}",
                             name=label.replace(" ", "_"), quiet=True,
                             nebular_mode="espop", wavelength_scale="vacuum",
                             line_components="auto", max_line_components=3)
    print(f"--- {label}")
    # every kinematic group and component is a line of the summary: "group 0",
    # "group 1" (high ionisation), "group 0#2" (the second component of group 0) ...
    groups = [k.split("group ")[1] for k in r.values if k.startswith("v0_gas group")]
    for g in groups:
        v = float(r.values[f"v0_gas group {g}"])
        s = float(r.values[f"sigma_gas group {g}"])
        print(f"  group {g:>4s}: v = {v:7.1f} km/s, sigma = {s:6.1f} km/s")
    fl = {k: v[0] for k, v in r.line_fluxes().items()}
    for line in ("Halpha_6563", "[O III]_Doublet"):      # a tied doublet is one entry
        extra = sum(v for k, v in fl.items() if k.startswith(line + " #"))
        print(f"  {line:16s} in extra components: {100 * extra / (fl[line] + extra):4.1f}% of its flux")

print(f"\ntruth: narrow v = 0, sigma = 90 km/s; wing v = -400, sigma = 450 km/s, "
      f"{100 * 8.5 / 28.5:.1f}% of every line's flux")
