"""
UI 自动化和系统诊断脚本
提供 UI 层次结构、UI 测试、元素查找、日志收集、性能分析、Bug 报告、设备重启等功能
"""
import sys
import os
import argparse
import tempfile
import time
import base64
import re
import xml.etree.ElementTree as ET

# 导入共享的 ADB 客户端模块
sys.path.insert(0, os.path.dirname(__file__))
from adb_client import get_device


def format_ui_hierarchy(xml_content: str, max_elements: int = 500) -> str:
    """Convert UI hierarchy XML to AI-friendly structured text format.

    Args:
        xml_content: UI hierarchy XML string
        max_elements: Maximum number of elements to output (default 500)

    Returns:
        str: Structured UI information with format:
            ViewType (Clickable: bool, Focusable: bool, Focused: bool)
                Center: (x, y)
                [TextView] Text: text content
                [View] Hint: hint information

    Note:
        - Automatically filters invalid coordinates (0, 0)
        - Elements sorted by priority: has text > interactive > special > others
        - Children indented 4 spaces relative to parent
    """
    try:
        root = ET.fromstring(xml_content)

        # 递归遍历 XML 树，收集元素信息
        elements = []

        def extract_element_info(node, depth=0):
            """提取元素信息"""
            # 获取元素属性
            class_name = node.get('class', '')
            if '.' in class_name:
                class_name = class_name.split('.')[-1]

            clickable = node.get('clickable', 'false') == 'true'
            focusable = node.get('focusable', 'false') == 'true'
            focused = node.get('focused', 'false') == 'true'

            # 获取文本内容（需要在后面使用）
            text = node.get('text', '')
            content_desc = node.get('content-desc', '')
            hint = node.get('hint', '')

            # 获取 bounds 并计算中心点
            bounds = node.get('bounds', '')
            center = ""
            valid_bounds = False
            if bounds:
                # bounds 格式: "[x1,y1][x2,y2]"
                match = re.search(r'\[(\d+),(\d+)\]\[(\d+),(\d+)\]', bounds)
                if match:
                    x1, y1, x2, y2 = map(int, match.groups())
                    # 过滤无效坐标（0,0）
                    if x1 > 0 or y1 > 0 or x2 > 0 or y2 > 0:
                        center_x = (x1 + x2) // 2
                        center_y = (y1 + y2) // 2
                        center = f"Center: ({center_x}, {center_y})"
                        valid_bounds = True

            # 跳过无效坐标的元素（通常是布局容器）
            if not valid_bounds and class_name in ['FrameLayout', 'LinearLayout', 'View']:
                if not text and not content_desc:
                    return

            # 构建元素信息
            element_lines = []
            indent = "    " * depth

            # 第一行：元素类型和属性
            attr_str = f"Clickable: {clickable}, Focusable: {focusable}, Focused: {focused}"
            element_lines.append(f"{indent}{class_name} ({attr_str})")

            # 第二行：中心坐标
            if center:
                element_lines.append(f"{indent}    {center}")

            # 第三行及之后：文本和提示
            if text:
                element_lines.append(f"{indent}    [TextView] Text: {text}")
            if content_desc:
                element_lines.append(f"{indent}    [View] Hint: {content_desc}")

            elements.append('\n'.join(element_lines))

            # 递归处理子元素
            for child in node:
                extract_element_info(child, depth + 1)

        # 开始遍历
        for child in root:
            extract_element_info(child)

        # 过滤和限制
        # 优先级：有文本 > 可交互 > 特殊元素 > 其他
        def get_priority(line):
            if '[TextView] Text:' in line:
                return 3
            if 'Clickable: True' in line:
                return 2
            if any(x in line for x in ['Button', 'EditText', 'ImageView', 'ImageButton']):
                return 1
            return 0

        # 排序并限制数量
        unique_lines = []
        seen = set()
        for elem_block in '\n'.join(elements).split('\n\n'):
            if elem_block and elem_block not in seen:
                seen.add(elem_block)
                # 检查块中是否有重要内容
                lines = elem_block.split('\n')
                # 只要有属性或文本就保留
                has_content = any('[TextView]' in l or '[View] Hint:' in l for l in lines)
                if has_content or 'Clickable: True' in lines[0]:
                    unique_lines.append(elem_block)

        # 按 priority 排序
        unique_lines.sort(key=get_priority, reverse=True)

        # 截断
        if len(unique_lines) > max_elements:
            unique_lines = unique_lines[:max_elements]
            truncated_msg = f"\n\n... (省略 {len(unique_lines) - max_elements} 个元素，共 {len(unique_lines)} 个元素显示)"
        else:
            truncated_msg = ""

        return '\n\n'.join(unique_lines) + truncated_msg

    except Exception as e:
        return f"格式化 UI 层次结构失败: {str(e)}"


