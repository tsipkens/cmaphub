# Copyright (C) 2026 Timothy A. Sipkens
# SPDX-License-Identifier: GPL-3.0-only
"""One place to get colormaps from matplotlib, seaborn, cmocean, cmasher,
cmcrameri and colorcet.

    import colormaps as cm

    cm.get("cmo.thermal")                  # a matplotlib Colormap, dark -> light
    cm.get("Blues", lo=0.2)                # drop the darkest 20 %
    cm.get("Blues_r", lo=0.2)              # same colours, light -> dark
    cm.set_color_order(8, "mako", hi=0.9)  # the next 8 lines span the colormap
    cm.available("sequential", "cmocean")  # list names
    cm.show(["viridis", "cmr.ember"])      # preview as a figure

In Jupyter, ending a cell with a colormap shows it. With the rich package,
terminals can too:

    from rich import print, pretty
    print(cm.get("cmo.thermal"))           # print one colormap
    pretty.install()                       # or show them at the >>> prompt

Direction: every sequential colormap runs dark -> light, whatever its package
does natively. Add "_r" for light -> dark. So "Blues" here is matplotlib's
"Blues_r". Diverging, cyclic and other colormaps keep their native direction.

Only matplotlib (>= 3.5) is required; other packages are used if installed:
    pip install cmocean cmasher seaborn cmcrameri colorcet rich

The colormaps are the work of those packages' authors, under their own licences.
Please cite the original when you publish with one.
"""
import difflib
import importlib

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import Colormap, ListedColormap

__all__ = ["get", "colors", "set_color_order", "kind", "available", "show"]

# Importing each package registers its colormaps with matplotlib under this
# prefix. Names without a prefix are looked up in this order.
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
            "cc": "colorcet", **{p: p for p in _PREFIXES}}
# Colormaps whose lightness alone would put them in the wrong group.
_KINDS = {
    "cool": "sequential", "cmo.oxy": "sequential",
    "tab20b": "qualitative", "tab20c": "qualitative",
    "jet": "other", "turbo": "other", "rainbow": "other",
    "cmr.fusion": "diverging", "cmr.holly": "diverging",
    "cmr.pride": "diverging", "cmr.viola": "diverging",
    "cmo.curl": "diverging",
}
_SEABORN = {"rocket", "mako", "icefire", "vlag", "flare", "crest"}

for _package in _PREFIXES:
    try:
        # cmcrameri registers its colormaps in its cm submodule
        importlib.import_module(
            "cmcrameri.cm" if _package == "cmcrameri" else _package)
    except ImportError:
        pass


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
    out.set_bad(base(np.ma.masked))
    return out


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
            raise ValueError(f"package must be one of {list(_PREFIXES)}")
        package = _ALIASES[package]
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
    candidates = [name] + [p + name for p in _PREFIXES.values()]
    head, dot, tail = name.partition(".")
    if dot and head in _ALIASES:
        candidates.append(_PREFIXES[_ALIASES[head]] + tail)
    for c in candidates:
        if c in mpl.colormaps:
            return mpl.colormaps[c], reverse

    for package, prefix in _PREFIXES.items():
        wanted = (prefix and name.startswith(prefix)) or _ALIASES.get(head) == package
        if wanted and not available(package=package):
            raise ValueError(f"{cmap!r} needs {package}: pip install {package}")
    close = difflib.get_close_matches(name, available(), n=3)
    hint = f" Did you mean {', '.join(close)}?" if close else ""
    raise ValueError(f"Unknown colormap {cmap!r}.{hint}")


def _package_of(name):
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
