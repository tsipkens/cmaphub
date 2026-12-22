# Copyright (C) 2026 Timothy A. Sipkens
# SPDX-License-Identifier: MIT
"""cmaphub: one place to get colormaps from matplotlib, seaborn, cmocean,
cmasher, cmcrameri and colorcet.

    import cmaphub as ch

    ch.get("cmo.thermal")                  # a matplotlib Colormap, dark -> light
    ch.get("Blues", lo=0.2)                # drop the darkest 20 %
    ch.get("Blues_r", lo=0.2)              # same colours, light -> dark
    ch.set_color_order(8, "mako", hi=0.9)  # the next 8 lines span the colormap
    ch.available("sequential", "cmocean")  # list names
    ch.show(["viridis", "cmr.ember"])      # preview as a figure
    ch.spectrum(450, 650)                  # visible spectrum, 450-650 nm

In Jupyter, ending a cell with a colormap shows it. With the rich package,
terminals can too:

    from rich import print, pretty
    print(ch.get("cmo.thermal"))           # print one colormap
    pretty.install()                       # or show them at the >>> prompt

Direction: every sequential colormap runs dark -> light, whatever its package
does natively. Add "_r" for light -> dark. So "Blues" here is matplotlib's
"Blues_r". Diverging, cyclic and other colormaps keep their native direction.

Only matplotlib (>= 3.5) is required; other packages are used if installed:
    pip install cmocean cmasher seaborn cmcrameri colorcet rich
Each is imported the first time one of its colormaps is asked for, which also
registers its colormaps with matplotlib. Importing cmaphub registers its own
extra colormaps (below) with matplotlib too, so cmap="visible" works anywhere.

This is a single file: install it with pip, or copy cmaphub.py into a project.
https://github.com/tsipkens/cmaphub

A few extra colormaps, package "this-repo", are defined at the end of this file:
    visible        the visible spectrum, 400-780 nm, from
                   https://lightsciencetech.com/visible-wavelength-range-plant-growth/
    svisible       matplotlib's Spectral, placed at roughly the right wavelengths
    spectral_d     darker versions of ColorBrewer's Spectral (Cynthia Brewer,
    spectral_d2    Mark Harrower and The Pennsylvania State University, Apache-2.0)
    spectral_d3

The other colormaps are the work of those packages' authors, under their own
licences. Please cite the original when you publish with one.
"""
import difflib
import importlib

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import Colormap, LinearSegmentedColormap, ListedColormap

__version__ = "0.1.0"
__all__ = ["get", "colors", "set_color_order", "kind", "available", "show", "spectrum"]

# Importing each package registers its colormaps with matplotlib under this
# prefix. Names without a prefix are looked up in matplotlib, then the prefixed
# packages in this order, then seaborn.
_PREFIXES = {
    "matplotlib": "",
    "seaborn": "",
    "cmocean": "cmo.",
    "cmasher": "cmr.",
    "cmcrameri": "cmc.",
    "colorcet": "cet_",
}
# Other prefixes accepted in names, e.g. "sns.rocket" or "cmocean.thermal".
_ALIASES = {"mpl": "matplotlib", "sns": "seaborn", "cet": "colorcet",
            "cc": "colorcet", "this-repo": "this-repo", **{p: p for p in _PREFIXES}}
# This project's own colormaps, defined at the end of this file.
_EXTRA = {"visible", "svisible", "spectral_d", "spectral_d2", "spectral_d3"}
_NM = (400, 780)  # wavelengths (nm) at the ends of visible and svisible
# Colormaps whose lightness alone would put them in the wrong group.
_KINDS = {
    "visible": "other", "svisible": "other",
    **dict.fromkeys(["spectral_d", "spectral_d2", "spectral_d3"], "diverging"),
    "cool": "sequential", "cmo.oxy": "sequential",
    "tab20b": "qualitative", "tab20c": "qualitative",
    "jet": "other", "turbo": "other", "rainbow": "other",
    "cmr.fusion": "diverging", "cmr.holly": "diverging",
    "cmr.pride": "diverging", "cmr.viola": "diverging",
    "cmo.curl": "diverging",
}
_SEABORN = {"rocket", "mako", "icefire", "vlag", "flare", "crest"}
# Whether each package is installed, filled in by _load().
_LOADED = {"matplotlib": True, "this-repo": True}


