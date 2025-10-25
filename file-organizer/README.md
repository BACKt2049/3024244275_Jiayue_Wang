# AI智能文件整理系统 (AI File Organizer)

基于大语言模型的智能文件整理系统，支持AI工具调用和自然语言交互。

## 🚀 核心功能

### 🤖 AI工具调用模式 (最新)
- **AI自主决策** - AI根据需求自主选择和使用工具
- **智能工具链** - AI组合多个工具完成复杂任务
- **上下文感知** - 工具调用间智能传递数据
- **错误处理** - 工具失败时AI智能调整策略

### 📁 传统整理功能
- **智能文件分类** - 根据文件类型、大小、日期等自动分类
- **自动目录创建** - 智能创建分类目录结构
- **批量文件操作** - 支持批量重命名、移动、删除等操作
- **重复文件检测** - 自动检测和处理重复文件
- **文件统计分析** - 提供详细的文件统计信息
- **智能建议** - 基于文件内容提供整理建议

## 🏗️ 系统架构

### 🤖 AI工具调用层 (最新)
- `AIToolCaller` - AI工具调用器，协调AI和工具
- `ToolDefinition` - 工具定义系统，让AI理解工具功能
- `ToolCallMapping` - 工具调用映射，执行AI指令
- `ContextManagement` - 上下文管理，工具间数据传递

### 🧠 AI决策层
- `LLMStrategySelector` - AI策略选择器
- `MoonshotLLMClient` - 大语言模型客户端
- `AIAnalysis` - AI需求分析和决策

### 🔧 工具执行层
- `FileAnalyzer` - 文件分析工具
- `FileClassifier` - 文件分类工具
- `FileMover` - 文件移动工具
- `DuplicateDetector` - 重复文件检测工具
- `FileStatistics` - 文件统计工具
- `FileCleaner` - 文件清理工具

### 📊 报告生成层
- `ReportGenerator` - 报告生成器
- `ReportViewer` - 报告查看器
- `DataExporter` - 数据导出器

### ⚙️ 配置管理层
- 支持多种整理策略配置
- 可自定义分类规则
- 支持批量操作配置

## 🚀 使用方法

### 🤖 AI工具调用模式 (推荐)
```bash
# AI直接调用工具完成整理
python main.py --strategy ai_tools

# 指定目录的AI工具调用
python main.py --strategy ai_tools --target ~/Downloads

# 描述需求的AI工具调用
python main.py --strategy ai_tools --prompt "整理我的照片，按日期分类"
```

### 💬 交互式AI对话
```bash
# 启动AI助手，自然语言交互
python main.py

# 指定目录，AI智能分析
python main.py --target ~/Downloads

# 直接描述需求
python main.py --prompt "帮我整理照片"
```

### 🔧 传统策略模式
```bash
# 智能分类（预览模式）
python main.py --strategy smart --dry-run

# 按类型分类（不备份）
python main.py --strategy by_type --no-backup

# 预览模式，安全测试
python main.py --target ~/Downloads --dry-run
```

## ⚙️ 配置选项

### 策略选择
- `ai_tools`: AI工具调用模式 (最新，推荐)
- `auto`: AI自动选择策略
- `smart`: 智能分类
- `by_type`: 按文件类型分类
- `by_date`: 按创建日期分类
- `by_size`: 按文件大小分类
- `by_usage`: 按文件用途分类

### 其他选项
- `target_path`: 目标整理目录
- `backup`: 是否创建备份
- `dry_run`: 预览模式，不实际执行操作
- `prompt`: 直接指定任务描述

## 📊 报告功能
```bash
# 查看生成的报告
python view_reports.py

# 报告保存位置
./reports/
# 文本报告: file_organization_report_*.txt
# 数据文件: file_organization_data_*.json
```

## 🧪 测试和演示
```bash
# 测试理想的AI工作流程 (推荐)
python test_ideal_workflow.py

# 测试AI工具调用功能 (交互式)
python test_ai_tool_calling.py

# 测试真实目录的AI工具调用
python test_real_directory.py

# 测试AI报告生成功能
python test_ai_reports.py

# 测试路径处理功能 (验证文件整理位置)
python test_path_handling.py

# 演示AI工具调用功能
python demo_ai_tools.py
```

## 💻 编程接口

### AI工具调用
```python
from ai_tool_caller import run_ai_file_organization

# 运行AI文件整理
result = await run_ai_file_organization(
    "整理我的照片，按日期分类",
    "/path/to/photos"
)
```

### 传统代理模式
```python
from file_organizer_agent import FileOrganizerAgent

# 创建代理实例
agent = FileOrganizerAgent(
    target_path="/path/to/organize",
    strategy="smart",
    backup_enabled=True,
    dry_run=False
)

# 整理指定目录
result = await agent.run("请帮我整理 /Users/username/Downloads 目录下的文件")
```

## 依赖要求

- Python 3.12+
- OpenManus框架
- 相关文件操作库

## 许可证

MIT License
