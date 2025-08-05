# gbonsai/pot.py

def draw_fancy_pot(stdscr, center_x, max_y):
    """Rysuje predefiniowaną, estetyczną doniczkę na dole ekranu."""
    pot = [
        r"    ╞════════════════════════════╡    ",
        r"     \‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾/      ",
        r"      \. . . . . . . . . . . . . /       ",
        r"       \________________________/        ",
    ]
    # Rysujemy doniczkę od dołu, aby była na stałej pozycji
    for i, line in enumerate(reversed(pot)):
        # Upewniamy się, że rysujemy w granicach ekranu
        if max_y - 1 - i >= 0:
            try:
                stdscr.addstr(max_y - 1 - i, center_x - len(line) // 2, line)
            except:
                pass # Ignoruj błędy, jeśli terminal jest za mały
