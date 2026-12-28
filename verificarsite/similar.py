"""Small DNS-only check for the operator's own brand."""

import asyncio
import re
from typing import Any

from . import network
from .rules import bi, finding, report
from .validation import parse


def variants(raw: str) -> list[str]:
    if not re.fullmatch(r"[a-zA-Z0-9.-]{5,253}", raw):
        raise ValueError
    t = parse(raw)
    label, _, suffix = t.host.partition(".")
    if (
        t.domain != t.host
        or t.literal
        or label.startswith("xn--")
        or not 4 <= len(label) <= 60
    ):
        raise ValueError
    candidates = (label[:-1], label[0] * 2 + label[1:], label[1] + label[0] + label[2:])
    out = []
    for x in candidates:
        if x == label or x.endswith("-"):
            continue
        dest = parse(x + "." + suffix)
        if dest.host == dest.domain and not dest.literal and dest.host not in out:
            out.append(dest.host)
    if not out:
        raise ValueError
    return out


async def watch(raw: str) -> dict[str, Any]:
    names = variants(raw)
    t = parse(raw)
    items = []
    for i, name in enumerate(names):
        if t.blocked or parse(name).blocked:
            items.append(
                finding(
                    "similar", bi(name + " · reservado", name + " · reserved"), "falhou"
                )
            )
            continue
        if i:
            await asyncio.sleep(1)
        try:
            ns = await network.query(name, "NS")
            info = (
                bi(name + " · NS observado", name + " · NS observed")
                if ns
                else bi(name + " · sem NS observado", name + " · no NS observed")
            )
            items.append(finding("similar", info))
        except network.Failure:
            items.append(
                finding(
                    "similar",
                    bi(name + " · DNS indisponível", name + " · DNS unavailable"),
                    "falhou",
                )
            )
    result = report(t, items, [])
    result.update(scope="dns", official=None)
    result["verdict"] = "unknown"
    result["label"] = bi("Inconclusivo", "Inconclusive")
    result["action"] = bi(
        "Consulte os detalhes de DNS abaixo. Semelhança e delegação não provam fraude. Ausência de NS não prova disponibilidade.",
        "See DNS details below. Similarity and delegation cannot prove fraud. Missing NS records do not establish availability.",
    )
    return result
