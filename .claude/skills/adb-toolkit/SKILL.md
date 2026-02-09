---
name: adb-toolkit
description: Android ADB 设备控制工具集（完全自包含）。支持屏幕操作、应用管理、文件传输、网络工具、UI 自动化和系统诊断。当 Claude 需要与 Android 设备交互、执行 ADB 命令、控制移动设备或自动化 Android 操作时使用此 skill。
---

# Android ADB Toolkit

完整的 Android Debug Bridge (ADB) 工具集，通过 Claude Code 控制 Android 设备。

**重要特性**：
- ✅ **完全自包含**：Python 3.13.1 和 ADB 已内置在 skill 中
- ✅ **零依赖**：无需安装 Python、ADB 或配置环境变量
- ✅ **相对路径**：所有路径使用相对路径，不依赖系统配置
- ✅ **UTF-8 支持**：所有 Python 脚本使用 `-X utf8` 参数

## 执行方式

**所有 Python 脚本必须使用以下方式执行**：

```bash
./runtime/python.exe -X utf8 ./scripts/<script_name>.py [arguments]
```

**关键要点**：
- 使用 `./runtime/python.exe`（内置的 Python 3.13.1）
- 必须添加 `-X utf8` 参数（确保 Windows 控制台正确处理 Unicode）
- 脚本路径相对于项目根目录（`./scripts/`）
- ADB 可执行文件位于 `./bin/adb.exe`（自动被脚本使用）
- **必须使用 `./` 前缀**，确保 Windows CMD/PowerShell 能正确识别相对路径

## 项目结构

```
adb-toolkit/
├── runtime/              # Python 3.13.1（嵌入式）
│   ├── python.exe        # Python 解释器
│   ├── python313._pth    # 路径配置文件
│   └── ...
├── bin/                  # ADB 可执行文件
│   └── adb.exe
├── lib/                  # Python 依赖（ppadb）
│   └── ppadb/
├── scripts/              # 功能脚本
│   ├── device.py
│   ├── screen.py
│   ├── input.py
│   ├── apps.py
│   ├── files.py
│   ├── network.py
│   ├── automation.py
│   ├── ui_helper.py      # UI 操作辅助模块（标准化流程）
│   └── adb_client.py     # ADB 客户端核心
└── SKILL.md
```

所有路径都是相对路径，从项目根目录计算。使用时必须加 `./` 前缀：
- `./runtime/python.exe`
- `./scripts/device.py`
- `./bin/adb.exe`

## 前提条件

- Android 设备已启用 USB 调试并连接到电脑
- **无需安装 Python、ADB 或任何依赖**

## 快速开始

### 连接设备

验证设备连接：
```bash
./runtime/python.exe -X utf8 ./scripts/device.py list
```

首次运行会提示设置默认设备（如果检测到多个设备）。

### 常用操作

#### 设备管理
```bash
# 列出所有连接的设备（首次运行会提示设置默认设备）
./runtime/python.exe -X utf8 ./scripts/device.py list

# 获取设备详细信息（自动使用默认设备）
./runtime/python.exe -X utf8 ./scripts/device.py info

# 获取屏幕分辨率
./runtime/python.exe -X utf8 ./scripts/device.py resolution

# 获取电池信息
./runtime/python.exe -X utf8 ./scripts/device.py battery

# 切换默认设备到第 2 个设备
./runtime/python.exe -X utf8 ./scripts/device.py switch 2
```

#### 屏幕操作（标准化流程）
```bash
# 截图
./runtime/python.exe -X utf8 ./scripts/screen.py screenshot

# 点击屏幕坐标
./runtime/python.exe -X utf8 ./scripts/screen.py tap 500 500

# 通过文本查找并点击元素（推荐）- 标准化流程
./runtime/python.exe -X utf8 ./scripts/screen.py tap-by-text "保存"
./runtime/python.exe -X utf8 ./scripts/screen.py tap-by-text "确定"
./runtime/python.exe -X utf8 ./scripts/screen.py tap-by-text "设置"

# 通过提示查找并点击元素（推荐）- 标准化流程
./runtime/python.exe -X utf8 ./scripts/screen.py tap-by-hint "刷新"
./runtime/python.exe -X utf8 ./scripts/screen.py tap-by-hint "更多选项"

# 滑动（从坐标 500,1000 滑动到 500,500）- 标准化流程
./runtime/python.exe -X utf8 ./scripts/screen.py swipe 672 2000 672 500

# 录屏（10秒）
./runtime/python.exe -X utf8 ./scripts/screen.py record --duration 10
```

