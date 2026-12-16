// Copyright (C) 2026 Timothy A. Sipkens. SPDX-License-Identifier: GPL-3.0-only
// The colour maths of colormaps.py, in JavaScript. Tables are Float arrays of r, g, b (0-255).
const decode = b64 => Float64Array.from(atob(b64), c => c.charCodeAt(0));

// Colours at positions xs (0-1). Like _sample(): short tables keep their steps.
function sample(t, xs) {
  const n = t.length / 3, out = new Float64Array(xs.length * 3);
  xs.forEach((x, i) => {
    if (n < 64) {
      const j = Math.min(Math.trunc(x * n), n - 1);
      for (let c = 0; c < 3; c++) out[3 * i + c] = t[3 * j + c];
    } else {
      const p = x * (n - 1), j = Math.min(Math.floor(p), n - 2), f = p - j;
      for (let c = 0; c < 3; c++) out[3 * i + c] = t[3 * j + c] * (1 - f) + t[3 * j + 3 + c] * f;
    }
  });
  return out;
}
const linspace = (a, b, n, end = true) => Array.from({ length: n }, (_, i) => a + (b - a) * i / (end ? n - 1 : n));

// Like get(): trimmed, then reversed.
function getMap(m, lo, hi, rev) {
  let t = m.table;
  if (m.kind !== 'qualitative' && (lo > 0 || hi < 1)) t = sample(t, linspace(lo, hi, Math.max(256, t.length / 3)));
  if (rev) {
    const r = new Float64Array(t.length), n = t.length / 3;
    for (let i = 0; i < n; i++) for (let c = 0; c < 3; c++) r[3 * i + c] = t[3 * (n - 1 - i) + c];
    t = r;
  }
  return t;
}

// Like colors(): n colours spanning the colormap.
function lineColors(m, n, lo, hi, rev) {
  const t = getMap(m, lo, hi, rev);
  if (m.kind === 'qualitative') {
    const k = t.length / 3;
    return Float64Array.from({ length: 3 * n }, (_, i) => t[3 * (Math.floor(i / 3) % k) + i % 3]);
  }
  return sample(t, linspace(0, 1, n, !(m.kind === 'cyclic' && lo === 0 && hi === 1)));
}

const toLinear = v => (v /= 255) <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
const toGamma = v => 255 * (v <= 0.0031308 ? 12.92 * Math.max(v, 0) : 1.055 * Math.min(v, 1) ** (1 / 2.4) - 0.055);
const lum = (t, i) => 0.2126 * toLinear(t[3 * i]) + 0.7152 * toLinear(t[3 * i + 1]) + 0.0722 * toLinear(t[3 * i + 2]);
const lstar = (t, i) => { const y = lum(t, i); return y > 0.008856 ? 116 * Math.cbrt(y) - 16 : 903.3 * y; };
const hex = (t, i) => '#' + [0, 1, 2].map(c => Math.round(t[3 * i + c]).toString(16).padStart(2, '0')).join('');

// OKLab a (green to red) and b (blue to yellow) of colour i, Ottosson (2020).
function oklab(t, i) {
  const r = toLinear(t[3 * i]), g = toLinear(t[3 * i + 1]), b = toLinear(t[3 * i + 2]);
  const l = Math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b);
  const m = Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b);
  const s = Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b);
  return [1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s, 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s];
}

// Hue for sorting, in degrees from HUE_START: the direction of the summed OKLab colours, so
// vivid ones count most. Diverging maps use their first half only, since opposite halves cancel.
// Grey maps go last.
const HUE_START = -25;  // between purple and pink, so pinks lead into reds
function sortHue(m) {
  const n = m.table.length / 3, k = m.kind === 'diverging' ? Math.ceil(n / 2) : n;
  let a = 0, b = 0, chroma = 0;
  for (let i = 0; i < k; i++) { const [x, y] = oklab(m.table, i); a += x; b += y; chroma += Math.hypot(x, y); }
  return chroma / k < 0.005 ? 999 : (Math.atan2(b, a) * 180 / Math.PI - HUE_START + 720) % 360;
}

// Colour vision deficiency at full severity, Machado et al. (2009), applied to linear RGB.
const VISION = {
  protan: [0.152286, 1.052583, -0.204868, 0.114503, 0.786281, 0.099216, -0.003882, -0.048116, 1.051998],
  deutan: [0.367322, 0.860646, -0.227968, 0.280085, 0.672501, 0.047413, -0.011820, 0.042940, 0.968881],
  tritan: [1.255528, -0.076749, -0.178779, -0.078411, 0.930809, 0.147602, 0.004733, 0.691367, 0.303900],
  grey: [0.2126, 0.7152, 0.0722, 0.2126, 0.7152, 0.0722, 0.2126, 0.7152, 0.0722],
};
function seenAs(t, vision) {
  const M = VISION[vision];
  if (!M) return t;
  const out = new Float64Array(t.length);
  for (let i = 0; i < t.length; i += 3) {
    const r = toLinear(t[i]), g = toLinear(t[i + 1]), b = toLinear(t[i + 2]);
    for (let c = 0; c < 3; c++) out[i + c] = toGamma(M[3 * c] * r + M[3 * c + 1] * g + M[3 * c + 2] * b);
  }
  return out;
}
if (typeof module !== 'undefined') module.exports = { decode, getMap, lineColors, oklab, sortHue };