class _RichColormap(ListedColormap):
    """A ListedColormap that the rich package can draw, in a terminal or Jupyter.

    Only rich calls __rich_console__, so rich doesn't have to be installed.
    """

    def __rich_console__(self, console, options):
        from rich.color import Color
        from rich.style import Style
        from rich.text import Text

        label = f"{self.name:<16} "
        width = max(8, min(64, options.max_width - len(label)))
        # Each character is a left half block: two colours, side by side.
        x = np.linspace(0, 1, 2 * width)
        rgb = np.round(_sample(_table(self), x)[:, :3] * 255).astype(int).tolist()
        line = Text(label, no_wrap=True)
        for left, right in zip(rgb[::2], rgb[1::2]):
            line.append("\u258c", Style(color=Color.from_rgb(*left),
                                        bgcolor=Color.from_rgb(*right)))
        yield line


# ---------------------------------------------------------------- main functions

def get(cmap, lo=0.0, hi=1.0):
    """Return a colormap, optionally truncated.

    Parameters
    ----------
    cmap : str or Colormap
        E.g. "viridis", "cmo.thermal", "cmr.ember", "cmc.batlow", "cet_fire".
        The prefix is optional; matplotlib wins if a name is in several packages.
    lo, hi : float
        Part of the colormap to keep, from 0 to 1. For sequential colormaps 0 is
        always the dark end and 1 the light end, even with "_r".
    """
    if not 0 <= lo < hi <= 1:
        raise ValueError(f"need 0 <= lo < hi <= 1, got lo={lo}, hi={hi}")

    base, reverse = _lookup(cmap)
    rgba = _table(base)
    k = kind(base)

    if k == "qualitative":
        if (lo, hi) != (0, 1):
            raise ValueError(f"{base.name!r} is qualitative; can't truncate it")
    else:
        if k == "sequential" and _lightness(rgba[0]) > _lightness(rgba[-1]):
            rgba = rgba[::-1]
        if (lo, hi) != (0, 1):
            rgba = _sample(rgba, np.linspace(lo, hi, max(256, len(rgba))))

    name = base.name + ("_r" if reverse else "")
    out = _RichColormap(rgba[::-1] if reverse else rgba, name=name)
    return out.with_extremes(bad=base(np.ma.masked))


def colors(n, cmap="viridis", lo=0.0, hi=1.0):
    """Return n RGBA colours evenly spaced along a colormap, as an (n, 4) array.

    Qualitative colormaps give their first n colours, repeating if necessary.
    """
    if n < 1:
        raise ValueError("n must be at least 1")
    rgba = _table(get(cmap, lo, hi))
    k = kind(cmap)
    if k == "qualitative":
        return rgba[np.arange(n) % len(rgba)]
    if n == 1:
        return _sample(rgba, np.array([0.5]))
    # The two ends of a full cyclic colormap match, so don't use both.
    wraps = k == "cyclic" and (lo, hi) == (0, 1)
    return _sample(rgba, np.linspace(0, 1, n, endpoint=not wraps))


def set_color_order(n, cmap="viridis", lo=0.0, hi=1.0, ax=None):
    """Make the next n lines span a colormap. Returns the colours.

    ax : Axes or array of Axes, optional
        Axes to change. If omitted, changes the default for axes created
        afterwards; undo that with ``plt.rcdefaults()``.
    """
    c = colors(n, cmap, lo, hi)
    cycle = mpl.cycler(color=[tuple(map(float, row)) for row in c])
    if ax is None:
        mpl.rcParams["axes.prop_cycle"] = cycle
    else:
        for a in np.ravel(ax):
            a.set_prop_cycle(cycle)
    return c


def kind(cmap):
    """"sequential", "diverging", "cyclic", "qualitative" or "other".

    Worked out from the colours themselves, apart from the exceptions in _KINDS.
    """
    base = _lookup(cmap)[0]
    return _KINDS.get(base.name) or _classify(_table(base))


