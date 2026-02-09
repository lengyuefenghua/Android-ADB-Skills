"""
UI 操作辅助模块
提供标准化的 UI 元素查找、验证、操作流程

每个操作都遵循严格的验证流程：
1. 获取 UI 信息
2. 查找元素（优先精确匹配，其次模糊匹配）
3. 执行操作
4. 验证结果（对比 UI 变化）
"""
import sys
import os
import time
import subprocess
import re

# 导入共享的 ADB 客户端模块
sys.path.insert(0, os.path.dirname(__file__))
from adb_client import get_device


def get_ui_info() -> str:
    """获取当前界面的结构化 UI 信息

    Returns:
        str: 结构化 UI 层次结构
    """
    try:
        scripts_dir = os.path.dirname(os.path.abspath(__file__))
        runtime_dir = os.path.join(os.path.dirname(scripts_dir), 'runtime')
        python_exe = os.path.join(runtime_dir, 'python.exe')
        automation_script = os.path.join(scripts_dir, 'automation.py')

        result = subprocess.run(
            [python_exe, '-X', 'utf8', automation_script, 'ui-dump', '--format', 'structured'],
            capture_output=True,
            text=True,
            timeout=10,
            encoding='utf-8',
            errors='ignore'
        )

        return result.stdout if result.returncode == 0 else ""
    except Exception as e:
        return ""


def find_element(marker: str, ui_info: str = None, search_hint: bool = True) -> dict:
    """查找 UI 元素（优先精确匹配，其次模糊匹配）

    Args:
        marker: 要查找的标记（文本或提示信息）
        ui_info: UI 信息（如果为 None，则重新获取）
        search_hint: 是否搜索 hint 字段

    Returns:
        dict: 元素信息：
            {
                'found': bool,           # 是否找到
                'clickable': bool,       # 是否可点击
                'focusable': bool,       # 是否可聚焦
                'focused': bool,         # 是否已聚焦
                'center_x': int,         # 中心点 X 坐标
                'center_y': int,         # 中心点 Y 坐标
                'text': str,             # 元素文本
                'hint': str,             # 提示信息
                'type': str,             # 元素类型
            }
            如果未找到，返回 {'found': False}
    """
    if ui_info is None:
        ui_info = get_ui_info()

    if not ui_info:
        return {'found': False}

    lines = ui_info.split('\n')

    # 优先级1: 精确匹配 [TextView] Text: "marker"
    for i, line in enumerate(lines):
        if f'[TextView] Text: {marker}' in line:
            return _extract_element_info(lines, i)

    # 优先级2: 精确匹配 [View] Hint: "marker"
    if search_hint:
        for i, line in enumerate(lines):
            if f'[View] Hint: {marker}' in line:
                return _extract_element_info(lines, i)

    # 优先级3: 模糊匹配 Text 包含 marker
    for i, line in enumerate(lines):
        if '[TextView] Text:' in line and marker in line:
            return _extract_element_info(lines, i)

    # 优先级4: 模糊匹配 Hint 包含 marker
    if search_hint:
        for i, line in enumerate(lines):
            if '[View] Hint:' in line and marker in line:
                return _extract_element_info(lines, i)

    return {'found': False}


def _extract_element_info(lines: list, text_line_idx: int) -> dict:
    """从文本行提取完整元素信息

    Args:
        lines: UI 信息行列表
        text_line_idx: 文本所在行的索引

    Returns:
        dict: 元素信息字典
    """
    # 向上查找最近的元素定义行（包含 Clickable, Focusable, Focused）
    attr_line_idx = -1
    for j in range(max(0, text_line_idx - 5), text_line_idx):
        line = lines[j]
        if 'Clickable:' in line and 'Focusable:' in line and 'Focused:' in line:
            # 解析属性
            clickable = 'Clickable: True' in line
            focusable = 'Focusable: True' in line
            focused = 'Focused: True' in line

            # 提取元素类型（第一个词）
            parts = line.split()
            elem_type = parts[0] if parts else 'Unknown'

            attr_line_idx = j
            break

    if attr_line_idx == -1:
        return {'found': False}

    # 向下查找 Center 坐标（限制在属性行和文本行之间）
    for k in range(attr_line_idx + 1, min(text_line_idx + 1, len(lines))):
        if 'Center:' in lines[k]:
            match = re.search(r'Center: \((\d+), (\d+)\)', lines[k])
            if match:
                center_x = int(match.group(1))
                center_y = int(match.group(2))

                # 提取文本内容
                text_line = lines[text_line_idx]
                text_match = re.search(r'Text: ([^\[]+)', text_line)
                text = text_match.group(1).strip() if text_match else ''

                # 提取 hint 内容
                hint_match = re.search(r'Hint: ([^\[]+)', text_line)
                hint = hint_match.group(1).strip() if hint_match else ''

                return {
                    'found': True,
                    'clickable': clickable,
                    'focusable': focusable,
                    'focused': focused,
                    'center_x': center_x,
                    'center_y': center_y,
                    'text': text,
                    'hint': hint,
                    'type': elem_type
                }

    return {'found': False}


