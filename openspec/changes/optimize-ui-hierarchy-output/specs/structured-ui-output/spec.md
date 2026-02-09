## ADDED Requirements

### Requirement: 结构化 UI 输出格式
系统 MUST 提供将原始 UI 层次结构 XML 转换为 AI 友好格式的功能，输出格式应包含元素的关键属性并以层级结构呈现。

#### Scenario: 生成结构化输出
- **WHEN** 调用结构化 UI 输出功能
- **THEN** 系统输出包含以下信息的文本：
  - 元素类型（View、TextView、Button 等）
  - 交互属性（Clickable、Focusable、Focused）
  - 中心坐标位置
  - 文本内容（如果有）
  - 提示信息（hint）
  - 父子关系（缩进表示层级）

### Requirement: 输出格式规范
系统 MUST 按照指定的格式输出结构化 UI 信息，确保 AI 容易解析。

#### Scenario: 输出 View 元素
- **WHEN** 输出一个 View 元素
- **THEN** 输出格式为：
  ```
  View (Clickable: <bool>, Focusable: <bool>, Focused: <bool>)
      Center: (<x>, <y>)
      [View/TextView/Button] <属性名>: <属性值>
  ```

#### Scenario: 输出带文本的元素
- **WHEN** 元素包含 text 属性
- **THEN** 输出包含：
  ```
  [TextView] Text: <实际文本内容>
  ```

#### Scenario: 输出带提示的元素
- **WHEN** 元素包含 content-desc 或 hint 属性
- **THEN** 输出包含：
  ```
  [View] Hint: <提示内容>
  ```

### Requirement: 层级关系表示
系统 MUST 使用缩进来表示 UI 元素的父子关系，子元素相对父元素缩进显示。

#### Scenario: 显示嵌套元素
- **WHEN** 元素包含子元素
- **THEN** 子元素缩进 4 个空格显示
- **AND** 输出格式示例：
  ```
  View (Clickable: true, Focusable: true, Focused: false)
      [TextView] Text: 父元素文本
      View (Clickable: false, Focusable: false, Focused: false)
          [TextView] Text: 子元素文本
  ```

### Requirement: 过滤冗余信息
系统 MUST 过滤掉对 AI 识别不重要的属性和元素。

#### Scenario: 忽略无意义元素
- **WHEN** 元素没有文本、提示、交互属性
- **THEN** 该元素可以被省略或简化显示

#### Scenario: 限制输出长度
- **WHEN** UI 层次结构超过 1000 个元素
- **THEN** 系统只输出前 500 个重要元素
- **AND** 在末尾添加省略提示

### Requirement: 保持向后兼容
系统 MUST 保留原始 XML 输出功能，不影响现有代码。

#### Scenario: 默认输出格式
- **WHEN** 调用 dump_ui_hierarchy() 且不指定格式参数
- **THEN** 返回原始 XML 格式（保持向后兼容）

#### Scenario: 结构化输出格式
- **WHEN** 调用 dump_ui_hierarchy(format="structured") 或指定结构化参数
- **THEN** 返回新的结构化文本格式
