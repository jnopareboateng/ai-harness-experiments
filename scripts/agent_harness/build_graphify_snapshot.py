from __future__ import annotations

import argparse
import json
from pathlib import Path

try:
    from graphify.analyze import god_nodes, suggest_questions, surprising_connections
    from graphify.build import build_from_json
    from graphify.cluster import cluster, score_all
    from graphify.export import to_html, to_json
    from graphify.extract import collect_files, extract
    from graphify.report import generate
except ModuleNotFoundError as exc:  # pragma: no cover - human-facing bootstrap guard
    raise SystemExit(
        "graphify is not installed. Use `uv pip install --python .venv\\Scripts\\python.exe graphifyy` "
        "for a temporary local install, or `uv add --dev graphifyy` if you want it tracked in project metadata."
    ) from exc


ROOT = Path(__file__).resolve().parents[2]


def default_targets(scope: str) -> list[Path]:
    if scope == "repo":
        return [ROOT]
    if scope == "backend-python":
        return [ROOT / "backend" / "python", ROOT / "scripts"]
    raise ValueError(f"unknown scope: {scope}")


def build_label_map(graph, communities: dict[int, list[str]]) -> dict[int, str]:
    labels: dict[int, str] = {}
    for cid, nodes in communities.items():
        node_labels = [graph.nodes[nid].get("label", nid) for nid in nodes[:5]]
        labels[cid] = " / ".join(node_labels[:3]) if node_labels else "Unlabeled community"
    return labels


def collect_words(paths: list[Path]) -> int:
    total = 0
    for path in paths:
        total += len(path.read_text(encoding="utf-8", errors="ignore").split())
    return total


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--scope",
        choices=("repo", "backend-python"),
        default="backend-python",
        help="Predefined corpus scope.",
    )
    parser.add_argument(
        "--output-dir",
        default=None,
        help="Override output directory. Defaults to graphify-out/<scope> except repo -> graphify-out/.",
    )
    args = parser.parse_args()

    targets = default_targets(args.scope)
    output_dir = (
        Path(args.output_dir)
        if args.output_dir
        else (ROOT / "graphify-out" if args.scope == "repo" else ROOT / "graphify-out" / args.scope)
    )
    output_dir.mkdir(parents=True, exist_ok=True)

    paths: list[Path] = []
    for target in targets:
        paths.extend(collect_files(target))
    paths = sorted(set(paths))

    extraction = extract(paths)
    graph = build_from_json(extraction)
    communities = cluster(graph)
    cohesion_scores = score_all(graph, communities)
    community_labels = build_label_map(graph, communities)
    gods = god_nodes(graph, top_n=10)
    surprises = surprising_connections(graph, communities=communities, top_n=8)
    suggested = suggest_questions(graph, communities, community_labels, top_n=7)

    detection_result = {
        "total_files": len(paths),
        "total_words": collect_words(paths),
    }
    token_cost = {"input": 0, "output": 0}

    (output_dir / "extraction.json").write_text(json.dumps(extraction, indent=2), encoding="utf-8")
    to_json(graph, communities, str(output_dir / "graph.json"))
    try:
        to_html(graph, communities, str(output_dir / "graph.html"), community_labels=community_labels)
    except Exception as exc:
        (output_dir / "graph_html_error.txt").write_text(str(exc), encoding="utf-8")

    root_label = "backend/python + scripts" if args.scope == "backend-python" else str(ROOT)
    report = generate(
        graph,
        communities,
        cohesion_scores,
        community_labels,
        gods,
        surprises,
        detection_result,
        token_cost,
        root_label,
        suggested_questions=suggested,
    )
    (output_dir / "GRAPH_REPORT.md").write_text(report, encoding="utf-8")

    print(
        f"scope={args.scope} files={len(paths)} nodes={graph.number_of_nodes()} "
        f"edges={graph.number_of_edges()} communities={len(communities)}"
    )
    print(output_dir / "GRAPH_REPORT.md")
    return 0


raise SystemExit(main())
