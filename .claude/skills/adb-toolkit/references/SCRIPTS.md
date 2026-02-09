# ADB Toolkit 脚本参考

完整的 Android ADB 工具集脚本使用说明。

## 目录

- [设备管理 (device.py)](#设备管理-devicepy)
- [屏幕操作 (screen.py)](#屏幕操作-screenpy)
- [输入模拟 (input.py)](#输入模拟-inputpy)
- [应用管理 (apps.py)](#应用管理-appspy)
- [文件操作 (files.py)](#文件操作-filespy)
- [网络工具 (network.py)](#网络工具-networkpy)
- [UI 自动化和系统诊断 (automation.py)](#ui-自动化和系统诊断-automationpy)

---

## 设备管理 (device.py)

### 命令列表

#### list
列出所有连接的设备

```bash
python scripts/device.py list
```

**输出示例**:
```
设备ID: emulator-5554
型号: sdk_gphone64_x86_64
Android版本: 13
```

#### info
获取设备详细信息

```bash
python scripts/device.py info
python scripts/device.py info --device-id <device_serial>
```

**输出信息**:
- 型号
- 品牌
- 制造商
- Android 版本
- API 级别
- 设备 ID
- CPU 架构
- 屏幕尺寸
- 电池状态

#### resolution
获取屏幕分辨率

```bash
python scripts/device.py resolution
```

#### battery
获取电池详细信息

```bash
python scripts/device.py battery
```

#### activity
获取当前前台 Activity

```bash
python scripts/device.py activity
```

#### packages
列出所有已安装的应用包

```bash
python scripts/device.py packages
```

---

## 屏幕操作 (screen.py)

### 命令列表

#### screenshot
截取设备屏幕，返回 base64 编码的 PNG 图片

```bash
python scripts/screen.py screenshot
```

**返回格式**: `data:image/png;base64,<base64_data>`

#### record
录制设备屏幕视频

```bash
python scripts/screen.py record --duration 10
```

**参数**:
- `--duration`: 录制时长（秒），默认 5 秒

**返回格式**: `data:video/mp4;base64,<base64_data>`

#### tap
点击屏幕指定位置

```bash
python scripts/screen.py tap 500 500
```

**参数**:
- `x`: 横坐标
- `y`: 纵坐标

**说明**: 使用 `ui_helper.tap_element()` 执行点击操作

#### tap-by-text
通过文本查找并点击元素（标准化流程）

```bash
python scripts/screen.py tap-by-text "保存"
python scripts/screen.py tap-by-text "确定"
```

**参数**:
- `marker`: 元素文本标记

**标准化流程**:
1. 获取点击前 UI 信息
2. 查找元素（优先精确匹配，其次模糊匹配）
3. 执行点击
4. 获取点击后 UI 信息
5. 验证界面是否变化
6. 返回详细结果

**返回示例**:
- `成功点击 "保存"，界面已变化`
- `点击 "确定" 完成，但界面无响应`
- `未找到包含文本 "xxx" 的元素`

#### tap-by-hint
通过提示信息查找并点击元素（标准化流程）

```bash
python scripts/screen.py tap-by-hint "刷新"
python scripts/screen.py tap-by-hint "更多选项"
```

**参数**:
- `hint`: 元素提示信息

**标准化流程**: 同 `tap-by-text`

#### swipe
在屏幕上滑动（标准化流程）

```bash
python scripts/screen.py swipe 500 1000 500 500
python scripts/screen.py swipe 500 1000 500 500 --duration 500
```

**参数**:
- `x1`: 起始横坐标
- `y1`: 起始纵坐标
- `x2`: 结束横坐标
- `y2`: 结束纵坐标
- `--duration`: 滑动持续时间（毫秒），默认 300ms

**标准化流程**:
1. 获取滑动前 UI 信息
2. 执行滑动
3. 获取滑动后 UI 信息
4. 验证界面是否变化
5. 返回详细结果

---

## 输入模拟 (input.py)

### 命令列表

#### text
输入文本（简单模式，无验证）

```bash
python scripts/input.py text "Hello World"
```

**注意**:
- 特殊字符会自动转义，空格替换为 `%s`
- 此模式不验证输入是否成功，仅发送输入命令
- **不支持中文**（ADB 系统限制）

#### input
在指定输入框中输入文本（标准化流程，带验证）

```bash
python scripts/input.py input "名称" "test"
python scripts/input.py input "RSS 地址" "https://example.com/feed"
```

**参数**:
- `element`: 输入框的标记（文本或提示信息）
- `content`: 要输入的文本内容

**标准化流程**:
1. 获取 UI 信息
2. 查找输入框（优先精确匹配，其次模糊匹配）
3. 检查焦点，没有焦点则点击并从步骤 1 重新开始
4. 输入文本
5. 再次获取 UI 信息
6. 验证文本是否已输入

**返回示例**:
- `成功在 "名称" 中输入文本: test (已验证)`
- `已在 "RSS 地址" 发送输入命令: https://example.com/feed (无法验证是否成功)`
- `输入框 "名称" 无法获取焦点`
- `未找到输入框 "xxx"`

**限制**:
- 不支持中文字符（ADB `input text` 命令限制）
- 只能输入 ASCII 字符（英文、数字、符号）

#### key
按下指定按键（使用按键代码）

```bash
python scripts/input.py key 4
```

**常用按键代码**:
- `3` - Home 键
- `4` - 返回键
- `24` - 音量+
- `25` - 音量-
- `26` - 电源键
- `187` - 应用切换键

#### back
按下返回键（快捷方式）

```bash
python scripts/input.py back
```

#### home
按下 Home 键（快捷方式）

```bash
python scripts/input.py home
```

#### apps
按下应用切换键（快捷方式）

```bash
python scripts/input.py apps
```

---

## 应用管理 (apps.py)

### 命令列表

#### start
启动应用

```bash
python scripts/apps.py start com.android.settings
```

#### install
安装 APK 文件

```bash
python scripts/apps.py install /path/to/app.apk
```

#### uninstall
卸载应用

```bash
python scripts/apps.py uninstall com.example.app
```

#### kill
强制停止应用

```bash
python scripts/apps.py kill com.example.app
```

#### clear
清除应用数据

```bash
python scripts/apps.py clear com.example.app
```

#### list
列出所有已安装的应用

```bash
python scripts/apps.py list
```

---

## 文件操作 (files.py)

### 命令列表

#### list
列出目录内容

```bash
python scripts/files.py list /sdcard/
python scripts/files.py list /sdcard/Download/
```

#### upload
上传文件到设备

```bash
python scripts/files.py upload /local/file.txt /sdcard/file.txt
```

**参数**:
- `local_path`: 本地文件路径
- `device_path`: 设备目标路径

#### download
从设备下载文件

```bash
python scripts/files.py download /sdcard/file.txt /local/file.txt
```

**参数**:
- `device_path`: 设备文件路径
- `local_path`: 本地保存路径

#### read
读取设备上的文本文件内容

```bash
python scripts/files.py read /sdcard/config.txt
```

#### write
在设备上创建或覆盖文本文件

```bash
python scripts/files.py write /sdcard/test.txt "Hello, World!"
```

#### delete
删除设备上的文件

```bash
python scripts/files.py delete /sdcard/old_file.txt
```

#### mkdir
在设备上创建目录

```bash
python scripts/files.py mkdir /sdcard/new_folder
```

---

## 网络工具 (network.py)

### 命令列表

#### wifi
开关 WiFi

```bash
python scripts/network.py wifi --enable
python scripts/network.py wifi --disable
```

#### data
开关移动数据

```bash
python scripts/network.py data --enable
python scripts/network.py data --disable
```

#### airplane
开关飞行模式

```bash
python scripts/network.py airplane --enable
python scripts/network.py airplane --disable
```

#### ip
获取设备 IP 地址

```bash
python scripts/network.py ip
```

#### ping
Ping 网络主机

```bash
python scripts/network.py ping google.com
python scripts/network.py ping google.com --count 10
```

**参数**:
- `host`: 主机地址
- `--count`: Ping 次数，默认 4 次

#### wifi-info
获取 WiFi 连接信息

```bash
python scripts/network.py wifi-info
```

---

## UI 自动化和系统诊断 (automation.py)

### 命令列表

#### ui-dump
获取 UI 层次结构

```bash
# 默认输出 XML 格式
python scripts/automation.py ui-dump

# 输出结构化格式（AI 友好，推荐）
python scripts/automation.py ui-dump --format structured
```

**参数**:
- `--format`: 输出格式
  - `xml`（默认）：原始 XML 格式
  - `structured`：结构化文本格式（AI 友好）

**结构化格式特性**:
- 过滤无效坐标元素（0, 0）
- 优先显示重要元素（有文本 > 可交互 > 特殊元素）
- 使用缩进表示层级关系（每层 4 空格）
- 限制最多输出 500 个元素
- 格式清晰，易于 AI 解析

**输出示例**（结构化格式）:
```
View (Clickable: True, Focusable: True, Focused: False)
    Center: (672, 925)
    [View] Hint: 我的收藏

TextView (Clickable: False, Focusable: False, Focused: False)
    Center: (268, 898)
    [TextView] Text: 我的收藏
```

#### ui-test
运行 UI 测试脚本

```bash
python scripts/automation.py ui-test test_script.txt
```

**测试脚本格式**:
```
# 注释行以 # 开头
tap 500 1000
wait 1
swipe 500 1000 500 500
text "Hello"
back
home
press 4
```

**支持的命令**:
- `tap x y` - 点击坐标
- `swipe x1 y1 x2 y2 [duration]` - 滑动
- `text "content"` - 输入文本
- `wait seconds` - 等待秒数
- `press keycode` - 按下按键
- `home` - 按 Home 键
- `back` - 按返回键

#### find-text
检查界面上是否存在包含指定文本的元素（标准化流程）

```bash
python scripts/automation.py find-text "设置"
```

**返回示例**:
- `找到包含文本 "设置" 的元素`
- `未找到包含文本 "设置" 的元素`

**说明**: 使用 `ui_helper.find_element()` 标准化查找流程

#### tap-text
点击包含指定文本的 UI 元素（标准化流程）

```bash
python scripts/automation.py tap-text "设置"
python scripts/automation.py tap-text "保存"
```

**标准化流程**:
1. 获取点击前 UI 信息
2. 查找元素（优先精确匹配文本，其次模糊匹配）
3. 如果没找到，尝试通过 hint 查找
4. 执行点击
5. 获取点击后 UI 信息
6. 验证界面是否变化
7. 返回详细结果

**返回示例**:
- `已点击文本为 '设置' 的元素，坐标: (500, 800)`
- `成功点击 "保存"，界面已变化`
- `未找到包含文本 "xxx" 的元素`

#### logs
收集设备日志

```bash
python scripts/automation.py logs --duration 30
```

**参数**:
- `--duration`: 收集时长（秒），默认 10 秒

#### performance
分析应用性能

```bash
python scripts/automation.py performance com.example.app --duration 30
```

**参数**:
- `package`: 应用包名
- `--duration`: 分析时长（秒），默认 10 秒

**分析内容**:
- CPU 使用率
- 内存使用
- 电池消耗

#### bugreport
获取系统 Bug 报告

```bash
python scripts/automation.py bugreport
```

**注意**: 报告可能很大，只会返回前面部分

#### reboot
重启设备

```bash
python scripts/automation.py reboot
```

---

## 通用参数

所有脚本都支持以下通用参数：

### --device-id
指定目标设备（当有多个设备连接时）

```bash
python scripts/device.py info --device-id emulator-5554
python scripts/screen.py tap 500 500 --device-id <serial>
```

### --help
显示帮助信息

```bash
python scripts/device.py --help
python scripts/screen.py --help
```

---

## 错误处理

所有脚本都包含错误处理机制：

1. **设备未连接**: 会提示检查 USB 连接和 ADB 设置
2. **权限不足**: 会返回具体的权限错误信息
3. **命令执行失败**: 会返回详细的错误信息

---

## 使用技巧

1. **设备选择**: 当有多个设备连接时，始终使用 `--device-id` 参数
2. **坐标获取**: 使用 `ui-dump` 命令查看 UI 元素坐标
3. **批量操作**: 编写 UI 测试脚本实现自动化操作
4. **日志收集**: 使用 `logs` 命令收集指定时长的日志
5. **性能监控**: 使用 `performance` 命令监控应用资源使用

---

## 常见问题

### Q: 如何获取设备 ID?
A: 运行 `python scripts/device.py list` 查看所有连接的设备及其 ID

### Q: 如何查看当前 Activity?
A: 运行 `python scripts/device.py activity`

### Q: 录屏时最长可以录制多久?
A: 默认最多 180 秒（3 分钟），可以通过 `--duration` 参数设置

### Q: 如何自动化一系列操作?
A: 编写 UI 测试脚本，使用 `ui-test` 命令执行

### Q: 网络工具需要 root 权限吗?
A: 大部分命令不需要，但某些高级操作可能需要

---

## 标准化 UI 操作流程

### 概述

所有 UI 操作（点击、输入、滑动）都遵循统一的标准化验证流程，确保操作可靠性和结果可验证性。

### 核心模块：ui_helper.py

提供标准化的 UI 操作辅助函数，所有操作都包含：

1. **获取操作前 UI 信息** - 使用 `ui-dump --format structured`
2. **查找目标元素** - 优先精确匹配，其次模糊匹配
3. **执行操作** - 点击/输入/滑动
4. **获取操作后 UI 信息** - 再次使用 `ui-dump --format structured`
5. **验证结果** - 对比前后 UI 变化
6. **返回详细结果** - 包含 success、message、found 等信息

### 支持的操作

#### 1. 点击操作

**通过文本点击** (`tap_by_text`)
```python
from ui_helper import tap_by_text
result = tap_by_text("保存")
# 返回: {'success': True, 'message': '成功点击 "保存"，界面已变化', 'found': True}
```

**通过提示点击** (`tap_by_hint`)
```python
from ui_helper import tap_by_hint
result = tap_by_hint("刷新")
# 返回: {'success': True, 'message': '成功点击 "刷新"，界面已变化', 'found': True}
```

**直接坐标点击** (`tap_element`)
```python
from ui_helper import tap_element
success = tap_element(672, 925)
# 返回: True 或 False
```

#### 2. 输入操作

**在指定输入框输入文本** (`input_text`)
```python
from ui_helper import input_text
result = input_text("名称", "test")
# 返回: {'success': True, 'message': '成功在 "名称" 中输入文本: test', 'found': True, 'inputted': True}
```

**特点**:
- 自动检查焦点，没有焦点则点击获取
- 递归验证（最多重试 1 次）
- 输入后验证文本是否成功输入
- 不支持中文（ADB 系统限制）

#### 3. 滑动操作

**滑动屏幕** (`swipe`)
```python
from ui_helper import swipe
result = swipe(672, 2000, 672, 500, 300)
# 返回: {'success': True, 'message': '滑动成功 (672, 2000) -> (672, 500)，界面已变化'}
```

#### 4. 元素查找

**查找元素** (`find_element`)
```python
from ui_helper import find_element
element = find_element("设置")
# 返回: {'found': True, 'clickable': True, 'focusable': True, 'focused': False, 
#        'center_x': 672, 'center_y': 925, 'text': '设置', 'type': 'Button'}
```

**匹配优先级**:
1. 精确匹配 `[TextView] Text: "marker"`
2. 精确匹配 `[View] Hint: "marker"`
3. 模糊匹配 Text 包含 marker
4. 模糊匹配 Hint 包含 marker

### 标准化流程的优势

1. **可靠性** - 每个操作都经过验证，确保执行成功
2. **可追踪** - 返回详细的操作结果和状态信息
3. **智能查找** - 多级匹配优先级，提高元素查找成功率
4. **自动重试** - 输入操作自动处理焦点获取
5. **AI 友好** - 结构化输出易于 AI 解析和理解

### 限制说明

1. **中文输入** - ADB `input text` 命令不支持中文，只能输入 ASCII 字符
2. **坐标验证** - 会自动过滤无效坐标（0, 0）的元素
3. **元素数量** - 结构化 UI 输出最多显示 500 个元素
4. **时序依赖** - 某些操作需要等待界面变化（默认 0.5 秒）

### 使用示例

```bash
# 完整的添加订阅源流程
cd adb-toolkit

# 1. 点击添加按钮
./runtime/python.exe -X utf8 scripts/screen.py tap-by-hint "添加"

# 2. 输入名称
./runtime/python.exe -X utf8 scripts/input.py input "名称" "testfeed"

# 3. 输入地址
./runtime/python.exe -X utf8 scripts/input.py input "RSS 地址" "https://example.com/feed"

# 4. 点击保存
./runtime/python.exe -X utf8 scripts/screen.py tap-by-text "保存"

# 5. 验证结果
./runtime/python.exe -X utf8 scripts/automation.py ui-dump --format structured | grep "testfeed"
```

---

## 更新日志

### v1.1.0 - 标准化 UI 操作流程

**新增功能**:
- ✅ 新增 `ui_helper.py` 核心模块，提供标准化 UI 操作流程
- ✅ 新增 `screen.py tap-by-text` 和 `tap-by-hint` 命令
- ✅ 新增 `input.py input` 命令，支持在指定输入框中输入文本
- ✅ 更新 `swipe` 操作，添加界面变化验证
- ✅ 更新 `automation.py tap-text` 和 `find-text`，使用标准化流程

**改进**:
- ✅ 所有操作都使用 `-X utf8` 参数，确保中文兼容性
- ✅ 结构化 UI 输出 (`ui-dump --format structured`) 修复变量顺序 bug
- ✅ 元素查找支持 4 级优先级匹配（精确文本 → 精确提示 → 模糊文本 → 模糊提示）
- ✅ 输入操作自动检查并获取焦点（递归验证）

**文档更新**:
- ✅ 更新 README.md，添加新命令说明
- ✅ 更新 SCRIPTS.md，添加详细的标准化流程文档
