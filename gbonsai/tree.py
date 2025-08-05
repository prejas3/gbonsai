# gbonsai/tree.py

import random
import json
import os
import curses
from gbonsai.segments import Segment
from gbonsai.branch import Branch
from gbonsai.config import get_config

class Tree:
    """Główna klasa zarządzająca całym drzewem, jego stanem i wzrostem."""

    # ZMIANA: Dodano maksymalny wiek
    MAX_AGE = 180

    GROWTH_STAGES = [
        {"age_max": 15, "trunk_width": 1, "char_left": "│", "char_right": "│"},
        {"age_max": 25, "trunk_width": 2, "char_left": "┃", "char_right": "┃"},
        {"age_max": 40, "trunk_width": 3, "char_left": "|", "char_right": "|"},
        {"age_max": 60, "trunk_width": 4, "char_left": "║", "char_right": "║"},
        {"age_max": 80, "trunk_width": 5, "char_left": "┃", "char_right": "┃"},
        {"age_max": 100,"trunk_width": 6, "char_left": "(", "char_right": ")"},
        {"age_max": 150,"trunk_width": 7, "char_left": "{", "char_right": "}"},
        {"age_max": 9999,"trunk_width": 8, "char_left": "[", "char_right": "]"},
    ]
    BRANCH_PARAMS = {
        "branch_prob": 0.12, "leaf_prob": 0.4,
        "branch_len_min": 10, "branch_len_max": 45,
        "sub_branch_prob": 0.08
    }
    # ZMIANA: Nowe, bardziej precyzyjne parametry wzrostu pnia
    TRUNK_PARAMS = {
        "first_bend_age": 3,           # W jakim wieku ma nastąpić pierwszy zwrot
        "target_change_interval_min": 10, # Jak często (minimum) ma następować zmiana kierunku
        "target_change_interval_max": 15,# Jak często (maksimum)
        "target_bend_range": 2.5,
        "momentum_smoothing": 0.2
    }

    def __init__(self):
        config = get_config()
        self.MAX_AGE = int(config['bonsai'].get('max_age', '180'))
        self.growth_speed = float(config['bonsai'].get('growth_speed', '0.1'))

        self.filename = os.path.expanduser("~/.gbonsai.json")
        self.trunk, self.branches, self.age = [], [], 0
        self.seed = None
        self.trunk_path = []
        self.trunk_momentum = 0.0
        self.target_momentum = 0.0
        self.target_countdown = 0
        self.has_triggered_first_bend = False
        self.load()


    def get_stage_params_for_age(self, age):
        for stage in self.GROWTH_STAGES:
            if age <= stage["age_max"]: return stage
        return self.GROWTH_STAGES[-1]

    def reset(self, center_x, max_y, seed=None):
        self.trunk, self.branches, self.age = [], [], 0

        if seed is None or seed == "random":
            self.seed = random.randint(0, 1_000_000)
        else:
            try:
                self.seed = int(seed)
            except ValueError:
                self.seed = random.randint(0, 1_000_000)

        random.seed(self.seed)

        self.trunk_path = [(center_x, max_y - 5)]
        self.trunk_momentum = 0.0
        self.target_momentum = random.uniform(-1.5, 1.5)
        self.target_countdown = self.TRUNK_PARAMS["first_bend_age"]
        self.has_triggered_first_bend = False

    def grow(self, center_x, max_x, max_y):
        # ZMIANA: Logika końca życia i automatycznego resetu
        if self.age >= self.MAX_AGE:
            self.reset(center_x, max_y)
            return

        if not self.trunk_path: self.reset(center_x, max_y); return
        self.age += 1
        age_to_height_ratio = 2
        target_height = self.age // age_to_height_ratio

        if len(self.trunk_path) <= target_height and self.trunk_path[-1][1] > 3:
            last_x, last_y = self.trunk_path[-1]

            # ZMIANA: Ulepszona logika wyznaczania nowego celu
            self.target_countdown -= 1
            if self.target_countdown <= 0:
                self.target_momentum = random.uniform(-self.TRUNK_PARAMS["target_bend_range"], self.TRUNK_PARAMS["target_bend_range"])

                # Ustaw odliczanie do następnej zmiany celu
                min_interval = self.TRUNK_PARAMS["target_change_interval_min"]
                max_interval = self.TRUNK_PARAMS["target_change_interval_max"]
                self.target_countdown = random.randint(min_interval, max_interval)

            smoothing = self.TRUNK_PARAMS["momentum_smoothing"]
            self.trunk_momentum += (self.target_momentum - self.trunk_momentum) * smoothing
            dx = int(round(self.trunk_momentum))
            dy = -1

            new_x, new_y = last_x + dx, last_y + dy
            new_x = max(3, min(max_x - 3, new_x))
            self.trunk_path.append((new_x, new_y))

        self.rebuild_trunk()
        self.grow_branches()

    def rebuild_trunk(self):
        self.trunk = []
        height = len(self.trunk_path)
        if height == 0: return
        for i, (path_x, path_y) in enumerate(self.trunk_path):
            age_ratio = (height - i) / height
            segment_age = int(self.age * age_ratio)
            params = self.get_stage_params_for_age(segment_age)
            width, offset = params.get("trunk_width", 1), -(params.get("trunk_width", 1) // 2)
            l_char, r_char = params["char_left"], params["char_right"]
            color = curses.color_pair(4) if age_ratio > 0.5 else curses.color_pair(3)
            if width <= 2:
                for j in range(width): self.trunk.append(Segment(path_x + offset + j, path_y, l_char, color=color))
            else:
                self.trunk.append(Segment(path_x + offset, path_y, l_char, color=color))
                self.trunk.append(Segment(path_x + offset + width - 1, path_y, r_char, color=color))

    def grow_branches(self):
        if random.random() < self.BRANCH_PARAMS["branch_prob"] and len(self.trunk_path) > 10:
            index = random.randint(len(self.trunk_path) // 2, len(self.trunk_path) - 1)
            branch_x, branch_y = self.trunk_path[index]
            side = random.choice(["left", "right"])
            min_len, max_len = self.BRANCH_PARAMS["branch_len_min"], self.BRANCH_PARAMS["branch_len_max"]
            self.branches.append(Branch(branch_x, branch_y, side, max_depth=random.randint(min_len, max_len)))
        for branch in self.branches: branch.grow(self.BRANCH_PARAMS)

    def draw(self, stdscr):
        drawn = set()
        for seg in self.trunk:
            if (seg.y, seg.x) not in drawn:
                try: stdscr.addstr(seg.y, seg.x, seg.char, seg.color); drawn.add((seg.y, seg.x))
                except: pass
        for branch in self.branches: branch.draw(stdscr)

    def to_dict(self):
        return {
            "age": self.age, "seed": self.seed, "trunk_path": self.trunk_path,
            "branches": [b.to_dict() for b in self.branches], "random_state": random.getstate(),
            "trunk_momentum": self.trunk_momentum, "target_momentum": self.target_momentum,
            "target_countdown": self.target_countdown, # Zapisujemy odliczanie
        }

    def save(self):
        try:
            with open(self.filename, 'w') as f: json.dump(self.to_dict(), f, indent=2)
        except: pass

    def load(self):
        if not os.path.exists(self.filename): return
        try:
            with open(self.filename, 'r') as f: data = json.load(f)
            self.age = data["age"]
            self.seed = data["seed"]
            self.trunk_path = data.get("trunk_path", [])
            if not self.trunk_path: return
            if "random_state" in data: random.setstate(tuple(data["random_state"]))
            self.branches = [Branch.from_dict(b) for b in data.get("branches", [])]
            self.trunk_momentum = data.get("trunk_momentum", 0.0)
            self.target_momentum = data.get("target_momentum", 0.0)
            self.target_countdown = data.get("target_countdown", 0) # Wczytujemy odliczanie
        except:
            self.trunk_path = []
