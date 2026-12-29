# jupyterlab-shadcn-theme

[![Build](https://github.com/erkin98/jupyterlab-shadcn-theme/actions/workflows/build.yml/badge.svg)](https://github.com/erkin98/jupyterlab-shadcn-theme/actions/workflows/build.yml)

Two themes for JupyterLab in the neutral style of [shadcn/ui](https://ui.shadcn.com): **shadcn Light** and **shadcn Dark**. Text keeps a contrast of at least 4.5 to 1, with the exceptions listed below.

![shadcn Light: a notebook and the file browser](https://raw.githubusercontent.com/erkin98/jupyterlab-shadcn-theme/main/docs/light.png)

![shadcn Dark: a notebook and the file browser](https://raw.githubusercontent.com/erkin98/jupyterlab-shadcn-theme/main/docs/dark.png)

## Requirements

- JupyterLab >= 4.0.0

Tried on the newest release of every version from JupyterLab 4.0 to 4.7.

## Install

```bash
pip install jupyterlab-shadcn-theme
```

Then pick a theme under **Settings > Theme**. In the extension manager of JupyterLab 4.7, type the full name: `jupyterlab-shadcn-theme`.

## Good to know

- **Following your system's light and dark mode:** choose shadcn Light and shadcn Dark as preferred themes in the theme settings, then turn on Adaptive Theme (JupyterLab 4.1 and newer; before 4.5 JupyterLab changes the theme only when you reload the page). While it is on, picking a theme by hand takes two tries: the first one only turns it off.
- **Scrollbars** follow the theme after you turn on **Settings > Theme > Theme Scrollbars**.
- **Fonts:** the themes use your system's fonts. Your own font settings in JupyterLab keep working.

## Change a colour

Put this into your [custom CSS](https://jupyterlab.readthedocs.io/en/stable/user/custom_css.html). A plain `:root` has no effect, because JupyterLab loads a theme last.

```css
html:root[data-shadcn-theme='dark'] {
  --shadcn-ansi-red: #ff9b93;
}
```

Use `light` for the light theme. The names of all colours are in [`style/variables.css`](https://github.com/erkin98/jupyterlab-shadcn-theme/blob/main/style/variables.css).

## Known limits

- A theme cannot change the colours of the CSV viewer's grid, of Vega and Mermaid charts, or the terminal's 16 colours.
- Text on a coloured output background can be under 4.5, because a program may choose any pair of colours.
- Dark text in a picture without a background is hard to read in shadcn Dark.
- Before JupyterLab 4.3, the page behind the tabs, menus and some corners look like JupyterLab's own.
- Not tried yet: Firefox and Safari.

## Uninstall

```bash
pip uninstall jupyterlab-shadcn-theme
```

## Contributing

See the [contributing guide](https://github.com/erkin98/jupyterlab-shadcn-theme/blob/main/CONTRIBUTING.md).

## Licence

BSD-3-Clause. The colours come from [shadcn/ui](https://github.com/shadcn-ui/ui) and, for code and coloured output, from [Primer](https://github.com/primer/primitives), both under the MIT licence.
