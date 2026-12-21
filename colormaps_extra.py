# Copyright (C) 2026 Timothy A. Sipkens
# SPDX-License-Identifier: GPL-3.0-only
"""Extra colormaps that aren't from any colormap package.

Kept apart from colormaps.py, which only gathers other packages' colormaps.
These are bundled here as colour lists instead.

    import colormaps_extra as cmx

    cmx.visible(450, 650)        # visible spectrum, cut to 450-650 nm
    cmx.get("spectral_d3_r")     # an extra colormap by name, reversed
    cmx.get("mako", hi=0.9)      # any other name goes to colormaps.get

Every colormap passes through colormaps.get, so lo, hi and "_r" work as usual.

    visible        the visible spectrum, 400-780 nm, from
                   https://lightsciencetech.com/visible-wavelength-range-plant-growth/
    svisible       an approximate spectrum built from matplotlib's Spectral
    spectral_d     darker versions of ColorBrewer's Spectral (Cynthia Brewer,
    spectral_d2    Mark Harrower and The Pennsylvania State University, Apache-2.0)
    spectral_d3
"""
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

import colormaps

__all__ = ["get", "visible", "svisible", "available", "LAM_MIN", "LAM_MAX"]

LAM_MIN, LAM_MAX = 400, 780  # wavelengths (nm) at the ends of visible and svisible

_HEX = {
    "visible": """
        #3e2d4f #562b87 #543590 #553e94 #55479c #544da1 #5453a4 #575aaa #5b69b2 #6176bb
        #6686c6 #6a93ce #71a0d7 #75aedf #7ab9e5 #7ec4ed #81cdf1 #85d5f8 #72cfe1 #5fc8cb
        #4ec2b5 #40ba9f #2fb68c #21b178 #15ad65 #13a756 #13a64f #15a94d #18ac49 #2ab143
        #3cb83a #52bf37 #68c52f #7ecc27 #96d321 #afda17 #c9e211 #e1eb0d #fef10e #ffeb09
        #ffe106 #fed609 #fbcb0f #fbc113 #fab517 #f9a819 #f99d19 #f89219 #f8851a #f6781a
        #f46c1a #f3601c #f2521d #f1431d #f03720 #ee2c21 #ee1d23 #ee1924 #ef1a24 #ef1a24
        #ef1a27 #ef1a27 #ef1a28 #ed1c29 #ef1a2a #ef1a2b #ef1a2d #ed192f #ed1930 #ee1b33
        #ed1934 #ed1937 #ee193a #ee193a #ee193a #ee193a #ec1a38 #ea193a #e71938 #e31937
        #d91a37 #cd1c33 #bd1d31 #a7202e #8b2429 #652724
    """,
    "spectral_d": """
        #4f0021 #520322 #580724 #5b0925 #610d26 #651027 #6a1529 #70192b #741c2c #7b212e
        #7f242f #84292f #892d2f #8c3030 #91342f #94372f #993c2f #9d3f2f #a2442f #a7492f
        #ab4c2f #ae5332 #b15834 #b55f38 #b8663b #bb6b3e #be7241 #c17744 #c57f48 #c7844a
        #cb8c4e #ce9354 #d09857 #d39f5c #d5a460 #d8ab66 #dbb26b #ddb76f #e0bf75 #e3c479
        #e6cc7f #e9d287 #ebd68c #eedc93 #f0e098 #f3e6a0 #f5eaa5 #f8f1ad #fbf7b5 #fdfcbb
        #fcfdbc #f8fab7 #f2f6b0 #edf2aa #e9efa6 #e3eb9f #dfe89b #dae495 #d6e291 #d1de8b
        #c9d988 #c3d588 #bbd088 #b5cd87 #acc786 #a4c286 #9fbf85 #97ba85 #92b784 #8ab283
        #82ad82 #7ca980 #74a47f #6fa17d #679c7c #62997a #5a9478 #538f77 #4e8c75 #478874
        #448374 #3e7c73 #397673 #367173 #316b73 #2e6773 #296073 #265c72 #225672 #1e5171
        #204d6e #22486a #244467 #263f63 #283a60 #29375d #2b3259 #2c2f57 #2e2a53 #2f2851
    """,
    "spectral_d2": """
        #4f0021 #520020 #58001f #5b001e #61001d #65001c #6a0019 #700017 #740015 #7b0012
        #7f000f #84000a #890004 #8c0000 #910700 #940b00 #991200 #9d1700 #a21d00 #a72400
        #ab2900 #ae2e00 #b13200 #b53800 #b83f00 #bb4300 #be4a00 #c14f00 #c55700 #c75d00
        #cb6500 #ce6b00 #d06f00 #d37600 #d57b00 #d88300 #db8b00 #dd9201 #e09e0a #e3a610
        #e6b219 #e9ba25 #ebc02d #eeca38 #f0d041 #f3d94d #f5e055 #f8e962 #fbf36f #fdfa78
        #fbfd7a #f6fa74 #eff66b #e7f262 #e2ef5c #dbeb53 #d6e84e #cfe445 #cbe240 #c4de38
        #b9d938 #b1d53b #a5d03f #9dcd42 #92c746 #86c249 #7fbf4c #74ba4f #6db752 #63b255
        #57ad57 #4fa958 #44a459 #3da15a #329c5b #2b995c #21945d #178f5e #108c5e #07885f
        #048364 #017c6b #007671 #006f73 #006573 #005e73 #005673 #005172 #004b72 #004571
        #003f6e #00376a #003167 #002863 #001f60 #00185d #000d59 #020757 #090153 #0f0051
    """,
    "spectral_d3": """
        #9e0041 #a2003f #a9003c #ad003a #b40036 #b80033 #be002e #c50028 #c90024 #d0001e
        #d40019 #d80010 #dc0006 #de0302 #e20b00 #e41200 #e81b00 #ea2200 #ee2b00 #f23400
        #f43a00 #f54100 #f64500 #f74d00 #f85400 #f95900 #fa6404 #fa6b07 #fb760c #fc7d0f
        #fd8814 #fd911c #fd9720 #fd9f28 #fda52d #feae34 #feb73b #febd40 #fec548 #fecb4d
        #fed355 #fed85e #fedc64 #fee16d #fee573 #ffea7c #ffee82 #fff38b #fff994 #fffc9a
        #fdfe9c #fbfe98 #f7fc91 #f3fb8b #f0fa87 #edf981 #eaf97c #e6f776 #e4f772 #e0f56c
        #d9f36c #d3f16e #caee72 #c4ed74 #bbea78 #b2e77b #ace57e #a2e281 #9de083 #94dd87
        #89da89 #82d88a #78d58c #70d38d #66d08f #5fce90 #54ca92 #4ac794 #43c595 #38c297
        #34bd9c #2eb7a3 #29b0ab #23aaae #199eb1 #1296b3 #078bb6 #0083b8 #007bbb #0073bc
        #006bba #005fb7 #0458b5 #0d50b2 #1747af #1d42ad #2639a9 #2c34a7 #362ba4 #3c26a2
    """,
}


