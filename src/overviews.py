"""Responsive vector overviews of the papers. Each is conceptual, with no empirical scales."""

from risk_art import ART as risk
from set_art import ART as sets
from math import pi, sin, cos

art = {**risk, **sets}
specs = {
    "s2rc": ("#ffdc51", "S²RC", 79, 25),
    "sc-lec": ("#83d5ff", "SC-LEC", 91, 24),
    "balancerag": ("#85dfc2", "BalanceRAG", 132, 23),
    "conformal-p": ("#ff8976", "p-Values", 108, 23),
    "feasibility": ("#bea8fb", "Feasibility", 124, 22),
    "visual-qa": ("#88d6ff", "Visual QA", 112, 23),
}


def defs():
    rays = ""
    for k in range(25):
        a = k * 2 * pi / 25
        rays += "M130 76l%.1f %.1fL%.1f %.1fZ" % (
            205 * cos(a),
            205 * sin(a),
            130 + 205 * cos(a + 0.10),
            76 + 205 * sin(a + 0.10),
        )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="0" height="0" style="position:absolute" aria-hidden="true">
    <defs>
    <pattern id="inkdots" width="5.5" height="5.5" patternUnits="userSpaceOnUse" patternTransform="rotate(25)"><circle cx="2.75" cy="2.75" r="1.15" fill="#131c2a" fill-opacity=".45" stroke="none"/></pattern>
    <path id="shine" fill="#fffdf2" stroke="#131c2a" stroke-width="2" stroke-linejoin="round" d="M0-11Q1-2 8 0Q1 1 0 11Q-1 2-8 0Q-1-1 0-11Z"/>
    <path id="dawn" fill="#fffff4" opacity=".28" stroke="none" d="{rays}"/>
    </defs></svg>"""


def diagram(id):
    # New papers remain publishable before a custom illustration is drawn.
    if id not in specs or id not in art:
        return """<svg class="diagram" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 260 144" aria-label="Research paper" role="img">
          <rect width="260" height="144" fill="#90d8ff"/>
          <use href="#dawn"/>
          <path d="M0 0H260L0 110V144L260 77V144H0Z" fill="url(#inkdots)" opacity=".36"/>
          <g stroke="#131c2a" stroke-width="3.5" fill="#fffdf2" stroke-linejoin="round" stroke-linecap="round">
            <rect width="96" height="106" x="73" y="19" rx="4" fill="#ffda39" transform="rotate(-11 120 72)"/>
            <g transform="rotate(5 137 72)">
              <path d="M88 16h76l20 18v94H88Z" fill="#131c2a"/>
              <path d="M83 11h76l20 18v94H83Z"/>
              <path d="M159 11v19h20" fill="#ffda39"/>
              <path d="M99 36h41M99 47h60M99 59h41M99 92h56M99 103h34"/>
              <path d="M101 76h54" stroke="#ff6049" stroke-width="9"/>
            </g>
            <use href="#shine" x="206" y="47"/><use href="#shine" x="44" y="94"/>
          </g></svg>"""
    color, txt, w, size = specs[id]
    title = (
        'S<tspan dy="-8" font-size="16">2</tspan><tspan dy="8">RC</tspan>' if id == "s2rc" else txt
    )
    return f"""<svg class="diagram" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 260 144" role="img" aria-label="{txt}">
            <rect width="260" height="144" fill="{color}"/>
            <use href="#dawn"/>
            <path d="M0 0H260V22L0 137ZM0 155L260 69V144Z" fill="url(#inkdots)" opacity=".33"/>
            <g fill="none" stroke="#131c2a" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round">
            {art[id]}
            <path d="M-4-4H{w+5}L{w-6} 31H-4Z" fill="#131c2a"/>
            <path d="M-4-4H{w+1}L{w-10} 29H-4Z" fill="#fffdf2" stroke-width="2.4"/>
            </g>
            <text class="method" x="{(w-10)/2}" y="22.8" text-anchor="middle" font-size="{size}" fill="#131c2a" letter-spacing=".6">{title}</text>
          </svg>"""
