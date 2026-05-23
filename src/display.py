"""终端显示工具"""

import sys

BOLD = '\033[1m'
DIM = '\033[2m'
GREEN = '\033[32m'
YELLOW = '\033[33m'
RED = '\033[31m'
CYAN = '\033[36m'
RESET = '\033[0m'


def header(title):
    print(f"\n{BOLD}{'=' * 50}")
    print(f"  {title}")
    print(f"{'=' * 50}{RESET}\n")


def step(msg):
    print(f"{CYAN}▶ {msg}{RESET}")


def success(msg):
    print(f"{GREEN}✓ {msg}{RESET}")


def error(msg):
    print(f"{RED}✗ {msg}{RESET}")


def info(msg):
    print(f"{DIM}{msg}{RESET}")


def divider():
    print(f"{DIM}{'─' * 50}{RESET}")


def progress_bar(current, total, width=30):
    filled = int(width * current / total) if total > 0 else 0
    bar = '█' * filled + '░' * (width - filled)
    pct = current / total * 100 if total > 0 else 0
    return f"[{bar}] {current}/{total} ({pct:.0f}%)"


def prompt_input(msg, default=""):
    hint = f" [{default}]" if default else ""
    val = input(f"{YELLOW}? {msg}{hint}: {RESET}").strip()
    return val if val else default


def confirm(msg, default=True):
    hint = "[Y/n]" if default else "[y/N]"
    val = input(f"{YELLOW}? {msg} {hint}: {RESET}").strip().lower()
    if not val:
        return default
    return val in ('y', 'yes')


def show_file_preview(filepath, label, max_lines=40):
    """预览文件内容"""
    if not filepath or not __import__('os').path.exists(filepath):
        info(f"{label}: (文件不存在)")
        return
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    divider()
    print(f"{BOLD}【{label}】{RESET}")
    divider()
    for line in lines[:max_lines]:
        print(line, end='')
    if len(lines) > max_lines:
        info(f"\n... 共 {len(lines)} 行，已显示前 {max_lines} 行")
    print()