def tap_element(x: int, y: int) -> bool:
    """点击指定坐标

    Args:
        x: X 坐标
        y: Y 坐标

    Returns:
        bool: 是否成功
    """
    try:
        device = get_device()
        device.shell(f"input tap {x} {y}")
        return True
    except Exception as e:
        return False


def tap_by_text(marker: str) -> dict:
    """通过文本查找并点击元素（标准化流程）

    流程：
    1. 获取 UI 信息
    2. 查找元素（优先精确匹配，其次模糊匹配）
    3. 如果未找到，返回失败
    4. 点击元素
    5. 再次获取 UI 信息
    6. 判断界面是否变化

    Args:
        marker: 元素文本标记

    Returns:
        dict: 操作结果
            {
                'success': bool,        # 是否成功
                'message': str,         # 结果消息
                'found': bool,          # 是否找到元素
            }
    """
    # 步骤1: 获取 UI 信息
    before_ui = get_ui_info()

    # 步骤2: 查找元素
    element = find_element(marker, before_ui)
    if not element.get('found'):
        return {
            'success': False,
            'message': f'未找到包含文本 "{marker}" 的元素',
            'found': False
        }

    # 步骤3: 执行点击
    if not tap_element(element['center_x'], element['center_y']):
        return {
            'success': False,
            'message': f'点击元素失败: {marker}',
            'found': True
        }

    # 步骤4: 等待并验证
    time.sleep(0.5)
    after_ui = get_ui_info()

    # 步骤5: 判断界面变化
    if after_ui != before_ui:
        return {
            'success': True,
            'message': f'成功点击 "{marker}"，界面已变化',
            'found': True
        }
    else:
        return {
            'success': True,
            'message': f'点击 "{marker}" 完成，但界面无响应',
            'found': True
        }


def tap_by_hint(hint: str) -> dict:
    """通过提示信息查找并点击元素（标准化流程）

    Args:
        hint: 元素提示信息

    Returns:
        dict: 操作结果（格式同 tap_by_text）
    """
    # 步骤1: 获取 UI 信息
    before_ui = get_ui_info()

    # 步骤2: 查找元素
    element = find_element(hint, before_ui, search_hint=True)
    if not element.get('found'):
        return {
            'success': False,
            'message': f'未找到包含提示 "{hint}" 的元素',
            'found': False
        }

    # 步骤3: 执行点击
    if not tap_element(element['center_x'], element['center_y']):
        return {
            'success': False,
            'message': f'点击元素失败: {hint}',
            'found': True
        }

    # 步骤4: 等待并验证
    time.sleep(0.5)
    after_ui = get_ui_info()

    # 步骤5: 判断界面变化
    if after_ui != before_ui:
        return {
            'success': True,
            'message': f'成功点击 "{hint}"，界面已变化',
            'found': True
        }
    else:
        return {
            'success': True,
            'message': f'点击 "{hint}" 完成，但界面无响应',
            'found': True
        }


def input_text(marker: str, text: str) -> dict:
    """在指定元素中输入文本（标准化流程）

    流程：
    1. 获取 UI 信息
    2. 查找元素（优先精确匹配，其次模糊匹配）
    3. 如果未找到，返回失败
    4. 检查焦点，没有焦点则点击并从步骤1重新开始
    5. 输入文本
    6. 再次获取 UI 信息
    7. 验证文本是否已输入

    Args:
        marker: 输入框的标记（文本或提示信息）
        text: 要输入的文本

    Returns:
        dict: 操作结果
            {
                'success': bool,        # 是否成功
                'message': str,         # 结果消息
                'found': bool,          # 是否找到元素
                'inputted': bool,       # 是否已输入
            }
    """
    return _input_text_recursive(marker, text, max_retries=1)


