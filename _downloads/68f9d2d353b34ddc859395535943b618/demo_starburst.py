"""Demo data for the nebular use cases: a starburst whose emission lines and
nebular continuum are made by its own ionising photons (Case B, 10^4 K,
100 cm^-3), built from the BC03 library with PyNeb's nebular continuum, so
that it does not depend on BRAIN's own nebular code.

    pip install pyneb
    from demo_starburst import starburst
    path, truth = starburst("demo/starburst.spec", young=0.12)

`young` is the share of the light at 5500 A in 5 Myr stars; the rest is
300 Myr and 10 Gyr. young=0 gives the same galaxy with no ionising stars
and no nebular emission.
"""
import json
import os

import numpy as np
import pyneb as pn

import brainsp
from brainsp import mock
from brainsp.brain_settings import read_catalogue

H, C = 6.62607015e-27, 2.99792458e18
ALPHA_B = 2.59e-13                         # cm^3 s^-1 at 10^4 K


def _hbeta_per_flux(pop, av):
    """Case B H-beta of the populations' photons, per unit observed flux at 5500 A."""
    j_hb = pn.RecAtom("H", 1).getEmissivity(1e4, 1e2, lev_i=4, lev_j=2)
    folder = brainsp.libraries.path("BC03")
    ssp, _ = read_catalogue(folder)
    total = 0.0
    for age, z, frac in pop:
        e = min(ssp, key=lambda x: abs(np.log10(x["age_gyr"] * 1e9) - np.log10(age))
                + abs(x["metallicity"] - z))
        w, f = np.loadtxt(os.path.join(folder, e["filename"]), usecols=(0, 1), unpack=True)
        uv = w <= 911.76
        q = np.trapezoid(w[uv] * f[uv] / (H * C), w[uv]) / np.interp(5500.0, w, f)
        total += frac * q
    return total * 10 ** (0.4 * av) * j_hb / ALPHA_B


def starburst(path, young=0.12, av=0.3, sn=60.0, seed=7):
    old = 1.0 - young
    pop = [(5.0e6, 0.02, young), (3.0e8, 0.02, 0.43 * old), (1.0e10, 0.02, 0.57 * old)]
    pop = [p for p in pop if p[2] > 0]
    ratios = dict(mock.LINE_RATIOS["star forming"])
    ratios["[O I]_6364"] = 0.31938 * ratios["[O I]_6300"]
    mock.LINE_RATIOS["demo starburst"] = ratios
    hbeta = _hbeta_per_flux(pop, av)
    saved = mock.REST_RANGE
    mock.REST_RANGE = (3400.0, 7150.0)
    try:
        wave, flux, _, flag, truth = mock.make_spectrum(
            pop, av=av, v=20.0, sigma=70.0, sn=1e12,
            lines="demo starburst" if hbeta > 0 else None,
            halpha=hbeta / ratios["Hbeta_4861"] if hbeta > 0 else 0.0,
            v_gas=25.0, sigma_gas=110.0, library="BC03", seed=seed, flag_fraction=0.0)
    finally:
        mock.REST_RANGE = saved
    gamma = pn.Continuum().get_continuum(tem=1e4, den=1e2, He1_H=0.08, wl=wave,
                                         HI_label="4_2")
    neb = hbeta * gamma
    flux = flux + neb
    level = np.interp(mock.NORM_WAVELENGTH, wave, flux)
    error = (level / sn) * np.sqrt(np.clip(flux / level, 0.05, None))
    flux = flux + np.random.default_rng(seed).normal(0.0, 1.0, flux.size) * error
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    np.savetxt(path, np.column_stack([wave, flux, error, flag]), fmt="%10.3f %14.6e %14.6e %d")
    truth.update(sn=sn, young_light=young, hbeta=hbeta,
                 nebular_fraction_5500=float(np.interp(5500.0, wave, neb) / level))
    json.dump(truth, open(path.replace(".spec", ".truth.json"), "w"), indent=1, default=float)
    return path, truth
