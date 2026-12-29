"""Checks that need no browser. Which rule wins on a page is checked on screen."""

import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
STYLE = ROOT / "style"
SHARE = Path(sys.prefix) / "share/jupyter"
DARK = ":root[data-shadcn-theme='dark']"

# Colours that are the same in both themes on purpose.
SHARED = (
    "accept-outline",
    "cell-editor-active-border",
    "collaborator-",
    "dialog-background",
    "elevation-z1",
    "elevation-z4",
    "elevation-z8",
    "elevation-z24",
    "focus-outline",
    "icon-contrast-color1",
    "icon-contrast-color2",
    "icon-contrast-color3",
    "input-active-border",
    "input-active-box",
    "input-box",
    "jupyter-icon",
    "reject-outline",
    "scrollbar-background",
    "search-selected",
    "shadow-",
)

# What is drawn, what is behind it, lowest contrast.
PAIRS = [
    ("ui-font-color0", "layout-color1", 4.5),
    ("ui-font-color0", "input-background", 4.5),
    ("ui-font-color1", "layout-color3", 4.5),
    ("ui-font-color1", "toolbar-background", 4.5),
    ("ui-font-color2", "layout-color2", 4.5),
    ("ui-font-color2", "cell-editor-background", 4.5),
    ("content-font-color0", "rendermime-error-background", 4.5),
    ("content-font-color1", "layout-color0", 4.5),
    ("content-link-color", "layout-color0", 4.5),
    ("ui-inverse-font-color1", "brand-color1", 4.5),
    ("accept-color-foreground", "accept-color-normal", 4.5),
    ("accept-color-foreground", "accept-color-hover", 4.5),
    ("reject-color-foreground", "reject-color-normal", 4.5),
    ("warn-color-foreground", "warn-color-normal", 4.5),
    ("warn-color0", "layout-color0", 4.5),
    ("search-selected-match-color", "search-selected-match-background-color", 4.5),
    ("search-unselected-match-color", "search-unselected-match-background-color", 4.5),
    ("input-active-box-shadow-color", "layout-color1", 3.0),
    ("focus-outline-color", "layout-color2", 3.0),
    ("focus-outline-color", "brand-color1", 3.0),
    ("notebook-icon-color", "layout-color2", 3.0),
    ("inverse-layout-color4", "layout-color2", 3.0),  # the lock in the plugin list
    *[(f"icon-contrast-color{i}", "layout-color2", 3.0) for i in range(4)],
    ("ui-font-color3", "layout-color2", 4.5),
    ("cell-inprompt-font-color", "layout-color0", 4.5),
    ("cell-outprompt-font-color", "layout-color0", 4.5),
    ("success-color1", "layout-color2", 4.5),  # the dot of a running file
    # Text of other extensions on our colours, see group 16 in readable.css.
    *[
        ("ui-inverse-font-color1", f"{name}-color{i}", 4.5)
        for name in ("error", "warn", "success", "info")
        for i in (0, 1)
    ],
]

# Code is drawn on each of these.
CODE_GROUNDS = [
    "cell-editor-background",
    "cell-editor-active-background",
    "editor-selected-background",
    "editor-selected-focused-background",
    "warn-color3",  # the line the debugger stopped on
]


# JupyterLab 4.0 to 4.5 reads the first three. Without them a search option looks
# the same on and off. 4.5 and 4.6 read the other two.
BEFORE_4_7 = {
    "--jp-search-toggle-off-opacity",
    "--jp-search-toggle-hover-opacity",
    "--jp-search-toggle-on-opacity",
    "--jp-shortcuts-button-background",
    "--jp-shortcuts-button-hover-background",
}

# Classes in group 16 of readable.css. These extensions are not installed here.
OTHER_EXTENSIONS = {
    "jp-git-sessions",
    "jp-CollaboratorIcon",
    "jp-MenuBar-anonymousIcon",
    "jp-NotebookKernelStatus",
    "jp-UserInfo-Icon",
    "jp-merge-accept-button",
    "jp-merge-reject-button",
    "jp-unified-diff-floating-panel",
}


def read(path):
    return re.sub(r"/\*.*?\*/", "", path.read_text(), flags=re.S)


def blocks(css):
    for selector, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
        pairs = re.findall(r"(--[\w-]+)\s*:\s*([^;]+)", body)
        yield selector.strip(), {name: value.strip() for name, value in pairs}


def values(mode, file="variables.css"):
    """The values of one theme, with every plain var() replaced by what it means."""
    found = {}
    for selector, pairs in blocks(read(STYLE / file)):
        if selector == ":root" or (selector == DARK and mode == "dark"):
            found |= pairs

    def value(name):
        return re.sub(r"var\((--[\w-]+)\)", lambda m: value(m[1]), found[name])

    return {name: value(name) for name in found}


def core_names():
    names = set()
    for mode in ("light", "dark"):
        core = SHARE / f"lab/themes/@jupyterlab/theme-{mode}-extension/index.css"
        for _, pairs in blocks(read(core)):
            names |= {name for name in pairs if name.startswith("--jp-")}
    return names


