"""Консольный транслятор конфигураций в XML."""

import argparse
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile

from language import ConfigError, translate
from xml_output import to_xml


def write_result(path: Path, data: bytes) -> None:
    """Заменяет выходной файл после полной записи результата."""
    stream = NamedTemporaryFile(dir=path.parent, delete=False)
    temporary = Path(stream.name)
    try:
        with stream:
            stream.write(data)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def main() -> int:
    """Читает конфигурацию и возвращает код завершения транслятора."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path,
                        help="исходная конфигурация в UTF-8")
    parser.add_argument("--output", required=True, type=Path,
                        help="путь к выходному XML")
    args = parser.parse_args()
    try:
        source = args.input.read_text(encoding="utf-8")
        write_result(args.output, to_xml(translate(source)))
    except (ConfigError, OSError, UnicodeError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
