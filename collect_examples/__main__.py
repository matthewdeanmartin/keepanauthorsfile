import os
import re
import shutil
import sys
from pathlib import Path
from typing import List, Protocol, runtime_checkable, Optional
import requests
from bs4 import BeautifulSoup
import os
import requests
from pathlib import Path

TOP_RANGE = 100


# Generate all combinations of base names and extensions, including case variants
def generate_filenames():
    # Base filenames (case-sensitive variations)
    base_names = ["AUTHORS", "THANKS", "CONTRIBUTORS", "CREDITS", "HUMANS"]

    # File extensions to consider (including empty string for no extension)
    extensions = ["", ".txt", ".md", ".rst"]

    filenames = set()
    for base in base_names:
        for case_variant in {base.upper(), base.title(), base.lower()}:
            for ext in extensions:
                filenames.add(f"{case_variant}{ext}")
    return sorted(filenames)


SEARCH_FILENAMES = list(generate_filenames())


@runtime_checkable
class TopProjectsProvider(Protocol):
    def get_top_projects(self, limit: int) -> List[str]:
        ...


class WheelodexProvider:
    def __init__(self, url: str = "https://www.wheelodex.org/rdepends-leaders/"):
        self.url = url

    def get_top_projects(self, limit: int) -> List[str]:
        resp = requests.get(self.url)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        project_links = soup.select("table tr td:first-child a")
        project_names = [a.text.strip() for a in project_links if a.text.strip()]
        return project_names[:limit]


class PyPIStatsProvider:
    def __init__(self, url: str = "https://pypistats.org/top"):
        self.url = url

    def get_top_projects(self, limit: int = 100) -> List[str]:
        resp = requests.get(self.url)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        project_links = soup.find_all("a", href=True)
        pattern = re.compile(r"^/packages/([a-zA-Z0-9_.-]+)$")
        project_names = []

        for link in project_links:
            match = pattern.match(link['href'])
            if match:
                name = match.group(1)
                if name not in project_names:
                    project_names.append(name)
                if len(project_names) >= limit:
                    break

        return project_names


def get_repo_url_from_pypi(project_name: str) -> Optional[str]:
    if not project_name:
        raise ValueError("No project name provided")
    try:
        resp = requests.get(f"https://pypi.org/pypi/{project_name}/json")
        resp.raise_for_status()
        data = resp.json()
        repo = data["info"].get("project_urls", {}).get("Source") \
               or data["info"].get("project_urls", {}).get("Repository") \
               or data["info"].get("project_urls", {}).get("repository") \
               or data["info"].get("project_urls", {}).get("Code") \
               or data["info"].get("project_urls", {}).get("code") \
               or data["info"].get("project_urls", {}).get("source") \
               or data["info"].get("home_page") \
               or data["info"].get("Homepage") \
               or data["info"].get("homepage")
        if not repo:
            print(data["info"].get("project_urls", {}))
        return repo
    except Exception:
        return None


def try_download_author_files(repo_url: str, project_name: str, results_dir: Path) -> None:
    if not repo_url or "github.com" not in repo_url:
        return

    # Read token from environment
    token = os.getenv("GITHUB_TOKEN")
    headers = {"Authorization": f"token {token}"} if token else {}

    user_repo = repo_url.rstrip("/").split("github.com/")[-1].replace(".git", "")

    for branch in ["main", "master"]:
        for filename in SEARCH_FILENAMES:
            raw_url = f"https://raw.githubusercontent.com/{user_repo}/{branch}/{filename}"
            try:
                response = requests.get(raw_url, headers=headers, timeout=5)
                if response.status_code == 200 and response.text.strip():
                    dest_dir = results_dir / project_name
                    dest_dir.mkdir(parents=True, exist_ok=True)
                    (dest_dir / filename).write_text(response.text, encoding="utf-8")
                    print(f"✔️ Found and saved: {filename}")
            except requests.RequestException as e:
                # Optionally log or print the error for debugging
                continue


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Collect author/thanks/etc. files from top Python projects")
    parser.add_argument("--provider", choices=["wheelodex", "pypistats"], default="wheelodex",
                        help="Which provider to use for top projects list")
    parser.add_argument("--limit", type=int, default=TOP_RANGE, help="How many projects to process")
    parser.add_argument("--results", type=Path, default=Path("results"), help="Where to store results")
    args = parser.parse_args()

    if args.provider == "wheelodex":
        provider = WheelodexProvider()
    else:
        provider = PyPIStatsProvider()

    top_projects = provider.get_top_projects(args.limit)
    print(f"Found {len(top_projects)} projects")

    for project in top_projects:
        print(f"Processing {project} ...")
        repo_url = get_repo_url_from_pypi(project)
        if not repo_url:
            print(f"  Skipping {project}: cannot determine repo URL")
            continue
        try_download_author_files(repo_url, project, args.results)


if __name__ == "__main__":
    main()
