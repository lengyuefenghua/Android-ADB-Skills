## 1. 环境准备

- [x] 1.1 验证 ADB 设备连接状态
- [x] 1.2 在设备上创建测试目录 `/sdcard/adb-toolkit-test/`
- [x] 1.3 创建测试结果记录文档 `openspec/changes/test-all-scripts/TEST_RESULTS.md`

## 2. device.py 脚本测试

- [x] 2.1 阅读 `scripts/device.py` 代码，列出所有功能函数
- [x] 2.2 测试 `device list` 功能 - 列出所有连接的设备
- [x] 2.3 测试 `device info` 功能 - 获取设备详细信息
- [x] 2.4 测试 `device battery` 功能 - 获取电池状态
- [x] 2.5 测试其他 device 功能（如 top_activity 等）
- [x] 2.6 记录测试结果到 TEST_RESULTS.md
- [x] 2.7 如发现错误，分析并修复问题
- [x] 2.8 验证所有 device 功能正常工作

## 3. screen.py 脚本测试

- [x] 3.1 阅读 `scripts/screen.py` 代码，列出所有功能函数
- [x] 3.2 测试 `screen screenshot` 功能 - 截取屏幕并验证文件生成
- [x] 3.3 测试 `screen tap` 功能 - 点击屏幕指定坐标
- [x] 3.4 测试 `screen swipe` 功能 - 滑动屏幕
- [x] 3.5 测试其他 screen 功能（如有）
- [x] 3.6 记录测试结果到 TEST_RESULTS.md
- [x] 3.7 如发现错误，分析并修复问题
- [x] 3.8 验证所有 screen 功能正常工作

## 4. input.py 脚本测试

- [x] 4.1 阅读 `scripts/input.py` 代码，列出所有功能函数
- [x] 4.2 测试 `input text` 功能 - 输入文本
- [x] 4.3 测试 `input back` 功能 - 返回键
- [x] 4.4 测试 `input home` 功能 - Home 键
- [x] 4.5 测试 `input recent` 功能 - 最近任务键
- [x] 4.6 测试其他 input 功能（如 keyevent、volume 等）
- [x] 4.7 记录测试结果到 TEST_RESULTS.md
- [x] 4.8 如发现错误，分析并修复问题
- [x] 4.9 验证所有 input 功能正常工作

## 5. apps.py 脚本测试

- [x] 5.1 阅读 `scripts/apps.py` 代码，列出所有功能函数
- [x] 5.2 测试 `apps list` 功能 - 列出所有应用
- [x] 5.3 测试 `apps start` 功能 - 启动应用（使用设置应用）
- [x] 5.4 测试 `apps stop` 功能 - 停止应用
- [x] 5.5 测试 `apps info` 功能 - 获取应用信息
- [x] 5.6 测试 `apps install` 功能（可选，如有测试 APK）
- [x] 5.7 测试 `apps uninstall` 功能（使用测试应用）
- [x] 5.8 测试其他 apps 功能（如 clear_cache 等）
- [x] 5.9 记录测试结果到 TEST_RESULTS.md
- [x] 5.10 如发现错误，分析并修复问题
- [x] 5.11 验证所有 apps 功能正常工作

## 6. files.py 脚本测试

- [x] 6.1 阅读 `scripts/files.py` 代码，列出所有功能函数
- [x] 6.2 测试 `files list` 功能 - 列出目录内容
- [x] 6.3 测试 `files push` 功能 - 上传测试文件到设备
- [x] 6.4 测试 `files pull` 功能 - 从设备下载文件
- [x] 6.5 测试 `files delete` 功能 - 删除文件
- [x] 6.6 测试 `files mkdir` 功能 - 创建目录
- [x] 6.7 测试其他 files 功能（如 move、copy 等）
- [x] 6.8 记录测试结果到 TEST_RESULTS.md
- [x] 6.9 如发现错误，分析并修复问题
- [x] 6.10 验证所有 files 功能正常工作
- [x] 6.11 清理测试目录 `/sdcard/adb-toolkit-test/`

## 7. network.py 脚本测试

- [x] 7.1 阅读 `scripts/network.py` 代码，列出所有功能函数
- [x] 7.2 测试 `network ip` 功能 - 获取设备 IP 地址
- [x] 7.3 测试 `network wifi --status` 功能 - 查看 WiFi 状态
- [x] 7.4 测试 `network wifi --enable` 功能（谨慎测试）
- [x] 7.5 测试 `network wifi --disable` 功能（测试后恢复）
- [x] 7.6 测试其他 network 功能（如 port-forward 等）
- [x] 7.7 记录测试结果到 TEST_RESULTS.md
- [x] 7.8 如发现错误，分析并修复问题
- [x] 7.9 验证所有 network 功能正常工作

## 8. automation.py 脚本测试

- [x] 8.1 阅读 `scripts/automation.py` 代码，列出所有功能函数
- [x] 8.2 测试 `automation ui-dump` 功能 - 获取 UI 层次结构
- [x] 8.3 测试 `automation tap-text` 功能 - 通过文本点击元素
- [x] 8.4 测试 `automation wait-for-text` 功能 - 等待文本出现
- [x] 8.5 测试其他 automation 功能（如 find-element 等）
- [x] 8.6 记录测试结果到 TEST_RESULTS.md
- [x] 8.7 如发现错误，分析并修复问题
- [x] 8.8 验证所有 automation 功能正常工作

## 9. 测试总结

- [x] 9.1 汇总所有测试结果
- [x] 9.2 列出所有修复的问题和解决方案
- [x] 9.3 列出待修复问题（如有）
- [x] 9.4 生成最终测试报告
- [x] 9.5 清理所有测试文件和测试目录
