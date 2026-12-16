"""Построение и решение лабиринта"""
from random import randint
from collections import deque


class MazeCell:
    """
    Одна клетка лабиринта, имеющая
    стенки и проход в другую клетку
    """

    def __init__(self, ways, coords):
        self.up, self.right, self.down, self.left = ways
        self.coords = coords

        #  ^
        # -|------->
        #  |


    def is_neighbour(self, cell):
        """
        Проверяет, соседняя ли ячейка к данной
        """

        other_coords = cell.coords

        dx = self.coords[0] - other_coords[0]
        dy = self.coords[1] - other_coords[1]

        return (abs(dx) + abs(dy) == 1, dx, dy)


class Maze:
    """
    Лабиринт размером m*n ячеек
    """

    def __init__(self, height, width):

        self.height = height
        self.width = width
        self.cells = {(x, y): None for x in range(width) for y in range(height)}


    def append_cell(self, cell):
        """
        Добавляет ячейку в словарь ячеек
        """

        self.cells[cell.coords] = cell


    def get_neighbour_cell(self, cell, direction):
        """
        Получаем для ячейки соседнюю 
        ячейку по направлению
        """

        vert = hor = 0

        match direction:
            case 'up':
                vert = -1
            case 'right':
                hor = 1
            case 'down':
                vert = 1
            case 'left':
                hor = -1
            case _:
                raise ValueError('Неправильно заданы направления')

        x, y = cell.coords
        neighbour_coords = (x + hor, y + vert)

        try:
            cell = self.cells[neighbour_coords]
            return cell
        except KeyError:
            return


    def is_way_between_cells(self, cell1, cell2):
        """
        Проверяет, есть ли путь между
        двумя соседними ячейками
        """

        flag, dx, dy = cell1.is_neighbour(cell2)

        if not flag:
            raise ValueError('Ячейки не соседние!')

        if dx == 1:
            return (cell1.left, 'left') #and cell2.up
        if dx == -1:
            return (cell1.right, 'right') #and cell2.down
        if dy == 1:
            return (cell1.up, 'up') #and cell2.right
        if dy == -1:
            return (cell1.down, 'down') #and cell2.left

        raise ValueError("Не удалось определить направление пути (is_way_between_cells)")


    def remove_wall(self, cell1, cell2):
        """
        Удаляет стену между двумя
        соседними ячейками
        """

        flag, direction = self.is_way_between_cells(cell1, cell2)

        if flag:
            raise ValueError('Между ячейками уже есть путь')

        match direction:
            case 'down':
                cell1.down = 1
                cell2.up = 1

            case 'up':
                cell1.up = 1
                cell2.down = 1

            case 'right':
                cell1.right = 1
                cell2.left = 1

            case 'left':
                cell1.left = 1
                cell2.right = 1

            case _:
                raise ValueError("Не удалось удалить стену")


def create_maze_by_binary_tree(height, width):
    """
    Генерация лабиринта алгоритмом 
    двоичного дерева
    """

    maze = Maze(height, width)

    for h in range(height):
        for w in range(width):
            cell = MazeCell((0, 0, 0, 0), (w, h))
            maze.append_cell(cell)


    for h in range(height):
        for w in range(width):

            dir = randint(0, 1)
            cell = maze.cells[(w, h)]

            if cell.coords[1] == 0 and cell.coords[0] == 0:
                continue
            if cell.coords[1] == 0:
                dir = 1
            if cell.coords[0] == 0:
                dir = 0

            if dir == 0:
                cell2 = maze.get_neighbour_cell(cell, 'up')

            else:
                cell2 = maze.get_neighbour_cell(cell, 'left')

            maze.remove_wall(cell, cell2)

    return maze


def solve_maze_by_bfs(maze):
    """
    Находит кратчайший путь от начала до 
    конца лабиринта обходом в ширину
    """

    start = maze.cells[(0,0)]
    finish = maze.cells[(maze.width - 1, maze.height - 1)]

    queue = deque([start])
    visited = {start.coords}
    parent = {start.coords: None}


    while queue:

        cell = queue.popleft()
        if cell.coords == finish.coords:
            break

        dirs = ('up', 'right', 'down', 'left')

        for dir in dirs:
            neighbour = maze.get_neighbour_cell(cell, dir)

            if neighbour is None:
                continue

            if maze.is_way_between_cells(cell, neighbour)[0] and neighbour.coords not in visited:
                queue.append(neighbour)
                visited.add(neighbour.coords)
                parent[neighbour.coords] = cell

    if finish.coords not in visited:
        return None

    route = []
    current = finish

    while current.coords != start.coords:

        route.append(current)
        current = parent[current.coords]

    route.append(start)
    route.reverse()
    return route
