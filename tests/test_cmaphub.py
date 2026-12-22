import importlib.util

import numpy as np
import pytest

import cmaphub as ch


def has(package):
    return importlib.util.find_spec(package) is not None


def test_sequential_runs_dark_to_light():
    for name in ["Blues", "viridis", "Greys"]:
        light = ch._lightness(ch._table(ch.get(name)))
        assert light[0] < light[-1], name
    light = ch._lightness(ch._table(ch.get("Blues_r")))
    assert light[0] > light[-1]


def test_trim_and_reverse():
    full, part = ch.get("viridis"), ch.get("viridis", lo=0.2, hi=0.8)
    assert np.allclose(part(0.0), full(0.2), atol=0.01)
    assert np.allclose(ch.get("viridis_r", lo=0.2)(1.0), full(0.2), atol=0.01)
    with pytest.raises(ValueError):
        ch.get("viridis", lo=0.8, hi=0.2)


def test_colors_and_color_order():
    assert ch.colors(5, "viridis").shape == (5, 4)
    assert len(ch.colors(12, "tab10")) == 12  # qualitative maps repeat
    c = ch.colors(4, "twilight")  # cyclic: the ends aren't both used
    assert not np.allclose(c[0], c[-1])


def test_extra_colormaps():
    assert set(ch.available(package="this-repo")) == ch._EXTRA
    assert ch.kind("visible") == "other"
    assert ch.kind("spectral_d") == "diverging"
    assert np.allclose(ch.spectrum(450, 650)(0.0), ch.get("visible")((450 - 400) / 380), atol=0.01)
    assert ch.get("this-repo.visible").name == "visible"
    with pytest.raises(ValueError):
        ch.spectrum(300, 500)


def test_unknown_name_suggests():
    with pytest.raises(ValueError, match="Did you mean"):
        ch.get("virids")


@pytest.mark.skipif(not has("cmocean"), reason="needs cmocean")
def test_prefixes_and_aliases():
    base = ch._table(ch.get("cmo.thermal"))
    for name in ["thermal", "cmocean.thermal"]:
        assert np.allclose(ch._table(ch.get(name)), base), name
    assert "cmo.thermal" in ch.available("sequential", "cmocean")


@pytest.mark.skipif(not has("seaborn"), reason="needs seaborn")
def test_seaborn_by_bare_name():
    assert ch._package_of(ch.get("rocket").name) == "seaborn"
    assert ch.get("sns.mako").name == "mako"
