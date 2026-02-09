## Why

当前的 `dump_ui_hierarchy` 功能返回原始的 XML 格式 UI 层次结构，包含大量冗余信息（如坐标、所有属性、深度嵌套的节点），导致：
1. AI 难以快速提取关键信息
2. 输出内容过长（常常超过 10000 行），影响处理效率
3. 缺乏结构化的可读格式，不便于自动化测试和 UI 交互

需要优化输出格式，返回简洁的、AI 友好的结构化文本。

## What Changes

- 修改 `scripts/automation.py` 中的 `dump_ui_hierarchy()` 函数
- 添加新的输出格式化函数，将原始 XML 转换为结构化文本
- 提取关键信息：元素类型、位置、文本、是否可点击/聚焦、层级关系
- 保留原有功能，添加可选参数选择输出格式

## Capabilities

### New Capabilities
- `structured-ui-output`: 提供 AI 友好的 UI 层次结构输出格式

### Modified Capabilities
- `ui-automation`: UI 自动化和测试能力（增强输出可读性）

## Impact

**影响范围**：
- `scripts/automation.py` - 主要修改文件
- 依赖 UI dump 的功能（如 `tap_element_by_text`、`check_element_exists`）

**兼容性**：
- 保持向后兼容，原有 XML 输出格式仍可用
- 新增格式化输出为可选增强功能
