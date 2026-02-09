"""
输入模拟脚本
提供文本输入和按键模拟功能
使用标准化 UI 操作流程
"""
import sys
import os
import argparse
from typing import Optional

# 导入共享的 ADB 客户端模块
sys.path.insert(0, os.path.dirname(__file__))
from adb_client import get_device
from ui_helper import input_text_in_element, find_element_by_text


def input_text_simple(text: str) -> str:
    """输入文本（简单模式，不验证）

    Args:
        text: 要输入的文本

    Returns:
        str: 操作结果
    """
    try:
        device = get_device()
        # 转义特殊字符
        escaped_text = text.replace("'", "\\'").replace('"', '\\"').replace(" ", "%s")
        device.shell(f"input text '{escaped_text}'")
        return f"成功输入文本: {text}"
    except Exception as e:
        return f"输入文本失败: {str(e)}"


def input_text_with_element(element_marker: str, text: str) -> str:
    """在指定元素中输入文本（标准化流程，带验证）

    Args:
        element_marker: 输入框的标记（文本或提示信息）
        text: 要输入的文本

    Returns:
        str: 操作结果
    """
    try:
        result = input_text_in_element(element_marker, text)
        return result['message']
    except Exception as e:
        return f"输入文本失败: {str(e)}"


def press_key(keycode: int) -> str:
    """按下指定按键

    Args:
        keycode: 按键代码，例如：4 (返回键)，3 (Home键)，26 (电源键)

    Returns:
        str: 操作结果
    """
    try:
        device = get_device()
        device.shell(f"input keyevent {keycode}")
        return f"成功按下按键: {keycode}"
    except Exception as e:
        return f"按键失败: {str(e)}"


def press_back() -> str:
    """按下返回键

    Returns:
        str: 操作结果
    """
    try:
        device = get_device()
        device.shell("input keyevent 4")
        return "成功按下返回键"
    except Exception as e:
        return f"按键失败: {str(e)}"


def press_home() -> str:
    """按下Home键

    Returns:
        str: 操作结果
    """
    try:
        device = get_device()
        device.shell("input keyevent 3")
        return "成功按下Home键"
    except Exception as e:
        return f"按键失败: {str(e)}"


def press_app_switch() -> str:
    """按下应用切换键（多任务键）

    Returns:
        str: 操作结果
    """
    try:
        device = get_device()
        device.shell("input keyevent 187")
        return "成功按下应用切换键"
    except Exception as e:
        return f"按键失败: {str(e)}"


def main():
    """主函数，处理命令行参数"""
    parser = argparse.ArgumentParser(
        description="Android 输入模拟工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s text "Hello World"              输入文本（简单模式）
  %(prog)s input "名称" "内容"              在标记为"名称"的输入框中输入"内容"（标准化流程）
  %(prog)s key 4                            按下返回键
  %(prog)s back                             按下返回键（快捷方式）
  %(prog)s home                             按下Home键（快捷方式）
  %(prog)s apps                             按下应用切换键（快捷方式）

常用按键代码:
  3 - Home键      4 - 返回键      26 - 电源键
  24 - 音量+      25 - 音量-      187 - 应用切换
        """
    )

    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # text 命令（简单模式，不验证）
    text_parser = subparsers.add_parser("text", help="输入文本（简单模式，不验证）")
    text_parser.add_argument("content", help="要输入的文本内容")

    # input 命令（标准化流程，带验证）
    input_parser = subparsers.add_parser("input", help="在指定输入框中输入文本（标准化流程）")
    input_parser.add_argument("element", help="输入框的标记（文本或提示信息）")
    input_parser.add_argument("content", help="要输入的文本内容")

    # key 命令
    key_parser = subparsers.add_parser("key", help="按下指定按键")
    key_parser.add_argument("keycode", type=int, help="按键代码")

    # 快捷按键命令
    subparsers.add_parser("back", help="按下返回键")
    subparsers.add_parser("home", help="按下Home键")
    subparsers.add_parser("apps", help="按下应用切换键")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    try:
        if args.command == "text":
            result = input_text_simple(args.content)
        elif args.command == "input":
            result = input_text_with_element(args.element, args.content)
        elif args.command == "key":
            result = press_key(args.keycode)
        elif args.command == "back":
            result = press_back()
        elif args.command == "home":
            result = press_home()
        elif args.command == "apps":
            result = press_app_switch()
        else:
            parser.print_help()
            return

        print(result)
    except Exception as e:
        print(f"错误: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
