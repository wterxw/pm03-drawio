"""Сверка подписей, направлений и исходов процесса."""
from pathlib import Path
from xml.etree import ElementTree as ET
from collections import Counter

folder = Path(__file__).resolve().parents[1] / "diagrams"
start, request, order, confirm, end = "Начало", "Принять заявку на трубы", "Оформить заказ", "Подтвердить заказ клиенту", "Конец"
stock, shortage = "Труб на складе достаточно?", "Сообщить о нехватке труб"
base = [(start, "", request), (order, "", confirm), (confirm, "", end)]
extended = base + [(request, "", stock), (stock, "Да", order),
                   (stock, "Нет", shortage), (shortage, "", end)]

def check(path, expected):
    root = ET.parse(path)
    if path.suffix == ".drawio":
        nodes = {n.get("id"): " ".join(n.get("value").split())
                 for n in root.findall(".//mxCell[@vertex='1']")}
        edges = [(e.get("source"), e.get("value", ""), e.get("target"))
                 for e in root.findall(".//mxCell[@edge='1']")]
    else:
        process = root.find("{*}process")
        nodes = {n.get("id"): n.get("name") for n in process
                 if not n.tag.endswith("}sequenceFlow")}
        edges = [(e.get("sourceRef"), e.get("name", ""), e.get("targetRef"))
                 for e in process.findall("{*}sequenceFlow")]
    actual = [(nodes[a], label, nodes[b]) for a, label, b in edges]
    linked = {x for a, _, b in edges for x in (a, b)}
    if linked != set(nodes) or len(nodes) != len(expected)+1 or Counter(actual) != Counter(expected):
        raise ValueError(f"{path.name}: проверьте связи и подписи")
    print(f"OK {path.name} ({len(nodes)} / {len(edges)})")

check(folder / "01_Заказ.drawio", base + [(request, "", order)])
check(folder / "02_Остатки.drawio", extended)
check(folder / "03_Заказ_StormBPMN.bpmn", extended)
