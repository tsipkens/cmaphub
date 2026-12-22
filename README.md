# colormaps

One Python module for colormaps from matplotlib, seaborn, cmocean, cmasher,
cmcrameri and colorcet, plus a web app to browse them.

## Python

```
pip install ".[all]"
```

Run that in this folder, or copy `colormaps.py` next to your script.

```python
import colormaps as cm

cm.get("cmo.thermal", lo=0.2)                # dark -> light, darkest 20 % dropped
cm.get("Blues_r")                            # "_r" = light -> dark
cm.set_color_order(8, "mako", hi=0.9, ax=ax) # 8 lines spanning the colormap
cm.available("sequential", "cmocean")
```

In Jupyter, ending a cell with a colormap shows it. With
[rich](https://github.com/Textualize/rich) installed, terminals can draw it too:

```python
from rich import print, pretty

print(cm.get("cmo.thermal"), cm.get("mako", hi=0.9))  # print some
pretty.install()                                      # or show them at the >>> prompt
```

Every sequential colormap runs dark to light. Some therefore run opposite to
their own package: `"Blues"` here is matplotlib's `"Blues_r"`.

### Extra colormaps

A few colormaps aren't from any package. They are listed under the package
`"this-repo"`: a visible spectrum (`visible`, 400-780 nm), Spectral placed at roughly
the right wavelengths (`svisible`), and darker versions of Spectral (`spectral_d`,
`spectral_d2`, `spectral_d3`).

```python
cm.spectrum(450, 650)              # visible spectrum, 450-650 nm
cm.spectrum(450, 650, "svisible")  # the same from Spectral
cm.get("spectral_d3_r")
```

## Web app

Open `docs/index.html` in a browser. To host it on GitHub Pages, push this folder
to a repository and set Pages to serve from `/docs`.

`docs/data.js` is generated from the module. After updating a colormap package or
`colormaps.py`, run `python build_app.py`.

## Credits and licences

Apart from the extra colormaps above, this project only gathers colormaps. The
colormaps themselves are the work of:

| Package | Authors | Licence | Cite |
|---|---|---|---|
| [matplotlib](https://matplotlib.org) | The Matplotlib Development Team | Matplotlib licence (PSF-based) | [Hunter (2007), Computing in Science & Engineering](https://doi.org/10.1109/MCSE.2007.55) |
| [seaborn](https://seaborn.pydata.org) | Michael Waskom | BSD-3-Clause | [Waskom (2021), JOSS](https://doi.org/10.21105/joss.03021) |
| [cmocean](https://matplotlib.org/cmocean/) | Kristen Thyng and co-authors | MIT | [Thyng et al. (2016), Oceanography](https://doi.org/10.5670/oceanog.2016.66) |
| [CMasher](https://cmasher.readthedocs.io) | Ellert van der Velden | BSD-3-Clause | [van der Velden (2020), JOSS](https://doi.org/10.21105/joss.02004) |
| [Scientific colour maps](https://www.fabiocrameri.ch/colourmaps/) | Fabio Crameri; Python package cmcrameri by Callum Rollo | MIT | [Crameri, Zenodo](https://doi.org/10.5281/zenodo.1243862) |
| [colorcet](https://colorcet.holoviz.org) | Peter Kovesi (CET maps); the colorcet and HoloViz contributors | CC BY 4.0 | [Kovesi (2015), arXiv:1509.03700](https://arxiv.org/abs/1509.03700) |

matplotlib also includes colormaps from ColorBrewer, the viridis authors, cividis,
Turbo, Yorick and others, some under their own licences.
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) lists every source and what was
changed, and [`LICENSES/`](LICENSES) has the full texts. To add or correct a credit,
edit `credits.py` and run `python build_app.py`.
