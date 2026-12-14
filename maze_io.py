"""Ввод и вывод лабиринта с текстовыми форматами"""

from maze import solve_maze_by_bfs, Maze, MazeCell


def show_route(maze, length: bool):
    """
    Выводит путь прохождения
    лабиринта в читаемом виде
    """

    route = solve_maze_by_bfs(maze)

    if not route:
        print("В лабиринте нет пути")
        return

    x, y = route[0].coords
    string = f'({x}, {y})'

    for cell in route[1:]:
        x, y = cell.coords
        string += f' -> ({x}, {y})'

    print(string)

    if length:
        print(len(route) - 1)


def save_to_text(maze, filename):
    """
    Сохраняет лабиринт в
    виде текстового файла
    """

    start = (0, 0)
    finish = (maze.width - 1, maze.height - 1)


    with open(filename, 'w', encoding='utf-8') as f:
        f.write(f'height={maze.height}\n')
        f.write(f'width={maze.width}\n')

        f.write(f'start={start[0]},{start[1]}\n')
        f.write(f'finish={finish[0]},{finish[1]}\n')

        for coords, cell in maze.cells.items():

            cell_string = f'cell={coords[0]},{coords[1]} '
            ways_string = f'up={cell.up} right={cell.right} down={cell.down} left={cell.left}\n'
            f.write(cell_string + ways_string)


def load_from_text(file: str):
    """
    Воссоздаёт лабиринт по
    данным из файла
    """
    try:
        with open(file, 'r', encoding='utf-8') as f:
            maze_data = dict(f.readline().strip().split('=') for _ in range(4))

            # Данные о лабиринте
            height = int(maze_data['height'])
            width = int(maze_data['width'])
            start = tuple(map(int, maze_data['start'].split(',')))
            finish = tuple(map(int, maze_data['finish'].split(',')))

            if len(start) != 2 or len(finish) != 2:
                raise ValueError("Координаты start и finish должны содержать ровно два числа")

            maze = Maze(height=height, width=width)

            # Ячейки лабиринта
            for string_num, string in enumerate(f, start=5):

                if not string:
                    continue

                try:
                    cell_data = dict(line.split('=') for line in string.strip().split(' '))
                    coords = tuple(map(int, cell_data['cell'].split(',')))

                    if len(coords) != 2:
                        raise ValueError("координаты клетки должны содержать 2 числа")

                    ways = tuple(int(cell_data[dir]) for dir in ('up', 'right', 'down', 'left'))

                    cell = MazeCell(ways, coords)
                    maze.append_cell(cell)

                except KeyError as e:
                    print(f"Ошибка формата в строке {string_num}: отсутствует параметр {e}.")
                    return None
                except ValueError as e:
                    print(f"Ошибка данных в строке {string_num} ('{string}'): {e}.")
                    return None

        return maze

    except FileNotFoundError:
        print(f"Ошибка: файл '{file}' не найден.")
    except UnicodeDecodeError:
        print("Ошибка: неверная кодировка файла (ожидается UTF-8).")
    except KeyError as e:
        print(f"Ошибка формата: в заголовке отсутствует обязательный параметр {e}.")
    except ValueError as e:
        print(f"Ошибка данных в заголовке файла: {e}.")

    return None
