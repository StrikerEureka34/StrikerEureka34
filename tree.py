"""Draws the Christmas tree banner for my GitHub profile.

    python tree.py out.svg               today's banner
    python tree.py out.svg 2027-01-05    the banner for another day
    python tree.py check                 draw 40 days and test each one
"""

import math
import random
import sys
import xml.dom.minidom
from datetime import date, timedelta


FIRST_DAY = date(2026, 12, 28)
NEW_YEAR = date(2027, 1, 1)
LAST_FIREWORKS = date(2027, 1, 3)

WIDTH = 840
HEIGHT = 440
LOOP = 22.0  # seconds

RED = "#ff5a5f"
GOLD = "#ffcf56"
ICE = "#8fe3ff"
GREEN = "#3fbf7f"
WINDOW_COLOUR = "#0a1222"

TREE_X = 640

WINDOW_X = 40
WINDOW_Y = 158
WINDOW_WIDTH = 414
WINDOW_HEIGHT = 218

TEXT_X = WINDOW_X + 20
TEXT_SIZE = 17
LETTER_WIDTH = 10.4


# The tree is a git graph. Each row has the height where its branches leave
# the trunk, the bulbs on those branches, and the bulb on the trunk itself.
# Bulbs are (distance from the trunk, height, colour).
ROWS = [
    {
        "branch_y": None,
        "bulbs": [],
        "trunk_bulb": (0, 146, ICE),
    },
    {
        "branch_y": 150,
        "bulbs": [(-36, 188, RED), (36, 188, ICE)],
        "trunk_bulb": None,
    },
    {
        "branch_y": 196,
        "bulbs": [(-34, 232, GOLD), (34, 232, RED), (-68, 254, ICE), (68, 254, GOLD)],
        "trunk_bulb": (0, 208, GOLD),
    },
    {
        "branch_y": 262,
        "bulbs": [(-46, 302, RED), (46, 302, GOLD), (-94, 330, GOLD), (94, 330, RED)],
        "trunk_bulb": (0, 276, GOLD),
    },
]

STARTING_BULBS = 13

# One of these goes on the tree each day, in this order.
EXTRA_BULBS = [
    (612, 326),
    (667, 326),
    (640, 240),
    (640, 176),
    (614, 272),
    (666, 272),
    (572, 316),
    (708, 316),
    (620, 163),
    (660, 163),
    (640, 308),
    (591, 257),
]
EXTRA_COLOURS = [RED, GOLD, ICE]


SANTA = """
<g transform="translate(500 366)">
  <path fill="none" stroke="#e9d9b0" stroke-width="1.4" opacity=".45" d="M22 -46 Q120 -20 230 -36 T290 -38"/>

  <path fill="#2f7d57" d="M-36 -40 q-8 -34 14 -38 q22 2 18 38z"/>
  <path fill="none" stroke="#ffcf56" stroke-width="3" d="M-31 -74 q9 5 18 0"/>

  <path fill="#d9434a" d="M-6 -36 q-2 -32 13 -33 q17 1 16 33z"/>
  <path fill="#fff" d="M-6 -44 h29 v5 h-29z"/>
  <path stroke="#d9434a" stroke-width="8" stroke-linecap="round" d="M12 -58 L24 -48"/>
  <circle cx="26" cy="-46" r="4.4" fill="#fff"/>

  <circle cx="9" cy="-76" r="8.6" fill="#f3c9a4"/>
  <path fill="#fff" d="M.5 -76 q0 17 9 17 q9 0 8.5 -17 q-4 5 -8.5 5 q-5 0 -9 -5z"/>
  <circle cx="12" cy="-78" r="1.3" fill="#2a1a12"/>
  <path fill="#d9434a" d="M0 -82 Q2 -98 14 -95 Q4 -94 -9 -86 Q6 -92 18 -82z"/>
  <path stroke="#fff" stroke-width="4.2" stroke-linecap="round" d="M0 -82 H18"/>
  <circle cx="-9" cy="-86" r="3.6" fill="#fff"/>

  <path fill="#a8242e" d="M-42 -46 q2 32 12 36 H28 q16 -3 15 -26 q-7 5 -14 4 H-14 q-18 0 -28 -14z"/>
  <path fill="none" stroke="#ffcf56" stroke-width="2.6" stroke-linecap="round" d="M-42 -46 q10 14 28 14 H29 q7 1 14 -4"/>
  <path fill="none" stroke="#ffcf56" stroke-width="3.6" stroke-linecap="round" d="M-40 0 H36 q13 0 13 -13 M-24 0 V-10 M20 0 V-10"/>
</g>
"""


