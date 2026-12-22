# cmaphub

One place to get colormaps from matplotlib, seaborn, cmocean, cmasher, cmcrameri
and colorcet in Python, plus a web app to browse them.

```python
import cmaphub as ch

ch.get("cmo.thermal", lo=0.2)                # dark -> light, darkest 20 % dropped
ch.get("Blues_r")                            # "_r" = light -> dark
ch.set_color_order(8, "mako", hi=0.9, ax=ax) # 8 lines spanning the colormap
ch.available("sequential", "cmocean")
```

## Install

Only numpy and matplotlib are required. `[all]` adds seaborn, cmocean, cmasher,
cmcrameri, colorcet and rich, for their colormaps. Leave it off and list the
packages you want instead.

**From GitHub**

```
pip install "cmaphub[all] @ git+https://github.com/tsipkens/cmaphub"
```

Add `@v0.1.0` (or any tag or commit) to the end of the URL to pin a version.

**From a local copy**, e.g. while working on it alongside another project:

```
pip install -e "path/to/cmaphub[all]"
```

**Copy the file.** cmaphub is a single module, so you can also drop `cmaphub.py`
into a project and install the colormap packages yourself.

### As a dependency of another project

In that project's `pyproject.toml`:

```toml
[project]
dependencies = ["cmaphub[all] @ git+https://github.com/tsipkens/cmaphub@v0.1.0"]
```

or in `requirements.txt`, the same line without the quotes. To use a local copy
with uv instead:

```toml
[project]
dependencies = ["cmaphub[all]"]

[tool.uv.sources]
cmaphub = { path = "../cmaphub", editable = true }
```

PyPI doesn't accept packages whose dependencies are git URLs, so a project
published there needs cmaphub to be on PyPI too.

## Use

Every sequential colormap runs dark to light. Some therefore run opposite to
their own package: `"Blues"` here is matplotlib's `"Blues_r"`. Names can have
their package's prefix (`"cmo.thermal"`) or not (`"thermal"`).

Each colormap package is imported the first time one of its colormaps is asked
for, so `import cmaphub` is quick. Importing a package registers its colormaps with
matplotlib, as importing it yourself would.

In Jupyter, ending a cell with a colormap shows it. With
[rich](https://github.com/Textualize/rich) installed, terminals can draw it too:

```python
from rich import print, pretty

print(ch.get("cmo.thermal"), ch.get("mako", hi=0.9))  # print some
pretty.install()                                      # or show them at the >>> prompt
```

### Extra colormaps

A few colormaps aren't from any package. They are listed under the package
`"this-repo"`: a visible spectrum (`visible`, 400-780 nm), Spectral placed at roughly
the right wavelengths (`svisible`), and darker versions of Spectral (`spectral_d`,
`spectral_d2`, `spectral_d3`). Importing cmaphub registers them with matplotlib, so
`plt.imshow(z, cmap="visible")` works too.

```python
ch.spectrum(450, 650)              # visible spectrum, 450-650 nm
ch.spectrum(450, 650, "svisible")  # the same from Spectral
ch.get("spectral_d3_r")
```

## Develop

```
pip install -e ".[all,test]"
pytest
```

## Web app

Open `docs/index.html` in a browser. To host it on GitHub Pages, push this folder
to a repository and set Pages to serve from `/docs`.

`docs/data.js` is generated from the module. After updating a colormap package or
`cmaphub.py`, run `python build_app.py`.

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
