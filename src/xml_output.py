"""Сериализация типизированных значений в XML 1.0."""

import re
from xml.etree import ElementTree as element_tree

INVALID = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]")


def append_value(parent, value):
    """Добавить элемент нужного типа, сохраняя порядок массива."""
    if isinstance(value, list):
        array = element_tree.SubElement(parent, "array")
        for item in value:
            append_value(array, item)
    elif isinstance(value, str):
        if INVALID.search(value):
            raise ValueError("Недопустимый символ XML в строке")
        element_tree.SubElement(parent, "string").text = value
    else:
        element_tree.SubElement(parent, "number").text = str(value)


def to_xml(entries):
    """Сформировать документ XML в UTF-8 из вычисленных записей."""
    root = element_tree.Element("config")
    for name, value in entries:
        parent = root
        if name is not None:
            parent = element_tree.SubElement(root, "constant", name=name)
        append_value(parent, value)
    element_tree.indent(root, space="  ")
    xml = element_tree.tostring(root, encoding="utf-8", xml_declaration=True)
    return xml + b"\n"
