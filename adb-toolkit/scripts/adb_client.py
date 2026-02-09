"""
ADB 客户端共享模块
提供统一的 ADB 客户端初始化和设备选择功能
支持多设备管理、设备别名、快捷编号选择
支持本地 ADB 可执行文件（Windows 版本）
"""
from typing import Optional, Dict
import os
import sys
import json
import subprocess
import time

# 项目根目录（使用相对路径）
SCRIPT_DIR = os.path.dirname(__file__)
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
LIB_DIR = os.path.join(PROJECT_ROOT, 'lib')
BIN_DIR = os.path.join(PROJECT_ROOT, 'bin')

# 添加 lib 到 Python 路径
if LIB_DIR not in sys.path:
    sys.path.insert(0, LIB_DIR)

from ppadb.client import Client as AdbClient

# Windows ADB 可执行文件
ADB_EXECUTABLE = os.path.join(BIN_DIR, 'adb.exe')


def get_adb_executable() -> Optional[str]:
    """
    获取本地 ADB 可执行文件路径（仅限 bin/ 目录）

    Returns:
        str: ADB 可执行文件的完整路径，如果找不到则返回 None
    """
    # 只检查本地 ADB
    if os.path.exists(ADB_EXECUTABLE):
        return ADB_EXECUTABLE

    return None


def start_adb_server() -> bool:
    """
    启动 ADB 服务器（使用本地 bin/adb.exe）

    Returns:
        bool: 是否成功启动
    """
    adb_path = get_adb_executable()

    if not adb_path:
        print('[错误] 未找到 ADB 可执行文件')
        print()
        print('请确保以下文件存在:')
        print(f'  {os.path.join(PROJECT_ROOT, "bin", "adb.exe")}')
        return False

    try:
        # 检查 ADB 服务器是否已运行
        result = subprocess.run(
            [adb_path, 'start-server'],
            capture_output=True,
            text=True,
            timeout=10,
            creationflags=subprocess.CREATE_NO_WINDOW
        )

        # 等待服务器启动
        time.sleep(0.5)

        return True

    except Exception as e:
        print(f'[错误] 启动 ADB 服务器失败: {e}')
        return False


def check_adb_server() -> bool:
    """
    检查 ADB 服务器是否正在运行

    Returns:
        bool: 服务器是否运行
    """
    try:
        import socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        result = sock.connect_ex(('127.0.0.1', 5037))
        sock.close()
        return result == 0
    except Exception:
        return False

# ADB 连接常量
ADB_HOST = "127.0.0.1"
ADB_PORT = 5037

# 客户端单例缓存
_client_cache = None

# 设备配置文件路径
DEVICES_CONFIG_PATH = os.path.join(os.path.dirname(__file__), ".adb_devices.json")


