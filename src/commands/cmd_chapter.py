"""chapter命令：生成/重新生成指定章节"""

import os

import config as cfg_mod
import state
import runner
import streamer
from display import step, success, error, info, divider, confirm


def run(cfg, chapter_num):
    novels_dir = cfg.get("novels_dir", "novels")
    active = state.find_active(novels_dir)

    if not active:
        all_novels = state.list_novels(novels_dir)
        if all_novels:
            active = all_novels[-1]
        else:
            error("没有找到小说项目。使用 python main.py new 创建")
            return

    novel_dir = active["novel_dir"]
    meta = active["meta"]
    total = active["total_chapters"] or meta["num_chapters"]
    word_number = meta["word_number"]
    guidance = meta.get("guidance", "")

    info(f"小说: {meta['topic']}")
    info(f"目录: {novel_dir}")

    if chapter_num < 1 or chapter_num > total:
        error(f"章节编号须在 1-{total} 之间")
        return

    if not active["has_architecture"] or not active["has_blueprint"]:
        error("请先完成架构和大纲生成。使用 python main.py continue")
        return

    chapter_file = os.path.join(novel_dir, "chapters", f"chapter_{chapter_num}.txt")
    if os.path.exists(chapter_file) and os.path.getsize(chapter_file) > 0:
        if not confirm(f"第{chapter_num}章已存在，确定重新生成？"):
            info("已取消")
            return

    divider()
    step(f"生成第 {chapter_num}/{total} 章...")

    try:
        content = streamer.stream_chapter(cfg, novel_dir, chapter_num, word_number, guidance)
        if not content:
            error("生成内容为空")
            return

        info("  正在定稿...")
        runner.run_finalize(cfg, novel_dir, chapter_num, word_number)
        success(f"第{chapter_num}章完成 ({len(content)}字)")
    except Exception as e:
        error(f"生成出错: {e}")
