"""
设备管理脚本
提供设备列表、信息获取、电池状态、默认设备切换等功能
"""
import sys
import argparse

# 导入共享的 ADB 客户端模块
sys.path.insert(0, __file__.replace("device.py", ""))
from adb_client import (
    get_device,
    list_devices_with_info,
    set_device_alias,
    remove_device_alias,
    list_device_aliases,
    get_default_device,
    set_default_device,
    ensure_default_device,
    is_first_run,
    load_config
)


def list_devices_cmd() -> str:
    """列出所有连接的 Android 设备（带编号和别名）"""
    devices_info = list_devices_with_info()

    if not devices_info:
        return "未找到连接的设备"

    lines = ["连接的设备:"]
    for info in devices_info:
        alias_str = f" [别名: {info['alias']}]" if info['alias'] else ""
        default_mark = " ⭐默认" if get_default_device() == str(info['index']) else ""
        lines.append(f"  [{info['index']}]{default_mark} {info['serial']}{alias_str}")
        lines.append(f"      型号: {info['model']}")

    return "\n".join(lines)


def get_device_info() -> str:
    """获取默认设备的详细信息"""
    device = get_device()  # 自动使用默认设备
    # 获取各种设备信息
    props = {
        "型号": "ro.product.model",
        "品牌": "ro.product.brand",
        "制造商": "ro.product.manufacturer",
        "Android版本": "ro.build.version.release",
        "API级别": "ro.build.version.sdk",
        "设备ID": "ro.serialno",
        "CPU架构": "ro.product.cpu.abi",
        "内核版本": "ro.kernel.version"
    }

    info = []
    for label, prop in props.items():
        try:
            value = device.shell(f"getprop {prop}").strip()
            info.append(f"{label}: {value}")
        except:
            info.append(f"{label}: 无法获取")

    # 获取屏幕分辨率
    try:
        resolution = device.shell("wm size").strip()
        info.append(f"屏幕尺寸: {resolution}")
    except:
        info.append("屏幕尺寸: 无法获取")

    # 获取电池信息
    try:
        battery = device.shell("dumpsys battery | grep level").strip()
        info.append(f"电池状态: {battery}")
    except:
        info.append("电池状态: 无法获取")

    return "\n".join(info)


def get_screen_resolution() -> str:
    """获取默认设备的屏幕分辨率"""
    try:
        device = get_device()
        output = device.shell("wm size")
        resolution = output.strip()
        return f"屏幕分辨率: {resolution}"
    except Exception as e:
        return f"获取屏幕分辨率失败: {str(e)}"


def get_battery_info() -> str:
    """获取默认设备的电池信息"""
    try:
        device = get_device()
        output = device.shell("dumpsys battery")
        return output.strip()
    except Exception as e:
        return f"获取电池信息失败: {str(e)}"


def get_current_activity() -> str:
    """获取默认设备的当前前台 Activity"""
    try:
        device = get_device()
        output = device.shell("dumpsys window windows | grep -E 'mCurrentFocus|mFocusedApp'")
        return output.strip()
    except Exception as e:
        return f"获取当前Activity失败: {str(e)}"


def list_installed_packages() -> str:
    """列出默认设备上已安装的所有应用包"""
    try:
        device = get_device()
        output = device.shell("pm list packages")
        packages = [line.replace("package:", "").strip() for line in output.splitlines() if line]
        return "\n".join(packages)
    except Exception as e:
        return f"获取应用列表失败: {str(e)}"


def main():
    """主函数，处理命令行参数"""

    # 首次运行时，确保已设置默认设备
    if is_first_run():
        result = ensure_default_device()
        if "选择默认设备" in result or "配置已取消" in result:
            return

    parser = argparse.ArgumentParser(
        description="Android 设备管理工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
所有命令自动使用默认设备，无需指定设备参数。

切换默认设备:
  switch 1                   切换到第 1 个设备
  switch 2                   切换到第 2 个设备

示例:
  %(prog)s list                    列出所有设备
  %(prog)s info                    查看默认设备信息
  %(prog)s switch 2                切换默认设备为第 2 个
  %(prog)s battery                 查看电池信息
  %(prog)s resolution              查看屏幕分辨率
        """
    )

    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # list 命令
    subparsers.add_parser("list", help="列出所有连接的设备（显示编号和别名）")

    # info 命令
    subparsers.add_parser("info", help="获取默认设备的详细信息")

    # switch 命令
    switch_parser = subparsers.add_parser("switch", help="切换默认设备")
    switch_parser.add_argument("device", help="设备编号")

    # resolution 命令
    subparsers.add_parser("resolution", help="获取屏幕分辨率")

    # battery 命令
    subparsers.add_parser("battery", help="获取电池信息")

    # activity 命令
    subparsers.add_parser("activity", help="获取当前 Activity")

    # packages 命令
    subparsers.add_parser("packages", help="列出已安装的应用包")

    # default 命令 - 查看当前默认设备
    subparsers.add_parser("default", help="查看当前默认设备")

    # alias-set 命令
    alias_set_parser = subparsers.add_parser("alias-set", help="为设备设置别名")
    alias_set_parser.add_argument("alias", help="别名名称")
    alias_set_parser.add_argument("device", nargs="?", help="设备编号")

    # alias-remove 命令
    alias_remove_parser = subparsers.add_parser("alias-remove", help="删除设备别名")
    alias_remove_parser.add_argument("alias", help="要删除的别名")

    # alias-list 命令
    subparsers.add_parser("alias-list", help="列出所有设备别名")

    args = parser.parse_args()

    # 如果没有指定命令，显示帮助
    if not args.command:
        parser.print_help()
        return

    # 执行对应的命令
    try:
        if args.command == "list":
            result = list_devices_cmd()
        elif args.command == "info":
            result = get_device_info()
        elif args.command == "switch":
            result = set_default_device(args.device)
        elif args.command == "resolution":
            result = get_screen_resolution()
        elif args.command == "battery":
            result = get_battery_info()
        elif args.command == "activity":
            result = get_current_activity()
        elif args.command == "packages":
            result = list_installed_packages()
        elif args.command == "default":
            default_dev = get_default_device()
            if default_dev:
                result = f"当前默认设备: {default_dev}"
            else:
                result = "未设置默认设备"
        elif args.command == "alias-set":
            device = args.device if args.device else "1"
            result = set_device_alias(args.alias, device)
        elif args.command == "alias-remove":
            result = remove_device_alias(args.alias)
        elif args.command == "alias-list":
            result = list_device_aliases()
        else:
            parser.print_help()
            return

        print(result)
    except Exception as e:
        print(f"错误: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