def dump_ui_hierarchy(format: str = "xml") -> str:
    """获取界面层次结构

    Args:
        format: 输出格式，可选值：
            - "xml"（默认）：返回原始 XML 格式
            - "structured"：返回 AI 友好的结构化文本格式

    Returns:
        str: UI 层次结构（XML 或结构化文本）

    Examples:
        >>> # 获取 XML 格式
        >>> dump_ui_hierarchy()
        '<?xml version...>'

        >>> # 获取结构化格式
        >>> dump_ui_hierarchy(format="structured")
        'View (Clickable: True, ...)\\n    Center: (100, 200)\\n    ...'
    """
    try:
        device = get_device()
        device.shell("uiautomator dump /sdcard/ui_hierarchy.xml")

        # 创建临时文件
        with tempfile.NamedTemporaryFile(suffix='.xml', delete=False) as temp_file:
            temp_path = temp_file.name

        # 拉取文件
        device.pull("/sdcard/ui_hierarchy.xml", temp_path)
        device.shell("rm /sdcard/ui_hierarchy.xml")

        # 读取内容
        with open(temp_path, 'r', errors='ignore') as file:
            content = file.read()

        # 删除临时文件
        os.remove(temp_path)

        # 根据格式返回
        if format == "structured":
            return format_ui_hierarchy(content)
        else:
            # 如果内容太长，只返回部分
            if len(content) > 10000:
                content = content[:10000] + "...\n[UI层次结构太长，只显示前面部分]"
            return content

    except Exception as e:
        return f"获取UI层次结构失败: {str(e)}"


def run_ui_test(test_steps: str) -> str:
    """执行UI测试步骤

    Args:
        test_steps: UI测试步骤，格式为每行一个命令，支持的命令有:
                  tap x y - 点击坐标
                  swipe x1 y1 x2 y2 [duration] - 滑动
                  text "content" - 输入文本
                  wait seconds - 等待秒数
                  press keycode - 按下按键
                  home - 按Home键
                  back - 按返回键

    Returns:
        str: 执行结果
    """
    try:
        device = get_device()
        results = []

        lines = test_steps.strip().split('\n')
        for line in lines:
            line = line.strip()
            if not line or line.startswith('#'):
                continue

            parts = line.split()
            cmd = parts[0].lower()

            if cmd == 'tap' and len(parts) >= 3:
                x, y = int(parts[1]), int(parts[2])
                device.shell(f"input tap {x} {y}")
                results.append(f"点击 ({x}, {y})")

            elif cmd == 'swipe' and len(parts) >= 5:
                x1, y1, x2, y2 = int(parts[1]), int(parts[2]), int(parts[3]), int(parts[4])
                duration = parts[5] if len(parts) >= 6 else "300"
                device.shell(f"input swipe {x1} {y1} {x2} {y2} {duration}")
                results.append(f"滑动 ({x1}, {y1}) 到 ({x2}, {y2})")

            elif cmd == 'text' and len(parts) >= 2:
                text = ' '.join(parts[1:])
                if text.startswith('"') and text.endswith('"'):
                    text = text[1:-1]
                escaped_text = text.replace("'", "\\'").replace('"', '\\"').replace(" ", "%s")
                device.shell(f"input text '{escaped_text}'")
                results.append(f"输入文本: {text}")

            elif cmd == 'wait' and len(parts) >= 2:
                seconds = float(parts[1])
                time.sleep(seconds)
                results.append(f"等待 {seconds} 秒")

            elif cmd == 'press' and len(parts) >= 2:
                keycode = parts[1]
                device.shell(f"input keyevent {keycode}")
                results.append(f"按下按键 {keycode}")

            elif cmd == 'home':
                device.shell("input keyevent 3")
                results.append("按下Home键")

            elif cmd == 'back':
                device.shell("input keyevent 4")
                results.append("按下返回键")

            else:
                results.append(f"未识别的命令: {line}")

            # 每个操作后短暂等待
            time.sleep(0.5)

        return "执行结果:\n" + "\n".join(results)
    except Exception as e:
        return f"执行UI测试失败: {str(e)}"


