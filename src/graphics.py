"""Small inline SVG drawings. All icons inherit the document ink color."""

symbols = {
    "download": '<path d="M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5"/>',
    "back": '<path d="M12 21V3m-7 7 7-7 7 7"/>',
    "up": '<path d="M5 19 19 5M6 5h13v13"/>',
    "go": '<path d="M3 12h17m-7-7 7 7-7 7"/>',
    "menu": '<path d="M3 6h18M3 12h18M3 18h18"/>',
    "close": '<path d="m5 5 14 14M5 19 19 5"/>',
    "pin": '<path fill="#ff5743" d="M12 22S4 14 4 9A8 8 0 0 1 20 9c0 5-8 13-8 13Z"/><circle cx="12" cy="9" r="3" fill="#fffdf3"/>',
    "copy": '<rect x="8" y="8" width="13" height="13" rx="2"/><path d="M16 5V3H3v13h2"/>',
    "mail": '<rect x="2" y="4.5" width="20" height="15" rx="1.6" fill="#ffebaa"/><path d="m2.5 5 9.5 8L21.5 5" fill="#ff6957"/><path d="M3 19l6.5-7.5m11.5 7.6-6-7.1" stroke-width="1.5"/>',
    "orcid": '<circle cx="12" cy="12" r="10.6" fill="#97cf3a" stroke-width="1.5"/><path stroke="#10172a" stroke-width="1.7" stroke-linecap="butt" d="M7.2 9v8m3.8-9h2.7a4.45 4.45 0 0 1 0 8.9H11Z"/><circle fill="#10172a" stroke="none" cx="7.2" cy="6.7" r="1.15"/>',
    "review": '<path fill="#b8e5ff" d="M4 2h11l5 5v15H4z"/><path d="M14 2v6h6M8 11h5m-5 4 2.8 2.8L16 13"/>',
    "dblp": '<g stroke-width="1.55"><path fill="#60b9e8" d="m3 6 10-4 5 8-11 4z"/><path fill="#ff8867" d="m5 14 12-4 4 9-11 3z"/></g>',
    "search": '<circle cx="10.5" cy="10.5" r="7.3"/><path d="m16.5 16.5 5 5"/>',
    "pdf": '<path d="M6 2h8l5 5v15H5V2Z"/><path d="M13 3v5h5M8 12h8m-8 4h5"/>',
    "cite": '<path d="M10 5H3v8h4c0 2-1 3.5-3.3 4.6l1.6 2.2C9 18 10 15 10 12zm11 0h-7v8h4c0 2-1 3.5-3.3 4.6l1.6 2.2C20 18 21 15 21 12z" fill="currentColor" stroke-width="1"/>',
    "more": '<path d="M5 9l7 7 7-7"/>',
    "book": '<path d="M12 6C9 4 5 3 2 4v15c3-1 7 0 10 2 3-2 6-3 10-2V4c-3-1-7 0-10 2zm0 0v15"/>',
    "award": '<path fill="#ff6852" d="M7 12 3 22l5-2 2 2 2-8 2 8 2-2 5 2-4-10Z"/><circle cx="12" cy="9" r="7.6" fill="#ffda35"/><path d="m12 5 1.1 2.7 3 .2-2.3 1.9.8 3-2.6-1.7-2.6 1.7.8-3-2.3-1.9 3-.2Z" fill="currentColor" stroke="none"/>',
    "edu": '<path fill="#74ceff" d="m1 9 11-6 11 6-11 6Z"/><path d="M5 12v5q7 6 14 0v-5m3-2v7"/>',
    "star": '<path fill="#ffda25" d="m12 1.5 3 7 7.5.8-5.6 5 .9 7.3-5.8-3.7-6 3.6 1.1-7.3-5.6-5L9 8.5Z"/>',
    "spark": '<path fill="#fffce8" stroke-width="1.7" d="M12 1C11 8 9 11 2 12c7 1 9 4 10 11 1-7 3-10 10-11-7-1-9-4-10-11Z"/>',
    "sound": '<g fill="#ff543d" stroke-width=".75"><path d="m2 18 1-15 4 .9-4 14.5zm4 1L13 5l3.5 2.3L7 20zm4 2 10-9 2 3-11.5 7Z"/></g>',
}


def ic(name):
    return (
        '<svg class="ic ic-'
        + name
        + '" viewBox="0 0 24 24" focusable="false" aria-hidden="true"><use href="#i-'
        + name
        + '"/></svg>'
    )


def sprite():
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="0" height="0" style="position:absolute" aria-hidden="true"><defs>\n'
        + "\n".join(
            '<symbol id="i-' + k + '" viewBox="0 0 24 24">' + v + "</symbol>"
            for k, v in symbols.items()
        )
        + "\n</defs></svg>"
    )
