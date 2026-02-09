# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

这是一个 **Android ADB 工具集项目**，包含两个主要部分：

1. **adb-toolkit/** - 开箱即用的 Windows ADB 工具集（完全自包含，Python 3.13.1 + ADB 内置）
2. **openspec/** - 使用 OpenSpec 规范驱动的变更管理系统（用于管理项目变更）

项目核心目标：提供一个零依赖、零配置的 Android 设备控制工具，支持屏幕操作、应用管理、文件传输、UI 自动化等功能。

## 执行命令的关键规则

### ⚠️ Python 脚本执行规范

**所有 Python 脚本必须使用以下方式执行**：

```bash
./runtime/python.exe -X utf8 ./scripts/<script_name>.py [arguments]
```

**不可违反的规则**：
- ❌ 不要使用 `python script.py`（系统 Python 不是嵌入式版本）
- ❌ 不要省略 `-X utf8` 参数（会导致中文编码问题）
- ❌ 不要使用绝对路径（破坏自包含特性）
- ✅ 必须使用 `./runtime/python.exe`
- ✅ 必须添加 `-X utf8`
- ✅ 必须使用 `./scripts/` 前缀

### Windows 路径规范

在 Windows CMD/PowerShell 中执行命令时：
```bash
# 正确 ✅
./runtime/python.exe -X utf8 ./scripts/device.py list

# 错误 ❌
runtime\python.exe -X utf8 scripts\device.py list
```

**必须使用 `./` 前缀**，确保 Windows 正确识别相对路径。

## 项目架构

### adb-toolkit 目录结构

```
adb-toolkit/
├── runtime/              # 嵌入式 Python 3.13.1
│   ├── python.exe
│   └── python313._pth  # 路径配置：指向 ../../lib 和 ../../scripts
├── bin/                  # ADB 可执行文件
│   └── adb.exe
├── lib/                  # Python 依赖
│   └── ppadb/           # Pure Python ADB 客户端库
├── scripts/              # 功能脚本
│   ├── adb_client.py   # ADB 客户端核心（设备管理、多设备支持）
│   ├── ui_helper.py     # UI 操作辅助模块（标准化流程）⭐
│   ├── device.py        # 设备管理
│   ├── screen.py        # 屏幕操作
│   ├── input.py         # 输入模拟
│   ├── automation.py    # UI 自动化（含结构化输出）
│   ├── apps.py          # 应用管理
│   ├── files.py         # 文件操作
│   └── network.py       # 网络工具
├── adb-toolkit.bat      # Windows 启动脚本
└── SKILL.md             # Claude Code Skill 文档
```

### 核心架构模块

#### 1. adb_client.py - ADB 客户端核心

**职责**：
- 设备连接和管理
- 多设备支持（设备编号、别名、默认设备）
- 自动 ADB 服务器启动
- 设备配置持久化（`.adb_devices.json`）

**关键函数**：
- `get_device()` - 获取当前默认设备
- `resolve_device_id()` - 解析设备选择器（编号/别名/序列号）
- `list_devices_with_info()` - 列出所有设备及其信息
- `set_default_device()` - 设置默认设备

**使用场景**：所有需要与设备交互的操作都必须通过此模块获取设备对象。

#### 2. ui_helper.py - UI 操作辅助模块 ⭐

**职责**：
- 提供标准化的 UI 操作流程（6-7步验证）
- 元素查找（4级优先级匹配）
- 操作验证（对比前后 UI 变化）

**核心函数**：
- `tap_by_text(marker)` - 通过文本查找并点击（6步验证流程）
- `tap_by_hint(hint)` - 通过提示查找并点击（6步验证流程）
- `input_text(marker, text)` - 输入文本（7步验证流程，含递归焦点检查）
- `swipe(x1, y1, x2, y2, duration)` - 滑动操作（5步验证流程）
- `find_element(marker, search_hint)` - 查找元素（4级优先级匹配）

**标准化流程**：
1. 获取操作前 UI 信息（`ui-dump --format structured`）
2. 查找元素（优先精确匹配 → 模糊匹配）
3. 执行操作（点击/输入/滑动）
4. 获取操作后 UI 信息
5. 验证界面变化（对比前后 UI）
6. 返回详细结果（success、message、found 等）

**使用场景**：所有需要可靠 UI 操作的场景都应该使用此模块的函数。

#### 3. automation.py - UI 自动化

**职责**：
- UI 层次结构获取（XML 和结构化格式）
- UI 测试脚本执行
- 系统诊断（日志、性能、Bug 报告）

**关键函数**：
- `dump_ui_hierarchy(format)` - 获取 UI 层次结构
  - `format="xml"` - 原始 XML（默认）
  - `format="structured"` - 结构化文本（AI 友好）
- `format_ui_hierarchy(xml_content, max_elements)` - XML 转结构化文本
  - 过滤无效坐标（0, 0）
  - 优先显示重要元素
  - 使用缩进表示层级
- `tap_element_by_text(text)` - 点击文本元素（使用 `ui_helper`）
- `check_element_exists(text)` - 检查元素存在（使用 `ui_helper`）

**结构化输出格式**：
```
ViewType (Clickable: bool, Focusable: bool, Focused: bool)
    Center: (x, y)
    [TextView] Text: text content
    [View] Hint: hint information
```

### openspec 目录结构

使用 **OpenSpec 规范驱动**的变更管理系统：

```
openspec/
├── config.yaml          # OpenSpec 配置
├── specs/               # 主规范（增量规范）
└── changes/             # 变更记录
    └── <change-name>/   # 每个变更的完整文档
        ├── proposal.md   # 提案
        ├── specs/        # 增量规范
        ├── design.md     # 设计决策
        └── tasks.md      # 任务清单
```

## 开发工作流

### 修改代码的步骤

1. **创建变更**：使用 OpenSpec 工作流
   ```bash
   /opsx:new  # 创建新变更
   # 或
   /opsx:continue  # 继续现有变更
   ```

2. **实现功能**：按照生成的 `tasks.md` 执行任务
   - OpenSpec 会生成 proposal → specs → design → tasks
   - 遵循 tasks.md 中的任务顺序实现

3. **测试验证**：使用真实设备测试
   ```bash
   ./runtime/python.exe -X utf8 ./scripts/device.py list
   ./runtime/python.exe -X utf8 ./scripts/screen.py tap-by-text "测试"
   ```

4. **归档变更**：完成后归档
   ```bash
   /opsx:archive
   ```

### 使用标准化 UI 操作流程

**重要**：所有 UI 交互操作都应该使用 `ui_helper.py` 的标准化函数：

```python
# 在脚本中导入
from ui_helper import tap_by_text, tap_by_hint, input_text, swipe, find_element

# 点击元素
result = tap_by_text("保存")
if result['success']:
    print(result['message'])  # "成功点击 '保存'，界面已变化"

# 输入文本
result = input_text("名称", "testfeed")
if result['inputted']:
    print(result['message'])  # "成功在 '名称' 中输入文本: testfeed"

# 查找元素
element = find_element("设置")
if element['found']:
    print(f"找到元素: {element['type']} at ({element['center_x']}, {element['center_y']})")
```

**不要绕过标准化流程**：
- ❌ 不要直接使用 `device.shell(f"input tap {x} {y}")`（无验证）
- ✅ 使用 `tap_element(x, y)` 或 `tap_by_text("text")`（有验证）
- ❌ 不要直接使用 `device.shell(f"input text '{text}'")`（无验证）
- ✅ 使用 `input_text("标记", text)`（有验证）

## 常用开发命令

### 测试设备连接

```bash
# 列出设备
./runtime/python.exe -X utf8 ./scripts/device.py list

# 获取设备信息
./runtime/python.exe -X utf8 ./scripts/device.py info

# 获取屏幕分辨率
./runtime/python.exe -X utf8 ./scripts/device.py resolution
```

### 测试 UI 操作

```bash
# 获取结构化 UI 信息（AI 友好）
./runtime/python.exe -X utf8 ./scripts/automation.py ui-dump --format structured

# 通过文本点击
./runtime/python.exe -X utf8 ./scripts/screen.py tap-by-text "设置"

# 通过提示点击
./runtime/python.exe -X utf8 ./scripts/screen.py tap-by-hint "刷新"

# 输入文本
./runtime/python.exe -X utf8 ./scripts/input.py input "名称" "test"

# 滑动
./runtime/python.exe -X utf8 ./scripts/screen.py swipe 672 2000 672 500
```

### 调试技巧

1. **查看 UI 状态**：使用 `ui-dump --format structured` 查看当前界面
2. **查找元素失败**：检查文本/提示是否精确匹配，尝试模糊匹配
3. **操作无响应**：检查是否有时序问题，增加等待时间
4. **中文输入失败**：这是 ADB 系统限制，不支持中文

## 已知限制

1. **中文输入** - ADB `input text` 不支持中文，只能输入 ASCII 字符
2. **多设备** - 需要手动设置默认设备（使用 `device.py switch <编号>`）
3. **平台限制** - 当前仅支持 Windows（Linux/macOS 需要手动下载对应平台组件）

## 重要文件

- **SKILL.md** - Claude Code Skill 核心文档（必须保持更新）
- **references/SCRIPTS.md** - 详细的脚本参考文档
- **CHANGELOG.md** - 版本更新日志
- **openspec/changes/** - 变更记录（所有修改都应记录）

## 技术栈

- **Python 3.13.1**（嵌入式）
- **Pure Python ADB**（ppadb）
- **XML 处理**：`xml.etree.ElementTree`（Python 标准库）
- **ADB Protocol**：通过 `adb.exe` 进行设备通信

## 代码风格

- 所有 Python 脚本使用 UTF-8 编码
- 函数文档字符串使用英文
- 注释和用户输出使用简体中文
- 遵循 PEP 8 代码风格
