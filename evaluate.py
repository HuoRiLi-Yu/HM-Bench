"""Evaluate the HM-Bench multiple-choice tasks using full VSR² inputs."""

import argparse
import json
import os
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from urllib.error import HTTPError, URLError

from vsr2 import REPORT_CHAR_LIMIT, build_prompt, build_request, infer, parse_answer


ROOT = Path(__file__).resolve().parent
TASK_IDS = range(1, 14)
VIEWS = {
    "rgb_path": ("RGB", ".png"),
    "pca_path": ("data_PCA_image", ".png"),
    "report_path": ("hsi_reports", ".txt"),
}


@dataclass(frozen=True)
class Sample:
    qa: dict
    rgb: tuple[Path, ...]
    pca: tuple[Path, ...]
    reports: tuple[Path, ...]


def resolve_paths(value, field, data_root, rgb_root):
    folder, extension = VIEWS[field]
    paths = [value] if isinstance(value, str) else value
    if not isinstance(paths, list) or not paths:
        raise ValueError(f"{field} must be a path or a nonempty list of paths.")
    resolved = []
    for entry in paths:
        relative = PurePosixPath(entry)
        if (relative.parts[:2] != ("data", folder) or ".." in relative.parts
                or relative.suffix.lower() != extension or "\\" in entry):
            raise ValueError(f"Invalid {field} path: {entry}")
        root = rgb_root if field == "rgb_path" and rgb_root is not None else data_root / folder
        resolved.append(root.joinpath(*relative.parts[2:]))
    return tuple(resolved)


def load_task(qa_path, data_root, rgb_root, limit):
    document = json.loads(qa_path.read_text(encoding="utf-8"))
    rows = document["data"]
    samples = []
    ids = set()
    for qa in rows[:limit]:
        item_id = qa["item_id"]
        if item_id in ids:
            raise ValueError(f"{qa_path}: duplicate item_id {item_id}.")
        ids.add(item_id)
        if qa["answer"] not in qa["options"]:
            raise ValueError(f"{qa_path}: invalid answer for item {item_id}.")
        paths = [resolve_paths(qa[field], field, data_root, rgb_root) for field in VIEWS]
        if len({len(view) for view in paths}) != 1:
            raise ValueError(f"{qa_path}: mismatched view counts for item {item_id}.")
        samples.append(Sample(qa, *paths))
    if not samples:
        raise ValueError(f"{qa_path}: no questions found.")
    return samples


def validate_assets(tasks):
    paths = {view: set() for view in ("rgb", "pca", "reports")}
    for samples in tasks.values():
        for sample in samples:
            for view, files in paths.items():
                files.update(getattr(sample, view))
    missing = [file for files in paths.values() for file in sorted(files) if not file.is_file()]
    if missing:
        preview = "\n".join(f"  {path}" for path in missing[:10])
        raise FileNotFoundError(
            f"Missing {len(missing)} input files. Extract all view archives at the repository root "
            f"or specify the input directories.\n{preview}"
        )
    print(f"Found {sum(map(len, tasks.values()))} questions in {len(tasks)} tasks "
          f"with {len(paths['rgb'])} RGB images, {len(paths['pca'])} PCA images "
          f"and {len(paths['reports'])} reports.")


def evaluate_sample(sample, args, api_key):
    qa = sample.qa
    report_parts = [path.read_text(encoding="utf-8").strip() for path in sample.reports]
    report = "\n\n".join(part for part in report_parts if part)[:REPORT_CHAR_LIMIT]
    if not report:
        raise ValueError(f"Empty report for item {qa['item_id']}: {sample.reports}")
    prompt = build_prompt(qa["question"], qa["options"], report,
                          len(sample.rgb), len(sample.pca), len(sample.reports))
    request = build_request(
        args.base_url.rstrip("/") + "/chat/completions", api_key, args.model,
        sample.rgb + sample.pca, prompt, args.temperature, args.max_tokens,
    )
    response = None
    error = None
    for attempt in range(args.attempts):
        try:
            response = infer(request, args.timeout)
            error = None
            break
        except HTTPError as exc:
            if exc.code in {401, 403, 404}:
                raise ValueError(f"Endpoint returned HTTP {exc.code}. Check the API URL, key and model name.") from None
            error = f"HTTP {exc.code}"
        except (URLError, TimeoutError, ValueError, KeyError, IndexError, TypeError) as exc:
            error = type(exc).__name__
        if attempt + 1 < args.attempts:
            time.sleep(1)

    parsed = parse_answer(response, qa["options"])
    return {
        "item_id": qa["item_id"],
        "task_type": qa["task_type"],
        "expected": qa["answer"],
        "predicted": parsed,
        "correct": parsed == qa["answer"],
        "raw_response": response,
        "api_error": error,
    }


