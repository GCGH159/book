#!/usr/bin/env python3
"""AI小说生成器 - CLI入口"""

import os
import sys
import argparse

BACKEND_PATH = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'AI_NovelGenerator'))
sys.path.insert(0, BACKEND_PATH)

from config import load_or_create, get_config_path
from display import header


def main():
    parser = argparse.ArgumentParser(description='AI小说生成器')
    parser.add_argument('--config', default=None, help='配置文件路径')
    sub = parser.add_subparsers(dest='command')

    sub.add_parser('new', help='开始创作新小说')
    sub.add_parser('continue', help='继续未完成的小说')
    sub.add_parser('status', help='查看所有小说进度')

    p_ch = sub.add_parser('chapter', help='生成/重新生成指定章节')
    p_ch.add_argument('number', type=int, help='章节编号')

    sub.add_parser('review', help='对最新章节进行一致性检查')

    args = parser.parse_args()
    config_path = args.config or get_config_path()
    cfg = load_or_create(config_path)

    header('AI 小说生成器')

    if args.command == 'new':
        from commands.cmd_new import run
        run(cfg)
    elif args.command == 'continue':
        from commands.cmd_continue import run
        run(cfg)
    elif args.command == 'status':
        from commands.cmd_status import run
        run(cfg)
    elif args.command == 'chapter':
        from commands.cmd_chapter import run
        run(cfg, args.number)
    elif args.command == 'review':
        from commands.cmd_review import run
        run(cfg)
    else:
        parser.print_help()
        print('\n使用示例:')
        print('  python main.py new        # 创作新小说')
        print('  python main.py continue   # 继续未完成的小说')
        print('  python main.py status     # 查看进度')
        print('  python main.py chapter 5  # 生成第5章')
        print('  python main.py review     # 一致性检查')


if __name__ == '__main__':
    main()
