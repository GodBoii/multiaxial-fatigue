# ruff: noqa: F821  (names come from exec of anes2014.py)
import numpy as np
import contextlib, io

with contextlib.redirect_stdout(io.StringIO()):
    exec(open("anes2014.py").read())
mask = T9[:, 1] < 1.5
r = T9[mask, 2] - pred[mask]
print(
    "printed coefs, R^2 without the 5 pure-torsion rows: %.3f"
    % (1 - (r**2).sum() / ((T9[mask, 2] - T9[mask, 2].mean()) ** 2).sum())
)


def ssf_fit(sa, l):
    return Xfun(sa, l) @ coef


def Xfun(sa, l):
    sa = np.atleast_1d(sa)
    l = np.atleast_1d(l)
    return np.c_[np.ones(len(sa)), sa, sa**2, sa**3, l**2, l**3, l**4, l**5]


th = np.linspace(0, 2 * np.pi, 6401)
for nm, fn in [("printed", ssf), ("refit", ssf_fit)]:
    sig = 510 * np.sin(th)
    tau = 294 * np.cos(th)
    l_ = np.arctan(np.abs(tau) / np.maximum(np.abs(sig), 1e-12))
    s_ = fn(np.abs(sig), l_)
    k = np.argmax(tau + s_ * sig)
    print(
        f"{nm}: case6 tau_eqv = {np.max(tau+s_*sig):.1f} at theta={np.degrees(th[k]):.1f} deg; ssf range on path [{s_.min():.2f},{s_.max():.2f}]"
    )
    out = []
    for sa, ta, Nf in T10:
        sig = sa * np.sin(th)
        tau = ta * np.cos(th)
        l_ = np.arctan(np.abs(tau) / np.maximum(np.abs(sig), 1e-12))
        te = np.max(tau + fn(np.abs(sig), l_) * sig)
        out.append(((te / 864.78) ** (-1 / 0.061)) / Nf)
    print("   N_pred/N_exp Table 10:", np.round(out, 2))