def get(cmap, lo=0.0, hi=1.0):
    """Return an extra colormap by name, or any other through colormaps.get.

    Parameters
    ----------
    cmap : str or Colormap
        A name from available(), optionally with "_r", or anything colormaps.get takes.
    lo, hi : float
        Part of the colormap to keep, from 0 to 1.
    """
    if isinstance(cmap, str) and cmap.removesuffix("_r") in available():
        name = cmap.removesuffix("_r")
        base = _svisible() if name == "svisible" else _listed(name)
        cmap = base.reversed() if name != cmap else base
    return colormaps.get(cmap, lo=lo, hi=hi)


def visible(lam1=LAM_MIN, lam2=LAM_MAX):
    """Visible spectrum between two wavelengths, in nm."""
    return get("visible", *_wavelengths(lam1, lam2))


def svisible(lam1=LAM_MIN, lam2=LAM_MAX):
    """Spectral, stretched to roughly match the visible spectrum, between two
    wavelengths in nm."""
    return get("svisible", *_wavelengths(lam1, lam2))


def available():
    """Names of the extra colormaps."""
    return sorted([*_HEX, "svisible"])


def _listed(name):
    return LinearSegmentedColormap.from_list(name, _HEX[name].split(), N=256)


def _svisible():
    # Spectral's colours placed at the wavelengths where they appear.
    spectral = colormaps.get("Spectral_r")
    nm = np.array([400, 475, 510, 570, 590, 650, 780])
    stops = zip((nm - LAM_MIN) / (LAM_MAX - LAM_MIN), spectral(np.linspace(0, 1, len(nm))))
    return LinearSegmentedColormap.from_list("svisible", list(stops), N=256)


def _wavelengths(lam1, lam2):
    """Wavelengths in nm as lo, hi fractions of LAM_MIN to LAM_MAX."""
    if not LAM_MIN <= lam1 < lam2 <= LAM_MAX:
        raise ValueError(f"need {LAM_MIN} <= lam1 < lam2 <= {LAM_MAX} nm, got {lam1}, {lam2}")
    return (lam1 - LAM_MIN) / (LAM_MAX - LAM_MIN), (lam2 - LAM_MIN) / (LAM_MAX - LAM_MIN)
