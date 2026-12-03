
from __future__ import annotations

import html
import json
import math
import os
import re
import urllib.request
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent
README_PATH = ROOT / "README.md"
ASSETS_PATH = ROOT / "assets"

PROJECTS_SVG_PATH = ASSETS_PATH / "projects.svg"
LANGUAGES_SVG_PATH = ASSETS_PATH / "languages.svg"

GITHUB_USERNAME = "1lucascb"

PROJECTS = [
    {
        "name": "emdg",
        "repository": "emdg",
        "package": "emdg",
        "description": (
            "Generate a single, portable HTML file "
            "from Markdown documentation."
        ),
    },
    {
        "name": "graph-lcb",
        "repository": "graph-lcb",
        "package": "graph-lcb",
        "description": (
            "A lightweight, agent-first CLI for building "
            "and querying structured JSON graphs."
        ),
    },
]

START_MARKER = "<!-- CUSTOM_CONTENT_START -->"
END_MARKER = "<!-- CUSTOM_CONTENT_END -->"

GITHUB_API = "https://api.github.com"
PYPI_API = "https://pypi.org/pypi"
PYPI_STATS_API = "https://pypistats.org/api/packages"

LANGUAGE_COLORS = {
    "Python": "#3572A5",
    "Go": "#00ADD8",
    "Java": "#B07219",
    "JavaScript": "#F1E05A",
    "TypeScript": "#3178C6",
    "HTML": "#E34C26",
    "CSS": "#663399",
    "Shell": "#89E051",
    "Rust": "#DEA584",
    "C": "#555555",
    "C++": "#F34B7D",
    "Ruby": "#701516",
    "PHP": "#4F5D95",
    "Kotlin": "#A97BFF",
    "Swift": "#F05138",
    "Dart": "#00B4AB",
    "Vue": "#41B883",
    "Svelte": "#FF3E00",
}


def get_json(url: str, *, github: bool = False) -> Any:
    headers = {
        "User-Agent": "github-profile-projects/1.0",
        "Accept": "application/vnd.github+json",
    }

    token = os.getenv("GITHUB_TOKEN")

    if github and token:
        headers["Authorization"] = f"Bearer {token}"

    request = urllib.request.Request(url, headers=headers)

    with urllib.request.urlopen(request, timeout=15) as response:
        return json.load(response)


# ---------------------------------------------------------
# PYTHON PACKAGE SHOWCASE
# ---------------------------------------------------------

def fetch_project(project: dict[str, str]) -> dict[str, Any]:
    repository = project["repository"]
    package = project["package"]

    github_data = get_json(
        f"{GITHUB_API}/repos/{GITHUB_USERNAME}/{repository}",
        github=True,
    )

    pypi_data = get_json(f"{PYPI_API}/{package}/json")
    package_info = pypi_data["info"]

    downloads = None

    try:
        stats = get_json(
            f"{PYPI_STATS_API}/{package}/recent?period=month"
        )
        downloads = stats["data"]["last_month"]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Could not fetch download stats for {package}: {exc}")

    return {
        "name": package_info["name"],
        "version": package_info["version"],
        "description": project["description"],
        "github_url": github_data["html_url"],
        "pypi_url": f"https://pypi.org/project/{package}/",
        "stars": github_data["stargazers_count"],
        "forks": github_data["forks_count"],
        "downloads": downloads,
    }


def format_number(value: int | None) -> str:
    if value is None:
        return "N/A"

    return f"{value:,}"


