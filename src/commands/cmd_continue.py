"""continue命令：恢复未完成的小说"""

import os

import config as cfg_mod
import state
import runner
import streamer
from display import step, success, error, info, divider, confirm, progress_bar, header


def run(cfg):
    novels_dir = cfg.get("novels_dir", "novels")
    active = state.find_active(novels_dir)

    if not active:
        # 列出所有小说让用户选择
        all_novels = state.list_novels(novels_dir)
        if not all_novels:
            error("没有找到任何小说项目。使用 python main.py new 创建新小说")
            return
        info("所有小说都已完成。如需重新生成某章，使用 python main.py chapter N")
        return

    novel_dir = active["novel_dir"]
    meta = active["meta"]
    topic = meta["topic"]
    genre = meta["genre"]
    num_chapters = meta["num_chapters"]
    word_number = meta["word_number"]
    guidance = meta.get("guidance", "")

    header(f"继续: {topic}")
    info(f"类型: {genre} | 目标: {num_chapters}章 × {word_number}字")
    info(f"目录: {novel_dir}")
    divider()

    # 检查架构
    if not active["has_architecture"]:
        if active["in_progress_architecture"]:
            step("检测到未完成的架构生成，继续...")
        else:
            step("Step 1: 生成小说架构...")
        ok = runner.run_architecture(cfg, novel_dir, topic, genre, num_chapters, word_number, guidance)
        if not ok:
            error("架构生成失败")
            return
        success("架构生成完成")

    # 检查蓝图
    if not active["has_blueprint"]:
        step("Step 2: 生成章节大纲...")
        ok = runner.run_blueprint(cfg, novel_dir, num_chapters, guidance)
        if not ok:
            error("大纲生成失败")
            return
        success("章节大纲生成完成")

    # 重新检测状态
    st = state.detect(novel_dir)
    completed = st["completed_chapters"]
    total = st["total_chapters"] or num_chapters

    if completed >= total:
        success(f"小说已全部完成！共 {total} 章")
        return

    info(f"进度: {progress_bar(completed, total)}")
    start = completed + 1

    if not confirm(f"从第{start}章继续生成？"):
        info("已取消")
        return

    # 逐章生成
    from commands.cmd_new import _generate_chapters
    _generate_chapters(cfg, novel_dir, start, total, word_number, guidance)
