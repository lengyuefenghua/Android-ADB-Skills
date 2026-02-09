## MODIFIED Requirements

### Requirement: UI 层次结构获取
UI 自动化功能 SHALL 支持获取设备当前界面的层次结构信息，并支持多种输出格式。

#### Scenario: 获取原始 XML 格式
- **WHEN** 调用 ui-dump 命令不指定格式
- **THEN** 返回完整的 XML 格式 UI 层次结构
- **AND** 包含所有元素和属性信息

#### Scenario: 获取结构化文本格式
- **WHEN** 调用 ui-dump 命令并指定 --format structured 参数
- **THEN** 返回 AI 友好的结构化文本格式
- **AND** 输出包含元素类型、位置、交互属性、文本内容
- **AND** 使用缩进表示父子关系

#### Scenario: 结构化输出包含关键属性
- **WHEN** 输出结构化格式
- **THEN** 每个元素包含以下关键信息：
  - 元素类型（View、TextView、Button、ImageButton 等）
  - 是否可点击（Clickable: true/false）
  - 是否可聚焦（Focusable: true/false）
  - 当前是否聚焦（Focused: true/false）
  - 中心坐标（Center: (x, y)）
  - 文本内容（如果存在 text 属性）
  - 提示信息（如果存在 content-desc 或 hint）

#### Scenario: 结构化输出过滤冗余信息
- **WHEN** 输出结构化格式
- **THEN** 系统自动过滤以下信息：
  - 空的 text 属性
  - 坐标 bounds 属性（转换为 Center）
  - package、class、checkable 等 UI 框架属性
  - 无意义的空内容元素

### Requirement: 结构化输出格式规范
系统 MUST 按照统一规范输出结构化 UI 信息，确保 AI 容易解析。

#### Scenario: View 元素输出格式
- **WHEN** 输出一个 View 元素
- **THEN** 格式为：
  ```
  View (Clickable: <bool>, Focusable: <bool>, Focused: <false>)
      Center: (<x>, <y>)
      [属性类型] <键>: <值>
  ```

#### Scenario: TextView 元素输出格式
- **WHEN** 输出一个包含文本的 TextView
- **THEN** 格式为：
  ```
  TextView (Clickable: <bool>, Focusable: <bool>, Focused: <bool>)
      Current Value: <文本内容>
      Center: (<x>, <y>)
  ```

#### Scenario: 嵌套元素缩进规则
- **WHEN** 显示父子关系
- **THEN** 子元素相对父元素缩进 4 个空格
- **AND** 同级元素对齐显示
