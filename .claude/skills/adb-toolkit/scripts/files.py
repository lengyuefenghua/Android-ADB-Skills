"""
文件操作脚本
提供文件上传、下载、列表、创建、删除等功能
"""
import sys
import os
import argparse
import tempfile
import base64
from typing import Optional

# 导入共享的 ADB 客户端模块
sys.path.insert(0, os.path.dirname(__file__))
from adb_client import get_device


def list_files(dir_path: str = "/sdcard") -> str:
    """列出指定目录的文件和子目录

    Args:
        dir_path: 要列出内容的目录路径，默认为/sdcard

    Returns:
        str: 文件列表
    """
    try:
        device = get_device()
        output = device.shell(f"ls -la {dir_path}")
        return output.strip()
    except Exception as e:
        return f"列出文件失败: {str(e)}"


def push_file(local_path: str, device_path: str) -> str:
    """将文件推送到设备

    Args:
        local_path: 本地文件路径
        device_path: 设备上的目标路径

    Returns:
        str: 操作结果
    """
    try:
        device = get_device()
        device.push(local_path, device_path)
        return f"成功将文件 {local_path} 推送到设备 {device_path}"
    except Exception as e:
        return f"推送文件失败: {str(e)}"


def pull_file(device_path: str, local_path: str) -> str:
    """从设备拉取文件

    Args:
        device_path: 设备上的文件路径
        local_path: 本地保存路径

    Returns:
        str: 操作结果
    """
    try:
        device = get_device()
        device.pull(device_path, local_path)
        return f"成功将设备上的文件 {device_path} 拉取到本地 {local_path}"
    except Exception as e:
        return f"拉取文件失败: {str(e)}"


def read_text_file(device_path: str) -> str:
    """读取设备上的文本文件

    Args:
        device_path: 设备上的文件路径

    Returns:
        str: 文件内容
    """
    try:
        device = get_device()
        output = device.shell(f"cat {device_path}")

        if len(output) > 10000:
            output = output[:10000] + "...\n[文件太长，只显示前面部分]"

        return output
    except Exception as e:
        return f"读取文件失败: {str(e)}"


def download_file(device_path: str) -> str:
    """下载设备上的文件并转换为base64

    Args:
        device_path: 设备上的文件路径

    Returns:
        str: base64 编码的文件数据
    """
    try:
        device = get_device()

        # 获取文件扩展名
        _, ext = os.path.splitext(device_path)

        # 创建临时文件
        with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as temp_file:
            temp_path = temp_file.name

        # 拉取文件
        device.pull(device_path, temp_path)

        # 将文件转换为base64
        with open(temp_path, 'rb') as file:
            base64_data = base64.b64encode(file.read()).decode('utf-8')

        # 删除临时文件
        os.remove(temp_path)

        # 根据文件类型设置MIME类型
        mime_types = {
            '.png': 'image/png',
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.gif': 'image/gif',
            '.pdf': 'application/pdf',
            '.mp4': 'video/mp4',
            '.mp3': 'audio/mpeg',
            '.txt': 'text/plain'
        }

        mime_type = mime_types.get(ext.lower(), 'application/octet-stream')

        return f"data:{mime_type};base64,{base64_data}"
    except Exception as e:
        return f"下载文件失败: {str(e)}"


def write_text_file(device_path: str, content: str) -> str:
    """在设备上创建或覆盖文本文件

    Args:
        device_path: 设备上的文件路径
        content: 要写入的文本内容

    Returns:
        str: 操作结果
    """
    try:
        device = get_device()

        # 创建临时文件
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as temp_file:
            temp_file.write(content)
            temp_path = temp_file.name

        # 推送到设备
        device.push(temp_path, device_path)

        # 删除临时文件
        os.remove(temp_path)

        return f"成功将内容写入设备文件: {device_path}"
    except Exception as e:
        return f"写入文件失败: {str(e)}"


def delete_file(device_path: str) -> str:
    """删除设备上的文件

    Args:
        device_path: 要删除的文件路径

    Returns:
        str: 操作结果
    """
    try:
        device = get_device()
        device.shell(f"rm {device_path}")
        return f"成功删除文件: {device_path}"
    except Exception as e:
        return f"删除文件失败: {str(e)}"


def make_directory(device_path: str) -> str:
    """在设备上创建目录

    Args:
        device_path: 要创建的目录路径

    Returns:
        str: 操作结果
    """
    try:
        device = get_device()
        device.shell(f"mkdir -p {device_path}")
        return f"成功创建目录: {device_path}"
    except Exception as e:
        return f"创建目录失败: {str(e)}"


def main():
    """主函数，处理命令行参数"""
    parser = argparse.ArgumentParser(
        description="Android 文件操作工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s list /sdcard              列出 /sdcard 目录
  %(prog)s upload local.txt /sdcard/  上传文件
  %(prog)s download /sdcard/file.txt  下载文件
  %(prog)s delete /sdcard/file.txt    删除文件
        """
    )

    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # list 命令
    list_parser = subparsers.add_parser("list", help="列出目录内容")
    list_parser.add_argument("path", nargs="?", default="/sdcard", help="目录路径")

    # upload 命令
    upload_parser = subparsers.add_parser("upload", help="上传文件到设备")
    upload_parser.add_argument("local_path", help="本地文件路径")
    upload_parser.add_argument("device_path", help="设备目标路径")

    # download 命令
    download_parser = subparsers.add_parser("download", help="从设备下载文件")
    download_parser.add_argument("device_path", help="设备文件路径")
    download_parser.add_argument("local_path", help="本地保存路径")

    # read 命令
    read_parser = subparsers.add_parser("read", help="读取文本文件内容")
    read_parser.add_argument("device_path", help="设备文件路径")

    # write 命令
    write_parser = subparsers.add_parser("write", help="写入文本文件")
    write_parser.add_argument("device_path", help="设备文件路径")
    write_parser.add_argument("content", help="文件内容")

    # delete 命令
    delete_parser = subparsers.add_parser("delete", help="删除文件")
    delete_parser.add_argument("device_path", help="要删除的文件路径")

    # mkdir 命令
    mkdir_parser = subparsers.add_parser("mkdir", help="创建目录")
    mkdir_parser.add_argument("device_path", help="目录路径")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    try:
        if args.command == "list":
            result = list_files(args.path)
        elif args.command == "upload":
            result = push_file(args.local_path, args.device_path)
        elif args.command == "download":
            result = pull_file(args.device_path, args.local_path)
        elif args.command == "read":
            result = read_text_file(args.device_path)
        elif args.command == "write":
            result = write_text_file(args.device_path, args.content)
        elif args.command == "delete":
            result = delete_file(args.device_path)
        elif args.command == "mkdir":
            result = make_directory(args.device_path)
        else:
            parser.print_help()
            return

        print(result)
    except Exception as e:
        print(f"错误: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
