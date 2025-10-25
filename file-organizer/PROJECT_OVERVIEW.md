# AI智能文件整理系统

> 基于大语言模型的智能文件管理系统，支持AI工具调用和自然语言交互

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![AI](https://img.shields.io/badge/AI-LLM%20Powered-green.svg)](https://openai.com)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 🎯 项目简介

AI智能文件整理系统是一个基于大语言模型的智能文件管理系统，能够通过自然语言交互理解用户需求，并自动执行文件整理任务。系统采用AI工具调用架构，让AI能够直接调用各种文件处理工具，实现真正的智能化文件整理。

### ✨ 核心特性

- 🤖 **AI智能决策** - 基于大语言模型的智能分析和决策
- 💬 **自然语言交互** - 支持自然语言描述文件整理需求
- 🔧 **AI工具调用** - AI自主选择和使用文件处理工具
- 📁 **智能文件分类** - 支持多种分类策略（类型、日期、大小、用途）
- 🔄 **重复文件检测** - 自动识别和处理重复文件
- 📊 **详细报告生成** - 生成完整的整理报告和统计信息
- 🛡️ **安全备份机制** - 操作前自动备份，支持预览模式

## 🚀 快速开始

### 环境要求

- Python 3.8+
- 依赖包：`aiohttp`, `toml`, `pathlib`

### 安装依赖

```bash
pip install -r requirements-simple.txt
```

### 配置LLM

编辑 `config.toml` 文件，配置您的LLM API密钥：

```toml
[llm]
model = "kimi-k2-0905-preview"
base_url = "https://api.moonshot.cn/v1"
api_key = "your-api-key-here"
max_tokens = 4096
temperature = 0.1
```

### 基本使用

#### 1. 交互式AI对话模式（推荐）

```bash
python main.py
```

系统会提示您输入文件整理需求和路径，例如：
```
💬 请描述您的文件整理需求和路径,(如:智能整理C:\Users\Lenovo\Desktop\casual_feelings)
```

#### 2. AI工具调用模式

```bash
python main.py --strategy ai_tools
```

AI将自主分析需求并调用相应的工具完成整理。

## 🏗️ 系统架构

### 架构层次

```
┌─────────────────────────────────────┐
│           应用层 (Application)        │
│         main.py - 用户交互           │
├─────────────────────────────────────┤
│           AI智能层 (AI Layer)        │
│  ai_tool_caller.py - AI工具调用      │
│  llm_client.py - LLM客户端          │
│  llm_strategy_selector.py - 策略选择  │
├─────────────────────────────────────┤
│           代理层 (Agent Layer)       │
│  file_organizer_agent.py - 文件代理   │
├─────────────────────────────────────┤
│           工具层 (Tool Layer)        │
│  file_analyzer.py - 文件分析         │
│  file_classifier.py - 文件分类       │
│  file_mover.py - 文件移动           │
│  file_statistics.py - 统计报告       │
│  duplicate_detector.py - 重复检测    │
│  file_cleaner.py - 文件清理         │
├─────────────────────────────────────┤
│           数据层 (Data Layer)        │
│  文件系统操作 + 报告生成 + 配置管理    │
└─────────────────────────────────────┘
```

### 核心组件

#### 🤖 AI智能层

- **AIToolCaller** - AI工具调用器，系统核心
- **MoonshotLLMClient** - 大语言模型客户端
- **LLMStrategySelector** - AI策略选择器

#### 🔧 工具执行层

- **FileAnalyzer** - 文件分析工具
- **FileClassifier** - 文件分类工具
- **FileMover** - 文件移动工具
- **FileStatistics** - 文件统计工具
- **DuplicateDetector** - 重复文件检测
- **FileCleaner** - 文件清理工具

## 🎮 使用模式

### 1. 交互式AI对话模式

这是最推荐的使用方式，支持自然语言交互：

```bash
python main.py
```

**使用流程：**
1. 启动程序
2. 输入文件整理需求和路径
3. AI分析需求并推荐策略
4. 自动执行整理操作
5. 生成详细报告

**示例输入：**
```
智能整理C:\Users\Lenovo\Desktop\casual_feelings
按时间整理我的照片文件夹
清理下载文件夹中的重复文件
```

### 2. AI工具调用模式

AI自主选择工具完成复杂任务：

```bash
python main.py --strategy ai_tools
```

**AI工具调用流程：**
1. AI分析用户需求
2. AI选择需要的工具
3. AI制定工具调用计划
4. 按计划执行各个工具
5. 整合结果并生成报告

### 3. 命令行模式

支持直接指定参数：

```bash
# 指定目录和策略
python main.py --target C:\Users\Downloads --strategy smart

# 预览模式
python main.py --target C:\Users\Downloads --dry-run

# 不创建备份
python main.py --target C:\Users\Downloads --no-backup
```

## 🛠️ 功能详解

### 文件分析功能

- **文件类型检测** - 自动识别文件类型和扩展名
- **文件大小统计** - 计算文件大小和目录总大小
- **创建时间分析** - 分析文件的创建和修改时间
- **目录结构分析** - 分析目录层次结构

### 智能分类功能

支持多种分类策略：

- **智能分类 (smart)** - AI智能选择最佳分类方式
- **按类型分类 (by_type)** - 按文件扩展名分类
- **按日期分类 (by_date)** - 按创建时间分类
- **按大小分类 (by_size)** - 按文件大小分类
- **按用途分类 (by_usage)** - 按文件用途分类

### 重复文件检测

- **基于文件哈希** - 使用MD5/SHA256检测重复文件
- **基于文件名** - 检测相似文件名
- **基于文件大小** - 检测相同大小的文件
- **组合检测** - 多种方法组合使用

### 文件清理功能

- **临时文件清理** - 清理.tmp、.temp等临时文件
- **日志文件清理** - 清理.log、.bak等日志文件
- **空文件清理** - 清理0字节的空文件
- **旧文件清理** - 清理超过指定时间的文件

## 📊 报告功能

### 报告类型

1. **文本报告** - 人类可读的详细报告
2. **JSON数据** - 机器可读的结构化数据
3. **统计图表** - 文件分布和整理效果统计

### 报告内容

- **整理前后对比** - 文件数量、大小、结构变化
- **操作统计** - 移动文件数、创建目录数、删除文件数
- **效果评估** - 整理效果评分和改进建议
- **详细文件信息** - 文件列表和属性信息

### 查看报告

```bash
# 查看所有报告
python view_reports.py

# 报告保存位置
./reports/
├── ai_tool_call_report_*.txt    # AI工具调用报告
├── ai_tool_call_data_*.json     # AI工具调用数据
├── file_organization_report_*.txt  # 传统整理报告
└── file_organization_data_*.json   # 传统整理数据
```

## 🧪 测试和演示

### 测试脚本

```bash
# 测试理想的AI工作流程
python test_ideal_workflow.py

# 测试AI工具调用功能
python test_ai_tool_calling.py

# 测试真实目录的AI工具调用
python test_real_directory.py

# 测试AI报告生成功能
python test_ai_reports.py

# 测试路径处理功能
python test_path_handling.py

# 演示AI工具调用功能
python demo_ai_tools.py
```

### 测试功能

- **功能测试** - 验证各个工具的功能
- **集成测试** - 测试完整的工作流程
- **路径测试** - 验证路径处理是否正确
- **报告测试** - 验证报告生成功能
- **AI测试** - 测试AI工具调用功能

## 🔧 配置选项

### 命令行参数

| 参数 | 说明 | 示例 |
|------|------|------|
| `--target <目录>` | 指定目标目录 | `--target C:\Users\Downloads` |
| `--strategy <策略>` | 指定整理策略 | `--strategy smart` |
| `--dry-run` | 预览模式，不实际执行 | `--dry-run` |
| `--prompt <描述>` | 直接指定任务描述 | `--prompt "整理我的照片"` |
| `--backup` | 创建备份（默认） | `--backup` |
| `--no-backup` | 不创建备份 | `--no-backup` |

### 策略选项

- `smart` - 智能分类（推荐）
- `by_type` - 按文件类型分类
- `by_date` - 按创建日期分类
- `by_size` - 按文件大小分类
- `by_usage` - 按文件用途分类
- `auto` - AI自动选择策略
- `ai_tools` - AI工具调用模式

## 📁 项目结构

```
file-organizer/
├── 🤖 核心AI系统
│   ├── ai_tool_caller.py          # AI工具调用器
│   ├── file_organizer_agent.py    # 传统文件整理代理
│   ├── llm_client.py              # LLM客户端
│   └── llm_strategy_selector.py   # AI策略选择器
├── 🔧 工具层
│   ├── tools/
│   │   ├── base_tool.py           # 工具基类
│   │   ├── file_analyzer.py       # 文件分析工具
│   │   ├── file_classifier.py     # 文件分类工具
│   │   ├── file_mover.py          # 文件移动工具
│   │   ├── file_statistics.py     # 文件统计工具
│   │   ├── duplicate_detector.py  # 重复文件检测
│   │   └── file_cleaner.py         # 文件清理工具
├── 🚀 入口和配置
│   ├── main.py                    # 主程序入口
│   ├── config.toml                # 配置文件
│   └── requirements-simple.txt    # 依赖管理
├── 🧪 测试和演示
│   ├── test_*.py                  # 各种测试脚本
│   ├── demo_*.py                  # 演示脚本
│   └── view_reports.py            # 报告查看器
└── 📄 文档和示例
    ├── README.md                  # 项目说明
    ├── ARCHITECTURE.md            # 架构文档
    ├── PROJECT_OVERVIEW.md        # 项目概览（本文档）
    └── examples/                  # 使用示例
```

## 🎯 使用场景

### 个人用户

- **桌面整理** - 整理桌面上的散乱文件
- **下载文件夹整理** - 整理下载文件夹中的文件
- **照片整理** - 按时间或主题整理照片
- **文档整理** - 按项目或类型整理文档
- **重复文件清理** - 清理系统中的重复文件

### 办公场景

- **项目文件整理** - 按项目分类整理工作文件
- **邮件附件整理** - 整理邮件下载的附件
- **会议资料整理** - 按会议时间整理资料
- **备份文件整理** - 整理系统备份文件

### 开发场景

- **代码文件整理** - 按项目整理代码文件
- **日志文件清理** - 清理过期的日志文件
- **临时文件清理** - 清理开发过程中的临时文件
- **依赖文件整理** - 整理项目依赖文件

## 🔮 技术特点

### AI智能化

- **大语言模型集成** - 基于Moonshot AI Kimi模型
- **自然语言理解** - 理解用户的自然语言描述
- **智能决策** - AI自主选择最佳策略和工具
- **上下文感知** - 工具调用间智能传递数据

### 架构设计

- **模块化设计** - 每个工具独立可测试
- **异步执行** - 支持异步文件操作
- **错误处理** - 完善的错误处理和恢复机制
- **可扩展性** - 易于添加新工具和功能

### 用户体验

- **自然语言交互** - 用户可以用自然语言描述需求
- **智能提示** - 提供清晰的输入提示和示例
- **预览模式** - 支持预览整理计划
- **详细报告** - 生成详细的整理报告

## 🚀 未来规划

### 短期目标

- **性能优化** - 优化大文件处理性能
- **更多AI工具** - 集成更多AI驱动的工具
- **用户界面** - 开发图形用户界面
- **批量处理** - 支持批量目录处理

### 长期目标

- **多模态AI** - 支持图像和音频文件分析
- **云端集成** - 支持云端存储服务
- **企业功能** - 企业级文件管理功能
- **智能学习** - 基于用户行为的智能学习

## 🤝 贡献指南

我们欢迎各种形式的贡献！

### 如何贡献

1. **Fork项目** - Fork本仓库到您的GitHub账户
2. **创建分支** - 创建功能分支进行开发
3. **提交代码** - 提交您的更改
4. **创建PR** - 创建Pull Request

### 贡献类型

- **Bug修复** - 修复系统中的错误
- **功能添加** - 添加新的功能
- **文档改进** - 改进项目文档
- **测试用例** - 添加测试用例
- **性能优化** - 优化系统性能

## 📄 许可证

本项目采用MIT许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🙏 致谢

感谢所有为这个项目做出贡献的开发者和用户！

---

**AI智能文件整理系统** - 让文件整理变得简单智能！

> 💡 提示：如果您在使用过程中遇到任何问题，请查看项目文档或提交Issue。