def _input_text_recursive(marker: str, text: str, max_retries: int = 1, retry_count: int = 0) -> dict:
    """递归实现输入文本（处理焦点获取）

    Args:
        marker: 输入框标记
        text: 要输入的文本
        max_retries: 最大重试次数
        retry_count: 当前重试次数

    Returns:
        dict: 操作结果
    """
    device = get_device()

    # 步骤1: 获取 UI 信息
    ui_info = get_ui_info()

    # 步骤2: 查找元素
    element = find_element(marker, ui_info, search_hint=True)
    if not element.get('found'):
        return {
            'success': False,
            'message': f'未找到输入框 "{marker}"',
            'found': False,
            'inputted': False
        }

    # 步骤3: 检查焦点
    if not element.get('focused', False):
        # 没有焦点，需要点击获取
        if retry_count >= max_retries:
            return {
                'success': False,
                'message': f'输入框 "{marker}" 无法获取焦点',
                'found': True,
                'inputted': False
            }

        # 点击获取焦点
        if not tap_element(element['center_x'], element['center_y']):
            return {
                'success': False,
                'message': f'点击输入框获取焦点失败: {marker}',
                'found': True,
                'inputted': False
            }

        # 等待焦点切换
        time.sleep(0.5)

        # 递归重新开始
        return _input_text_recursive(marker, text, max_retries, retry_count + 1)

    # 步骤4: 有焦点，执行输入
    # 检查是否包含中文（ADB 不支持）
    has_chinese = any('\u4e00' <= char <= '\u9fff' for char in text)

    if has_chinese:
        return {
            'success': False,
            'message': f'输入包含中文字符，ADB input text 不支持中文: {text}',
            'found': True,
            'inputted': False
        }

    # 转义并输入
    escaped_text = text.replace("'", "\\'").replace('"', '\\"').replace(" ", "%s")
    device.shell(f"input text '{escaped_text}'")

    # 等待输入完成
    time.sleep(0.5)

    # 步骤5: 验证输入结果
    new_ui_info = get_ui_info()

    # 查找元素并验证文本
    new_element = find_element(marker, new_ui_info, search_hint=True)

    # 检查文本是否已输入（在元素的新文本中）
    if text in new_ui_info and (f'Text: {text}' in new_ui_info or text in str(new_element)):
        return {
            'success': True,
            'message': f'成功在 "{marker}" 中输入文本: {text}',
            'found': True,
            'inputted': True
        }
    else:
        return {
            'success': True,
            'message': f'已在 "{marker}" 发送输入命令: {text}（无法验证是否成功）',
            'found': True,
            'inputted': True
        }


def swipe(x1: int, y1: int, x2: int, y2: int, duration: int = 300) -> dict:
    """滑动操作（标准化流程）

    流程：
    1. 获取滑动前 UI 信息
    2. 执行滑动
    3. 获取滑动后 UI 信息
    4. 判断界面是否变化

    Args:
        x1: 起始 X 坐标
        y1: 起始 Y 坐标
        x2: 结束 X 坐标
        y2: 结束 Y 坐标
        duration: 滑动时长（毫秒）

    Returns:
        dict: 操作结果
            {
                'success': bool,        # 是否成功
                'message': str,         # 结果消息
            }
    """
    device = get_device()

    # 步骤1: 获取滑动前 UI
    before_ui = get_ui_info()

    # 步骤2: 执行滑动
    try:
        device.shell(f"input swipe {x1} {y1} {x2} {y2} {duration}")
    except Exception as e:
        return {
            'success': False,
            'message': f'滑动失败: {str(e)}'
        }

    # 步骤3: 等待滑动完成
    time.sleep(0.5)

    # 步骤4: 获取滑动后 UI
    after_ui = get_ui_info()

    # 步骤5: 判断界面变化
    if after_ui != before_ui:
        return {
            'success': True,
            'message': f'滑动成功 ({x1}, {y1}) -> ({x2}, {y2})，界面已变化'
        }
    else:
        return {
            'success': True,
            'message': f'滑动完成 ({x1}, {y1}) -> ({x2}, {y2})，但界面无明显变化'
        }
