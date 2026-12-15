"""One wording for "when was this checked, and from what" (Phase 16 A2): `Launch Library 2, data checked Dec 15, 4:39 PM.` The same words on every page that shows
data, in Spanish through data/es/91-checked.json. `when` is a time element (written in UTC by the build, put into the visitor's zone by launch.js) or a plain day;
`source` is one of SOURCES, so the Spanish has an exact line for each."""
import html

SOURCES = (
    "Launch Library 2",
    "Launch Library 2 (The Space Devs)",
    "Launch Library 2 and its update notes",
    "CelesTrak",
)


def inner(source, when):
    assert source in SOURCES, source
    return f"{html.escape(source)}, data checked {when}."


def line(source, when, cls="muted chk"):
    """a quiet paragraph of its own"""
    return f'<p class="{cls}">{inner(source, when)}</p>\n'