def draw_reindeer(x, nose_colour, nose_size):
    return f"""
<g transform="translate({x} 366)">
  <path fill="none" stroke="#6f452c" stroke-width="3.6" stroke-linecap="round" d="M-12 -26 L-15 0 M-6 -24 L-4 0 M9 -24 L7 0 M14 -26 L17 0"/>
  <ellipse cy="-31" rx="19" ry="9.5" fill="#9a6540"/>
  <path fill="#9a6540" d="M8 -34 L20 -54 L29 -49 L19 -25z"/>
  <ellipse cx="29" cy="-53" rx="9" ry="5.4" fill="#9a6540" transform="rotate(14 29 -53)"/>
  <path stroke="#d9434a" stroke-width="3.4" d="M14 -42 L23 -37"/>
  <path fill="none" stroke="#e2c197" stroke-width="2.2" stroke-linecap="round" d="M24 -57 q-3 -9 -11 -13 M19 -64 l1 -9 M27 -57 q2 -10 9 -14 M30 -65 l-2 -8"/>
  <circle cx="38" cy="-50" r="{nose_size}" fill="{nose_colour}"/>
</g>
"""


def draw_far_pine(x, y, size):
    return (
        f'<path fill="#1c3357" d="M{x} {y - 34 * size:g} '
        f"l{9 * size:g} {14 * size:g} h{-4 * size:g} "
        f"l{8 * size:g} {12 * size:g} h{-26 * size:g} "
        f'l{8 * size:g} {-12 * size:g} h{-4 * size:g}z"/>'
    )


def draw_gift(x, y, width, height, colour, ribbon):
    middle = x + width / 2

    return f"""
<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="2" fill="{colour}"/>
<path fill="#000" opacity=".16" d="M{middle} {y} h{width / 2} v{height} h{-width / 2}z"/>
<path fill="{ribbon}" d="M{middle - 3} {y} h6 v{height} h-6z"/>
<path fill="none" stroke="{ribbon}" stroke-width="3.4" stroke-linejoin="round" d="M{middle} {y} q-13 -13 -14 -4 q1 5 14 4 q13 -13 14 -4 q-1 5 -14 4"/>
"""


def tier_side(top, bottom, half_width, side):
    """One edge of a tier, from its tip down and back along the bottom.

    side is -1 for the left edge and 1 for the right.
    """
    height = bottom - top
    reach = side * half_width

    return (
        f"C{TREE_X + reach * .22:g} {top + height * .45:g} "
        f"{TREE_X + reach * .6:g} {bottom - height * .16:g} "
        f"{TREE_X + reach:g} {bottom} "
        f"Q{TREE_X + reach * .72:g} {bottom + 11} {TREE_X + reach * .48:g} {bottom + 3} "
        f"Q{TREE_X + reach * .24:g} {bottom + 15} {TREE_X} {bottom + 5}"
    )


def tier_snow(top, bottom, half_width, side, start, end):
    """Snow that follows the same curve as tier_side, between start and end."""
    height = bottom - top
    points = []

    for step in range(7):
        t = start + (end - start) * step / 6
        near_tip = 3 * (1 - t) ** 2 * t
        near_end = 3 * (1 - t) * t ** 2

        x = TREE_X + side * half_width * (near_tip * .22 + near_end * .6 + t ** 3)
        y = (
            (1 - t) ** 3 * top
            + near_tip * (top + height * .45)
            + near_end * (bottom - height * .16)
            + t ** 3 * bottom
            + 1
        )
        points.append(f"{x:.1f} {y:.1f}")

    return "M" + " L".join(points)


