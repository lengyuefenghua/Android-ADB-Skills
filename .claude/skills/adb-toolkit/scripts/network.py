"""
网络工具脚本
提供 WiFi、移动数据、飞行模式控制以及网络诊断功能
"""
import sys
import os
import argparse
from typing import Optional

# 导入共享的 ADB 客户端模块
sys.path.insert(0, os.path.dirname(__file__))
from adb_client import get_device


def toggle_wifi(enable: bool) -> str:
    """打开或关闭 WiFi

    Args:
        enable: 是否启用 WiFi

    Returns:
        str: 操作结果
    """
    try:
        device = get_device()
        state = "enable" if enable else "disable"
        device.shell(f"svc wifi {state}")
        return f"WiFi已{'开启' if enable else '关闭'}"
    except Exception as e:
        return f"操作WiFi失败: {str(e)}"


def toggle_mobile_data(enable: bool) -> str:
    """打开或关闭移动数据

    Args:
        enable: 是否启用移动数据

    Returns:
        str: 操作结果
    """
    try:
        device = get_device()
        state = "enable" if enable else "disable"
        device.shell(f"svc data {state}")
        return f"移动数据已{'开启' if enable else '关闭'}"
    except Exception as e:
        return f"操作移动数据失败: {str(e)}"


def toggle_airplane_mode(enable: bool) -> str:
    """打开或关闭飞行模式

    Args:
        enable: 是否启用飞行模式

    Returns:
        str: 操作结果
    """
    try:
        device = get_device()
        mode = 1 if enable else 0
        device.shell(f"settings put global airplane_mode_on {mode}")
        # 广播飞行模式变化
        state_str = "true" if enable else "false"
        device.shell(f"am broadcast -a android.intent.action.AIRPLANE_MODE --ez state {state_str}")
        return f"飞行模式已{'开启' if enable else '关闭'}"
    except Exception as e:
        return f"操作飞行模式失败: {str(e)}"


def get_wifi_info() -> str:
    """获取 WiFi 连接信息

    Returns:
        str: WiFi 信息
    """
    try:
        device = get_device()
        output = device.shell("dumpsys wifi | grep 'mNetworkInfo\\|SSID'")
        return output.strip()
    except Exception as e:
        return f"获取WiFi信息失败: {str(e)}"


def ping(host: str, count: int = 4) -> str:
    """Ping 网络主机

    Args:
        host: 要 ping 的主机地址
        count: ping 的次数

    Returns:
        str: Ping 结果
    """
    try:
        device = get_device()
        output = device.shell(f"ping -c {count} {host}")
        return output.strip()
    except Exception as e:
        return f"Ping失败: {str(e)}"


def get_ip_address() -> str:
    """获取设备 IP 地址

    Returns:
        str: IP 地址
    """
    try:
        device = get_device()
        output = device.shell("ip addr show wlan0 | grep 'inet ' | awk '{print $2}'")
        return f"设备IP地址: {output.strip()}"
    except Exception as e:
        return f"获取IP地址失败: {str(e)}"


def main():
    """主函数，处理命令行参数"""
    parser = argparse.ArgumentParser(
        description="Android 网络工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s wifi --enable                  开启 WiFi
  %(prog)s wifi --disable                 关闭 WiFi
  %(prog)s data --enable                  开启移动数据
  %(prog)s airplane --enable              开启飞行模式
  %(prog)s ip                             获取 IP 地址
  %(prog)s ping google.com                Ping 测试
  %(prog)s wifi-info                      获取 WiFi 信息
        """
    )

    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # wifi 命令
    wifi_parser = subparsers.add_parser("wifi", help="开关 WiFi")
    wifi_group = wifi_parser.add_mutually_exclusive_group(required=True)
    wifi_group.add_argument("--enable", action="store_true", help="开启 WiFi")
    wifi_group.add_argument("--disable", action="store_true", help="关闭 WiFi")

    # data 命令
    data_parser = subparsers.add_parser("data", help="开关移动数据")
    data_group = data_parser.add_mutually_exclusive_group(required=True)
    data_group.add_argument("--enable", action="store_true", help="开启移动数据")
    data_group.add_argument("--disable", action="store_true", help="关闭移动数据")

    # airplane 命令
    airplane_parser = subparsers.add_parser("airplane", help="开关飞行模式")
    airplane_group = airplane_parser.add_mutually_exclusive_group(required=True)
    airplane_group.add_argument("--enable", action="store_true", help="开启飞行模式")
    airplane_group.add_argument("--disable", action="store_true", help="关闭飞行模式")

    # ip 命令
    subparsers.add_parser("ip", help="获取设备 IP 地址")

    # ping 命令
    ping_parser = subparsers.add_parser("ping", help="Ping 网络主机")
    ping_parser.add_argument("host", help="主机地址")
    ping_parser.add_argument("--count", type=int, default=4, help="Ping 次数")

    # wifi-info 命令
    subparsers.add_parser("wifi-info", help="获取 WiFi 连接信息")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    try:
        if args.command == "wifi":
            result = toggle_wifi(args.enable)
        elif args.command == "data":
            result = toggle_mobile_data(args.enable)
        elif args.command == "airplane":
            result = toggle_airplane_mode(args.enable)
        elif args.command == "ip":
            result = get_ip_address()
        elif args.command == "ping":
            result = ping(args.host, args.count)
        elif args.command == "wifi-info":
            result = get_wifi_info()
        else:
            parser.print_help()
            return

        print(result)
    except Exception as e:
        print(f"错误: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
