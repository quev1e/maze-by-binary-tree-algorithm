from PIL import Image, ImageDraw
from maze import Maze, MazeCell

CELL_SIZE = 50
WALL_THICKNESS = 4
MARGIN = 50
THRESHOLD = 128

BACKGROUND = 'white'
WALL_COLOR = 'black'


def draw_maze(maze, filename, cell_size=CELL_SIZE):
    """
    Создаёт изображение лабиринта
    """
    image_width = MARGIN * 2 + maze.width * cell_size
    image_height = MARGIN * 2 + maze.height * cell_size

    image = Image.new('RGB', (image_width, image_height), BACKGROUND)

    draw = ImageDraw.Draw(image)

    # Границы лабиринта
    borders = [
        # Верхняя левая
        (MARGIN, MARGIN),
        # Верхняя правая
        (image.width - MARGIN, MARGIN),
        # Нижняя левая
        (MARGIN, image.height - MARGIN),
        # Нижняя правая
        (image.width - MARGIN, image.height - MARGIN)
    ]

    wall_thickness = max(1, min(WALL_THICKNESS, cell_size // 5))

    for comb in [[0, 1], [0, 2], [1, 3], [2, 3]]:
        draw.line(
            [borders[comb[0]], borders[comb[1]]],
            fill=WALL_COLOR,
            width=wall_thickness
        )

    # Стены между клетками
    for cell_coords, cell in maze.cells.items():

        left = MARGIN + cell_coords[0] * cell_size
        top = MARGIN + cell_coords[1] * cell_size
        right = left + cell_size
        bottom = top + cell_size

        ways = [
            (
                cell.up,
                [(left, top), (right, top)]
            ),
            (
                cell.left,
                [(left, top), (left, bottom)]
            )
        ]

        for way, coords in ways:
            if way == 0:
                draw.line(
                    coords,
                    fill=WALL_COLOR,
                    width=wall_thickness
                )

    # Вход и выход и лабиринта
    start_and_finish = [
        [(MARGIN, MARGIN), (MARGIN + cell_size, MARGIN)],
        [
            (image_width - MARGIN - cell_size, image_height - MARGIN),
            (image_width - MARGIN, image_height - MARGIN)
        ]
    ]
    for line in start_and_finish:
        draw.line(
            line,
            fill=BACKGROUND,
            width=wall_thickness
        )

    if filename[-3:] not in ('png', 'jpg'):
        raise ValueError("Неверно введёно расширение файла")

    image.save(filename)


def load_from_image(
    filename,
    cell_size=CELL_SIZE,
    margin=MARGIN,
    threshold=THRESHOLD
):
    """
    Загружает лабиринт из изображения,
    созданного draw_maze()
    """

    image = Image.open(filename).convert('L')
    pixels = image.load()

    image_width, image_height = image.size

    wall_thickness = max(1, min(WALL_THICKNESS, cell_size // 5))

    if image_width <= 2 * margin or image_height <= 2 * margin:
        raise ValueError('Изображение слишком маленькое для заданного margin')

    maze_width = (image_width - 2 * margin) // cell_size
    maze_height = (image_height - 2 * margin) // cell_size

    if maze_width <= 0 or maze_height <= 0:
        raise ValueError('Не удалось определить размеры лабиринта')

    if (image_width - 2 * margin) % cell_size != 0:
        raise ValueError('Ширина изображения не соответствует cell_size и margin')

    if (image_height - 2 * margin) % cell_size != 0:
        raise ValueError('Высота изображения не соответствует cell_size и margin')

    maze = Maze(maze_height, maze_width)

    for y in range(maze_height):
        for x in range(maze_width):
            maze.append_cell(MazeCell((0, 0, 0, 0), (x, y)))

    band = max(1, min(wall_thickness, cell_size // 5))
    inset = max(2, band + 1, cell_size // 10)

    def has_dark_horizontal(x1, x2, y):
        """
        Есть ли хотя бы один тёмный пиксель
        вдоль горизонтального отрезка
        """
        for px in range(x1, x2 + 1):
            for py in range(y - band, y + band + 1):
                if 0 <= px < image_width and 0 <= py < image_height:
                    if pixels[px, py] < threshold:
                        return True
        return False


    def has_dark_vertical(x, y1, y2):
        """
        Есть ли хотя бы один тёмный пиксель
        вдоль вертикального отрезка
        """
        for py in range(y1, y2 + 1):
            for px in range(x - band, x + band + 1):
                if 0 <= px < image_width and 0 <= py < image_height:
                    if pixels[px, py] < threshold:
                        return True
        return False


    for y in range(maze_height):
        for x in range(maze_width):
            cell = maze.cells[(x, y)]

            left = margin + x * cell_size
            top = margin + y * cell_size
            right = left + cell_size
            bottom = top + cell_size

            # Верхняя стена
            if not has_dark_horizontal(left + inset, right - inset, top):
                cell.up = 1
                if y > 0:
                    maze.cells[(x, y - 1)].down = 1

            # Левая стена
            if not has_dark_vertical(left, top + inset, bottom - inset):
                cell.left = 1
                if x > 0:
                    maze.cells[(x - 1, y)].right = 1

            # Правая внешняя стена последнего столбца
            if x == maze_width - 1:
                if not has_dark_vertical(right, top + inset, bottom - inset):
                    cell.right = 1

            # Нижняя внешняя стена последней строки
            if y == maze_height - 1:
                if not has_dark_horizontal(left + inset, right - inset, bottom):
                    cell.down = 1

    return maze

