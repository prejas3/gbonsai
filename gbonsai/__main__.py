import curses
import time
import sys
from gbonsai.pot import draw_fancy_pot
from gbonsai.tree import Tree
from gbonsai.config import get_config, open_config_editor

def run_animation(stdscr, config):
    """Główna pętla animacji, używająca wczytanej konfiguracji."""
    curses.curs_set(0)
    stdscr.nodelay(True)

    curses.start_color()
    curses.use_default_colors()
    curses.init_pair(1, curses.COLOR_GREEN, -1)
    curses.init_pair(2, 22, -1)
    curses.init_pair(3, curses.COLOR_YELLOW, -1)
    curses.init_pair(4, 130, -1)

    max_y, max_x = stdscr.getmaxyx()
    center_x = max_x // 2

    tree = Tree()

    if not tree.trunk_path:
        tree.reset(center_x, max_y)  # seed pobierze sam z configu

    while True:
        stdscr.clear()
        max_y, max_x = stdscr.getmaxyx()
        center_x = max_x // 2

        draw_fancy_pot(stdscr, center_x, max_y)
        tree.draw(stdscr)
        info_str = f"Wiek: {tree.age}/{tree.MAX_AGE} | Seed: {tree.seed}"
        stdscr.addstr(0, 1, info_str)
        stdscr.refresh()

        tree.grow(center_x, max_x, max_y)
        time.sleep(tree.growth_speed)  # <-- odczyt z Tree, nie lokalnie

        try:
            key = stdscr.getkey()
            if key.lower() == 'q':
                tree.save()
                break
            if key.lower() == 'r':
                tree.reset(center_x, max_y)
        except:
            pass

def run():
    """Główny punkt wejścia programu - obsługuje argumenty CLI."""
    if "-c" in sys.argv or "--config" in sys.argv:
        config = get_config()
        from gbonsai.config import CONFIG_PATH
        print(f"Otwieram plik konfiguracyjny: {CONFIG_PATH}")
        open_config_editor()
    else:
        config = get_config()
        curses.wrapper(run_animation, config)

if __name__ == "__main__":
    run()
