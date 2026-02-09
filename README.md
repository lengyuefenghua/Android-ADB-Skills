# ADB Toolkit - 开箱即用的 Android ADB 工具集

**零依赖！零配置！双击即用！**

## 🚀 30秒开始使用

### 1. 连接设备

- Android 设备上启用"开发者选项" → "USB 调试"
- 用 USB 线连接到电脑
- 设备上点击"允许 USB 调试"

### 2. 运行命令

```bash
# 双击运行或在命令行执行
adb-toolkit.bat device list
```

**就这么简单！**

---

## 📖 常用命令

```bash
# 设备管理
adb-toolkit.bat device list          # 列出设备
adb-toolkit.bat device info           # 设备信息
adb-toolkit.bat device battery        # 电池状态

# 屏幕操作
adb-toolkit.bat screen screenshot              # 截图
adb-toolkit.bat screen tap 500 500              # 点击屏幕坐标
adb-toolkit.bat screen tap-by-text "保存"       # 通过文本查找并点击（标准化流程）
adb-toolkit.bat screen tap-by-hint "刷新"       # 通过提示查找并点击（标准化流程）
adb-toolkit.bat screen swipe 500 1000 500 500    # 滑动（标准化流程）

# 输入操作
adb-toolkit.bat input text "Hello"              # 输入文本（简单模式）
adb-toolkit.bat input input "名称" "test"        # 在标记为"名称"的输入框中输入"test"（标准化流程）
adb-toolkit.bat input back                      # 返回键
adb-toolkit.bat input home                      # Home键

# 应用管理
adb-toolkit.bat apps start com.android.settings    # 启动应用
adb-toolkit.bat apps install app.apk               # 安装APK
adb-toolkit.bat apps uninstall com.example.app      # 卸载应用

# 文件操作
adb-toolkit.bat files list /sdcard/               # 列出文件
adb-toolkit.bat files upload local.txt /sdcard/   # 上传文件
adb-toolkit.bat files download /sdcard/file.txt   # 下载文件

# 网络工具
adb-toolkit.bat network ip                         # 获取IP
adb-toolkit.bat network wifi --enable              # 开启WiFi

# UI自动化（标准化流程）
adb-toolkit.bat automation ui-dump                         # 获取UI层次（XML格式）
adb-toolkit.bat automation ui-dump --format structured  # 获取UI层次（结构化格式，AI友好）
adb-toolkit.bat automation tap-text "设置"               # 通过文本查找并点击（标准化流程，支持验证）
adb-toolkit.bat automation find-text "搜索"              # 检查文本是否存在（标准化流程）

---

## 📁 项目结构

```
adb-toolkit/
├── runtime/windows/       # ← 嵌入式 Python（已包含）
├── bin/                   # ← ADB 可执行文件（已包含）
├── lib/                   # ← Python 依赖（已包含）
├── scripts/               # ← 功能脚本
├── adb-toolkit.bat        # ← 启动脚本
└── README.md              # ← 本文档
```

**所有组件都已嵌入，无需下载任何东西！**

---

## ✨ 特性

- ✅ **零依赖** - 无需安装 Python、ADB 或任何东西
- ✅ **零配置** - 双击即用，无需配置环境变量
- ✅ **开箱即用** - 克隆或解压后立即使用
- ✅ **完全独立** - 不影响系统，完全隔离
- ✅ **功能完整** - 45+ ADB 功能，满足所有需求

---

## 🎯 适用场景

### Claude Code Skill

将 `adb-toolkit` 目录复制到 Claude Skills 目录：

```bash
# Windows
xcopy /E /I adb-toolkit %APPDATA%\Claude\skills\adb-toolkit

# macOS
cp -r adb-toolkit ~/Library/Application\ Support/Claude/skills/
```

然后在 Claude Code 中直接对话：
- "查看我的 Android 设备"
- "截取设备屏幕"
- "启动设置应用"

### 命令行使用

```bash
# 直接在命令行使用
adb-toolkit.bat device list
adb-toolkit.bat screen screenshot
```

---

## 🛠️ 技术细节

### 已包含的组件

1. **Python 3.13.1**（嵌入式版本）
   - 位置：`runtime/windows/python.exe`
   - 大小：~25 MB

2. **ADB Platform Tools**
   - 位置：`bin/adb.exe`
   - 大小：~10 MB

3. **Pure Python ADB**
   - 位置：`lib/ppadb/`
   - 大小：~0.5 MB

### 总大小

- **源代码**：~200 KB
- **包含运行时**：~35 MB

---

## 📝 注意事项

1. **仅支持 Windows**
   - 当前版本只包含 Windows 可执行文件
   - Linux/macOS 用户需要手动下载对应平台的组件

2. **USB 调试**
   - 确保设备已启用 USB 调试
   - 首次连接需要在设备上授权

3. **设备驱动**
   - Windows 可能需要安装设备驱动
   - 通常会自动安装

---

## 🔧 故障排除

### 问题：未找到设备

```bash
# 检查 ADB 连接
bin\adb.exe devices

# 应该看到设备列表
# 如果显示 "unauthorized"，在设备上重新授权
```

### 问题：Python 脚本错误

```bash
# 检查 Python 路径配置
type runtime\windows\python313._pth

# 应该包含：
# python313.zip
# .
# ../../lib
# ../../scripts
```

### 问题：ADB 启动失败

```bash
# 手动启动 ADB
bin\adb.exe start-server

# 检查端口
netstat -ano | findstr 5037
```

---

## 📚 更多信息

- **快速参考**：[QUICKREF.md](QUICKREF.md)
- **脚本参考**：[references/SCRIPTS.md](references/SCRIPTS.md)
- **Skill 文档**：[SKILL.md](SKILL.md)

---

## 🎉 开始使用

```bash
# 1. 下载项目
git clone https://github.com/wolfcoming/adb_mcp_server.git
cd adb_mcp_server/adb-toolkit

# 2. 运行命令
adb-toolkit.bat device list

# 3. 开始使用！
```

**无需安装，无需配置，开箱即用！** 🚀
