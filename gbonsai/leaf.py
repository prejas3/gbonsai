# gbonsai/leaf.py

import random
from gbonsai.segments import Segment

class Leaf:
    """Klasa odpowiedzialna za generowanie liści."""

    @staticmethod
    def grow_cluster(x, y, bias=0):
        """
        ZMIANA: Tworzy owalną "chmurę" liści wokół centralnego punktu (x, y),
        a nie tylko linię nad gałęzią.
        """
        leaves = []
        # Zwiększamy liczbę liści, aby klastry były gęstsze
        count = random.randint(10, 18)

        for _ in range(count):
            # Generuj losowe przesunięcia od centralnego punktu,
            # tworząc kształt elipsy (szerszej niż wyższej).
            offset_x = random.randint(-4, 4) + bias
            offset_y = random.randint(-1, 1)

            leaf_char = random.choice(['&', '♣', '✿']) # Dodajemy trochę różnorodności w znakach liści

            # Tworzymy segment liścia w nowym, losowym miejscu
            leaf = Segment(x + offset_x, y + offset_y, leaf_char, depth=99)

            # Dajemy szansę, że liść faktycznie "wyrośnie"
            if random.random() < 0.85:
                leaves.append(leaf)
        return leaves