def wrap_text(text: str, max_chars: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""

    for word in words:
        candidate = f"{current} {word}".strip()

        if len(candidate) > max_chars and current:
            lines.append(current)
            current = word
        else:
            current = candidate

    if current:
        lines.append(current)

    return lines


def render_project_card(
    project: dict[str, Any],
    x: int,
    y: int,
) -> str:
    width = 420
    height = 270

    name = html.escape(project["name"])
    github_url = html.escape(project["github_url"], quote=True)
    pypi_url = html.escape(project["pypi_url"], quote=True)

    description_lines = wrap_text(project["description"], 48)

    description_svg = "\n".join(
        f'<text x="{x + 24}" y="{y + 105 + i * 20}" '
        f'class="description">{html.escape(line)}</text>'
        for i, line in enumerate(description_lines[:2])
    )

    install_command = html.escape(
        f"pip install {project['name']}"
    )

    downloads = format_number(project["downloads"])
    stars = format_number(project["stars"])
    forks = format_number(project["forks"])

    return f"""
    <rect x="{x}" y="{y}" width="{width}" height="{height}"
          rx="12" class="card"/>

    <a href="{github_url}">
      <text x="{x + 24}" y="{y + 40}" class="project-name">
        {name}
      </text>
    </a>

    <a href="{pypi_url}">
      <text x="{x + 24}" y="{y + 69}" class="version">
        v{html.escape(project['version'])}
      </text>
    </a>

    {description_svg}

    <rect x="{x + 24}" y="{y + 151}" width="230" height="30"
          rx="5" class="code-bg"/>

    <text x="{x + 36}" y="{y + 171}" class="install-command">
      $ {install_command}
    </text>

    <line x1="{x + 24}" y1="{y + 198}"
          x2="{x + width - 24}" y2="{y + 198}"
          class="divider"/>

    <text x="{x + 24}" y="{y + 229}" class="metric-value">
      {downloads}
    </text>
    <text x="{x + 24}" y="{y + 249}" class="metric-label">
      DOWNLOADS / MONTH
    </text>

    <text x="{x + 220}" y="{y + 229}" class="metric-value">
      {stars}
    </text>
    <text x="{x + 220}" y="{y + 249}" class="metric-label">
      GITHUB STARS
    </text>

    <text x="{x + 330}" y="{y + 229}" class="metric-value">
      {forks}
    </text>
    <text x="{x + 330}" y="{y + 249}" class="metric-label">
      FORKS
    </text>
    """


def render_projects_svg(projects: list[dict[str, Any]]) -> str:
    cards = "\n".join(
        render_project_card(project, x=20 + index * 440, y=65)
        for index, project in enumerate(projects)
    )

    width = max(900, 40 + len(projects) * 440)
    height = 370

    return f"""\
<svg xmlns="http://www.w3.org/2000/svg"
     width="{width}" height="{height}"
     viewBox="0 0 {width} {height}"
     role="img" aria-label="Lucas's Python packages">

  <style>
    .card {{
      fill: #0d1117;
      stroke: #30363d;
      stroke-width: 1;
    }}

    .project-name {{
      fill: #e6edf3;
      font: 600 21px sans-serif;
    }}

    .version {{
      fill: #58a6ff;
      font: 13px monospace;
    }}

    .description {{
      fill: #8b949e;
      font: 12px sans-serif;
    }}

    .code-bg {{
      fill: #161b22;
      stroke: #30363d;
    }}

    .install-command {{
      fill: #7ee787;
      font: 11px monospace;
    }}

    .divider {{
      stroke: #30363d;
      stroke-width: 1;
    }}

    .metric-value {{
      fill: #e6edf3;
      font: 600 14px sans-serif;
    }}

    .metric-label {{
      fill: #8b949e;
      font: 9px sans-serif;
      letter-spacing: .5px;
    }}
  </style>

  <text x="20" y="30"
        fill="#e6edf3"
        font-family="sans-serif"
        font-size="17"
        font-weight="600">
    My Python Packages
  </text>

  {cards}
</svg>
"""


# ---------------------------------------------------------
# GITHUB LANGUAGE STATISTICS
# ---------------------------------------------------------

def fetch_all_repositories() -> list[dict[str, Any]]:
    repositories = []
    page = 1

    while True:
        batch = get_json(
            f"{GITHUB_API}/users/{GITHUB_USERNAME}/repos"
            f"?type=owner&per_page=100&page={page}",
            github=True,
        )

        if not batch:
            break

        repositories.extend(batch)
        page += 1

    return [
        repo
        for repo in repositories
        if not repo["fork"] and not repo["archived"]
    ]


def fetch_language_stats() -> dict[str, int]:
    totals: dict[str, int] = {}

    repositories = fetch_all_repositories()

    print(f"Found {len(repositories)} repositories.")

    for repo in repositories:
        name = repo["name"]

        try:
            languages = get_json(
                f"{GITHUB_API}/repos/"
                f"{GITHUB_USERNAME}/{name}/languages",
                github=True,
            )

            for language, byte_count in languages.items():
                totals[language] = (
                    totals.get(language, 0) + byte_count
                )

            print(f"Fetched languages: {name}")

        except (OSError, ValueError, TypeError) as exc:
            print(f"Could not fetch languages for {name}: {exc}")

    return totals


def describe_arc(
    cx: float,
    cy: float,
    radius: float,
    start_angle: float,
    end_angle: float,
) -> str:
    start = math.radians(start_angle)
    end = math.radians(end_angle)

    x1 = cx + radius * math.cos(start)
    y1 = cy + radius * math.sin(start)

    x2 = cx + radius * math.cos(end)
    y2 = cy + radius * math.sin(end)

    large_arc = 1 if end_angle - start_angle > 180 else 0

    return (
        f"M {cx} {cy} "
        f"L {x1:.3f} {y1:.3f} "
        f"A {radius} {radius} 0 "
        f"{large_arc} 1 {x2:.3f} {y2:.3f} Z"
    )


def render_languages_svg(
    languages: dict[str, int],
) -> str:
    # Remove zero-byte entries.
    languages = {
        name: value
        for name, value in languages.items()
        if value > 0
    }

    total = sum(languages.values())

    if total == 0:
        raise ValueError("No language statistics available.")

    sorted_languages = sorted(
        languages.items(),
        key=lambda item: item[1],
        reverse=True,
    )

    # Keep the visualization readable.
    top_languages = sorted_languages[:7]
    remaining = sorted_languages[7:]

    if remaining:
        top_languages.append(
            ("Other", sum(value for _, value in remaining))
        )

    width = 900
    height = max(340, 100 + len(top_languages) * 36)

    cx = 175
    cy = height / 2 + 15
    radius = 120

    paths = []
    legend = []

    current_angle = -90

    for index, (language, byte_count) in enumerate(top_languages):
        percentage = byte_count / total
        angle = percentage * 360

        color = LANGUAGE_COLORS.get(language, "#8b949e")

        if len(top_languages) == 1:
            paths.append(
                f'<circle cx="{cx}" cy="{cy}" '
                f'r="{radius}" fill="{color}"/>'
            )
        else:
            paths.append(
                f'<path d="{describe_arc(cx, cy, radius, current_angle, current_angle + angle)}" '
                f'fill="{color}" stroke="#0d1117" stroke-width="1"/>'
            )

        legend_y = 65 + index * 36

        legend.append(f"""
        <rect x="390" y="{legend_y - 11}"
              width="12" height="12" rx="3"
              fill="{color}"/>

        <text x="414" y="{legend_y}"
              class="language">
            {html.escape(language)}
        </text>

        <text x="850" y="{legend_y}"
              class="percentage">
            {percentage:.1%}
        </text>
        """)

        current_angle += angle

    return f"""\
<svg xmlns="http://www.w3.org/2000/svg"
     width="{width}" height="{height}"
     viewBox="0 0 {width} {height}"
     role="img" aria-label="GitHub repository language distribution">

  <style>
    .title {{
      fill: #e6edf3;
      font: 600 20px sans-serif;
    }}

    .language {{
      fill: #c9d1d9;
      font: 14px sans-serif;
    }}

    .percentage {{
      fill: #e6edf3;
      font: 600 14px monospace;
      text-anchor: end;
    }}

    .subtitle {{
      fill: #8b949e;
      font: 11px sans-serif;
    }}
  </style>

  <text x="20" y="30" class="title">
    My GitHub Languages
  </text>

  <text x="20" y="48" class="subtitle">
    Based on repository source code
  </text>

  {''.join(paths)}
  {''.join(legend)}

</svg>
"""


# ---------------------------------------------------------
# README UPDATE
# ---------------------------------------------------------

def update_readme() -> None:
    readme = README_PATH.read_text(encoding="utf-8")

    pattern = re.compile(
        re.escape(START_MARKER)
        + r".*?"
        + re.escape(END_MARKER),
        re.DOTALL,
    )

    replacement = (
        f"{START_MARKER}\n\n"
        '<p align="center">\n'
        '  <img src="assets/projects.svg" '
        'alt="My Python packages" width="100%" />\n'
        '</p>\n\n'
        '<p align="center">\n'
        '  <img src="assets/languages.svg" '
        'alt="My GitHub languages" width="100%" />\n'
        '</p>\n\n'
        f"{END_MARKER}"
    )

    updated, count = pattern.subn(replacement, readme)

    if count != 1:
        raise RuntimeError(
            "Expected exactly one pair of custom content markers "
            f"in {README_PATH}, found {count}."
        )

    README_PATH.write_text(updated, encoding="utf-8")


# ---------------------------------------------------------
# MAIN
# ---------------------------------------------------------

def main() -> None:
    ASSETS_PATH.mkdir(parents=True, exist_ok=True)

    # Generate package showcase.
    projects = [
        fetch_project(project)
        for project in PROJECTS
    ]

    PROJECTS_SVG_PATH.write_text(
        render_projects_svg(projects),
        encoding="utf-8",
    )

    print(f"Generated: {PROJECTS_SVG_PATH}")

    # Generate language distribution.
    language_stats = fetch_language_stats()

    if not language_stats:
        raise RuntimeError("No GitHub language statistics found.")

    LANGUAGES_SVG_PATH.write_text(
        render_languages_svg(language_stats),
        encoding="utf-8",
    )

    print(f"Generated: {LANGUAGES_SVG_PATH}")

    # Update README.
    update_readme()

    print(f"Updated: {README_PATH}")


if __name__ == "__main__":
    main()