def load_config() -> dict:
    """
    加载设备配置（包括别名和默认设备）

    Returns:
        dict: 配置字典，包含 'aliases' 和 'default_device'
    """
    if os.path.exists(DEVICES_CONFIG_PATH):
        try:
            with open(DEVICES_CONFIG_PATH, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            pass
    return {'aliases': {}, 'default_device': None}


def save_config(config: dict):
    """
    保存设备配置

    Args:
        config: 配置字典，包含 'aliases' 和 'default_device'
    """
    try:
        with open(DEVICES_CONFIG_PATH, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
    except Exception:
        pass


def load_device_aliases() -> Dict[str, str]:
    """
    加载设备别名配置

    Returns:
        dict: 别名到设备序列号的映射
    """
    config = load_config()
    return config.get('aliases', {})


def save_device_aliases(aliases: Dict[str, str]):
    """
    保存设备别名配置

    Args:
        aliases: 别名到设备序列号的映射
    """
    config = load_config()
    config['aliases'] = aliases
    save_config(config)


def get_default_device() -> Optional[str]:
    """
    获取默认设备

    Returns:
        str: 默认设备选择器（编号/别名/序列号），如果未设置则返回 None
    """
    config = load_config()
    return config.get('default_device')


def set_default_device(device_selector: str) -> str:
    """
    设置默认设备

    Args:
        device_selector: 设备选择器（编号/别名/序列号）

    Returns:
        str: 操作结果消息
    """
    # 验证设备是否存在
    try:
        device = get_device(device_selector)
        # 如果能获取到设备，说明有效
        config = load_config()
        config['default_device'] = device_selector
        save_config(config)
        return f"✓ 默认设备已设置为: {device_selector} (实际设备: {device.serial})"
    except Exception as e:
        return f"✗ 设置失败: {str(e)}"


def is_first_run() -> bool:
    """
    检测是否首次运行

    Returns:
        bool: 如果是首次运行（没有配置文件）返回 True
    """
    return not os.path.exists(DEVICES_CONFIG_PATH)


def ensure_default_device() -> str:
    """
    确保已设置默认设备（首次使用时自动配置）
    - 如果只有一个设备：自动设置为默认
    - 如果有多个设备：返回设备列表，让 AI 询问用户选择

    Returns:
        str: 配置信息
    """
    # 如果已经有配置，直接返回
    if not is_first_run():
        default = get_default_device()
        if default:
            return f"使用默认设备: {default}"
        return "未设置默认设备"

    devices_info = list_devices_with_info()

    if not devices_info:
        return "[警告] 未找到连接的设备，无法配置"

    # 只有一个设备，自动设置为默认
    if len(devices_info) == 1:
        device = devices_info[0]
        set_default_device(str(device['index']))
        return f"[OK] 自动设置默认设备: [{device['index']}] {device['serial']} ({device['model']})"

    # 多个设备，返回列表让 AI 询问用户
    lines = []
    lines.append(f"[多设备] 检测到 {len(devices_info)} 个设备，请询问用户选择哪个作为默认设备:")
    lines.append("")

    for info in devices_info:
        lines.append(f"  [{info['index']}] {info['serial']} - {info['model']}")

    lines.append("")
    lines.append("等待用户选择后，使用以下命令设置默认设备:")
    lines.append("  ./runtime/python.exe -X utf8 ./scripts/device.py switch <编号>")

    return "\n".join(lines)


def get_device_hint() -> str:
    """
    获取设备选择提示信息

    Returns:
        str: 友好的提示信息，帮助用户选择设备
    """
    devices_info = list_devices_with_info()
    if not devices_info:
        return "未找到连接的设备。请确保：\n" \
               "1. 设备已通过 USB 连接\n" \
               "2. 已启用 USB 调试\n" \
               "3. 已授权此电脑进行调试\n" \
               "4. ADB 服务器已运行"

    lines = ["当前连接的设备:"]
    for info in devices_info:
        alias_str = f" [别名: {info['alias']}]" if info['alias'] else ""
        lines.append(f"  [{info['index']}] {info['serial']}{alias_str}")
        lines.append(f"      型号: {info['model']}")

    default_device = get_default_device()
    if default_device:
        lines.append(f"\n当前默认设备: {default_device}")

    lines.append("\n选择方式:")
    lines.append("  - 使用编号: 如 '1', '2'")
    lines.append("  - 使用别名: 如 'work', 'personal'")
    lines.append("  - 使用序列号: 如 'emulator-5554'")

    return "\n".join(lines)


def get_adb_client() -> AdbClient:
    """
    获取 ADB 客户端单例

    自动确保 ADB 服务器已启动

    Returns:
        AdbClient: ADB 客户端实例
    """
    global _client_cache

    # 确保 ADB 服务器正在运行
    if not check_adb_server():
        print('[提示] ADB 服务器未运行，正在启动...')
        if not start_adb_server():
            raise ValueError('无法启动 ADB 服务器，请确保 ADB 已正确安装')

    if _client_cache is None:
        _client_cache = AdbClient(host=ADB_HOST, port=ADB_PORT)

    return _client_cache


def list_devices_with_info() -> list:
    """
    列出所有连接的设备及其详细信息

    Returns:
        list: 设备信息列表，每个元素包含 (序号, 序列号, 别名, 型号)
    """
    client = get_adb_client()
    devices = client.devices()
    aliases = load_device_aliases()

    device_list = []
    for idx, device in enumerate(devices, 1):
        serial = device.serial
        alias = None

        # 查找该序列号的别名
        for alias_name, alias_serial in aliases.items():
            if alias_serial == serial:
                alias = alias_name
                break

        # 获取设备型号
        try:
            model = device.shell("getprop ro.product.model").strip()
        except Exception:
            model = "Unknown"

        device_list.append({
            'index': idx,
            'serial': serial,
            'alias': alias,
            'model': model
        })

    return device_list


def resolve_device_id(device_selector: Optional[str] = None) -> Optional[str]:
    """
    解析设备选择器，返回实际的设备序列号

    支持的格式：
    - None: 使用默认设备（第一个设备）
    - 序列号: 直接使用（如 "emulator-5554"）
    - 编号: 数字字符串（如 "1", "2"）转换为对应设备
    - 别名: 使用配置的别名（如 "work", "personal"）

    Args:
        device_selector: 设备选择器

    Returns:
        str: 设备序列号，如果为 None 则返回 None（使用默认设备）
    """
    if device_selector is None:
        return None

    # 尝试解析为编号
    try:
        index = int(device_selector)
        devices = get_adb_client().devices()
        if 1 <= index <= len(devices):
            return devices[index - 1].serial
        raise ValueError(f"设备编号 {index} 超出范围（共 {len(devices)} 个设备）")
    except ValueError:
        pass  # 不是编号，继续其他匹配

    # 尝试匹配别名
    aliases = load_device_aliases()
    if device_selector in aliases:
        return aliases[device_selector]

    # 直接作为序列号返回
    return device_selector


def get_device(device_id: Optional[str] = None, auto_select: bool = True):
    """
    获取 ADB 设备

    Args:
        device_id: 设备选择器（已废弃，保留用于兼容性）
        auto_select: 是否自动选择默认设备

    Returns:
        Device: ADB 设备对象

    Raises:
        ValueError: 如果没有找到设备
    """
    client = get_adb_client()
    devices = client.devices()

    if not devices:
        raise ValueError("未找到连接的设备。请确保：\n"
                        "1. 设备已通过 USB 连接\n"
                        "2. 已启用 USB 调试\n"
                        "3. 已授权此电脑进行调试\n"
                        "4. ADB 服务器已运行 (adb start-server)")

    # 自动使用默认设备
    if auto_select:
        default_device = get_default_device()
        if default_device:
            resolved_id = resolve_device_id(default_device)
            if resolved_id:
                for device in devices:
                    if device.serial == resolved_id:
                        return device
        # 没有默认设备但有多个设备，使用第一个
        # 首次使用会提示用户设置默认设备
        # 这里静默使用第一个，让调用方处理提示
        return devices[0]

    # 兼容旧的指定设备方式（已废弃）
    if device_id:
        resolved_id = resolve_device_id(device_id)
        if resolved_id:
            for device in devices:
                if device.serial == resolved_id:
                    return device
        raise ValueError(f"未找到指定的设备: {device_id}")

    return devices[0]


def set_device_alias(alias: str, device_serial: str) -> str:
    """
    为设备设置别名

    Args:
        alias: 别名（如 "work", "personal", "emulator1"）
        device_serial: 设备序列号

    Returns:
        str: 操作结果消息
    """
    # 验证设备是否存在
    client = get_adb_client()
    devices = client.devices()

    device_exists = False
    for device in devices:
        if device.serial == device_serial:
            device_exists = True
            break

    if not device_exists:
        # 尝试通过编号解析
        try:
            index = int(device_serial)
            if 1 <= index <= len(devices):
                device_serial = devices[index - 1].serial
                device_exists = True
        except ValueError:
            pass

    if not device_exists:
        return f"错误: 未找到设备 {device_serial}"

    # 保存别名
    aliases = load_device_aliases()
    aliases[alias] = device_serial
    save_device_aliases(aliases)

    return f"成功设置别名: '{alias}' -> {device_serial}"


def remove_device_alias(alias: str) -> str:
    """
    删除设备别名

    Args:
        alias: 要删除的别名

    Returns:
        str: 操作结果消息
    """
    aliases = load_device_aliases()

    if alias not in aliases:
        return f"错误: 别名 '{alias}' 不存在"

    del aliases[alias]
    save_device_aliases(aliases)

    return f"成功删除别名: '{alias}'"


def list_device_aliases() -> str:
    """
    列出所有设备别名

    Returns:
        str: 别名列表格式化输出
    """
    aliases = load_device_aliases()

    if not aliases:
        return "未配置任何设备别名"

    lines = ["设备别名:"]
    for alias, serial in aliases.items():
        lines.append(f"  {alias} -> {serial}")

    return "\n".join(lines)
