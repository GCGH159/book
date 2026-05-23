"""后端调用封装：架构生成、蓝图生成、章节定稿"""

import os
import io
import contextlib
import logging

import config as cfg_mod


def _suppress(func, *args, **kwargs):
    """抑制后端的stdout调试输出"""
    with contextlib.redirect_stdout(io.StringIO()):
        return func(*args, **kwargs)


def _llm_kwargs(cfg):
    """提取LLM参数"""
    return {
        "interface_format": cfg_mod.get(cfg, "interface_format"),
        "api_key": cfg_mod.get(cfg, "api_key"),
        "base_url": cfg_mod.get(cfg, "base_url"),
        "llm_model": cfg_mod.get(cfg, "model_name"),
        "temperature": cfg.get("temperature", 0.7),
        "max_tokens": cfg.get("max_tokens", 4096),
        "timeout": cfg.get("timeout", 600),
    }


def _embedding_kwargs(cfg):
    """提取embedding参数（禁用时传空值，后端会优雅降级）"""
    emb = cfg_mod.get_embedding(cfg)
    return {
        "embedding_api_key": emb["api_key"] or "",
        "embedding_url": emb["base_url"] or "",
        "embedding_interface_format": emb["interface_format"] or "OpenAI",
        "embedding_model_name": emb["model_name"] or "text-embedding-ada-002",
    }


def run_architecture(cfg, novel_dir, topic, genre, num_chapters, word_number, guidance=""):
    """生成小说架构（核心种子→角色→世界观→情节）"""
    from novel_generator.architecture import Novel_architecture_generate
    kw = _llm_kwargs(cfg)
    _suppress(
        Novel_architecture_generate,
        topic=topic,
        genre=genre,
        number_of_chapters=num_chapters,
        word_number=word_number,
        filepath=novel_dir,
        user_guidance=guidance,
        **kw
    )
    arch_file = os.path.join(novel_dir, "Novel_architecture.txt")
    return os.path.exists(arch_file) and os.path.getsize(arch_file) > 0


def run_blueprint(cfg, novel_dir, num_chapters, guidance=""):
    """生成章节蓝图（大纲）"""
    from novel_generator.blueprint import Chapter_blueprint_generate
    kw = _llm_kwargs(cfg)
    _suppress(
        Chapter_blueprint_generate,
        filepath=novel_dir,
        number_of_chapters=num_chapters,
        user_guidance=guidance,
        **kw
    )
    dir_file = os.path.join(novel_dir, "Novel_directory.txt")
    return os.path.exists(dir_file) and os.path.getsize(dir_file) > 0


def run_finalize(cfg, novel_dir, chapter_num, word_number):
    """定稿章节：更新摘要、角色状态、向量库"""
    from novel_generator.finalization import finalize_chapter
    kw = _llm_kwargs(cfg)
    emb = _embedding_kwargs(cfg)
    _suppress(
        finalize_chapter,
        novel_number=chapter_num,
        word_number=word_number,
        api_key=kw["api_key"],
        base_url=kw["base_url"],
        model_name=kw["llm_model"],
        temperature=kw["temperature"],
        filepath=novel_dir,
        interface_format=kw["interface_format"],
        max_tokens=kw["max_tokens"],
        timeout=kw["timeout"],
        **emb
    )
    return True


def run_consistency_check(cfg, novel_dir, chapter_num):
    """一致性检查"""
    from consistency_checker import check_consistency
    from utils import read_file

    arch_file = os.path.join(novel_dir, "Novel_architecture.txt")
    char_file = os.path.join(novel_dir, "character_state.txt")
    summary_file = os.path.join(novel_dir, "global_summary.txt")
    chapter_file = os.path.join(novel_dir, "chapters", f"chapter_{chapter_num}.txt")

    kw = _llm_kwargs(cfg)
    result = _suppress(
        check_consistency,
        novel_setting=read_file(arch_file),
        character_state=read_file(char_file),
        global_summary=read_file(summary_file),
        chapter_text=read_file(chapter_file),
        api_key=kw["api_key"],
        base_url=kw["base_url"],
        model_name=kw["llm_model"],
        temperature=0.3,
        interface_format=kw["interface_format"],
        max_tokens=kw["max_tokens"],
        timeout=kw["timeout"]
    )
    return result
