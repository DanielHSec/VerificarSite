import argparse
import asyncio
import json
import sys

from .engine import analyze
from .similar import watch


def main() -> int:
    parser = argparse.ArgumentParser(description="VerificarSite")
    parser.add_argument("url")
    parser.add_argument(
        "--marca-propria",
        action="store_true",
        help="Confirma domínio próprio. Consulta NS de até três variações.",
    )
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--lang", choices=["pt", "en"], default="pt")
    args = parser.parse_args()
    try:
        result = asyncio.run((watch if args.marca_propria else analyze)(args.url))
    except ValueError:
        print(
            '{"error":{"code":"url"}}' if args.json else "URL inválida / Invalid URL",
            file=sys.stderr,
        )
        return 2
    except Exception:
        print(
            '{"error":{"code":"internal"}}'
            if args.json
            else "Falha interna / Internal error",
            file=sys.stderr,
        )
        return 5
    if args.json:
        print(json.dumps(result))
    else:
        lang = args.lang
        print(result["domain"], "·", result["label"][lang])
        print(result["action"][lang])
        coverage = result["coverage"]
        print(f"{coverage['completed']}/{coverage['total']}")
        for entry in result["findings"]:
            print(
                f"{entry['id']} (+{entry['weight']})",
                entry["title"][lang],
                ("(falhou)" if lang == "pt" else "(failed)")
                if entry["state"] == "falhou"
                else "",
                "—",
                entry["evidence"][lang],
            )
    return {"clear": 0, "attention": 1, "high": 3, "unknown": 4}[result["verdict"]]


if __name__ == "__main__":
    raise SystemExit(main())
