# Copyright (C) 2026 Timothy A. Sipkens
# SPDX-License-Identifier: MIT
"""Who made each colormap, and under what licence. Used by build_app.py.

Each source: title, people, licence, files in LICENSES/, link, and the paper or
record to cite (label, link), if its authors have one.
"""

SOURCES = {
    "matplotlib": ("matplotlib", "The Matplotlib Development Team", "Matplotlib (PSF-based)",
                   ["matplotlib.txt"], "https://matplotlib.org",
                   ("Hunter (2007), Computing in Science & Engineering", "https://doi.org/10.1109/MCSE.2007.55")),
    "seaborn": ("seaborn", "Michael Waskom", "BSD-3-Clause",
                ["seaborn.txt"], "https://seaborn.pydata.org",
                ("Waskom (2021), JOSS", "https://doi.org/10.21105/joss.03021")),
    "cmocean": ("cmocean", "Kristen Thyng and co-authors", "MIT",
                ["cmocean.txt"], "https://matplotlib.org/cmocean/",
                ("Thyng et al. (2016), Oceanography", "https://doi.org/10.5670/oceanog.2016.66")),
    "cmasher": ("CMasher", "Ellert van der Velden", "BSD-3-Clause",
                ["cmasher.txt"], "https://cmasher.readthedocs.io",
                ("van der Velden (2020), JOSS", "https://doi.org/10.21105/joss.02004")),
    "cmcrameri": ("Scientific colour maps", "Fabio Crameri; Python package cmcrameri by Callum Rollo", "MIT",
                  ["cmcrameri.txt"], "https://www.fabiocrameri.ch/colourmaps/",
                  ("Crameri, Zenodo", "https://doi.org/10.5281/zenodo.1243862")),
    "colorcet": ("colorcet", "Peter Kovesi (CET maps); the colorcet and HoloViz contributors", "CC BY 4.0",
                 ["colorcet-CC-BY-4.0.txt"], "https://colorcet.holoviz.org",
                 ("Kovesi (2015), arXiv:1509.03700", "https://arxiv.org/abs/1509.03700")),
    # Colormaps that matplotlib includes from elsewhere
    "colorbrewer": ("ColorBrewer", "Cynthia Brewer, Mark Harrower and The Pennsylvania State University", "Apache-2.0",
                    ["colorbrewer.txt", "Apache-2.0.txt"], "https://colorbrewer2.org", None),
    "viridis": ("viridis family", "Nathaniel Smith, Stéfan van der Walt and, for viridis, Eric Firing", "CC0 (public domain)",
                ["mpl-colormaps.txt"], "https://bids.github.io/colormap/", None),
    "cividis": ("cividis", "Jamie Nuñez, Christopher Anderton and Ryan Renslow", "Battelle (BSD-style)",
                ["cividis.txt"], "https://github.com/pnnl/cmaputil",
                ("Nuñez et al. (2018), PLOS ONE", "https://doi.org/10.1371/journal.pone.0199239")),
    "turbo": ("turbo", "Anton Mikhailov, Google", "Apache-2.0",
              ["turbo.txt", "Apache-2.0.txt"],
              "https://research.google/blog/turbo-an-improved-rainbow-colormap-for-visualization/", None),
    "yorick": ("Gist and Yorick palettes", "David H. Munro; The Regents of the University of California", "BSD-style",
               ["yorick.txt"], "https://github.com/LLNL/yorick", None),
    "wistia": ("Wistia", "Wistia (jringenberg)", "MIT",
               ["wistia.txt"], "https://github.com/wistia/heatmap-palette", None),
    "twilight": ("twilight", "Bastian Bechtold", "Matplotlib (PSF-based)",
                 ["matplotlib.txt"], "https://github.com/bastibe/twilight", None),
    "cubehelix": ("cubehelix", "Dave Green", "Matplotlib (PSF-based)",
                  ["matplotlib.txt"], "https://people.phy.cam.ac.uk/dag9/CUBEHELIX/",
                  ("Green (2011), Bull. Astr. Soc. India", "https://arxiv.org/abs/1108.5083")),
    "coolwarm": ("coolwarm", "Kenneth Moreland", "Matplotlib (PSF-based)",
                 ["matplotlib.txt"], "https://www.kennethmoreland.com/color-maps/", None),
    "cmrmap": ("CMRmap", "Carey Rappaport", "Matplotlib (PSF-based)",
               ["matplotlib.txt"], "https://www.mathworks.com/matlabcentral/fileexchange/2662-cmrmap-m", None),
    "okabe_ito": ("Okabe-Ito palette", "Masataka Okabe and Kei Ito", "Matplotlib (PSF-based)",
                  ["matplotlib.txt"], "https://jfly.uni-koeln.de/color/", None),
    "vega": ("Category palettes", "The Vega project", "Matplotlib (PSF-based)",
             ["matplotlib.txt"], "https://github.com/vega/vega/wiki/Scales", None),
    # This project's own colormaps, the "this-repo" package
    "visible": ("Visible spectrum", "Light Science Technologies; sampled from their chart", "Not stated",
                [], "https://lightsciencetech.com/visible-wavelength-range-plant-growth/", None),
    "spectral_x": ("Spectral variants", "Timothy A. Sipkens, from ColorBrewer's Spectral by Cynthia Brewer, "
                   "Mark Harrower and The Pennsylvania State University", "Apache-2.0",
                   ["colorbrewer.txt", "Apache-2.0.txt"], "https://colorbrewer2.org", None),
}

