"""Automated Madder Design System checks on index.html, app.css, app.js, the tokens file and copy.py."""
import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HTML = (ROOT / "app" / "templates" / "index.html").read_text(encoding="utf-8")
CSS = (ROOT / "app" / "static" / "app.css").read_text(encoding="utf-8")
JS = (ROOT / "app" / "static" / "app.js").read_text(encoding="utf-8")
TOKENS = (ROOT / "app" / "static" / "madder-tokens.css").read_text(encoding="utf-8")
COPY = (ROOT / "app" / "copy.py").read_text(encoding="utf-8")
OWN = {"index.html": HTML, "app.css": CSS, "app.js": JS}

NAMED_COLORS = ("red", "blue", "green", "yellow", "orange", "purple", "pink", "white", "black", "gray", "grey",
                "silver", "maroon", "navy", "teal", "olive", "lime", "aqua", "fuchsia", "cyan", "magenta", "brown",
                "beige", "ivory", "gold", "coral", "salmon", "tomato", "crimson", "indigo", "violet", "turquoise")


def declarations(prop_pattern):
    """(property, value) pairs in app.css whose property matches the pattern."""
    return [(p, v.strip()) for p, v in re.findall(r"([a-z-]+)\s*:\s*([^;{}]+);", CSS) if re.fullmatch(prop_pattern, p)]


def test_no_color_literals():
    for name, text in OWN.items():
        assert not re.search(r"#[0-9a-fA-F]{3}(?![\w-])|#[0-9a-fA-F]{6}(?![\w-])|#[0-9a-fA-F]{8}(?![\w-])", text), name
        assert "rgb(" not in text and "rgba(" not in text, name
        assert not re.search(r"hsl\(\s*\d", text), name
    for prop, value in declarations(r"(background|background-color|color|border(-[a-z]+)?-color|border(-[a-z]+)?|fill|stroke|outline(-color)?)"):
        assert not re.search(r"\b(" + "|".join(NAMED_COLORS) + r")\b", value), (prop, value)


def test_border_radius_is_none_or_full():
    values = [v for _, v in declarations(r"border(-[a-z]+)*-radius")]
    assert values, "expected explicit border-radius declarations"
    for value in values:
        assert value in ("0", "var(--radius-none)", "var(--radius-full)"), value


def test_no_shadows_or_gradients():
    for prop, value in declarations(r"box-shadow"):
        assert value == "none", value
    for name, text in OWN.items():
        assert "gradient(" not in text, name


def test_font_weights():
    for _, value in declarations(r"font-weight"):
        assert value in ("400", "500", "var(--weight-normal)", "var(--weight-medium)"), value


def test_font_families():
    for _, value in declarations(r"font-family"):
        assert value in ("var(--font-sans)", "var(--font-serif)", "inherit"), value
    assert "font:" not in CSS.replace("font-", "")


def test_font_sizes():
    for _, value in declarations(r"font-size"):
        assert value == "inherit" or re.fullmatch(r"var\(--text-[a-z0-9]+\)", value), value


def test_spacing_from_tokens():
    for prop, value in declarations(r"(padding|margin|gap|row-gap|column-gap)(-[a-z]+)?"):
        rest = re.sub(r"var\(--space-[0-9-]+\)|\b0\b|\bauto\b|\s+", "", value)
        assert rest == "", (prop, value)


def test_no_urls_outside_google_fonts():
    for name, text in OWN.items():
        for url in re.findall(r"https?://[^\s\"')]+", text):
            assert re.match(r"https://fonts\.(googleapis|gstatic)\.com/", url), (name, url)


def test_no_images_or_icon_fonts_and_brand_present():
    assert "<img" not in HTML
    for link in re.findall(r"<link[^>]*>", HTML):
        assert "icon" not in link.lower(), link
    assert "Madder" in HTML
    assert 'media="print"' in HTML and "onload=\"this.media='all'\"" in HTML
    assert HTML.index("madder-tokens.css") < HTML.index("app.css")


def test_tokens_file_is_the_design_system_copy():
    for declaration in ("--surface-bg: #ffffff", "--text-primary: #121212", "--border-hairline: #e6e6e6",
                        "--radius-none: 0px", "--text-display: 38px", "--header-height: 70px", "--destructive: 0, 84.2%, 46%"):
        assert declaration in TOKENS, declaration


def copy_strings():
    return [node.value for node in ast.walk(ast.parse(COPY)) if isinstance(node, ast.Constant) and isinstance(node.value, str)]


def test_copy_has_no_exclamation_marks_or_emoji():
    emoji = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F]")
    for text in copy_strings():
        assert "!" not in text, text
        assert not emoji.search(text), text


def test_tab_and_action_labels_are_title_case():
    namespace = {}
    exec(COPY, namespace)  # noqa: S102 - our own file, no imports
    for label in list(namespace["TAB_LABELS"].values()) + list(namespace["ACTION_LABELS"].values()):
        assert all(word[0].isupper() for word in label.split()), label


def test_destructive_color_only_for_blocked_bookings():
    uses = [m.start() for m in re.finditer(r"--destructive", CSS)]
    assert uses, "the blocked booking needs the destructive color"
    for position in uses:
        block_start = CSS.rfind("}", 0, position) + 1
        selector = CSS[block_start:CSS.find("{", block_start)].strip()
        assert "blocked" in selector or "destructive" in selector, selector