def check_element_exists(text: str) -> str:
    """检查界面上是否存在包含指定文本的元素（使用标准化流程）

    Args:
        text: 要查找的文本内容

    Returns:
        str: 检查结果
    """
    try:
        from ui_helper import find_element

        element = find_element(text)
        if element.get('found'):
            return f"找到包含文本 '{text}' 的元素"
        else:
            return f"未找到包含文本 '{text}' 的元素"
    except Exception as e:
        return f"检查元素失败: {str(e)}"


def tap_element_by_text(text: str) -> str:
    """点击包含指定文本的UI元素（使用标准化流程）

    Args:
        text: 元素包含的文本

    Returns:
        str: 操作结果
    """
    try:
        from ui_helper import tap_by_text, tap_by_hint

        # 优先尝试通过文本点击
        result = tap_by_text(text)
        if result.get('found'):
            return result['message']

        # 如果没找到，尝试通过 hint 点击
        result_hint = tap_by_hint(text)
        return result_hint['message']

    except Exception as e:
        return f"点击文本元素失败: {str(e)}"


def collect_device_logs(duration: int = 10) -> str:
    """收集设备日志

    Args:
        duration: 收集日志的时长（秒），默认10秒

    Returns:
        str: 日志内容
    """
    try:
        device = get_device()

        # 清除旧日志
        device.shell("logcat -c")

        # 收集指定时长的日志
        print(f"正在收集 {duration} 秒的设备日志...")
        time.sleep(duration)

        # 获取日志
        logs = device.shell(f"logcat -d -v threadtime")

        # 如果日志太长，只返回最后部分
        if len(logs) > 10000:
            logs = "...\n[日志太长，只显示最后部分]\n" + logs[-10000:]

        return logs
    except Exception as e:
        return f"收集设备日志失败: {str(e)}"


def analyze_performance(package_name: str, duration: int = 10) -> str:
    """分析应用性能

    Args:
        package_name: 应用包名
        duration: 分析时长（秒），默认10秒

    Returns:
        str: 性能分析结果
    """
    try:
        device = get_device()

        # 启动应用
        device.shell(f"monkey -p {package_name} -c android.intent.category.LAUNCHER 1")
        time.sleep(2)  # 等待应用启动

        # 收集性能数据
        print(f"正在收集 {duration} 秒的性能数据...")
        performance_data = []

        start_time = time.time()
        while time.time() - start_time < duration:
            # 获取内存使用
            mem_info = device.shell(f"dumpsys meminfo {package_name}")

            # 获取CPU使用
            cpu_info = device.shell(f"top -n 1 | grep {package_name}")

            # 获取电池消耗
            battery_info = device.shell("dumpsys battery | grep level")

            performance_data.append(f"时间点: {time.time() - start_time:.2f}秒\n"
                                  f"CPU: {cpu_info.strip()}\n"
                                  f"电池: {battery_info.strip()}\n"
                                  f"内存摘要: {' '.join(mem_info.split()[:20]) if mem_info else '无法获取'}")

            time.sleep(1)

        return "性能分析结果:\n\n" + "\n\n".join(performance_data)
    except Exception as e:
        return f"分析应用性能失败: {str(e)}"