def available(which=None, package=None):
    """List colormap names, optionally of one kind and/or from one package.

    which is one of the groups returned by kind().
    """
    if package is not None:
        if package not in _ALIASES:
            raise ValueError(f"package must be one of {[*_PREFIXES, 'this-repo']}")
        package = _ALIASES[package]
    for p in [package] if package else _PREFIXES:
        _load(p)
    names = [n for n in mpl.colormaps
             if not n.endswith(("_r", "_i"))
             and (package is None or _package_of(n) == package)]
    if which is not None:
        names = [n for n in names if kind(n) == which]
    return sorted(names, key=str.lower)


def show(names, lo=0.0, hi=1.0):
    """Draw a strip for each colormap. Returns the figure."""
    names = [names] if isinstance(names, (str, Colormap)) else list(names)
    fig, axes = plt.subplots(len(names), 1, squeeze=False, layout="constrained",
                             figsize=(7, 0.35 * len(names) + 0.2))
    for ax, name in zip(axes[:, 0], names):
        cmap = get(name, lo, hi)
        ax.imshow(np.arange(cmap.N)[None], cmap=cmap, aspect="auto",
                  interpolation="nearest")
        ax.set_xticks([])
        ax.set_yticks([0], [cmap.name])
        ax.tick_params(length=0)
        ax.spines[:].set_visible(False)
    return fig


def spectrum(lam1=_NM[0], lam2=_NM[1], cmap="visible"):
    """The visible spectrum from lam1 to lam2, in nm (400 to 780).

    cmap is "visible" or "svisible", optionally with "_r" for long to short.
    """
    if cmap.removesuffix("_r") not in ("visible", "svisible"):
        raise ValueError(f'cmap must be "visible" or "svisible", got {cmap!r}')
    a, b = _NM
    if not a <= lam1 < lam2 <= b:
        raise ValueError(f"need {a} <= lam1 < lam2 <= {b} nm, got {lam1}, {lam2}")
    return get(cmap, (lam1 - a) / (b - a), (lam2 - a) / (b - a))


# ----------------------------------------------------------------------- helpers

def _lookup(cmap):
    """Return (colormap without "_r", whether "_r" was asked for)."""
    if isinstance(cmap, Colormap):
        if not cmap.name.endswith("_r"):
            return cmap, False
        base = cmap.reversed()
        base.name = cmap.name.removesuffix("_r")
        return base, True

    name = cmap.removesuffix("_r")
    reverse = name != cmap
    # (package, registered name) pairs to try, loading each package only if needed.
    head, dot, tail = name.partition(".")
    if dot and head in _ALIASES:                   # "sns.rocket", "cmocean.thermal"
        package = _ALIASES[head]
        candidates = [(package, _PREFIXES.get(package, "") + tail)]
    elif _package_of(name) != "matplotlib":        # "cmo.thermal", "rocket", "visible"
        candidates = [(_package_of(name), name)]
    else:                                          # "viridis", or "thermal" for cmo.thermal
        candidates = [("matplotlib", name)]
        candidates += [(p, prefix + name) for p, prefix in _PREFIXES.items() if prefix]
        candidates += [("seaborn", name)]
    for package, c in candidates:
        if c in mpl.colormaps or (_load(package) and c in mpl.colormaps):
            return mpl.colormaps[c], reverse

    package = candidates[0][0]
    if len(candidates) == 1 and not _load(package):
        raise ValueError(f"{cmap!r} needs {package}: pip install {package}")
    close = difflib.get_close_matches(name, available(), n=3)
    hint = f" Did you mean {', '.join(close)}?" if close else ""
    raise ValueError(f"Unknown colormap {cmap!r}.{hint}")


def _load(package):
    """Import a package, which registers its colormaps. Returns whether it's installed."""
    if package not in _LOADED:
        try:
            # cmcrameri registers its colormaps in its cm submodule
            importlib.import_module("cmcrameri.cm" if package == "cmcrameri" else package)
            _LOADED[package] = True
        except ImportError:
            _LOADED[package] = False
    return _LOADED[package]


