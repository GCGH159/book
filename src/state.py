"""小说状态检测：从磁盘文件推断进度"""

import os
import json
import re


def detect(novel_dir):
    """检测小说目录的当前状态"""
    arch_file = os.path.join(novel_dir, "Novel_architecture.txt")
    dir_file = os.path.join(novel_dir, "Novel_directory.txt")
    partial_file = os.path.join(novel_dir, "partial_architecture.json")
    chapters_dir = os.path.join(novel_dir, "chapters")

    has_architecture = os.path.exists(arch_file) and os.path.getsize(arch_file) > 0
    has_blueprint = os.path.exists(dir_file) and os.path.getsize(dir_file) > 0
    in_progress_arch = os.path.exists(partial_file)

    total_chapters = 0
    if has_blueprint:
        try:
            from chapter_directory_parser import parse_chapter_blueprint
            with open(dir_file, 'r', encoding='utf-8') as f:
                bp_text = f.read()
            chapters_list = parse_chapter_blueprint(bp_text)
            total_chapters = len(chapters_list)
        except Exception:
            total_chapters = _count_chapters_fallback(dir_file)

    completed = 0
    if os.path.isdir(chapters_dir):
        for fname in os.listdir(chapters_dir):
            m = re.match(r'chapter_(\d+)\.txt', fname)
            if m:
                fpath = os.path.join(chapters_dir, fname)
                if os.path.getsize(fpath) > 0:
                    completed = max(completed, int(m.group(1)))

    return {
        "novel_dir": novel_dir,
        "has_architecture": has_architecture,
        "has_blueprint": has_blueprint,
        "in_progress_architecture": in_progress_arch,
        "total_chapters": total_chapters,
        "completed_chapters": completed,
        "next_chapter": completed + 1,
        "is_complete": has_blueprint and completed >= total_chapters > 0,
    }


def _count_chapters_fallback(dir_file):
    """不依赖后端的备用章节计数"""
    try:
        with open(dir_file, 'r', encoding='utf-8') as f:
            text = f.read()
        return len(re.findall(r'第\s*\d+\s*章', text))
    except Exception:
        return 0


def save_meta(novel_dir, topic, genre, num_chapters, word_number, guidance=""):
    """保存小说元信息"""
    meta = {
        "topic": topic,
        "genre": genre,
        "num_chapters": num_chapters,
        "word_number": word_number,
        "guidance": guidance,
    }
    path = os.path.join(novel_dir, ".novel_meta.json")
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)


def load_meta(novel_dir):
    """加载小说元信息"""
    path = os.path.join(novel_dir, ".novel_meta.json")
    if not os.path.exists(path):
        return None
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def list_novels(novels_dir):
    """列出所有小说及其状态"""
    if not os.path.isdir(novels_dir):
        return []
    results = []
    for name in sorted(os.listdir(novels_dir)):
        d = os.path.join(novels_dir, name)
        if os.path.isdir(d):
            meta = load_meta(d)
            if meta:
                st = detect(d)
                st["name"] = name
                st["meta"] = meta
                results.append(st)
    return results


def find_active(novels_dir):
    """找到未完成的小说，返回最近修改的那个"""
    novels = list_novels(novels_dir)
    incomplete = [n for n in novels if not n["is_complete"]]
    if not incomplete:
        return None
    incomplete.sort(key=lambda n: os.path.getmtime(n["novel_dir"]), reverse=True)
    return incomplete[0]


def slugify(text):
    """将文本转为目录名"""
    text = re.sub(r'[^\w一-鿿]+', '_', text)
    text = text.strip('_')[:50]
    return text or "novel"
