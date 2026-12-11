"""Use case: BRAIN's pieces without a fit.

The extinction laws, the Galactic correction and the line diagnostics are
plain functions of arrays, so they can be used on spectra and line fluxes
from anywhere: another fitting code, a catalogue, a simulation.
"""
import numpy as np
from brainsp import corrections, reddening_laws
from brainsp.megacube import bpt_nii_class, bpt_sii_class, whan_class

# 1. Remove Milky Way dust from any spectrum: E(B-V) = 0.05 at z = 0.03.
wave_obs = np.linspace(3800.0, 9000.0, 6)
factor = corrections.galactic_factor(wave_obs, ebv=0.05, rv=3.1, law="CCM")
print("Galactic correction at", wave_obs.astype(int), "A:", np.round(factor, 4))

# 2. Compare extinction laws: A_lambda / A_V at a few wavelengths.
lam = np.array([1500.0, 2175.0, 3650.0, 4861.0, 6563.0, 22000.0])
for law in ("CCM", "CAL", "GD1", "GD24"):
    k = reddening_laws.get_k_lambda(lam, law)
    print(f"{law:5s} k(lambda) =", np.round(k, 3))

# 3. Classify line ratios measured by any code, e.g. a catalogue of nuclei.
n2ha = np.log10([0.30, 0.55, 1.20, 1.10])       # [N II] 6583 / H-alpha
o3hb = np.log10([0.50, 1.20, 1.00, 8.00])       # [O III] 5007 / H-beta
s2ha = np.log10([0.25, 0.40, 0.70, 0.60])       # [S II] 6716+6731 / H-alpha
ew_ha = np.array([25.0, 8.0, 1.5, 12.0])        # H-alpha EW, A, emission positive
names = {1: "SF", 2: "composite", 3: "LINER", 4: "Seyfert"}
print("[N II] BPT:", [names[int(c)] for c in bpt_nii_class(n2ha, o3hb)])
print("[S II] BPT:", [{1: "SF", 2: "LINER", 3: "Seyfert"}[int(c)] for c in bpt_sii_class(s2ha, o3hb)])
print("WHAN      :", [{1: "SF", 2: "retired", 3: "weak AGN", 4: "strong AGN"}[int(c)]
                      for c in whan_class(n2ha, ew_ha)])
