"""配置管理：加载/创建配置，支持环境变量覆盖"""

import os
import json

DEFAULTS = {
    "interface_format": "OpenAI",
    # "api_key": "49b3ff997e95baed9cdaa9359b5d5a35",
    "api_key": "YOUR_API_KEY_HERE",
    # "base_url": "https://idealab.alibaba-inc.com/api/openai/v1",
    "base_url": "YOUR_BASE_URL_HERE",
    # "model_name": "qwen3.7-max",
    "model_name": "YOUR_MODEL_NAME_HERE",
    "temperature": 0.7,
    "max_tokens": 4096,
    "timeout": 600,
    "word_number": 3000,
    "novels_dir": os.path.join(os.path.dirname(os.path.abspath(__file__)), "novels"),
    "embedding": {
        "enabled": False,
        "interface_format": "OpenAI",
        "api_key": "",
        "base_url": "",
        "model_name": "text-embedding-ada-002",
        "retrieval_k": 2
    }
}


def get_config_path():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")


def load_or_create(config_path):
    if os.path.exists(config_path):
        with open(config_path, 'r', encoding='utf-8') as f:
            cfg = json.load(f)
        for k, v in DEFAULTS.items():
            cfg.setdefault(k, v)
        if isinstance(cfg.get("embedding"), dict):
            for ek, ev in DEFAULTS["embedding"].items():
                cfg["embedding"].setdefault(ek, ev)
    else:
        cfg = dict(DEFAULTS)
        cfg["novels_dir"] = os.path.join(os.path.dirname(os.path.abspath(config_path)), "novels")
        os.makedirs(os.path.dirname(config_path), exist_ok=True)
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
    return cfg


def get(cfg, key):
    """获取配置值，环境变量优先"""
    env_map = {
        "api_key": "OPENAI_API_KEY",
        "base_url": "OPENAI_BASE_URL",
        "model_name": "OPENAI_MODEL",
    }
    if key in env_map and os.environ.get(env_map[key]):
        return os.environ[env_map[key]]
    return cfg.get(key, DEFAULTS.get(key))


def get_embedding(cfg):
    """获取embedding配置，返回dict"""
    emb = cfg.get("embedding", DEFAULTS["embedding"])
    return {
        "enabled": emb.get("enabled", False),
        "api_key": emb.get("api_key", ""),
        "base_url": emb.get("base_url", ""),
        "interface_format": emb.get("interface_format", "OpenAI"),
        "model_name": emb.get("model_name", "text-embedding-ada-002"),
        "retrieval_k": emb.get("retrieval_k", 2),
    }


def save(cfg, config_path):
    with open(config_path, 'w', encoding='utf-8') as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)