# matplotlib colormaps that came from somewhere else
_MATPLOTLIB = {
    "colorbrewer": "Blues BrBG BuGn BuPu GnBu Grays Greens Greys Oranges OrRd PiYG PRGn PuBu PuBuGn PuOr PuRd "
                   "Purples RdBu RdGy RdPu RdYlBu RdYlGn Reds Spectral YlGn YlGnBu YlOrBr YlOrRd "
                   "Accent Dark2 Paired Pastel1 Pastel2 Set1 Set2 Set3",
    "viridis": "viridis magma inferno plasma",
    "cividis": "cividis",
    "turbo": "turbo",
    "yorick": "gist_earth gist_gray gist_grey gist_heat gist_ncar gist_rainbow gist_stern gist_yarg gist_yerg",
    "wistia": "Wistia",
    "twilight": "twilight twilight_shifted",
    "cubehelix": "cubehelix",
    "coolwarm": "coolwarm",
    "cmrmap": "CMRmap",
    "okabe_ito": "okabe_ito",
    "vega": "tab10 tab20 tab20b tab20c",
    "cmcrameri": "berlin managua vanimo",
}
_BY_NAME = {name: key for key, names in _MATPLOTLIB.items() for name in names.split()}
# The extra colormaps defined in colormaps.py
_EXTRA = {"visible": "visible", "spectral_x": "svisible spectral_d spectral_d2 spectral_d3"}
_BY_EXTRA = {name: key for key, names in _EXTRA.items() for name in names.split()}


def source_of(name, package):
    """Key in SOURCES for a colormap."""
    if package == "this-repo":
        return _BY_EXTRA[name]
    return _BY_NAME.get(name, package) if package == "matplotlib" else package


def notices():
    """The text of THIRD_PARTY_NOTICES.md."""
    rows = []
    for key, (title, people, licence, files, link, cite) in SOURCES.items():
        texts = ", ".join(f"[{f}](LICENSES/{f})" for f in files)
        pkg, names = ("matplotlib", _MATPLOTLIB.get(key)) if key in _MATPLOTLIB else ("this-repo", _EXTRA.get(key))
        maps = f" ({pkg}: " + ", ".join(f"`{n}`" for n in names.split()) + ")" if names else ""
        rows.append(f"| [{title}]({link}){maps} | {people} | {licence}{': ' + texts if texts else ''} | "
                    + (f"[{cite[0]}]({cite[1]})" if cite else "") + " |")
    return f"""# Third-party notices

Generated by `build_app.py` from `credits.py`.

This project's own code is Copyright (C) 2026 Timothy A. Sipkens, under
the [MIT licence](LICENSE). The work listed below belongs
to others and keeps its own licence.

The colormaps belong to their authors. Apart from the few "this-repo" ones below, none
of them were made for this project. Please cite the original work, not this
repository, when you use a colormap.

## Colormaps

`colormaps.py` loads colormaps from the packages you install. The only colour data
it contains is for the extra colormaps: a visible spectrum sampled from a chart by
Light Science Technologies, and variants of ColorBrewer's Spectral.
`docs/data.js`, behind the web app, contains copies of all the colours.

**Changes made to them:** colours are rounded to 8 bits, sequential colormaps that
run light to dark are reversed, and identical colormaps in one package share an
entry. The module and the web app can also trim, reverse and resample them.

| Source | Authors | Licence | Cite |
|---|---|---|---|
{chr(10).join(rows)}

Where matplotlib lists no separate licence for a colormap it includes, the table
gives matplotlib's own.

## Web app

- **Styling:** adapted from [autils](https://github.com/tsipkens/autils), by the same
  author, who licenses it here under MIT.
- **Colour vision simulation:** uses the matrices published by
  [Machado, Oliveira and Fernandes (2009)](https://doi.org/10.1109/TVCG.2009.113).
- **Hue sorting:** uses [OKLab](https://bottosson.github.io/posts/oklab/) by Björn Ottosson.
- **Font:** [Outfit](https://fonts.google.com/specimen/Outfit), under the SIL Open
  Font License 1.1. It loads from Google Fonts and is not included here.
"""