def _package_of(name):
    if name in _EXTRA:
        return "this-repo"
    for package, prefix in _PREFIXES.items():
        if prefix and name.startswith(prefix):
            return package
    return "seaborn" if name in _SEABORN else "matplotlib"


def _table(cmap):
    """All of a colormap's colours, as an (N, 4) array."""
    return cmap(np.arange(cmap.N))


def _sample(rgba, x):
    """Colours at positions x (0 to 1), keeping the steps of stepped colormaps."""
    n = len(rgba)
    if n < 64:
        return rgba[np.minimum((x * n).astype(int), n - 1)]
    pos = np.linspace(0, 1, n)
    return np.column_stack([np.interp(x, pos, channel) for channel in rgba.T])


def _lightness(rgba):
    """CIE L*: perceived lightness, 0 (black) to 100 (white)."""
    rgb = np.asarray(rgba)[..., :3]
    linear = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    y = linear @ [0.2126, 0.7152, 0.0722]
    return np.where(y > 0.008856, 116 * np.cbrt(y) - 16, 903.3 * y)


def _classify(rgba):
    rgb = rgba[:, :3]
    step = np.linalg.norm(np.diff(rgb, axis=0), axis=1)
    size = np.linalg.norm(np.ptp(rgb, axis=0))
    light = _lightness(rgba)
    change = np.diff(light)
    span = np.ptp(light)

    # Sequential: lightness goes (almost) only one way.
    wrong_way = min(change[change > 0].sum(), -change[change < 0].sum())
    if span > 10 and wrong_way < 0.05 * span:
        return "sequential"
    # Qualitative: neighbouring colours are unrelated.
    if size > 0 and np.median(step) > 0.25 * size:
        return "qualitative"
    # Cyclic: the ends meet.
    if np.linalg.norm(rgb[0] - rgb[-1]) < 0.1 * size:
        return "cyclic"
    # Diverging: lightness peaks (or dips) once, near the middle.
    for l in (light, -light):
        peak = np.argmax(l)
        d = np.diff(l)
        wrong_way = -d[:peak][d[:peak] < 0].sum() + d[peak:][d[peak:] > 0].sum()
        if 0.35 < peak / (len(l) - 1) < 0.65 and wrong_way < 0.1 * span:
            return "diverging"
    return "other"


# ------------------------------------------------- this project's own colormaps

