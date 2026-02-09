# 更新日志

所有重要的项目变更都将记录在此文件中。

## [1.1.0] - 2026-02-08

### 新增功能 - 标准化 UI 操作流程

#### 核心模块
- **ui_helper.py** - 新增标准化 UI 操作辅助模块
  - `tap_by_text(marker)` - 通过文本查找并点击元素（6步验证流程）
  - `tap_by_hint(hint)` - 通过提示查找并点击元素（6步验证流程）
  - `input_text(marker, text)` - 在指定输入框中输入文本（7步验证流程，含递归焦点检查）
  - `swipe(x1, y1, x2, y2, duration)` - 滑动操作（5步验证流程）
  - `find_element(marker, search_hint)` - 查找元素（4级优先级匹配）

#### 新增命令

**screen.py**:
- `tap-by-text <marker>` - 通过文本查找并点击元素
- `tap-by-hint <hint>` - 通过提示查找并点击元素

**input.py**:
- `input <element> <content>` - 在指定输入框中输入文本（标准化流程）

#### 更新功能

**automation.py**:
- `tap_element_by_text()` - 使用 `ui_helper` 标准化流程
- `check_element_exists()` - 使用 `ui_helper` 标准化查找
- `format_ui_hierarchy()` - 修复变量顺序 bug（text/content_desc 在使用前未定义）

**screen.py**:
- `swipe()` - 使用 `ui_helper.swipe()` 标准化流程

#### 改进

- ✅ 所有 Python 命令都使用 `-X utf8` 参数，确保中文兼容性
- ✅ 元素查找支持 4 级优先级匹配：
  1. 精确匹配 `[TextView] Text: "marker"`
  2. 精确匹配 `[View] Hint: "marker"`
  3. 模糊匹配 Text 包含 marker
  4. 模糊匹配 Hint 包含 marker
- ✅ 输入操作自动检查并获取焦点（递归验证，最多重试 1 次）
- ✅ 所有操作都返回详细结果字典（success、message、found 等）

#### 文档更新

- ✅ **README.md** - 更新常用命令，添加新命令示例
- ✅ **references/SCRIPTS.md** - 完整更新脚本参考文档
  - 添加标准化流程说明章节
  - 更新 screen.py、input.py、automation.py 命令文档
  - 添加使用示例和限制说明
- ✅ **CHANGELOG.md** - 新建更新日志文件

#### Bug 修复

- ✅ 修复 `format_ui_hierarchy()` 函数变量顺序错误
  - 问题：第 73 行使用 `text` 和 `content_desc` 变量，但在第 77-78 行才定义
  - 修复：将文本获取代码移到 bounds 处理之前

#### 测试验证

所有功能都已在真实设备（emulator-5556）上测试通过：
- ✅ `tap_by_text("NewsReader 用户")` - 成功点击并检测到界面变化
- ✅ `swipe(672, 2000, 672, 500)` - 滑动成功并验证界面状态
- ✅ `input_text("名称", "testfeed")` - 输入成功并验证文本已输入
- ✅ `ui-dump --format structured` - 结构化输出正常工作

#### 已知限制

1. **中文输入** - ADB `input text` 命令不支持中文
   - 只能输入 ASCII 字符（英文、数字、符号）
   - 这是 Android ADB 系统限制，无法绕过

2. **元素数量** - 结构化 UI 输出最多显示 500 个元素
   - 超出部分会被截断
   - 会在输出末尾提示省略的元素数量

3. **时序依赖** - 某些操作需要等待界面变化
   - 默认等待时间：0.5 秒
   - 对于慢速设备可能需要增加等待时间

#### 向后兼容性

- ✅ 所有旧命令保持完全兼容
- ✅ 新增命令使用独立的子命令（如 `tap-by-text`）
- ✅ 默认行为保持不变（如 `ui-dump` 默认仍输出 XML）

---

## [1.0.0] - 2026-02-07

### 初始版本

- ✅ 完整的 ADB 工具集
- ✅ 零依赖、零配置设计
- ✅ 45+ ADB 功能
- ✅ 嵌入式 Python 运行时
- ✅ Windows 平台支持
