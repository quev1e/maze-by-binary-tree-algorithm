import random
import unittest
from maze import Maze, MazeCell, create_maze_by_binary_tree, solve_maze_by_bfs


def cells_list(maze):
    """Возвращает список всех ячеек лабиринта."""
    return list(maze.cells.values())


def wall_open(cell, other):
    """
    Проверяет, открыта ли стена со стороны cell в сторону other.
    Возвращает True, если проход есть.
    """
    is_neighbour, dx, dy = cell.is_neighbour(other)

    if not is_neighbour:
        return False

    if dx == 1:
        return cell.left == 1
    if dx == -1:
        return cell.right == 1
    if dy == 1:
        return cell.up == 1
    if dy == -1:
        return cell.down == 1

    return False


def has_passage(cell1, cell2):
    """
    Проверяет, есть ли проход между двумя соседними ячейками
    с обеих сторон.
    """
    return wall_open(cell1, cell2) and wall_open(cell2, cell1)


def build_adjacency(maze):
    """Строит список смежности по проходам лабиринта."""
    cells = cells_list(maze)
    adj = {cell.coords: [] for cell in cells}

    for i, first in enumerate(cells):
        for second in cells[i + 1:]:
            if has_passage(first, second):
                adj[first.coords].append(second.coords)
                adj[second.coords].append(first.coords)

    return adj


def count_passages(maze):
    """Считает количество проходов между ячейками."""
    cells = cells_list(maze)
    total = 0

    for i, first in enumerate(cells):
        for second in cells[i + 1:]:
            if has_passage(first, second):
                total += 1

    return total


def reachable_coords(maze, start=(0, 0)):
    """Возвращает множество координат, достижимых из start."""
    adj = build_adjacency(maze)
    visited = {start}
    stack = [start]

    while stack:
        current = stack.pop()
        for neighbour in adj[current]:
            if neighbour not in visited:
                visited.add(neighbour)
                stack.append(neighbour)

    return visited


class TestMazeGeneration(unittest.TestCase):

    def test_returns_maze_with_requested_size(self):
        """Генератор возвращает лабиринт нужного размера."""
        for height, width in [(1, 1), (2, 2), (5, 4), (10, 7)]:
            maze = create_maze_by_binary_tree(height, width)

            self.assertIsInstance(maze, Maze)
            self.assertEqual(maze.height, height)
            self.assertEqual(maze.width, width)
            self.assertEqual(len(maze.cells), height * width)

    def test_all_cells_are_initialized(self):
        """Все ячейки созданы и имеют правильные координаты."""
        maze = create_maze_by_binary_tree(4, 6)

        for coords, cell in maze.cells.items():
            self.assertIsNotNone(cell)
            self.assertIsInstance(cell, MazeCell)
            self.assertEqual(cell.coords, coords)

    def test_wall_values_are_binary(self):
        """Каждая стена имеет значение 0 или 1."""
        maze = create_maze_by_binary_tree(5, 5)

        for cell in cells_list(maze):
            for wall in (cell.up, cell.right, cell.down, cell.left):
                self.assertIn(wall, (0, 1))

    def test_walls_are_consistent_between_neighbours(self):
        """Если у одной ячейки стена открыта, у соседа она тоже открыта."""
        maze = create_maze_by_binary_tree(5, 6)
        cells = cells_list(maze)

        for i, first in enumerate(cells):
            for second in cells[i + 1:]:
                is_neighbour, _, _ = first.is_neighbour(second)
                if not is_neighbour:
                    continue

                self.assertEqual(
                    wall_open(first, second),
                    wall_open(second, first),
                    msg=f"Несогласованные стены между {first.coords} и {second.coords}"
                )

    def test_maze_is_connected(self):
        """Из стартовой ячейки достижимы все ячейки лабиринта."""
        maze = create_maze_by_binary_tree(6, 8)

        visited = reachable_coords(maze, start=(0, 0))

        self.assertEqual(
            visited,
            set(maze.cells.keys()),
            msg="Лабиринт не связный: не все ячейки достижимы"
        )

    def test_maze_has_no_cycles(self):
        """В лабиринте ровно N - 1 проход, значит циклов нет."""
        maze = create_maze_by_binary_tree(5, 7)
        cells_count = maze.height * maze.width

        self.assertEqual(count_passages(maze), cells_count - 1)

    def test_no_isolated_cells(self):
        """В лабиринте больше одной ячейки нет изолированных клеток."""
        maze = create_maze_by_binary_tree(4, 5)
        adj = build_adjacency(maze)

        for coords, neighbours in adj.items():
            self.assertGreaterEqual(
                len(neighbours), 1,
                msg=f"Ячейка {coords} изолирована"
            )

    def test_same_seed_gives_same_maze(self):
        """При одинаковом seed лабиринты совпадают."""
        random.seed(12345)
        maze1 = create_maze_by_binary_tree(5, 6)

        random.seed(12345)
        maze2 = create_maze_by_binary_tree(5, 6)

        for coords in maze1.cells:
            cell1 = maze1.cells[coords]
            cell2 = maze2.cells[coords]

            self.assertEqual(cell1.up, cell2.up)
            self.assertEqual(cell1.right, cell2.right)
            self.assertEqual(cell1.down, cell2.down)
            self.assertEqual(cell1.left, cell2.left)

    def test_different_seeds_usually_give_different_mazes(self):
        """При разных seed лабиринты, как правило, различаются."""
        random.seed(1)
        maze1 = create_maze_by_binary_tree(6, 6)

        random.seed(2)
        maze2 = create_maze_by_binary_tree(6, 6)

        walls1 = [
            (cell.up, cell.right, cell.down, cell.left)
            for cell in cells_list(maze1)
        ]
        walls2 = [
            (cell.up, cell.right, cell.down, cell.left)
            for cell in cells_list(maze2)
        ]

        self.assertNotEqual(walls1, walls2)

    def test_small_mazes(self):
        """Генератор корректно работает на маленьких лабиринтах."""
        for height, width in [(1, 1), (1, 2), (2, 1), (2, 2), (3, 3)]:
            maze = create_maze_by_binary_tree(height, width)

            self.assertEqual(len(maze.cells), height * width)

            if height * width == 1:
                continue

            visited = reachable_coords(maze)
            self.assertEqual(visited, set(maze.cells.keys()))

    def test_single_cell_maze_has_no_passages(self):
        """Лабиринт 1x1 не содержит проходов."""
        maze = create_maze_by_binary_tree(1, 1)

        self.assertEqual(count_passages(maze), 0)


