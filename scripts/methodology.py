"""Keep the published weight table aligned with the executable policy."""

from pathlib import Path

from verificarsite.rules import RULES


def table() -> str:
    rows = [
        "| ID | Grupo | Peso | Interpretação | Referência |",
        "| --- | --- | ---: | --- | --- |",
    ]
    for key, rule in RULES.items():
        rows.append(
            f"| `{key}` | {rule.category} | {rule.weight} | {rule.explanation['pt']} | [Fonte]({rule.reference}) |"
        )
    return "\n".join(rows)


if __name__ == "__main__":
    path = Path("docs/metodologia.md")
    before, _, after = path.read_text("utf-8").split("<!-- rules -->")
    path.write_text(
        before + "<!-- rules -->\n" + table() + "\n<!-- rules -->" + after, "utf-8"
    )
