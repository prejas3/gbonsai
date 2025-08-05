# gbonsai/segments.py

class Segment:
    """Reprezentuje pojedynczy segment drzewa, gałęzi lub liścia."""
    def __init__(self, x, y, char, depth=0, color=None): # ZMIANA
        self.x = x
        self.y = y
        self.char = char
        self.depth = depth
        self.children = []
        self.color = color # ZMIANA

    def to_dict(self):
        """Konwertuje segment i jego dzieci do formatu słownika."""
        d = { 'x': self.x, 'y': self.y, 'char': self.char, 'depth': self.depth,
              'children': [child.to_dict() for child in self.children] }
        # Koloru nie trzeba zapisywać, jest dynamicznie nadawany
        return d

    @staticmethod
    def from_dict(data):
        """Tworzy segment na podstawie danych ze słownika."""
        segment = Segment(data['x'], data['y'], data['char'], data['depth'])
        segment.children = [Segment.from_dict(child_data) for child_data in data.get('children', [])]
        return segment
