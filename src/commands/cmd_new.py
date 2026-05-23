"""new命令：创建新小说的完整交互流程"""

import os

import config as cfg_mod
import state
import runner
import streamer
from display import step, success, error, info, divider, header, \
    prompt_input, confirm, show_file_preview, progress_bar


def run(cfg):
    novels_dir = cfg.get("novels_dir", "novels")
    os.makedirs(novels_dir, exist_ok=True)

    # 1. 收集参数
    divider()
    topic = prompt_input("小说主题（描述你想要的故事）")
    if not topic:
        error("主题不能为空")
        return

    genre = prompt_input("小说类型（玄幻/科幻/言情/悬疑/...）", "玄幻")
    num_chapters = int(prompt_input("总章节数", "10"))
    word_number = int(prompt_input("每章字数", "3000"))
    guidance = prompt_input("额外写作指导（可选，回车跳过）", "")

    # 2. 创建目录
    slug = state.slugify(topic)
    novel_dir = os.path.join(novels_dir, slug)
    if os.path.exists(novel_dir):
        idx = 1
        while os.path.exists(f"{novel_dir}_{idx}"):
            idx += 1
        novel_dir = f"{novel_dir}_{idx}"
    os.makedirs(novel_dir, exist_ok=True)
    state.save_meta(novel_dir, topic, genre, num_chapters, word_number, guidance)
    success(f"小说目录: {novel_dir}")

    # 3. 生成架构
    divider()
    step("Step 1/4: 生成小说架构（核心种子→角色→世界观→情节）...")
    info("  这一步需要4次LLM调用，请耐心等待...")
    ok = runner.run_architecture(cfg, novel_dir, topic, genre, num_chapters, word_number, guidance)
    if not ok:
        error("架构生成失败，请检查API配置后重试: python main.py continue")
        return
    success("架构生成完成")
    show_file_preview(os.path.join(novel_dir, "Novel_architecture.txt"), "小说架构")

    if not confirm("架构看起来OK？继续生成章节大纲？"):
        info("已暂停。稍后使用 python main.py continue 继续")
        return

    # 4. 生成蓝图
    divider()
    step("Step 2/4: 生成章节大纲...")
    ok = runner.run_blueprint(cfg, novel_dir, num_chapters, guidance)
    if not ok:
        error("大纲生成失败")
        return
    success("章节大纲生成完成")
    show_file_preview(os.path.join(novel_dir, "Novel_directory.txt"), "章节大纲")

    if not confirm("大纲看起来OK？开始逐章生成正文？"):
        info("已暂停。稍后使用 python main.py continue 继续")
        return

    # 5. 逐章生成
    _generate_chapters(cfg, novel_dir, 1, num_chapters, word_number, guidance)


def _generate_chapters(cfg, novel_dir, start_chapter, num_chapters, word_number, guidance):
    """从指定章节开始生成"""
    divider()
    step(f"Step 3-4: 逐章生成正文（第{start_chapter}章 → 第{num_chapters}章）")

    for ch in range(start_chapter, num_chapters + 1):
        divider()
        print(f"\n{progress_bar(ch - 1, num_chapters)}")
        step(f"正在生成第 {ch}/{num_chapters} 章...")

        try:
            content = streamer.stream_chapter(
                cfg, novel_dir, ch, word_number, guidance
            )
            if not content:
                error(f"第{ch}章生成内容为空，跳过定稿")
                continue

            info(f"  正在定稿第{ch}章（更新摘要和角色状态）...")
            runner.run_finalize(cfg, novel_dir, ch, word_number)
            success(f"第{ch}章完成 ({len(content)}字)")

        except KeyboardInterrupt:
            info(f"\n已中断。当前进度到第{ch}章。使用 python main.py continue 继续")
            return
        except Exception as e:
            error(f"第{ch}章生成出错: {e}")
            info("使用 python main.py continue 从此处继续")
            return

    divider()
    print(f"\n{progress_bar(num_chapters, num_chapters)}")
    header("小说生成完毕！")
    success(f"所有 {num_chapters} 章已完成，文件保存在: {novel_dir}/chapters/")
