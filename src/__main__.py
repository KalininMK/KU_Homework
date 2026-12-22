"""Преобразование учебной конфигурации в XML."""

import argparse
from pathlib import Path
from tempfile import NamedTemporaryFile

from .evaluator import translate
from .xml_output import to_xml


def convert(source, output):
    """Проверить документ и заменить выходной файл после успешной записи."""
    if output.exists() and source.samefile(output):
        raise ValueError("Входной и выходной пути совпадают")
    data = to_xml(translate(source.read_text(encoding="utf-8-sig")))
    with NamedTemporaryFile(dir=output.parent, delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(data)
            stream.close()
            temporary.replace(output)
        finally:
            temporary.unlink(missing_ok=True)


def main():
    """Получить пути из аргументов и сообщить об ошибках в stderr."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "-i", "--input", type=Path, required=True, help="конфигурация UTF-8"
    )
    parser.add_argument(
        "-o", "--output", type=Path, required=True, help="выходной XML"
    )
    args = parser.parse_args()
    try:
        convert(args.input, args.output)
    except (OSError, ValueError, OverflowError, RecursionError) as error:
        parser.exit(1, f"Ошибка: {error}\n")


if __name__ == "__main__":
    main()
