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

## Web app

Open `docs/index.html` in a browser. To host it on GitHub Pages, push this folder
to a repository and set Pages to serve from `/docs`.

`docs/data.js` is generated from the module. After updating a colormap package or
`colormaps.py`, run `python build_app.py`.

The app's styling is adapted from [autils](https://github.com/tsipkens/autils) (GPL-3.0).