def contrast(first, second):
    def light(color):
        assert re.fullmatch(r"#[0-9a-f]{6}", color), color
        parts = [int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
        r, g, b = (
            c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in parts
        )
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    low, high = sorted((light(first), light(second)))
    return (high + 0.05) / (low + 0.05)


@pytest.mark.parametrize("mode", ["light", "dark"])
def test_every_jupyterlab_variable_is_set(mode):
    names = core_names()
    assert names
    missing = (names | BEFORE_4_7) - values(mode).keys()
    # This rule stands for these eleven.
    assert ".jp-Completer-type[data-color-index] {" in read(STYLE / "readable.css")
    assert missing <= {f"--jp-completer-type-background{i}" for i in range(11)}


def test_dark_sets_every_colour_again():
    parts = list(blocks(read(STYLE / "variables.css")))
    assert [selector for selector, _ in parts] == [":root", DARK]
    found = dict(parts)
    colours = {n for n, v in found[":root"].items() if re.search(r"#|^\d+, ", v)}
    forgotten = colours - found[DARK].keys()
    assert sorted(n for n in forgotten if not n.startswith(SHARED, len("--jp-"))) == []


@pytest.mark.parametrize("mode", ["light", "dark"])
def test_values_that_scripts_read_have_the_right_format(mode):
    v = values(mode)
    for name in ("layout-color1", "brand-color1", "error-color1"):
        assert re.fullmatch(r"#[0-9a-f]{6}", v[f"--jp-{name}"])
    sizes = ("ui-font-size1", "content-font-size1", "code-font-size")
    for name in (
        "border-width",
        "border-radius",
        "cell-padding",
        "code-padding",
        *sizes,
    ):
        assert re.fullmatch(r"\d+px", v[f"--jp-{name}"])
    assert re.fullmatch(r"\d+, \d+, \d+", v["--jp-scrollbar-thumb-color"])
    assert not [name for name, value in v.items() if "oklch" in value]


@pytest.mark.parametrize("mode", ["light", "dark"])
@pytest.mark.parametrize(("front", "back", "lowest"), PAIRS)
def test_contrast(mode, front, back, lowest):
    v = values(mode)
    assert contrast(v[f"--jp-{front}"], v[f"--jp-{back}"]) >= lowest


@pytest.mark.parametrize("mode", ["light", "dark"])
def test_code_and_output_colours(mode):
    v = values(mode)
    code = {n: c for n, c in v.items() if "mirror-editor" in n}
    output = {n: c for n, c in v.items() if n.startswith("--shadcn-ansi-")}
    pages = ("layout-color0", "layout-color1", "rendermime-error-background")
    assert code and output
    low = [
        (n, g)
        for n, c in code.items()
        for g in CODE_GROUNDS
        if contrast(c, v[f"--jp-{g}"]) < 4.5
    ]
    low += [
        (n, g)
        for n, c in output.items()
        for g in pages
        if contrast(c, v[f"--jp-{g}"]) < 4.5
    ]
    assert low == []


def test_initials_of_collaborators():
    for mode, text in (("light", "ui-inverse-font-color1"), ("dark", "ui-font-color1")):
        v = values(mode)
        for i in range(1, 8):
            back = v[f"--jp-collaborator-color{i}"]
            assert contrast(v[f"--jp-{text}"], back) >= 4.5


def test_our_rules_use_only_names_that_exist():
    rules = read(STYLE / "readable.css") + read(STYLE / "look.css")
    classes = set(
        re.findall(r"(?m)(?:^|[.#])((?:jp|lm|ansi|jupyter|widget|noUi)[\w-]+)", rules)
    )
    files = [
        *(SHARE / "lab/static").glob("*.js"),
        *(SHARE / "labextensions").rglob("*.js"),
    ]
    words, shadow_parts = set(), set()
    for file in files:
        text = file.read_text(errors="replace")
        words |= set(re.findall(r"[\w-]+", text))
        shadow_parts |= set(re.findall(r'part="([\w-]+)"', text))
    assert classes
    assert sorted(classes - words - OTHER_EXTENSIONS) == []
    # Variables that we set for JupyterLab's toolkit or ipywidgets to read.
    ours = set(re.findall(r"(--[\w-]+)\s*:", rules)) - values("light").keys()
    assert sorted(name for name in ours if not {name, name[2:]} & words) == []
    known = values("light").keys() | set(re.findall(r"(--[\w-]+)\s*:", rules))
    assert sorted(set(re.findall(r"var\((--[\w-]+)", rules)) - known) == []
    parts = set(re.findall(r"::part\(([\w-]+)\)", rules))
    assert parts and parts <= shadow_parts
    theme = set(re.findall(r":root(\[[^\]]*\])", rules + read(STYLE / "variables.css")))
    modes = {f"[data-shadcn-theme='{mode}']" for mode in ("light", "dark")}
    assert theme == {"[data-shadcn-theme]"} | modes


def test_the_parts_are_joined():
    package = (ROOT / "package.json").read_text()
    assert '"themePath": "style/index.css"' in package
    assert '"style":' not in package
    assert '"styleModule":' not in package
    index = read(STYLE / "index.css")
    for part in ("variables", "readable", "look"):
        assert f"@import url('./{part}.css');" in index
    plugin = (ROOT / "src/index.ts").read_text()
    assert f"'{json.loads(package)['name']}/index.css'" in plugin
    assert plugin.count(".css") == 1
    assert "autoStart: true" in plugin
    assert "of ['light', 'dark'] as const" in plugin
    assert "name: mode === 'light' ? 'shadcn Light' : 'shadcn Dark'" in plugin
    assert "isLight: mode === 'light'" in plugin
    assert "dataset.shadcnTheme = mode" in plugin
    assert "delete document.documentElement.dataset.shadcnTheme" in plugin


def test_the_build_keeps_the_weight():
    # The build turns :is() into :-webkit-any(). Chrome counts that as a class,
    # so an element name in the list would weigh more than it says.
    for file in ("readable.css", "look.css"):
        css = read(STYLE / file)
        assert re.findall(r":is\(\s*[a-z][^)]*|:is\([^()]*,\s*[a-z][^)]*", css) == []
