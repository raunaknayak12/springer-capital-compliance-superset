"""
Generate COMMIT_LOG.md from Git repository history.
"""
import subprocess
import os

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMMIT_LOG_PATH = os.path.join(REPO_ROOT, "COMMIT_LOG.md")

def generate_commit_log():
    cmd = ["git", "log", "--reverse", "--pretty=format:%h|%ad|%an|%s", "--date=short"]
    result = subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True, check=True)
    lines = result.stdout.strip().split("\n")

    markdown = "# Git Commit Log\n\n"
    markdown += "| # | Commit | Date | Author | Message |\n"
    markdown += "|---|---|---|---|---|\n"

    for idx, line in enumerate(lines, 1):
        if not line.strip():
            continue
        parts = line.split("|", 3)
        if len(parts) == 4:
            chash, date, author, msg = parts
            markdown += f"| C{idx:02d} | `{chash}` | {date} | {author} | {msg} |\n"

    with open(COMMIT_LOG_PATH, "w", encoding="utf-8") as f:
        f.write(markdown)
    print(f"Generated COMMIT_LOG.md with {len(lines)} commits.")

if __name__ == "__main__":
    generate_commit_log()
