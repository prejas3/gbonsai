# gbonsai/branch.py

import random
import curses
from gbonsai.segments import Segment
from gbonsai.leaf import Leaf

class Branch:
    """Reprezentuje gałąź, która może mieć grubość."""

    # ZMIANA: Proste etapy grubości dla gałęzi
    THICKNESS_STAGES = [
        {"len_max": 15, "width": 1}, # Pierwsze 15 segmentów ma grubość 1
        {"len_max": 30, "width": 2}, # Do 30 segmentu ma grubość 2
        {"len_max": 999, "width": 3}  # Powyżej ma grubość 3
    ]

    def __init__(self, x, y, direction, max_depth=50):
        start_char = "╱" if direction == "right" else "╲"
        self.segments = [Segment(x, y, start_char, depth=1)]
        self.direction = direction
        self.max_depth = max_depth

    def get_thickness_for_len(self, length):
        """Zwraca grubość gałęzi na podstawie jej 'wieku' (długości)."""
        for stage in self.THICKNESS_STAGES:
            if length <= stage["len_max"]:
                return stage["width"]
        return self.THICKNESS_STAGES[-1]["width"]

    def grow(self, params):
        """Logika wzrostu gałęzi (wydłużania jej ścieżki)."""
        if len(self.segments) >= self.max_depth:
            return

        last = self.segments[-1]
        dx = 1 if self.direction == "right" else -1
        dy = random.choices([0, -1], weights=[0.8, 0.2])[0]

        char = "─"
        if dy != 0: char = "╱" if self.direction == "right" else "╲"
        else: char = random.choice(["─", "~", "_"])

        new_seg = Segment(last.x + dx, last.y + dy, char, depth=1)

        if new_seg.y < 3: return

        # ZMIANA: Liście rosną teraz w chmurach wokół segmentów
        if random.random() < params.get("leaf_prob", 0.5):
            new_seg.children.extend(Leaf.grow_cluster(new_seg.x, new_seg.y, bias=dx))

        self.segments.append(new_seg)

    def draw(self, stdscr):
        """ZMIANA: Całkowicie nowa logika rysowania z grubością."""
        leaf_color_1 = curses.color_pair(1)
        leaf_color_2 = curses.color_pair(2)
        branch_color = curses.color_pair(3)
        drawn = set()

        # Rysuj grube gałęzie
        for i, seg in enumerate(reversed(self.segments)):
            # Grubość zależy od tego, jak blisko pnia jest segment
            # (odwrócona pętla, więc `i` rośnie od końca gałęzi)
            thickness = self.get_thickness_for_len(len(self.segments) - i)
            offset = -(thickness // 2)

            # Rysuj pionową linię w miejscu segmentu
            for j in range(thickness):
                coord = (seg.y + offset + j, seg.x)
                if coord not in drawn:
                    try:
                        stdscr.addstr(coord[0], coord[1], seg.char, branch_color)
                        drawn.add(coord)
                    except: pass

        # Rysuj liście nad gałęziami
        for seg in self.segments:
            for child in seg.children:
                coord = (child.y, child.x)
                if coord not in drawn:
                    try:
                        # Losowy kolor liścia
                        color = random.choice([leaf_color_1, leaf_color_2])
                        stdscr.addstr(child.y, child.x, child.char, color)
                        drawn.add(coord)
                    except: pass

    def to_dict(self):
        return {
            "type": "Branch", "segments": [s.to_dict() for s in self.segments],
            "direction": self.direction, "max_depth": self.max_depth,
        }

    @staticmethod
    def from_dict(data):
        branch = Branch(x=0, y=0, direction=data['direction'], max_depth=data['max_depth'])
        branch.segments = [Segment.from_dict(s) for s in data['segments']]
        return branch
