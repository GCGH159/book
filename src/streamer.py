"""流式章节生成：构建prompt后流式输出"""

import os
import io
import contextlib

import config as cfg_mod
from display import step, info


def stream_chapter(cfg, novel_dir, chapter_num, word_number, guidance="",
                   characters_involved="", key_items="", scene_location="", time_constraint=""):
    """构建章节prompt，然后流式生成内容"""
    from novel_generator.chapter import build_chapter_prompt
    from utils import clear_file_content, save_string_to_txt

    kw_llm = {
        "api_key": cfg_mod.get(cfg, "api_key"),
        "base_url": cfg_mod.get(cfg, "base_url"),
        "model_name": cfg_mod.get(cfg, "model_name"),
        "temperature": cfg.get("temperature", 0.7),
        "max_tokens": cfg.get("max_tokens", 4096),
        "timeout": cfg.get("timeout", 600),
        "interface_format": cfg_mod.get(cfg, "interface_format"),
    }
    emb = cfg_mod.get_embedding(cfg)
    kw_emb = {
        "embedding_api_key": emb["api_key"] or "",
        "embedding_url": emb["base_url"] or "",
        "embedding_interface_format": emb["interface_format"] or "OpenAI",
        "embedding_model_name": emb["model_name"] or "text-embedding-ada-002",
        "embedding_retrieval_k": emb["retrieval_k"] if emb["enabled"] else 0,
    }

    # Step 1: 构建prompt（抑制后端调试输出）
    info("  准备章节上下文...")
    with contextlib.redirect_stdout(io.StringIO()):
        prompt_text = build_chapter_prompt(
            filepath=novel_dir,
            novel_number=chapter_num,
            word_number=word_number,
            user_guidance=guidance,
            characters_involved=characters_involved,
            key_items=key_items,
            scene_location=scene_location,
            time_constraint=time_constraint,
            **kw_llm,
            **kw_emb,
        )

    # Step 2: 流式生成
    from langchain_openai import ChatOpenAI
    from langchain_core.messages import HumanMessage

    llm = ChatOpenAI(
        model=kw_llm["model_name"],
        api_key=kw_llm["api_key"],
        base_url=kw_llm["base_url"],
        temperature=kw_llm["temperature"],
        max_tokens=kw_llm["max_tokens"],
        timeout=kw_llm["timeout"],
        streaming=True,
    )

    chunks = []
    for chunk in llm.stream([HumanMessage(content=prompt_text)]):
        text = chunk.content
        if text:
            print(text, end="", flush=True)
            chunks.append(text)
    print()

    content = "".join(chunks)

    # 清理markdown围栏
    if content.startswith("```"):
        lines = content.split('\n')
        if lines[-1].strip() == '```':
            lines = lines[1:-1]
        else:
            lines = lines[1:]
        content = '\n'.join(lines)

    # Step 3: 保存
    chapters_dir = os.path.join(novel_dir, "chapters")
    os.makedirs(chapters_dir, exist_ok=True)
    chapter_file = os.path.join(chapters_dir, f"chapter_{chapter_num}.txt")
    clear_file_content(chapter_file)
    save_string_to_txt(content, chapter_file)

    return content
