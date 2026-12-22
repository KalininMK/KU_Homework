"""Сериализация типизированных значений в XML 1.0."""

import re
from xml.etree import ElementTree as ET

INVALID = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]")


def append_value(parent, value):
    """Добавить элемент нужного типа, сохраняя порядок массива."""
    if isinstance(value, list):
        array = ET.SubElement(parent, "array")
        for item in value:
            append_value(array, item)
    elif isinstance(value, str):
        if INVALID.search(value):
            raise ValueError("Недопустимый символ XML в строке")
        ET.SubElement(parent, "string").text = value
    else:
        ET.SubElement(parent, "number").text = str(value)


def to_xml(entries):
    """Сформировать документ XML в UTF-8 из вычисленных записей."""
    root = ET.Element("config")
    for name, value in entries:
        parent = root
        if name is not None:
            parent = ET.SubElement(root, "constant", name=name)
        append_value(parent, value)
    ET.indent(root, space="  ")
    return ET.tostring(root, encoding="utf-8", xml_declaration=True) + b"\n"
