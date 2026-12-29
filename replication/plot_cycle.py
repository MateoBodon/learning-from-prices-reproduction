"""Render the worked two-cycle directly from the map. OpenAI Codex."""
from fractions import Fraction as F

from run_analysis import partial_map, partial_root, rel_coeff

PARAMS = (F(1), F(1, 100), F(25, 8), F(1, 4))


def cycle():
    vector = (F(0),) * 4
    states = []
    for _ in range(3):
        status, vector = partial_map(vector, *PARAMS)
        if status != "DEFINED":
            raise ValueError(status)
        states.append(vector)
    if states[0] == states[1] or states[0] != states[2]:
        raise ValueError("The two-cycle did not repeat.")
    root = partial_root(*PARAMS)
    errors = [rel_coeff(state, root) for state in states[:2]]
    if errors != [F(26, 625), F(1, 25)]:
        raise ValueError("The annotated errors no longer match the map.")
    return errors


def render():
    errors = cycle()
    steps = (1, 2, 3, 4, 997, 998, 999, 1000, 1001)
    xs = (116, 170, 224, 278, 370, 425, 480, 535, 609)
    ys = [206 - int((errors[(k - 1) % 2] - F(1, 25)) * 75000) for k in steps]
    svg = ['''<svg xmlns="http://www.w3.org/2000/svg" width="658" height="276" viewBox="0 0 658 276" role="img" aria-labelledby="t d">
<title id="t">A two-cycle meets a 4% error limit at update 1,000 and misses at 1,001</title>
<desc id="d">Relative coefficient error alternates between 4.16 percent on odd updates and exactly 4 percent on even updates. Updates 5 through 996 are omitted. The dashed vertical line separates the test window from the next update.</desc>
<rect width="658" height="276" fill="#f8faf9"/>
<rect x="568" width="90" height="276" fill="#eee9df"/>
<g font-family="Arial, Helvetica, sans-serif" font-size="21" fill="#182d37">
<text x="19" y="35" font-size="25" font-weight="bold">Relative coefficient error at the 4% limit</text>
<text x="611" y="35" text-anchor="middle">Next</text>
<path d="M568 0V276" stroke="#8b7956" stroke-dasharray="5 4"/>
<path d="M98 86H295 M351 86H642" stroke="#adbdbe" stroke-width="1.5"/>
<path d="M98 206H295 M351 206H642" stroke="#163fc1" stroke-width="2.5" stroke-dasharray="6 4"/>
<text x="19" y="93" fill="#9b3513" font-weight="bold">4.16%</text>
<text x="19" y="213" fill="#163fc1" font-weight="bold">4.00%</text>
<text x="19" y="255">Update</text>
<path d="m310 159 12 -25m3 25 12 -25" stroke-width="2" stroke="#65797d"/>''']
    for group in (range(4), range(4, 8), (7, 8)):
        coords = " ".join(f"{xs[i]},{ys[i]}" for i in group)
        dash = ' stroke-dasharray="6 5"' if group == (7, 8) else ""
        svg.append(f'<polyline points="{coords}" fill="none" stroke="#46606a" stroke-width="2.5"{dash}/>')
    for k, x, y in zip(steps, xs, ys):
        if k % 2:
            svg.append(f'<circle cx="{x}" cy="{y}" r="8" fill="#a34020"/>')
        else:
            svg.append(f'<rect x="{x-7}" y="{y-7}" width="14" height="14" fill="#163fc1"/>')
        svg.append(f'<text x="{x}" y="255" text-anchor="middle">{k}</text>')
    svg.append("</g></svg>\n")
    return "\n".join(svg)


if __name__ == "__main__":
    print(render(), end="")