**标准化流程说明**：
- ✅ `tap-by-text` 和 `tap-by-hint` 使用 6 步验证流程：
  1. 获取操作前 UI 信息
  2. 查找元素（优先精确匹配，其次模糊匹配）
  3. 执行点击
  4. 获取操作后 UI 信息
  5. 验证界面是否变化
  6. 返回详细结果
- ✅ `swipe` 使用 5 步验证流程，确保滑动成功
- ✅ 所有操作都返回详细的验证结果

#### 输入操作（标准化流程）
```bash
# 输入文本（简单模式，无验证）
./runtime/python.exe -X utf8 ./scripts/input.py text "HelloWorld123"

# 在指定输入框中输入文本（推荐）- 标准化流程
./runtime/python.exe -X utf8 ./scripts/input.py input "名称" "testfeed"
./runtime/python.exe -X utf8 ./scripts/input.py input "RSS 地址" "https://example.com/feed"

# 按下返回键
./runtime/python.exe -X utf8 ./scripts/input.py back

# 按下 Home 键
./runtime/python.exe -X utf8 ./scripts/input.py home
```

**标准化流程说明**：
- ✅ `input` 命令使用 7 步验证流程：
  1. 获取 UI 信息
  2. 查找输入框（优先精确匹配，其次模糊匹配）
  3. 检查焦点，没有焦点则点击并从步骤 1 重新开始
  4. 输入文本
  5. 再次获取 UI 信息
  6. 验证文本是否已输入
  7. 返回详细结果

**限制说明**：
- ⚠️ 不支持中文输入（ADB `input text` 系统限制）
- ⚠️ 只能输入 ASCII 字符（英文、数字、符号）

#### 应用管理
```bash
# 启动应用
./runtime/python.exe -X utf8 ./scripts/apps.py start com.android.settings

# 安装 APK
./runtime/python.exe -X utf8 ./scripts/apps.py install /path/to/app.apk

# 卸载应用
./runtime/python.exe -X utf8 ./scripts/apps.py uninstall com.example.app

# 强制停止应用
./runtime/python.exe -X utf8 ./scripts/apps.py kill com.example.app

# 清除应用数据
./runtime/python.exe -X utf8 ./scripts/apps.py clear com.example.app
```

#### 文件操作
```bash
# 列出设备上的文件
./runtime/python.exe -X utf8 ./scripts/files.py list /sdcard/

# 上传文件到设备
./runtime/python.exe -X utf8 ./scripts/files.py upload /local/file.txt /sdcard/file.txt

# 从设备下载文件
./runtime/python.exe -X utf8 ./scripts/files.py download /sdcard/file.txt /local/file.txt

# 删除设备上的文件
./runtime/python.exe -X utf8 ./scripts/files.py delete /sdcard/file.txt
```

#### 网络工具
```bash
# 获取设备 IP 地址
./runtime/python.exe -X utf8 ./scripts/network.py ip

# Ping 测试
./runtime/python.exe -X utf8 ./scripts/network.py ping google.com

# 获取 WiFi 状态
./runtime/python.exe -X utf8 ./scripts/network.py wifi-status

# 连接 WiFi
./runtime/python.exe -X utf8 ./scripts/network.py wifi-connect "SSID" "password"
```

#### UI 自动化和系统诊断（标准化流程）
```bash
# 获取 UI 层次结构（XML 格式）
./runtime/python.exe -X utf8 ./scripts/automation.py ui-dump

# 获取结构化 UI 层次结构（AI 友好，推荐）
./runtime/python.exe -X utf8 ./scripts/automation.py ui-dump --format structured

# 查找并点击包含文本的元素（标准化流程）
./runtime/python.exe -X utf8 ./scripts/automation.py tap-text "设置"

# 检查元素是否存在（标准化流程）
./runtime/python.exe -X utf8 ./scripts/automation.py find-text "搜索"

# 分析应用性能
./runtime/python.exe -X utf8 ./scripts/automation.py performance com.example.app --duration 30

# 收集设备日志
./runtime/python.exe -X utf8 ./scripts/automation.py logs

# 重启设备
./runtime/python.exe -X utf8 ./scripts/automation.py reboot
```

