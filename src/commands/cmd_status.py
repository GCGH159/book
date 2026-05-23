"""status命令：显示所有小说的进度"""

import state
from display import info, success, error, divider, progress_bar, header


def run(cfg):
    novels_dir = cfg.get("novels_dir", "novels")
    novels = state.list_novels(novels_dir)

    if not novels:
        info("暂无小说项目。使用 python main.py new 创建新小说")
        return

    for n in novels:
        meta = n["meta"]
        total = n["total_chapters"] or meta["num_chapters"]
        completed = n["completed_chapters"]

        divider()
        status_icon = "✓" if n["is_complete"] else "…"
        print(f"  {status_icon} {meta['topic']}")
        print(f"    类型: {meta['genre']} | 每章 {meta['word_number']} 字")
        print(f"    {progress_bar(completed, total)}")
        print(f"    目录: {n['novel_dir']}")

        if not n["has_architecture"]:
            stage = "等待架构生成"
        elif not n["has_blueprint"]:
            stage = "等待大纲生成"
        elif n["is_complete"]:
            stage = "已完成"
        else:
            stage = f"等待生成第{n['next_chapter']}章"

        if n["in_progress_architecture"]:
            stage += " (架构生成中断，可恢复)"
        print(f"    状态: {stage}")

    divider()
    total_novels = len(novels)
    done = sum(1 for n in novels if n["is_complete"])
    info(f"共 {total_novels} 部小说，{done} 部已完成")
