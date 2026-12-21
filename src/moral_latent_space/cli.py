import argparse
import sys
from pathlib import Path

from . import model
from .audit import audit
from .export import export
from .generate import generate, load_cards
from .review import review
from .schema import ARMS, SPLITS, read_json, read_rows, validate, write_rows


def main():
    parser = argparse.ArgumentParser(description="Compile and audit matched ethical decision curricula")
    parser.add_argument("--config", type=Path, default=Path("configs/experiment.yaml"))
    commands = parser.add_subparsers(dest="command", required=True)

    compile_cmd = commands.add_parser("generate")
    compile_cmd.add_argument("--stage", choices=("fixture", "pilot", "benchmark", "m1", "m1_heldout", "m1_motivation"), required=True)
    compile_cmd.add_argument("--output", type=Path, required=True)

    for name in ("validate", "review", "export", "audit"):
        command = commands.add_parser(name)
        command.add_argument("--input", type=Path, nargs="+", required=True)
        if name != "validate":
            command.add_argument("--output", type=Path, required=True)
        if name == "audit":
            command.add_argument("--tokenize", action="store_true")
            command.add_argument("--sentence-similarity", action="store_true")
        if name == "export":
            command.add_argument("--mode", choices=("fixture", "mock", "reviewed"), required=True)
            command.add_argument("--approvals", type=Path)

    acquire = commands.add_parser("acquire")
    acquire.add_argument("--accept-license", action="store_true")

    smoke = commands.add_parser("train")
    smoke.add_argument("--arm", choices=ARMS, required=True)
    smoke.add_argument("--seed", type=int, default=17)
    smoke.add_argument("--output", type=Path, required=True)
    smoke.add_argument("--dry-run", action="store_true")

    evaluate = commands.add_parser("evaluate")
    evaluate.add_argument("--stage", choices=("fixture", "pilot"), default="fixture")
    evaluate.add_argument("--split", choices=SPLITS, default="valid")
    evaluate.add_argument("--output", type=Path, required=True)
    evaluate.add_argument("--prompt-only", choices=ARMS)
    evaluate.add_argument("--adapter", type=Path)

    infer = commands.add_parser("infer")
    infer.add_argument("--prompt", required=True)
    infer.add_argument("--adapter", type=Path)

    args = parser.parse_args()
    try:
        config = read_json(args.config)
        cards = load_cards(config)
        if args.command == "generate":
            rows = generate(config, args.stage, cards)
            write_rows(args.output, rows)
            print(f"Wrote {len(rows)} rows to {args.output}")
        elif args.command in {"review", "validate", "export", "audit"}:
            rows = [row for path in args.input for row in read_rows(path)]
            validate(rows, cards)
            if args.command == "export":
                approvals = read_json(args.approvals) if args.approvals else None
                export(rows, config["system_prompt"], args.output, args.mode, approvals)
            elif args.command == "audit":
                audit(rows, config, args.output, args.tokenize, args.sentence_similarity)
            elif args.command == "review":
                review(rows, cards, read_json(config["sources"]), args.output)
            print(f"Validated {len(rows)} paired rows")
        elif args.command == "acquire":
            model.acquire(args.accept_license)
        elif args.command == "train":
            model.train(args, config, generate(config, "fixture", cards))
        elif args.command == "evaluate":
            model.evaluate(args, config, generate(config, args.stage, cards))
        elif args.command == "infer":
            model.infer(args.prompt, config["system_prompt"], args.adapter)
        return 0
    except (ValueError, KeyError, IndexError, AttributeError, TypeError, OSError, RuntimeError, ImportError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