def take_bugreport() -> str:
    """获取系统 Bug 报告

    Returns:
        str: Bug 报告内容
    """
    try:
        device = get_device()
        device.shell("bugreport > /sdcard/bugreport.txt")

        # 创建临时文件
        with tempfile.NamedTemporaryFile(suffix='.txt', delete=False) as temp_file:
            temp_path = temp_file.name

        # 拉取报告
        device.pull("/sdcard/bugreport.txt", temp_path)
        device.shell("rm /sdcard/bugreport.txt")

        # 读取报告内容
        with open(temp_path, 'r', errors='ignore') as file:
            content = file.read()

        # 删除临时文件
        os.remove(temp_path)

        # 如果报告过长，只返回前面部分
        if len(content) > 10000:
            content = content[:10000] + "...\n[Bug报告太长，只显示前面部分]"

        return content
    except Exception as e:
        return f"获取Bug报告失败: {str(e)}"


def reboot_device() -> str:
    """重启设备

    Returns:
        str: 操作结果
    """
    try:
        device = get_device()
        device.shell("reboot")
        return "设备正在重启..."
    except Exception as e:
        return f"重启设备失败: {str(e)}"


def main():
    """主函数，处理命令行参数"""
    parser = argparse.ArgumentParser(
        description="Android UI 自动化和系统诊断工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s ui-dump                      获取 UI 层次结构
  %(prog)s ui-test test.txt             运行 UI 测试脚本
  %(prog)s find-text "设置"              查找包含文本的元素
  %(prog)s tap-text "设置"               点击包含文本的元素
  %(prog)s logs --duration 30            收集 30 秒日志
  %(prog)s performance com.example.app  分析应用性能
  %(prog)s bugreport                     获取 Bug 报告
  %(prog)s reboot                       重启设备
        """
    )

    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # ui-dump 命令
    ui_dump_parser = subparsers.add_parser("ui-dump", help="获取 UI 层次结构")
    ui_dump_parser.add_argument("--format", choices=["xml", "structured"], default="xml",
                               help="输出格式: xml（默认）或 structured（结构化文本）")

    # ui-test 命令
    test_parser = subparsers.add_parser("ui-test", help="运行 UI 测试脚本")
    test_parser.add_argument("script_file", help="测试脚本文件")

    # find-text 命令
    find_parser = subparsers.add_parser("find-text", help="查找包含文本的 UI 元素")
    find_parser.add_argument("text", help="要查找的文本")

    # tap-text 命令
    tap_parser = subparsers.add_parser("tap-text", help="点击包含文本的 UI 元素")
    tap_parser.add_argument("text", help="元素包含的文本")

    # logs 命令
    logs_parser = subparsers.add_parser("logs", help="收集设备日志")
    logs_parser.add_argument("--duration", type=int, default=10, help="收集时长（秒）")

    # performance 命令
    perf_parser = subparsers.add_parser("performance", help="分析应用性能")
    perf_parser.add_argument("package", help="应用包名")
    perf_parser.add_argument("--duration", type=int, default=10, help="分析时长（秒）")

    # bugreport 命令
    subparsers.add_parser("bugreport", help="获取系统 Bug 报告")

    # reboot 命令
    subparsers.add_parser("reboot", help="重启设备")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    try:
        if args.command == "ui-dump":
            result = dump_ui_hierarchy(args.format)
        elif args.command == "ui-test":
            with open(args.script_file, 'r') as f:
                test_steps = f.read()
            result = run_ui_test(test_steps)
        elif args.command == "find-text":
            result = check_element_exists(args.text)
        elif args.command == "tap-text":
            result = tap_element_by_text(args.text)
        elif args.command == "logs":
            result = collect_device_logs(args.duration)
        elif args.command == "performance":
            result = analyze_performance(args.package, args.duration)
        elif args.command == "bugreport":
            result = take_bugreport()
        elif args.command == "reboot":
            result = reboot_device()
        else:
            parser.print_help()
            return

        print(result)
    except Exception as e:
        print(f"错误: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