_EXTRA_HEX = {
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
        #2f2851 #2e2a53 #2c2f57 #2b3259 #29375d #283a60 #263f63 #244467 #22486a #204d6e
        #1e5171 #225672 #265c72 #296073 #2e6773 #316b73 #367173 #397673 #3e7c73 #448374
        #478874 #4e8c75 #538f77 #5a9478 #62997a #679c7c #6fa17d #74a47f #7ca980 #82ad82
        #8ab283 #92b784 #97ba85 #9fbf85 #a4c286 #acc786 #b5cd87 #bbd088 #c3d588 #c9d988
        #d1de8b #d6e291 #dae495 #dfe89b #e3eb9f #e9efa6 #edf2aa #f2f6b0 #f8fab7 #fcfdbc
        #fdfcbb #fbf7b5 #f8f1ad #f5eaa5 #f3e6a0 #f0e098 #eedc93 #ebd68c #e9d287 #e6cc7f
        #e3c479 #e0bf75 #ddb76f #dbb26b #d8ab66 #d5a460 #d39f5c #d09857 #ce9354 #cb8c4e
        #c7844a #c57f48 #c17744 #be7241 #bb6b3e #b8663b #b55f38 #b15834 #ae5332 #ab4c2f
        #a7492f #a2442f #9d3f2f #993c2f #94372f #91342f #8c3030 #892d2f #84292f #7f242f
        #7b212e #741c2c #70192b #6a1529 #651027 #610d26 #5b0925 #580724 #520322 #4f0021
    """,
    "spectral_d2": """
        #0f0051 #090153 #020757 #000d59 #00185d #001f60 #002863 #003167 #00376a #003f6e
        #004571 #004b72 #005172 #005673 #005e73 #006573 #006f73 #007671 #017c6b #048364
        #07885f #108c5e #178f5e #21945d #2b995c #329c5b #3da15a #44a459 #4fa958 #57ad57
        #63b255 #6db752 #74ba4f #7fbf4c #86c249 #92c746 #9dcd42 #a5d03f #b1d53b #b9d938
        #c4de38 #cbe240 #cfe445 #d6e84e #dbeb53 #e2ef5c #e7f262 #eff66b #f6fa74 #fbfd7a
        #fdfa78 #fbf36f #f8e962 #f5e055 #f3d94d #f0d041 #eeca38 #ebc02d #e9ba25 #e6b219
        #e3a610 #e09e0a #dd9201 #db8b00 #d88300 #d57b00 #d37600 #d06f00 #ce6b00 #cb6500
        #c75d00 #c55700 #c14f00 #be4a00 #bb4300 #b83f00 #b53800 #b13200 #ae2e00 #ab2900
        #a72400 #a21d00 #9d1700 #991200 #940b00 #910700 #8c0000 #890004 #84000a #7f000f
        #7b0012 #740015 #700017 #6a0019 #65001c #61001d #5b001e #58001f #520020 #4f0021
    """,
    "spectral_d3": """
        #3c26a2 #362ba4 #2c34a7 #2639a9 #1d42ad #1747af #0d50b2 #0458b5 #005fb7 #006bba
        #0073bc #007bbb #0083b8 #078bb6 #1296b3 #199eb1 #23aaae #29b0ab #2eb7a3 #34bd9c
        #38c297 #43c595 #4ac794 #54ca92 #5fce90 #66d08f #70d38d #78d58c #82d88a #89da89
        #94dd87 #9de083 #a2e281 #ace57e #b2e77b #bbea78 #c4ed74 #caee72 #d3f16e #d9f36c
        #e0f56c #e4f772 #e6f776 #eaf97c #edf981 #f0fa87 #f3fb8b #f7fc91 #fbfe98 #fdfe9c
        #fffc9a #fff994 #fff38b #ffee82 #ffea7c #fee573 #fee16d #fedc64 #fed85e #fed355
        #fecb4d #fec548 #febd40 #feb73b #feae34 #fda52d #fd9f28 #fd9720 #fd911c #fd8814
        #fc7d0f #fb760c #fa6b07 #fa6404 #f95900 #f85400 #f74d00 #f64500 #f54100 #f43a00
        #f23400 #ee2b00 #ea2200 #e81b00 #e41200 #e20b00 #de0302 #dc0006 #d80010 #d40019
        #d0001e #c90024 #c50028 #be002e #b80033 #b40036 #ad003a #a9003c #a2003f #9e0041
    """,
}


def _register_extra():
    cmaps = [LinearSegmentedColormap.from_list(name, hexes.split(), N=256)
             for name, hexes in _EXTRA_HEX.items()]
    # svisible: Spectral's colours placed at the wavelengths where they appear.
    nm = np.array([400, 475, 510, 570, 590, 650, 780])
    colours = mpl.colormaps["Spectral_r"](np.linspace(0, 1, len(nm)))
    stops = list(zip((nm - _NM[0]) / (_NM[1] - _NM[0]), colours))
    cmaps.append(LinearSegmentedColormap.from_list("svisible", stops, N=256))
    for cmap in cmaps:
        if cmap.name not in mpl.colormaps:
            try:
                mpl.colormaps.register(cmap)
            except AttributeError:  # matplotlib 3.5
                mpl.cm.register_cmap(cmap=cmap)


_register_extra()


if __name__ == "__main__":
    x = np.linspace(0, 2 * np.pi, 200)
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.5), layout="constrained")
    for ax, (name, lo, hi) in zip(axes, [("cmo.thermal", 0, 1),
                                         ("cmo.thermal", 0.2, 0.9)]):
        set_color_order(10, name, lo, hi, ax=ax)
        for i in range(10):
            ax.plot(x, np.sin(x - i / 5) + i / 3)
        ax.set_title(f"{name}, lo={lo}, hi={hi}")
    show(["viridis", "Blues", "rocket", "cmo.deep", "cmr.ember", "cmc.batlow",
          "cet_fire"])
    plt.show()
