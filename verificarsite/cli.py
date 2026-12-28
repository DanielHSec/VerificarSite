import argparse
import asyncio
import json
import sys
from pathlib import Path

from . import batch
from .engine import analyze
from .similar import watch


def main() -> int:
    parser = argparse.ArgumentParser(description="VerificarSite")
    parser.add_argument("url", nargs="?")
    parser.add_argument(
        "--lote",
        "--batch",
        type=Path,
        help="Arquivo de até 20 URLs / File with up to 20 URLs",
    )
    parser.add_argument("--csv", action="store_true")
    parser.add_argument(
        "--marca-propria",
        action="store_true",
        help="Confirma domínio próprio. Consulta NS de até três variações.",
    )
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--lang", choices=["pt", "en"], default="pt")
    args = parser.parse_args()
    if args.lote:
        if args.url or args.marca_propria or (args.csv and args.json):
            parser.error("Opções incompatíveis / Incompatible options")
        try:
            rows = asyncio.run(batch.load(args.lote))
        except (ValueError, OSError):
            print('{"error":{"code":"input"}}', file=sys.stderr)
            return 2
        if args.csv:
            sys.stdout.write(batch.csv_text(rows))
        else:
            print(json.dumps(rows))
        return (
            4
            if any("error" in r or r.get("coverage", {}).get("failed") for r in rows)
            else 0
        )
    if not args.url or args.csv:
        parser.error("Informe URL ou --lote / Specify URL or --batch")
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
        if official := result.get("official"):
            print(official["brand"], official["verified"], official["source"])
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
