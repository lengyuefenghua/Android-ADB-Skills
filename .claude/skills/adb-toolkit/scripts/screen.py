"""
屏幕操作脚本
提供截图、录屏、点击、滑动等功能
使用标准化 UI 操作流程
"""
import sys
import os
import argparse
import tempfile
import time
import base64
from typing import Optional

# 导入共享的 ADB 客户端模块
sys.path.insert(0, os.path.dirname(__file__))
from adb_client import get_device, ensure_default_device
from ui_helper import tap_by_text, tap_by_hint, tap_element, swipe as ui_swipe


def take_screenshot() -> str:
    """截取设备屏幕

    Returns:
        str: base64 编码的截图数据
    """
    try:
        device = get_device()

        # 创建临时文件存储截图
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as temp_file:
            temp_path = temp_file.name

        # 在设备上截图并保存到临时文件
        device.shell("screencap -p /sdcard/screenshot.png")
        device.pull("/sdcard/screenshot.png", temp_path)
        device.shell("rm /sdcard/screenshot.png")

        # 将图片转换为base64
        with open(temp_path, 'rb') as img_file:
            base64_data = base64.b64encode(img_file.read()).decode('utf-8')

        # 删除临时文件
        os.remove(temp_path)

        # 直接返回 base64 字符串，不添加前缀以避免被系统处理
        # 如果需要完整的 data URI，可以取消注释下面的行
        # return f"data:image/png;base64,{base64_data}"
        return base64_data
    except Exception as e:
        return f"截图失败: {str(e)}"


def record_screen(duration: int = 5) -> str:
    """录制设备屏幕

    Args:
        duration: 录制时长（秒）

    Returns:
        str: base64 编码的视频数据
    """
    try:
        device = get_device()

        # 创建临时文件存储视频
        with tempfile.NamedTemporaryFile(suffix='.mp4', delete=False) as temp_file:
            temp_path = temp_file.name

        # 在设备上录制屏幕
        device.shell(f"screenrecord --time-limit {duration} /sdcard/screenrecord.mp4")
        time.sleep(duration + 1)  # 等待录制完成

        # 将视频拉到本地
        device.pull("/sdcard/screenrecord.mp4", temp_path)
        device.shell("rm /sdcard/screenrecord.mp4")

        # 将视频转换为base64
        with open(temp_path, 'rb') as video_file:
            base64_data = base64.b64encode(video_file.read()).decode('utf-8')

        # 删除临时文件
        os.remove(temp_path)

        return f"data:video/mp4;base64,{base64_data}"
    except Exception as e:
        return f"录屏失败: {str(e)}"


def tap_screen(x: int, y: int) -> str:
    """点击屏幕上的指定位置（标准化流程）

    Args:
        x: 横坐标
        y: 纵坐标

    Returns:
        str: 操作结果
    """
    try:
        # 执行点击
        if not tap_element(x, y):
            return f"点击失败: ({x}, {y})"

        # 等待并返回
        time.sleep(0.5)
        return f"成功点击位置 ({x}, {y})"
    except Exception as e:
        return f"点击失败: {str(e)}"


def tap_by_text_cmd(marker: str) -> str:
    """通过文本查找并点击元素（标准化流程）

    Args:
        marker: 元素文本标记

    Returns:
        str: 操作结果
    """
    try:
        result = tap_by_text(marker)
        return result['message']
    except Exception as e:
        return f"点击失败: {str(e)}"


def tap_by_hint_cmd(hint: str) -> str:
    """通过提示信息查找并点击元素（标准化流程）

    Args:
        hint: 元素提示信息

    Returns:
        str: 操作结果
    """
    try:
        result = tap_by_hint(hint)
        return result['message']
    except Exception as e:
        return f"点击失败: {str(e)}"


def multi_tap(taps: list) -> str:
    """多点点击屏幕

    Args:
        taps: 点击坐标列表，格式为 [{"x": 100, "y": 200}, {"x": 300, "y": 400}]

    Returns:
        str: 操作结果
    """
    try:
        results = []
        for point in taps:
            x = point.get("x")
            y = point.get("y")
            if x is not None and y is not None:
                tap_result = tap_screen(x, y)
                results.append(tap_result)
                time.sleep(0.5)  # 点击间隔

        return f"成功执行多点点击: {', '.join(results)}"
    except Exception as e:
        return f"多点点击失败: {str(e)}"


def swipe(start_x: int, start_y: int, end_x: int, end_y: int, duration: int = 300) -> str:
    """在屏幕上滑动（标准化流程）

    Args:
        start_x: 起始横坐标
        start_y: 起始纵坐标
        end_x: 结束横坐标
        end_y: 结束纵坐标
        duration: 滑动持续时间（毫秒）

    Returns:
        str: 操作结果
    """
    try:
        result = ui_swipe(start_x, start_y, end_x, end_y, duration)
        return result['message']
    except Exception as e:
        return f"滑动失败: {str(e)}"


def main():
    """主函数，处理命令行参数"""
    parser = argparse.ArgumentParser(
        description="Android 屏幕操作工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s screenshot                          截图
  %(prog)s record --duration 10                录屏10秒
  %(prog)s tap 500 500                         点击坐标(500,500)
  %(prog)s tap-by-text "保存"                   点击包含"保存"文本的元素
  %(prog)s tap-by-hint "刷新"                   点击提示为"刷新"的元素
  %(prog)s swipe 500 1000 500 500              向上滑动
  %(prog)s swipe 500 500 100 500 --duration 500  向左滑动(500ms)
        """
    )

    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # screenshot 命令
    subparsers.add_parser("screenshot", help="截取屏幕")

    # record 命令
    record_parser = subparsers.add_parser("record", help="录制屏幕")
    record_parser.add_argument("--duration", type=int, default=5, help="录制时长（秒）")

    # tap 命令
    tap_parser = subparsers.add_parser("tap", help="点击屏幕坐标")
    tap_parser.add_argument("x", type=int, help="横坐标")
    tap_parser.add_argument("y", type=int, help="纵坐标")

    # tap-by-text 命令
    tap_text_parser = subparsers.add_parser("tap-by-text", help="通过文本查找并点击元素")
    tap_text_parser.add_argument("marker", help="元素文本标记")

    # tap-by-hint 命令
    tap_hint_parser = subparsers.add_parser("tap-by-hint", help="通过提示信息查找并点击元素")
    tap_hint_parser.add_argument("hint", help="元素提示信息")

    # swipe 命令
    swipe_parser = subparsers.add_parser("swipe", help="滑动屏幕")
    swipe_parser.add_argument("x1", type=int, help="起始横坐标")
    swipe_parser.add_argument("y1", type=int, help="起始纵坐标")
    swipe_parser.add_argument("x2", type=int, help="结束横坐标")
    swipe_parser.add_argument("y2", type=int, help="结束纵坐标")
    swipe_parser.add_argument("--duration", type=int, default=300, help="滑动持续时间（毫秒）")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    try:
        if args.command == "screenshot":
            result = take_screenshot()
        elif args.command == "record":
            result = record_screen(args.duration)
        elif args.command == "tap":
            result = tap_screen(args.x, args.y)
        elif args.command == "tap-by-text":
            result = tap_by_text_cmd(args.marker)
        elif args.command == "tap-by-hint":
            result = tap_by_hint_cmd(args.hint)
        elif args.command == "swipe":
            result = swipe(args.x1, args.y1, args.x2, args.y2, args.duration)
        else:
            parser.print_help()
            return

        print(result)
    except Exception as e:
        print(f"错误: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