def draw_tier(top, bottom, half_width, colour):
    left = tier_side(top, bottom, half_width, -1)
    right = tier_side(top, bottom, half_width, 1)

    left_snow = tier_snow(top, bottom, half_width, -1, .6, .95)
    right_snow = tier_snow(top, bottom, half_width, 1, .72, .9)

    return f"""
<path fill="{colour}" d="M{TREE_X} {top} {left}z"/>
<path fill="{colour}" d="M{TREE_X} {top} {right}z"/>
<path fill="#04140f" opacity=".32" d="M{TREE_X} {top} {right}z"/>
<path fill="none" stroke="#eef6ff" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" opacity=".95" d="{left_snow} {right_snow}"/>
"""


def row_for_height(y):
    if y < 180:
        return 1

    if y < 262:
        return 2

    return 3


class Banner:

    def __init__(self, today):
        self.today = today
        self.is_new_year = today >= NEW_YEAR

        self.shapes = []
        self.css = []

        day_number = (today - FIRST_DAY).days + 1
        extra_count = max(0, min(day_number, len(EXTRA_BULBS)))

        self.extra_bulbs = EXTRA_BULBS[:extra_count]
        self.bulbs_after = STARTING_BULBS + extra_count
        self.bulbs_before = self.bulbs_after
        self.new_bulb = None

        if 0 < day_number <= len(EXTRA_BULBS):
            self.new_bulb = self.extra_bulbs[-1]
            self.bulbs_before -= 1

        self.flickering_bulb = day_number % STARTING_BULBS

    def animate(self, name, steps):
        """Add a looping animation. Each step is (second, css)."""
        frames = ""

        for second, style in steps:
            frames += f"{second / LOOP * 100:.2f}%{{{style}}}"

        self.css.append(f"@keyframes {name}{{{frames}}}")
        self.css.append(f".{name}{{animation:{name} {LOOP:g}s linear infinite}}")

    def show_from(self, name, second):
        self.animate(name, [
            (0, "opacity:0"),
            (second, "opacity:0"),
            (second + .15, "opacity:1"),
            (21.3, "opacity:1"),
            (21.7, "opacity:0"),
            (LOOP, "opacity:0"),
        ])

    def draw_sky(self):
        self.shapes.append(f'<rect width="{WIDTH}" height="{HEIGHT}" fill="url(#sky)"/>')

        self.shapes.append('<g fill="#dce9ff">')
        for _ in range(60):
            x = random.randint(8, WIDTH - 8)
            y = random.randint(6, 210)
            size = random.choice([.7, .9, 1.3])
            opacity = random.choice([.35, .55, .8])
            self.shapes.append(f'<circle cx="{x}" cy="{y}" r="{size}" opacity="{opacity}"/>')
        self.shapes.append("</g>")

        self.shapes.append('<path fill="#182c4e" d="M0 312 Q120 262 260 300 T520 296 T840 286 V440 H0z"/>')

        for x, y, size in [
            (22, 322, 1.3),
            (500, 318, 1.1),
            (524, 322, 1.5),
            (545, 320, 1),
            (778, 316, 1.6),
            (806, 318, 1.2),
            (828, 314, 1.7),
        ]:
            self.shapes.append(draw_far_pine(x, y, size))

    def draw_fireworks(self):
        if self.today > LAST_FIREWORKS:
            return

        bursts = [
            (394, 42, 24, "#ffd76a", 12.1),
            (588, 40, 22, "#ff6b6b", 12.7),
            (762, 84, 50, "#8fe3ff", 12.4),
            (792, 206, 28, "#ffd76a", 13.3),
            (500, 190, 30, "#ff6b6b", 13.6),
        ]

        for number, (x, y, radius, colour, first_burst) in enumerate(bursts):
            rays = ""
            sparks = ""

            for ray in range(14):
                angle = ray * math.pi / 7
                across = math.cos(angle) * radius
                down = math.sin(angle) * radius

                rays += f"M{across * .4:.1f} {down * .4:.1f} L{across:.1f} {down:.1f} "
                sparks += f'<circle cx="{across * 1.18:.1f}" cy="{down * 1.18:.1f}" r="1.6"/>'

            steps = [(0, "opacity:0;transform:scale(.05)")]

            for repeat in range(3):
                start = first_burst + repeat * 2.9
                steps += [
                    (start, "opacity:0;transform:scale(.05)"),
                    (start + .12, "opacity:1;transform:scale(.25)"),
                    (start + .8, "opacity:1;transform:scale(1)"),
                    (start + 1.9, "opacity:0;transform:scale(1.12)"),
                ]

            steps.append((LOOP, "opacity:0;transform:scale(.05)"))
            self.animate(f"f{number}", steps)

            self.shapes.append(f"""
<g transform="translate({x} {y})">
  <g class="f{number}" fill="{colour}" stroke="{colour}" stroke-width="2.2" stroke-linecap="round">
    <path d="{rays}"/>
    {sparks}
  </g>
</g>
""")

    def draw_santa(self):
        if self.is_new_year:
            return

        # He starts out hidden behind the terminal window.
        hidden = "transform:translate(-430px,-40px)"
        parked = "transform:translate(0,0)"
        gone = "transform:translate(390px,-150px)"

        slow_down = "animation-timing-function:cubic-bezier(.2,.7,.3,1)"
        speed_up = "animation-timing-function:cubic-bezier(.6,0,.8,.5)"

        self.animate("sl", [
            (0, f"{hidden};opacity:0"),
            (4.5, f"{hidden};opacity:0"),
            (4.55, f"{hidden};opacity:1;{slow_down}"),
            (6.3, f"{parked};opacity:1"),
            (9.8, f"{parked};opacity:1;{speed_up}"),
            (11.6, f"{gone};opacity:1"),
            (11.65, f"{gone};opacity:0"),
            (LOOP, f"{hidden};opacity:0"),
        ])

        self.shapes.append('<g class="sl">')
        self.shapes.append(draw_reindeer(733, "#3b2417", 2))
        self.shapes.append(draw_reindeer(788, "#ff4b4b", 3.2))
        self.shapes.append(SANTA)
        self.shapes.append("</g>")

    def draw_tree(self):
        self.shapes.append(f'<path fill="#4a2f23" d="M{TREE_X - 13} 330 h26 v46 h-26z"/>')

        self.shapes.append(draw_tier(205, 338, 122, "#14563f"))
        self.shapes.append(draw_tier(152, 262, 92, "#196a4c"))
        self.shapes.append(draw_tier(108, 196, 62, "#1f7d59"))

        self.shapes.append(
            f'<path stroke="#0a2b20" stroke-width="3.5" stroke-linecap="round" d="M{TREE_X} 118 V336"/>'
        )

        self.draw_lights()
        self.draw_new_bulb()
        self.draw_star()

    def draw_lights(self):
        bulbs_drawn = 0

        for row_number, row in enumerate(ROWS):
            if not self.is_new_year:
                self.animate_blackout(row_number)

            self.shapes.append(f'<g class="r{row_number}">')

            if row["bulbs"]:
                self.draw_branch(row["branch_y"], row["bulbs"][-2])
                self.draw_branch(row["branch_y"], row["bulbs"][-1])

            for position, (x, y, colour) in enumerate(self.bulbs_in_row(row_number)):
                flickers = self.is_new_year and bulbs_drawn == self.flickering_bulb
                twinkle_delay = (row_number * 5 + position * 3) % 7 * .4

                self.draw_bulb(x, y, colour, twinkle_delay, flickers)
                bulbs_drawn += 1

            self.shapes.append("</g>")

    def bulbs_in_row(self, row_number):
        row = ROWS[row_number]
        bulbs = []

        for offset, y, colour in row["bulbs"]:
            bulbs.append((TREE_X + offset, y, colour))

        if row["trunk_bulb"]:
            offset, y, colour = row["trunk_bulb"]
            bulbs.append((TREE_X + offset, y, colour))

        for number, (x, y) in enumerate(self.extra_bulbs):
            if row_for_height(y) == row_number and (x, y) != self.new_bulb:
                bulbs.append((x, y, EXTRA_COLOURS[number % 3]))

        return bulbs

    def animate_blackout(self, row_number):
        # Lights go out from the top and come back from the bottom.
        off = 3.4 + row_number * .3
        on = 6.2 + (len(ROWS) - 1 - row_number) * .75

        self.animate(f"r{row_number}", [
            (0, "opacity:1"),
            (off, "opacity:1"),
            (off + .08, "opacity:.25"),
            (off + .16, "opacity:.9"),
            (off + .28, "opacity:.1"),
            (on, "opacity:.1"),
            (on + .08, "opacity:.8"),
            (on + .16, "opacity:.2"),
            (on + .35, "opacity:1"),
            (LOOP, "opacity:1"),
        ])

    def draw_branch(self, start_y, last_bulb):
        offset, end_y, colour = last_bulb
        drop = end_y - start_y

        self.shapes.append(
            f'<path fill="none" stroke="{colour}" stroke-width="2.6" stroke-linecap="round" '
            f'd="M{TREE_X} {start_y} C{TREE_X} {start_y + drop * .6:g} '
            f"{TREE_X + offset * .45:g} {end_y - drop * .42:g} "
            f'{TREE_X + offset} {end_y}"/>'
        )

    def draw_bulb(self, x, y, colour, twinkle_delay, flickers):
        if flickers:
            self.animate_flicker()
            self.shapes.append('<g class="bad">')
        else:
            self.shapes.append("<g>")

        self.shapes.append(f"""
  <g class="tw" style="animation-delay:-{twinkle_delay:.1f}s">
    <circle cx="{x}" cy="{y}" r="15" fill="{colour}" opacity=".22"/>
  </g>
  <circle cx="{x}" cy="{y}" r="6.8" fill="{colour}" stroke="#fff" stroke-width="2"/>
</g>
""")

    def animate_flicker(self):
        brightness = [.15, .9, .2, .2, 1, .1, .1, .7] * 3
        steps = [(0, "opacity:1")]

        for number in range(23):
            second = (number + 1) * .3
            steps.append((second, f"opacity:{brightness[number]}"))

        steps += [
            (7.4, "opacity:.1"),
            (7.5, "opacity:1"),
            (LOOP, "opacity:1"),
        ]
        self.animate("bad", steps)

    def draw_new_bulb(self):
        if self.new_bulb is None:
            return

        x, y = self.new_bulb
        colour = EXTRA_COLOURS[(len(self.extra_bulbs) - 1) % 3]

        arrives = 8.9
        if self.is_new_year:
            arrives = 7.5

        self.animate("fr", [
            (0, "opacity:0;transform:scale(0)"),
            (arrives, "opacity:0;transform:scale(0)"),
            (arrives + .25, "opacity:1;transform:scale(1.9)"),
            (arrives + .6, "opacity:1;transform:scale(1)"),
            (21.3, "opacity:1;transform:scale(1)"),
            (21.7, "opacity:0;transform:scale(1)"),
            (LOOP, "opacity:0;transform:scale(0)"),
        ])

        self.shapes.append(f"""
<g transform="translate({x} {y})">
  <g class="fr">
    <circle r="17" fill="{colour}" opacity=".3"/>
    <circle r="7.4" fill="{colour}" stroke="#fff" stroke-width="2.2"/>
  </g>
</g>
""")

    def draw_star(self):
        star = "M0 -19 L5.2 -6.4 L18.4 -5.6 L8.2 3 L11.5 16 L0 8.8 L-11.5 16 L-8.2 3 L-18.4 -5.6 L-5.2 -6.4z"

        if not self.is_new_year:
            self.show_from("st", 12.0)

        self.shapes.append(f"""
<g transform="translate({TREE_X} 102)">
  <path d="{star}" fill="#3a4766" stroke="#5a6a90"/>
  <g class="st">
    <circle r="34" fill="url(#glow)"/>
    <path d="{star}" fill="#ffe28a" stroke="#fff6d6" stroke-width="1.5"/>
  </g>
</g>
""")

    def draw_snowfall(self):
        layers = [
            (30, 1.3, .55, 19),
            (22, 2.1, .75, 13),
            (12, 3.1, .9, 9),
        ]

        for number, (count, size, opacity, fall_time) in enumerate(layers):
            flakes = ""

            for _ in range(count):
                x = random.randint(0, WIDTH)
                y = random.randint(0, HEIGHT)
                radius = size * random.uniform(.75, 1.2)
                flakes += f'<circle cx="{x}" cy="{y}" r="{radius:.1f}"/>'

            # The second copy sits one screen higher, so the loop has no gap.
            self.shapes.append(f"""
<g class="sw" style="animation-duration:{5 + number * 1.7:g}s">
  <g class="sn" style="animation-duration:{fall_time}s" fill="#fff" opacity="{opacity}">
    <g id="s{number}">{flakes}</g>
    <use href="#s{number}" y="-{HEIGHT}"/>
  </g>
</g>
""")

    def draw_ground_and_gifts(self):
        self.shapes.append('<path fill="#c9dcf4" d="M0 366 Q150 344 330 362 T640 356 T840 350 V440 H0z"/>')

        self.shapes.append(draw_gift(556, 338, 40, 34, "#d9434a", "#ffe08a"))
        self.shapes.append(draw_gift(690, 344, 34, 28, "#e9b949", "#fff4d2"))
        self.shapes.append(draw_gift(728, 332, 30, 40, "#3d8fc4", "#eaf7ff"))

    def draw_terminal(self):
        left = WINDOW_X
        top = WINDOW_Y

        self.shapes.append(f"""
<rect x="{left}" y="{top}" width="{WINDOW_WIDTH}" height="{WINDOW_HEIGHT}" rx="11" fill="{WINDOW_COLOUR}" stroke="#33476e" stroke-width="1.4"/>
<path fill="#16223b" d="M{left + .7} {top + 30} V{top + 11} a10.3 10.3 0 0 1 10.3 -10.3 h{WINDOW_WIDTH - 22} a10.3 10.3 0 0 1 10.3 10.3 V{top + 30}z"/>
<circle cx="{left + 20}" cy="{top + 16}" r="5" fill="{RED}"/>
<circle cx="{left + 38}" cy="{top + 16}" r="5" fill="{GOLD}"/>
<circle cx="{left + 56}" cy="{top + 16}" r="5" fill="{GREEN}"/>
<text x="{left + WINDOW_WIDTH / 2}" y="{top + 21}" text-anchor="middle" font-size="13.5" fill="#8ea3c9">ayush@github ~</text>
""")

        if self.is_new_year:
            self.write_new_year_story()
        else:
            self.write_blackout_story()

        self.draw_window_snow()

    def write_blackout_story(self):
        before = self.bulbs_before
        after = self.bulbs_after

        self.type_command(1, "krknctl run christmas-lights-out", .1, .7, 3.0, 4.7)
        self.print_line(2, f"✗ {before}/{before} lights down", RED, 4.8)
        self.print_line(3, f"✓ {after}/{after} back up{self.new_bulb_text()}", "#5fe0a0", 9.0)
        self.type_command(4, "git checkout -b 2027", 9.7, 10.1, 11.6, 11.9)
        self.print_line(5, "Switched to a new branch '2027'", GOLD, 12.0)

    def write_new_year_story(self):
        before = self.bulbs_before
        after = self.bulbs_after
        day_of_year = (self.today - NEW_YEAR).days + 1

        self.type_command(1, "kubectl get bulbs", .1, .7, 2.2, 2.6)
        self.print_line(2, f"✗ {before - 1}/{before} lit, 1 flickering", RED, 2.7)
        self.type_command(3, f'git commit -m "fix: bulb {self.flickering_bulb + 1}"', 4.2, 4.6, 7.0, 7.4)
        self.print_line(4, f"✓ {after}/{after} lit{self.new_bulb_text()}", "#5fe0a0", 7.6)
        self.print_line(5, f"day {day_of_year} of 2027", GOLD, 8.6)

    def new_bulb_text(self):
        if self.new_bulb is None:
            return ""

        return ", 1 new bulb"

    def line_y(self, number):
        return WINDOW_Y + 60 + (number - 1) * 31

    def print_line(self, number, text, colour, appears):
        self.show_from(f"l{number}", appears)

        self.shapes.append(
            f'<g class="l{number}">'
            f'<text x="{TEXT_X}" y="{self.line_y(number)}" font-size="{TEXT_SIZE}" fill="{colour}" '
            f'textLength="{len(text) * LETTER_WIDTH:g}" xml:space="preserve">{text}</text>'
            "</g>"
        )

    def type_command(self, number, command, appears, start, end, cursor_off):
        letters = len(command)
        y = self.line_y(number)
        x = TEXT_X + 2 * LETTER_WIDTH
        distance = letters * LETTER_WIDTH
        one_letter_at_a_time = f"animation-timing-function:steps({letters},end)"

        self.show_from(f"l{number}", appears)

        # The whole command is already there. A cover in the window's colour
        # shrinks away from it, which looks like typing.
        self.animate(f"c{number}", [
            (0, "transform:scaleX(1)"),
            (start, f"transform:scaleX(1);{one_letter_at_a_time}"),
            (end, "transform:scaleX(0)"),
            (LOOP, "transform:scaleX(0)"),
        ])

        self.animate(f"u{number}", [
            (0, "transform:translateX(0);opacity:1"),
            (start, f"transform:translateX(0);opacity:1;{one_letter_at_a_time}"),
            (end, f"transform:translateX({distance:g}px);opacity:1"),
            (cursor_off, f"transform:translateX({distance:g}px);opacity:1"),
            (cursor_off + .05, f"transform:translateX({distance:g}px);opacity:0"),
            (LOOP, "transform:translateX(0);opacity:0"),
        ])

        self.shapes.append(
            f'<g class="l{number}">'
            f'<text x="{TEXT_X}" y="{y}" font-size="{TEXT_SIZE}" fill="#e8f0ff" '
            f'textLength="{(letters + 2) * LETTER_WIDTH:g}" xml:space="preserve">'
            f'<tspan fill="{GREEN}">$</tspan> {command}</text>'
            f'<rect class="c{number} cov" x="{x:g}" y="{y - 15}" width="{distance + 2:g}" height="21" '
            f'fill="{WINDOW_COLOUR}" transform="scale(0 1)"/>'
            f'<rect class="u{number}" x="{x:g}" y="{y - 14}" width="9" height="18" fill="#dce9ff" opacity="0"/>'
            "</g>"
        )

    def draw_window_snow(self):
        left = WINDOW_X
        right = WINDOW_X + WINDOW_WIDTH
        top = WINDOW_Y

        self.shapes.append(
            f'<path fill="#f4f9ff" d="M{left + 4} {top + 3} '
            f"Q{left + 10} {top - 9} {left + 52} {top - 8} "
            f"T{left + 130} {top - 5} T{left + 214} {top - 10} "
            f"T{left + 300} {top - 5} T{left + 372} {top - 9} "
            f"Q{right - 6} {top - 8} {right - 3} {top + 4} "
            f"Q{right - 30} {top + 1} {left + 300} {top + 2} "
            f'T{left + 130} {top + 2} T{left + 4} {top + 3}z"/>'
        )

    def draw_front_snow(self):
        self.shapes.append('<path fill="#eaf3ff" d="M0 384 Q90 366 210 379 T470 378 T700 372 T840 380 V440 H0z"/>')
        self.shapes.append('<path fill="#fff" d="M0 410 Q180 392 380 408 T840 400 V440 H0z"/>')

    def draw_name(self):
        self.shapes.append(f"""
<g>
  <text x="{WINDOW_X}" y="78" font-size="50" font-weight="700" fill="#fff" textLength="300" lengthAdjust="spacingAndGlyphs">Ayush Kumar</text>
  <text x="{WINDOW_X + 2}" y="112" font-size="21" fill="#bcd0f2">Developer and AI engineer</text>
</g>
""")

    def draw_clock(self):
        if not self.is_new_year:
            self.show_from("ny", 12.0)
            self.animate("ck", [
                (0, "opacity:1"),
                (11.95, "opacity:1"),
                (12.05, "opacity:0"),
                (21.4, "opacity:0"),
                (21.9, "opacity:1"),
                (LOOP, "opacity:1"),
            ])

        self.shapes.append("""
<g text-anchor="middle">
  <g class="ck" opacity="0">
    <text x="495" y="86" font-size="38" font-weight="700" fill="#bcd0f2">23:59</text>
    <text x="495" y="110" font-size="15" fill="#8ea3c9">31 Dec 2026</text>
  </g>
  <g class="ny">
    <text x="495" y="90" font-size="50" font-weight="700" fill="#ffd76a">2027</text>
    <text x="495" y="114" font-size="15.5" fill="#ffe9ae">happy new year</text>
  </g>
</g>
""")

    def title(self):
        if self.is_new_year:
            return (
                "A Christmas tree drawn as a git graph: a flickering bulb "
                "gets fixed and a new one is added for 2027"
            )

        return (
            "Lights out: a Christmas tree drawn as a git graph loses its lights, "
            "Santa brings a new bulb, and it checks out 2027"
        )

    def shared_css(self):
        return [
            "text{font-family:ui-monospace,'JetBrains Mono',SFMono-Regular,Consolas,Menlo,monospace}",
            ".cov{transform-box:fill-box;transform-origin:100% 50%}",
            f"@keyframes sn{{to{{transform:translateY({HEIGHT}px)}}}}",
            ".sn{animation:sn linear infinite}",
            "@keyframes sw{to{transform:translateX(16px)}}",
            ".sw{animation:sw ease-in-out infinite alternate}",
            "@keyframes tw{50%{opacity:.25}}",
            ".tw{animation:tw 2.8s ease-in-out infinite}",
            "@media(prefers-reduced-motion:reduce){*{animation:none!important}}",
        ]

    def to_svg(self):
        # Same seed every time, so the stars stay put from day to day.
        random.seed(27)

        # Back to front. Santa comes before the tree and the terminal so that
        # both of them can hide him.
        self.draw_sky()
        self.draw_fireworks()
        self.draw_santa()
        self.draw_tree()
        self.draw_snowfall()
        self.draw_ground_and_gifts()
        self.draw_terminal()
        self.draw_front_snow()
        self.draw_name()
        self.draw_clock()

        title = self.title()
        css = "\n".join(self.css + self.shared_css())
        shapes = "\n".join(self.shapes)

        return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" width="{WIDTH}" height="{HEIGHT}" role="img" aria-label="{title}">