**结构化 UI 输出特性**：
- ✅ 过滤无效坐标元素（0, 0）
- ✅ 优先显示重要元素（有文本 > 可交互 > 特殊元素）
- ✅ 使用缩进表示层级关系（每层 4 空格）
- ✅ 限制最多输出 500 个元素
- ✅ 格式清晰，易于 AI 解析和识别可交互元素

**输出示例**：
```
View (Clickable: True, Focusable: True, Focused: False)
    Center: (672, 925)
    [View] Hint: 我的收藏
    [TextView] Text: 我的收藏
```

## 脚本参考

详细的脚本用法、参数说明和更多示例请参阅 [SCRIPTS.md](references/SCRIPTS.md)

## 多设备支持

本 skill 自动管理多设备，无需在命令中指定设备：

- **单设备**：首次运行自动设置为默认设备
- **多设备**：首次运行时 AI 应该询问用户选择哪个设备，然后执行 `device.py switch <编号>` 设置
- **切换设备**：使用 `device.py switch <编号>` 切换默认设备

示例：
```bash
# 首次运行（多设备）
./runtime/python.exe -X utf8 ./scripts/device.py list

# 输出：
# [多设备] 检测到 2 个设备，请询问用户选择哪个作为默认设备:
#
#   [1] emulator-5554 - Pixel_5
#   [2] emulator-5558 - Samsung_Galaxy
#
# 等待用户选择后，使用以下命令设置默认设备:
#   ./runtime/python.exe -X utf8 ./scripts/device.py switch <编号>

# AI 询问用户："检测到 2 个设备，请选择要使用哪个设备？"
# 用户回答："第 2 个"
# AI 执行设置命令
./runtime/python.exe -X utf8 ./scripts/device.py switch 2
# 输出：[OK] 默认设备已设置为: 2 (实际设备: emulator-5558)

# 所有后续命令自动使用默认设备
./runtime/python.exe -X utf8 ./scripts/screen.py screenshot
```

## 技术细节

### 路径配置

`runtime/python313._pth` 配置文件：
```
python313.zip
.
../../lib
../../scripts
```

这样嵌入式 Python 可以找到项目依赖（lib/ppadb/）和脚本（scripts/）。

### ADB 集成

- ADB 可执行文件：`./bin/adb.exe`
- 脚本自动使用相对路径调用 ADB
- 无需手动启动 ADB 服务器（脚本会自动处理）

### UTF-8 编码

所有 Python 执行必须添加 `-X utf8` 参数：
```bash
./runtime/python.exe -X utf8 ./scripts/device.py list
```

这确保 Windows 控制台正确处理 Unicode 字符（如中文、emoji）。

### 不修改环境变量

- ❌ 不修改 PATH
- ❌ 不修改 PYTHONPATH
- ❌ 不修改任何系统环境变量
- ✅ 所有路径都在脚本中硬编码为相对路径

### 仅限 Windows

此 Skill 仅支持 Windows 系统
### 错误处理

如果遇到问题：

1. **未找到设备**：确保设备已连接并授权 USB 调试
2. **ADB 服务器未运行**：脚本会自动启动，无需手动干预
3. **Python 脚本错误**：确保使用 `-X utf8` 参数
4. **路径错误**：确保在项目根目录执行命令

手动检查 ADB 连接：
```bash
./bin/adb.exe devices
```

---

## 标准化 UI 操作流程

所有 UI 操作都遵循统一的标准化验证流程，确保操作可靠性和结果可验证性。

### 核心模块：ui_helper.py

提供标准化的 UI 操作辅助函数，所有操作都包含完整的验证流程。

### 支持的标准化操作

#### 1. 点击操作

**通过文本点击** (`tap_by_text`)
- 流程：获取 UI → 查找元素 → 点击 → 验证变化 → 返回结果
- 匹配：优先精确匹配，其次模糊匹配
- 验证：对比前后 UI 是否变化

```bash
# 示例：点击"保存"按钮
./runtime/python.exe -X utf8 ./scripts/screen.py tap-by-text "保存"
```

