"""Use case: measure absorption indices on the fitted spectra, and compare
two fits of the same data (two libraries here; two codes in the paper).

The best-fit model is noiseless, so an index measured on it is the index the
fitted populations predict. Comparing it between two fits, spaxel by spaxel,
shows whether they agree on the absorption lines and not only on the mean
age; comparing it with the data shows what the templates cannot reproduce.
The index is the equivalent width against a straight pseudo-continuum
through the mean fluxes of two side bands. Data: brainsp.mock (no real data).
"""
import numpy as np
import brainsp

# Lick bands (Trager et al. 1998), air wavelengths in A: feature, blue, red.
# The mock is in vacuum; the 1.4 A offset is small against these bands, and
# it is the same for both fits being compared.
INDICES = {"Hbeta":  ((4847.875, 4876.625), (4827.875, 4847.875), (4876.625, 4891.625)),
           "Mgb":    ((5160.125, 5192.625), (5142.625, 5161.375), (5191.375, 5206.375)),
           "Fe5270": ((5245.650, 5285.650), (5233.150, 5248.150), (5285.650, 5318.150))}


def index_ew(wave, flux, bands):
    """EW (A) against the straight line through the side bands' mean fluxes."""
    (f0, f1), blue, red = bands
    def mean(a, b):
        m = (wave >= a) & (wave <= b)
        return np.mean(flux[m]), 0.5 * (a + b)
    (cb, lb), (cr, lr) = mean(*blue), mean(*red)
    m = (wave >= f0) & (wave <= f1)
    cont = cb + (cr - cb) * (wave[m] - lb) / (lr - lb)
    return np.trapezoid(1.0 - flux[m] / cont, wave[m])


folder = brainsp.mock.write_examples(cube=False)
spec = f"{folder}/spectra/mock_old_population.spec"
fits = {lib: brainsp.fit_spectrum(spec, output_dir=f"fits/old_{lib}", quiet=True,
                                  nebular_mode="spop", base_folder=lib)
        for lib in ("BasesGM", "M13")}

print(f"{'index':8s} {'data':>7s} {'BasesGM':>8s} {'M13':>8s}   (M13 - BasesGM)/mean")
for name, bands in INDICES.items():
    r = fits["BasesGM"]
    data = index_ew(r.wavelength, r.observed, bands)
    a = index_ew(r.wavelength, r.model, bands)
    b = index_ew(fits["M13"].wavelength, fits["M13"].model, bands)
    print(f"{name:8s} {data:7.3f} {a:8.3f} {b:8.3f}   {100 * (b - a) / (0.5 * (a + b)):+6.1f}%")
for lib, r in fits.items():
    print(f"{lib:8s} <log t>_L = {r.mean_log_age_light:.2f}, A_V = {r.av:.3f}, chi2/N = {r.chi2:.3f}")