def accuracy_stats(counts):
    return {
        "questions": counts["questions"],
        "correct": counts["correct"],
        "accuracy": counts["correct"] / counts["questions"],
        "invalid_answers": counts["invalid_answers"],
        "api_errors": counts["api_errors"],
    }


def run(tasks, args):
    api_key = os.environ.get("OPENAI_API_KEY")
    args.output_dir.mkdir(parents=True, exist_ok=False)
    task_results = {}
    total = Counter()

    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        for task_id, samples in tasks.items():
            counts = Counter()
            with (args.output_dir / f"task_{task_id}.jsonl").open("x", encoding="utf-8") as output:
                for start in range(0, len(samples), args.workers):
                    batch = samples[start:start + args.workers]
                    for result in executor.map(lambda sample: evaluate_sample(sample, args, api_key), batch):
                        output.write(json.dumps(result, ensure_ascii=False) + "\n")
                        counts["questions"] += 1
                        counts["correct"] += result["correct"]
                        counts["invalid_answers"] += result["predicted"] is None and result["api_error"] is None
                        counts["api_errors"] += result["api_error"] is not None
                    output.flush()
            stats = accuracy_stats(counts)
            task_results[f"task_{task_id}"] = stats
            total.update(counts)
            print(f"Task {task_id:>2}: {stats['correct']}/{stats['questions']} "
                  f"({stats['accuracy']:.2%}), {stats['api_errors']} API failures")

    summary = {
        "model": args.model,
        "input_setting": "rgb_pca_report",
        "temperature": args.temperature,
        "max_tokens": args.max_tokens,
        "report_char_limit": REPORT_CHAR_LIMIT,
        "limit_per_task": args.limit,
        "overall": accuracy_stats(total),
        "per_task": task_results,
    }
    (args.output_dir / "summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Overall accuracy: {summary['overall']['accuracy']:.2%}. Results: {args.output_dir}")
    if total["api_errors"]:
        print(f"{total['api_errors']} API failures were counted as incorrect. Fix the endpoint and rerun for a complete evaluation.")
        return 1
    return 0


def positive_int(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("Expected a positive integer.")
    return number


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", type=int, nargs="+", choices=TASK_IDS, default=list(TASK_IDS))
    parser.add_argument("--qa-root", type=Path, default=ROOT / "data" / "qa")
    parser.add_argument("--data-root", type=Path, default=ROOT / "data")
    parser.add_argument("--rgb-root", type=Path, help="Override the RGB directory inside --data-root.")
    parser.add_argument("--limit", type=positive_int, help="Maximum questions per selected task.")
    parser.add_argument("--check-data", action="store_true", help="Check data paths without calling a model.")
    parser.add_argument("--model", default=os.environ.get("MODEL_NAME"))
    parser.add_argument("--base-url", default=os.environ.get("OPENAI_BASE_URL", "http://127.0.0.1:8000/v1"))
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--omit-temperature", action="store_true", help="Use the server's decoding default.")
    parser.add_argument("--max-tokens", type=positive_int, default=64)
    parser.add_argument("--timeout", type=positive_int, default=120)
    parser.add_argument("--attempts", type=positive_int, default=3)
    parser.add_argument("--workers", type=positive_int, default=1)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "runs" / "vsr2",
                        help="A new directory for predictions and metrics.")
    args = parser.parse_args()
    if args.omit_temperature:
        args.temperature = None
    try:
        tasks = {
            task_id: load_task(args.qa_root / f"task_{task_id}" / "mcq_only.json",
                               args.data_root, args.rgb_root, args.limit)
            for task_id in dict.fromkeys(args.task)
        }
        validate_assets(tasks)
        if args.check_data:
            return 0
        if not args.model:
            parser.error("Set --model or MODEL_NAME to the model exposed by your endpoint.")
        return run(tasks, args)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f"Error: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