def build_empty_maze(height, width):
    """Создаёт лабиринт без проходов, то есть все стены закрыты."""
    maze = Maze(height, width)

    for y in range(height):
        for x in range(width):
            maze.append_cell(MazeCell((0, 0, 0, 0), (x, y)))

    return maze


def connect(maze, coords1, coords2):
    """Открывает проход между двумя соседними клетками."""
    maze.remove_wall(maze.cells[coords1], maze.cells[coords2])


def as_coords(path):
    """
    Приводит путь к списку координат.
    Поддерживает как MazeCell, так и кортежи координат.
    """
    if path is None:
        return None

    result = []

    for item in path:
        if isinstance(item, MazeCell):
            result.append(item.coords)
        else:
            result.append(tuple(item))

    return result


def passage_open(maze, coords1, coords2):
    """Проверяет, что между двумя соседними клетками есть проход."""
    cell1 = maze.cells[coords1]
    cell2 = maze.cells[coords2]

    is_neighbour, dx, dy = cell1.is_neighbour(cell2)

    if not is_neighbour:
        return False

    if dx == 1:
        return cell1.left == 1 and cell2.right == 1
    if dx == -1:
        return cell1.right == 1 and cell2.left == 1
    if dy == 1:
        return cell1.up == 1 and cell2.down == 1
    if dy == -1:
        return cell1.down == 1 and cell2.up == 1

    return False


