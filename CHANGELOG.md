# Changelog

## 0.2

- Import named top-level Inkscape layers directly from a master SVG.
- Retain individual SVG imports and allow per-layer overrides.
- Preserve shared SVG definitions and ignore editor-only visibility on selected layers.
- Include the fix for stale Krita Window wrappers: resolve the active window when the action is triggered.
- Include a master SVG and matching Testing Gravity project.
- Add repository documentation, GPL-3.0-or-later license, regression tests, and a release ZIP builder.
- Retain the original 0.2 engine and menu integration for this repository packaging.

## 0.1

- Import JSON projects as separately editable animated paint layers.
- Render SVG artwork via Inkscape.
- Interpolate translation, rotation, scaling, opacity and camera motion.
- Introduce linear, quadratic, smoothstep and hold interpolation.
- Include a smoke test and the original multi-SVG Testing Gravity example.
