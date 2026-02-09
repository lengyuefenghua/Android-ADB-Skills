"""
应用管理脚本
提供应用启动、安装、卸载、强制停止、清除数据等功能
"""
import sys
import os
import argparse
from typing import Optional

# 导入共享的 ADB 客户端模块
sys.path.insert(0, os.path.dirname(__file__))
from adb_client import get_device


def start_app(package_name: str) -> str:
    """启动应用

    Args:
        package_name: 应用包名

    Returns:
        str: 操作结果
    """
    try:
        device = get_device()
        device.shell(f"monkey -p {package_name} -c android.intent.category.LAUNCHER 1")
        return f"成功启动应用: {package_name}"
    except Exception as e:
        return f"启动应用失败: {str(e)}"


def install_apk(apk_path: str) -> str:
    """安装 APK 文件

    Args:
        apk_path: APK 文件路径

    Returns:
        str: 操作结果
    """
    try:
        device = get_device()
        result = device.install(apk_path)
        return f"安装成功: {apk_path}"
    except Exception as e:
        return f"安装失败: {str(e)}"


def uninstall_app(package_name: str) -> str:
    """卸载应用

    Args:
        package_name: 应用包名

    Returns:
        str: 操作结果
    """
    try:
        device = get_device()
        result = device.shell(f"pm uninstall {package_name}")
        return f"卸载结果: {result}"
    except Exception as e:
        return f"卸载失败: {str(e)}"


def kill_app(package_name: str) -> str:
    """强制停止应用

    Args:
        package_name: 应用包名

    Returns:
        str: 操作结果
    """
    try:
        device = get_device()
        device.shell(f"am force-stop {package_name}")
        return f"成功停止应用: {package_name}"
    except Exception as e:
        return f"停止应用失败: {str(e)}"


def clear_app_data(package_name: str) -> str:
    """清除应用数据

    Args:
        package_name: 应用包名

    Returns:
        str: 操作结果
    """
    try:
        device = get_device()
        device.shell(f"pm clear {package_name}")
        return f"成功清除应用数据: {package_name}"
    except Exception as e:
        return f"清除应用数据失败: {str(e)}"


def list_installed_packages() -> str:
    """列出设备上已安装的所有应用包

    Returns:
        str: 应用包列表
    """
    try:
        device = get_device()
        output = device.shell("pm list packages")
        packages = [line.replace("package:", "").strip() for line in output.splitlines() if line]
        return "\n".join(packages)
    except Exception as e:
        return f"获取应用列表失败: {str(e)}"


def get_app_info(package_name: str) -> str:
    """获取应用的详细信息

    Args:
        package_name: 应用包名

    Returns:
        str: 应用信息
    """
    try:
        device = get_device()

        # 获取应用版本信息
        version_info = device.shell(f"dumpsys package {package_name} | grep -E 'versionCode|versionName|targetSdk'")
        version_lines = [line.strip() for line in version_info.splitlines() if line.strip()]

        # 获取应用安装时间
        install_time = device.shell(f"dumpsys package {package_name} | grep 'firstInstallTime'").strip()

        # 获取应用权限
        permissions = device.shell(f"dumpsys package {package_name} | grep -A 100 'granted=true' | grep 'android.permission' | wc -l").strip()

        # 获取应用数据目录
        data_dir = device.shell(f"pm dump {package_name} | grep 'dataDir='").strip()

        # 获取应用进程信息
        process_info = device.shell(f"pidof {package_name}").strip()
        if process_info:
            process_info = f"进程ID: {process_info}"
        else:
            process_info = "进程ID: 未运行"

        info = [
            f"应用包名: {package_name}",
            f"{install_time}",
            f"权限数量: {permissions} 个已授权",
            f"{data_dir}",
            process_info,
            "\n版本信息:",
        ]
        info.extend(version_lines)

        return "\n".join(info)
    except Exception as e:
        return f"获取应用信息失败: {str(e)}"


def main():
    """主函数，处理命令行参数"""
    parser = argparse.ArgumentParser(
        description="Android 应用管理工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s start com.android.settings    启动设置应用
  %(prog)s install app.apk               安装 APK
  %(prog)s uninstall com.example.app     卸载应用
  %(prog)s kill com.example.app          强制停止应用
  %(prog)s clear com.example.app         清除应用数据
  %(prog)s list                          列出所有应用
        """
    )

    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # start 命令
    start_parser = subparsers.add_parser("start", help="启动应用")
    start_parser.add_argument("package", help="应用包名")

    # install 命令
    install_parser = subparsers.add_parser("install", help="安装 APK")
    install_parser.add_argument("apk_path", help="APK 文件路径")

    # uninstall 命令
    uninstall_parser = subparsers.add_parser("uninstall", help="卸载应用")
    uninstall_parser.add_argument("package", help="应用包名")

    # kill 命令
    kill_parser = subparsers.add_parser("kill", help="强制停止应用")
    kill_parser.add_argument("package", help="应用包名")

    # clear 命令
    clear_parser = subparsers.add_parser("clear", help="清除应用数据")
    clear_parser.add_argument("package", help="应用包名")

    # list 命令
    subparsers.add_parser("list", help="列出所有已安装的应用")

    # info 命令
    info_parser = subparsers.add_parser("info", help="获取应用详细信息")
    info_parser.add_argument("package", help="应用包名")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    try:
        if args.command == "start":
            result = start_app(args.package)
        elif args.command == "install":
            result = install_apk(args.apk_path)
        elif args.command == "uninstall":
            result = uninstall_app(args.package)
        elif args.command == "kill":
            result = kill_app(args.package)
        elif args.command == "clear":
            result = clear_app_data(args.package)
        elif args.command == "list":
            result = list_installed_packages()
        elif args.command == "info":
            result = get_app_info(args.package)
        else:
            parser.print_help()
            return

        print(result)
    except Exception as e:
        print(f"错误: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
