"""Render GitHub profile cards from the owner's public repositories."""
import json
import subprocess
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from html import escape
from pathlib import Path

OUTPUT = Path(__file__).resolve().parents[1] / "assets" / "activity"
COLORS = ("#70e6cf", "#66b6ed", "#9ab4ff", "#f1c886", "#cfaddf")


def get_json(endpoint, *options):
    raw = subprocess.check_output(["gh", "api", endpoint, *options], timeout=30)
    return json.loads(raw)


def public_repos(owner):
    pages = get_json(f"users/{owner}/repos?type=owner&per_page=100", "--paginate", "--slurp")
    return [repo for page in pages for repo in page if not repo["fork"] and not repo["private"]]


def language_sizes(repo):
    return get_json(f"repos/{repo['full_name']}/languages")


def svg_text(x, y, value, size=15, color="#c9e3ea", anchor="start", weight=400):
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
        f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>'
    )


def card(filename, title, description, content):
    elements = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 235" role="img" aria-labelledby="title desc">',
        f'<title id="title">{escape(title)}</title>',
        f'<desc id="desc">{escape(description)}</desc>',
        '<rect x=".5" y=".5" width="439" height="234" rx="15" fill="#0b1c2b" stroke="#315363"/>',
        '<g font-family="Arial, Helvetica, sans-serif">',
        svg_text(24, 38, title, size=21, color="#edfbfd", weight=700),
        *content,
        "</g>",
        "</svg>",
    ]
    (OUTPUT / filename).write_text("\n".join(elements) + "\n", encoding="utf-8", newline="\n")


def render_repo_card(repos):
    metrics = (
        ("Public repositories", len(repos)),
        ("Stars received", sum(repo["stargazers_count"] for repo in repos)),
        ("Forks of your repositories", sum(repo["forks_count"] for repo in repos)),
    )
    content = [svg_text(24, 65, "Repositories owned by @shadmanrahman1", size=13)]
    for index, (label, value) in enumerate(metrics):
        y = 105 + 42 * index
        content.extend([
            f'<path d="M24 {y + 12}H416" stroke="#284452"/>',
            svg_text(24, y, label),
            svg_text(416, y, value, size=21, color="#70e6cf", anchor="end", weight=700),
        ])
    description = ". ".join(f"{label}: {value}" for label, value in metrics)
    card("public-repos.svg", "Public GitHub activity", description, content)


def render_language_card(repos):
    languages = Counter()
    with ThreadPoolExecutor(max_workers=4) as pool:
        for counts in pool.map(language_sizes, repos):
            languages.update(counts)
    total = sum(languages.values())
    top = sorted(languages.items(), key=lambda item: (-item[1], item[0]))[:5]
    content = [svg_text(24, 65, "By source size across public repositories", size=13)]
    description = "No language data"
    if top:
        x = 24
        for index, (_, size) in enumerate(top):
            width = 392 * size / total
            content.append(f'<rect x="{x:.2f}" y="82" width="{width:.2f}" height="7" fill="{COLORS[index]}"/>')
            x += width
        if x < 415.99:
            content.append(f'<rect x="{x:.2f}" y="82" width="{416 - x:.2f}" height="7" fill="#405866"/>')
        for index, (language, size) in enumerate(top):
            y = 114 + 24 * index
            content.extend([
                f'<circle cx="28" cy="{y - 4}" r="4" fill="{COLORS[index]}"/>',
                svg_text(40, y, language),
                svg_text(416, y, f"{size / total:.1%}", anchor="end"),
            ])
        description = ", ".join(f"{language}: {size / total:.1%}" for language, size in top)
    else:
        content.append(svg_text(24, 114, description))
    card("languages.svg", "Most used languages", description, content)


if __name__ == "__main__":
    repositories = list(public_repos("shadmanrahman1"))
    OUTPUT.mkdir(parents=True, exist_ok=True)
    render_repo_card(repositories)
    render_language_card(repositories)