class TestMazeSolver(unittest.TestCase):

    def assert_valid_path(self, maze, path, start, finish):
        """Проверяет, что путь корректен."""
        coords = as_coords(path)

        self.assertIsNotNone(coords, "Путь не найден, хотя должен существовать")
        self.assertGreaterEqual(len(coords), 1, "Путь пустой")

        self.assertEqual(coords[0], start.coords, "Путь не начинается со старта")
        self.assertEqual(coords[-1], finish.coords, "Путь не заканчивается на финише")

        self.assertEqual(
            len(coords),
            len(set(coords)),
            "Путь содержит повторяющиеся клетки"
        )

        for first, second in zip(coords, coords[1:]):
            distance = abs(first[0] - second[0]) + abs(first[1] - second[1])

            self.assertEqual(
                distance,
                1,
                f"Клетки {first} и {second} не являются соседними"
            )

            self.assertTrue(
                passage_open(maze, first, second),
                f"Между {first} и {second} нет прохода"
            )

    def test_straight_corridor(self):
        """BFS находит единственный путь в прямом коридоре."""
        maze = build_empty_maze(1, 5)

        for x in range(4):
            connect(maze, (x, 0), (x + 1, 0))

        start = maze.cells[(0, 0)]
        finish = maze.cells[(4, 0)]

        path = solve_maze_by_bfs(maze, start, finish)

        self.assertEqual(
            as_coords(path),
            [(0, 0), (1, 0), (2, 0), (3, 0), (4, 0)]
        )

    def test_vertical_corridor(self):
        """BFS работает и для вертикального коридора."""
        maze = build_empty_maze(5, 1)

        for y in range(4):
            connect(maze, (0, y), (0, y + 1))

        start = maze.cells[(0, 0)]
        finish = maze.cells[(0, 4)]

        path = solve_maze_by_bfs(maze, start, finish)

        self.assertEqual(
            as_coords(path),
            [(0, 0), (0, 1), (0, 2), (0, 3), (0, 4)]
        )

    def test_l_shaped_path(self):
        """BFS проходит по L-образному маршруту."""
        maze = build_empty_maze(3, 3)

        connect(maze, (0, 0), (1, 0))
        connect(maze, (1, 0), (1, 1))
        connect(maze, (1, 1), (1, 2))
        connect(maze, (1, 2), (2, 2))

        start = maze.cells[(0, 0)]
        finish = maze.cells[(2, 2)]

        path = solve_maze_by_bfs(maze, start, finish)

        self.assertEqual(
            as_coords(path),
            [(0, 0), (1, 0), (1, 1), (1, 2), (2, 2)]
        )

    def test_start_equals_finish(self):
        """Если старт совпадает с финишем, путь состоит из одной клетки."""
        maze = build_empty_maze(2, 2)

        start = maze.cells[(0, 0)]
        finish = maze.cells[(0, 0)]

        path = solve_maze_by_bfs(maze, start, finish)

        self.assertEqual(as_coords(path), [(0, 0)])

    def test_no_path(self):
        """Если пути нет, возвращается None или пустой список."""
        maze = build_empty_maze(2, 2)

        start = maze.cells[(0, 0)]
        finish = maze.cells[(1, 1)]

        path = solve_maze_by_bfs(maze, start, finish)

        self.assertTrue(
            path is None or path == [],
            "Ожидался None или пустой список при отсутствии пути"
        )

    def test_bfs_chooses_shortest_path(self):
        """
        При наличии короткого и длинного маршрута
        BFS должен выбрать короткий.
        """
        maze = build_empty_maze(3, 3)

        # Короткий путь:
        # (0,0) -> (1,0) -> (2,0) -> (2,1) -> (2,2)
        connect(maze, (0, 0), (1, 0))
        connect(maze, (1, 0), (2, 0))
        connect(maze, (2, 0), (2, 1))
        connect(maze, (2, 1), (2, 2))

        # Длинный обход:
        # (0,0) -> (0,1) -> (0,2) -> (1,2) -> (1,1) -> (2,1)
        connect(maze, (0, 0), (0, 1))
        connect(maze, (0, 1), (0, 2))
        connect(maze, (0, 2), (1, 2))
        connect(maze, (1, 2), (1, 1))
        connect(maze, (1, 1), (2, 1))

        start = maze.cells[(0, 0)]
        finish = maze.cells[(2, 2)]

        path = solve_maze_by_bfs(maze, start, finish)
        coords = as_coords(path)

        self.assertIsNotNone(coords)
        self.assertEqual(len(coords), 5, "BFS выбрал не кратчайший путь")

        self.assertEqual(
            coords,
            [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2)]
        )

    def test_path_is_valid_on_manual_maze(self):
        """Путь проходит только через открытые проходы."""
        maze = build_empty_maze(4, 4)

        connect(maze, (0, 0), (0, 1))
        connect(maze, (0, 1), (1, 1))
        connect(maze, (1, 1), (1, 2))
        connect(maze, (1, 2), (2, 2))
        connect(maze, (2, 2), (2, 3))
        connect(maze, (2, 3), (3, 3))

        start = maze.cells[(0, 0)]
        finish = maze.cells[(3, 3)]

        path = solve_maze_by_bfs(maze, start, finish)

        self.assert_valid_path(maze, path, start, finish)

    def test_solver_on_generated_mazes(self):
        """BFS находит корректный путь в сгенерированных лабиринтах."""
        for seed in (1, 2, 3, 42):
            with self.subTest(seed=seed):
                random.seed(seed)
                maze = create_maze_by_binary_tree(6, 8)

                start = maze.cells[(0, 0)]
                finish = maze.cells[(maze.width - 1, maze.height - 1)]

                path = solve_maze_by_bfs(maze, start, finish)

                self.assert_valid_path(maze, path, start, finish)

    def test_solver_does_not_revisit_cells(self):
        """BFS не должен возвращать путь с повторяющимися клетками."""
        random.seed(7)
        maze = create_maze_by_binary_tree(10, 10)

        start = maze.cells[(0, 0)]
        finish = maze.cells[(maze.width - 1, maze.height - 1)]

        path = solve_maze_by_bfs(maze, start, finish)
        coords = as_coords(path)

        self.assertIsNotNone(coords)
        self.assertEqual(len(coords), len(set(coords)))



if __name__ == "__main__":
    unittest.main()