<title>{title}</title>
<style>
{css}
</style>
<defs>
  <linearGradient id="sky" x2="0" y2="1">
    <stop stop-color="#0a1230"/>
    <stop offset=".8" stop-color="#27457a"/>
  </linearGradient>
  <radialGradient id="glow">
    <stop stop-color="#ffe28a" stop-opacity=".75"/>
    <stop offset="1" stop-color="#ffe28a" stop-opacity="0"/>
  </radialGradient>
  <clipPath id="card">
    <rect width="{WIDTH}" height="{HEIGHT}" rx="14"/>
  </clipPath>
</defs>
<g clip-path="url(#card)">
{shapes}
</g>
</svg>
"""


def build(today):
    svg = Banner(today).to_svg()

    xml.dom.minidom.parseString(svg.encode())

    # GitHub won't run scripts or load outside files in a README image.
    # The one allowed "http" is the SVG namespace.
    assert "<script" not in svg
    assert svg.count("http") == 1

    return svg


def check():
    for days_later in range(40):
        today = FIRST_DAY + timedelta(days=days_later)
        svg = build(today)

        bulbs = STARTING_BULBS + min(days_later + 1, len(EXTRA_BULBS))
        has_santa = 'class="sl"' in svg
        has_fireworks = 'class="f0"' in svg

        assert f"{bulbs}/{bulbs}" in svg, today
        assert has_santa == (today < NEW_YEAR), today
        assert has_fireworks == (today <= LAST_FIREWORKS), today

    print("40 days ok")


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)

    if sys.argv[1] == "check":
        check()
        return

    today = date.today()
    if len(sys.argv) > 2:
        today = date.fromisoformat(sys.argv[2])

    with open(sys.argv[1], "w", encoding="utf-8", newline="\n") as file:
        file.write(build(today))


if __name__ == "__main__":
    main()
