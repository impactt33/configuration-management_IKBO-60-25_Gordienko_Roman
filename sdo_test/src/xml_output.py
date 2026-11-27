"""Представление итогового значения в XML 1.0."""

import re
from xml.etree import ElementTree as ET

from language import ConfigError, Value

INVALID_XML_CHAR = re.compile(
    r"[^\x09\x0a\x0d\x20-\ud7ff\ue000-\ufffd\U00010000-\U0010ffff]"
)


def fill(element: ET.Element, value: Value) -> None:
    """Заполняет элемент текстом либо дочерними полями словаря."""
    if isinstance(value, dict):
        for name, child in value.items():
            fill(ET.SubElement(element, name), child)
    else:
        if INVALID_XML_CHAR.search(value):
            raise ConfigError("значение содержит недопустимый символ XML")
        element.text = value


def to_xml(value: Value) -> bytes:
    """Возвращает XML с корнем config в кодировке UTF-8."""
    root = ET.Element("config")
    fill(root, value)
    ET.indent(root, space="  ")
    return ET.tostring(root, encoding="utf-8", xml_declaration=True) + b"\n"
