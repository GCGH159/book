"""review命令：对最新章节进行一致性检查"""

import state
import runner
from display import step, success, error, info, divider, header


def run(cfg):
    novels_dir = cfg.get("novels_dir", "novels")

    all_novels = state.list_novels(novels_dir)
    if not all_novels:
        error("没有找到小说项目")
        return

    # 选最近修改的有章节的小说
    candidates = [n for n in all_novels if n["completed_chapters"] > 0]
    if not candidates:
        error("没有已完成的章节可供检查")
        return

    import os
    candidates.sort(key=lambda n: os.path.getmtime(n["novel_dir"]), reverse=True)
    novel = candidates[0]
    novel_dir = novel["novel_dir"]
    chapter_num = novel["completed_chapters"]
    meta = novel["meta"]

    header(f"一致性检查: {meta['topic']}")
    info(f"检查第 {chapter_num} 章")
    divider()

    step("正在分析...")
    try:
        result = runner.run_consistency_check(cfg, novel_dir, chapter_num)
        divider()
        print(result)
        divider()
        if "无明显冲突" in result or "无冲突" in result:
            success("检查通过，未发现明显冲突")
        else:
            info("检查完成，请查看上方分析结果")
    except Exception as e:
        error(f"检查出错: {e}")