**通过提示点击** (`tap_by_hint`)
- 流程：同上
- 适用于：没有文本但有提示信息的元素

```bash
# 示例：点击"刷新"按钮
./runtime/python.exe -X utf8 ./scripts/screen.py tap-by-hint "刷新"
```

#### 2. 输入操作

**在指定输入框输入** (`input_text`)
- 流程：获取 UI → 查找输入框 → 检查焦点 → （无焦点则点击）→ 重新开始 → 输入 → 验证
- 特点：自动检查并获取焦点（递归验证，最多重试 1 次）
- 验证：检查文本是否成功输入到输入框

```bash
# 示例：在"名称"输入框中输入 "testfeed"
./runtime/python.exe -X utf8 ./scripts/input.py input "名称" "testfeed"
```

#### 3. 滑动操作

**滑动屏幕** (`swipe`)
- 流程：获取滑动前 UI → 执行滑动 → 获取滑动后 UI → 验证变化 → 返回结果
- 验证：对比前后 UI 是否变化

```bash
# 示例：向上滚动
./runtime/python.exe -X utf8 ./scripts/screen.py swipe 672 2000 672 500
```

#### 4. 元素查找

**查找 UI 元素** (`find_element`)
- 4 级优先级匹配：
  1. 精确匹配 `[TextView] Text: "marker"`
  2. 精确匹配 `[View] Hint: "marker"`
  3. 模糊匹配 Text 包含 marker
  4. 模糊匹配 Hint 包含 marker

### 返回结果格式

所有标准化操作都返回详细的结果字典：

```python
# 点击操作返回
{
    'success': True,        # 操作是否成功
    'message': '...',      # 详细消息
    'found': True          # 是否找到元素
}

# 输入操作返回
{
    'success': True,        # 操作是否成功
    'message': '...',      # 详细消息
    'found': True,         # 是否找到输入框
    'inputted': True       # 文本是否已输入
}

# 滑动操作返回
{
    'success': True,        # 操作是否成功
    'message': '...'       # 详细消息
}
```

### 典型使用场景

#### 场景 1：添加订阅源（完整流程）

```bash
# 1. 点击添加按钮
./runtime/python.exe -X utf8 ./scripts/screen.py tap-by-hint "添加"

# 2. 输入名称
./runtime/python.exe -X utf8 ./scripts/input.py input "名称" "testfeed"

# 3. 输入 RSS 地址
./runtime/python.exe -X utf8 ./scripts/input.py input "RSS 地址" "https://example.com/feed"

# 4. 点击保存
./runtime/python.exe -X utf8 ./scripts/screen.py tap-by-text "保存"

# 5. 验证：检查是否添加成功
./runtime/python.exe -X utf8 ./scripts/automation.py ui-dump --format structured | grep "testfeed"
```

#### 场景 2：分析当前界面可交互元素

```bash
# 获取结构化 UI 信息
./runtime/python.exe -X utf8 ./scripts/automation.py ui-dump --format structured

# Claude 会自动识别可交互元素（Clickable: True）
# 并告诉用户有哪些可执行的交互操作
```

### 限制和注意事项

1. **中文输入**
   - ❌ 不支持中文（ADB `input text` 系统限制）
   - ✅ 只能输入 ASCII 字符（英文、数字、符号）

2. **元素查找**
   - ⚠️ 优先使用精确匹配（文本或提示完全相等）
   - ⚠️ 模糊匹配可能找到多个元素，选择第一个

3. **时序依赖**
   - ⚠️ 某些操作需要等待界面变化（默认 0.5 秒）
   - ⚠️ 慢速设备可能需要增加等待时间

4. **坐标验证**
   - ✅ 自动过滤无效坐标（0, 0）
   - ✅ 只显示有效的可交互元素

### 与旧版命令的区别

| 功能 | 旧命令 | 新命令（标准化） |
|------|--------|----------------|
| 点击 | `tap x y` | `tap-by-text "文本"` / `tap-by-hint "提示"` |
| 输入 | `text "内容"` | `input "标记" "内容"` |
| 查找 | 手动解析 UI | `find-text "文本"` / `tap-text "文本"` |
| 验证 | ❌ 无验证 | ✅ 完整验证流程 |

**建议**：所有新代码都使用标准化流程命令，确保操作可靠性！
