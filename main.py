"""CLI для генерации (загрузки) и решения лабиринта"""

import argparse
import sys
from PIL import UnidentifiedImageError
from maze import create_maze_by_binary_tree
from maze_io import show_route, load_from_text, save_to_text
from maze_image import draw_maze, load_from_image, CELL_SIZE


def build_parser():
    """Парсер для CLI"""

    parser = argparse.ArgumentParser(
        prog="maze",
        description="Генерация и решение лабиринта"
    )

    parser.add_argument(
        "-s", "--size",
        nargs=2,
        type=int,
        metavar=("WIDTH", "HEIGHT"),
        default=[20, 20],
        help="Размеры лабиринта в клетках: ширина и высота",
    )

    parser.add_argument(
        "--text",
        metavar='FILE',
        help="Сохранить лабиринт в текстовый файл",
    )
    parser.add_argument(
        "--image",
        metavar='FILE',
        help="Сохранить лабиринт в виде изображения",
    )

    src = parser.add_mutually_exclusive_group()
    src.add_argument(
        "--load-text",
        metavar='FILE',
        help="Загрузить лабиринт из текстового файла",
    )
    src.add_argument(
        "--load-image",
        metavar='FILE',
        help="Загрузить лабиринт из изображения",
    )
    src.add_argument(
        "--generate",
        action='store_true',
        help='Cгенерировать новый лабиринт'
    )

    parser.add_argument(
        "--cell-size",
        type=int,
        default=CELL_SIZE,
        help="Длина клетки лабиринта в пикселях на изображении",
    )

    parser.add_argument(
        "--solve",
        action="store_true",
        help="Показать решение",
    )

    return parser


def main(argv=None):
    """CLI"""
    parser = build_parser()
    args = parser.parse_args(argv)

    # Создание лабиринта
    try:
        if args.load_text:
            maze = load_from_text(args.load_text)
            if maze is None:
                parser.error("Не удалось загрузить лабиринт из текста")

        elif args.load_image:
            maze = load_from_image(
                args.load_image,
                cell_size=args.cell_size
            )
        else:
            width, height = args.size
            if width <= 0 or height <= 0:
                raise ValueError("Ширина и высота лабиринта должны быть больше 0")
            maze = create_maze_by_binary_tree(height, width)

    except FileNotFoundError as e:
        parser.error(f"файл не найден: {e.filename}")
    except (UnidentifiedImageError, UnicodeDecodeError):
        parser.error("неверный формат файла или повреждённое содержимое")
    except OSError as e:
        parser.error(f"ошибка при чтении файла: {e}")
    except ValueError as e:
        parser.error(str(e))

    if args.text:
        save_to_text(maze, args.text)

    if args.image:
        draw_maze(maze, args.image, args.cell_size)

    if args.solve:
        show_route(maze, True)

    return 0


if __name__ == "__main__":
    sys.exit(main())
