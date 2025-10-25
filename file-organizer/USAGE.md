# 文件整理系统使用指南

## 快速开始

### 1. 安装依赖

```bash
# 安装Python依赖
pip install -r requirements.txt

# 配置OpenManus环境
# 确保OpenManus项目在正确位置
```

### 2. 基本使用

```bash
# 交互式整理
python main.py

# 整理指定目录
python main.py --target /path/to/organize

# 预览模式（不实际执行）
python main.py --target /path/to/organize --dry-run

# 指定整理策略
python main.py --target /path/to/organize --strategy by_type
```

### 3. 高级配置

```bash
# 不创建备份
python main.py --target /path/to/organize --no-backup

# 使用配置文件
python main.py --config custom_config.toml

# 直接指定任务
python main.py --prompt "整理我的下载文件夹"
```

## 整理策略

### Smart（智能分类）
- 自动分析文件类型和用途
- 创建合理的目录结构
- 推荐使用

```bash
python main.py --strategy smart
```

### By Type（按类型分类）
- 按文件扩展名分类
- 适合文件类型明确的情况

```bash
python main.py --strategy by_type
```

### By Date（按日期分类）
- 按文件创建日期分类
- 适合按时间管理文件

```bash
python main.py --strategy by_date
```

### By Size（按大小分类）
- 按文件大小分类
- 适合管理存储空间

```bash
python main.py --strategy by_size
```

### By Usage（按用途分类）
- 按文件用途分类
- 适合个人文件管理

```bash
python main.py --strategy by_usage
```

## 工具功能

### 文件分析工具
```python
# 分析目录结构
result = await agent.available_tools.execute(
    name="file_analyzer",
    tool_input={
        "path": "/path/to/analyze",
        "recursive": True,
        "include_hidden": False
    }
)
```

### 文件分类工具
```python
# 智能分类
result = await agent.available_tools.execute(
    name="file_classifier",
    tool_input={
        "analysis_result": analysis_data,
        "strategy": "smart"
    }
)
```

### 重复文件检测
```python
# 检测重复文件
result = await agent.available_tools.execute(
    name="duplicate_detector",
    tool_input={
        "path": "/path/to/check",
        "method": "hash",
        "action": "report"
    }
)
```

### 文件清理工具
```python
# 清理不需要的文件
result = await agent.available_tools.execute(
    name="file_cleaner",
    tool_input={
        "path": "/path/to/clean",
        "cleanup_types": ["temp", "empty", "old"],
        "max_age_days": 30,
        "dry_run": True
    }
)
```

## 配置文件

### 基本配置
```toml
# config.toml
[llm]
model = "gpt-4o"
api_key = "your-api-key"

[file_organizer]
default_strategy = "smart"
default_backup = true
default_dry_run = false
```

### 高级配置
```toml
[cleanup]
clean_temp_files = true
clean_empty_files = true
clean_duplicates = true
clean_old_files_days = 30

[classification]
[classification.custom_types]
"开发文件" = ["py", "js", "html", "css"]
"设计文件" = ["psd", "ai", "sketch"]
```

## 编程接口

### 基本使用
```python
from file_organizer_agent import FileOrganizerAgent

# 创建代理
agent = await FileOrganizerAgent.create(
    target_path="/path/to/organize",
    strategy="smart",
    backup_enabled=True,
    dry_run=False
)

# 执行整理
result = await agent.run("请帮我整理这个目录")
```

### 高级使用
```python
# 自定义分类规则
custom_rules = {
    "工作文档": ["doc", "pdf", "xls"],
    "个人照片": ["jpg", "png", "gif"],
    "开发项目": ["py", "js", "html"]
}

# 执行自定义分类
result = await agent.available_tools.execute(
    name="file_classifier",
    tool_input={
        "analysis_result": analysis_data,
        "strategy": "smart",
        "custom_rules": custom_rules
    }
)
```

## 最佳实践

### 1. 安全使用
- 始终使用 `--dry-run` 预览操作
- 启用备份功能 `--backup`
- 在测试目录中先试用

### 2. 性能优化
- 对于大目录，使用递归分析
- 合理设置文件大小限制
- 定期清理临时文件

### 3. 错误处理
- 检查权限问题
- 处理文件名冲突
- 监控磁盘空间

### 4. 维护建议
- 定期运行重复文件检测
- 清理旧文件释放空间
- 更新分类规则

## 故障排除

### 常见问题

1. **权限错误**
   ```bash
   # 检查目录权限
   ls -la /path/to/organize
   ```

2. **API配置错误**
   ```bash
   # 检查配置文件
   cat config.toml
   ```

3. **依赖缺失**
   ```bash
   # 重新安装依赖
   pip install -r requirements.txt
   ```

### 调试模式
```bash
# 启用详细日志
export LOG_LEVEL=DEBUG
python main.py --target /path/to/organize
```

## 示例项目

查看 `examples/` 目录中的示例：
- `basic_usage.py` - 基本使用示例
- `advanced_usage.py` - 高级功能示例

运行示例：
```bash
python examples/basic_usage.py
python examples/advanced_usage.py
```

## 技术支持

如遇问题，请检查：
1. 配置文件是否正确
2. 依赖是否完整安装
3. 目标目录是否存在
4. 权限是否足够

更多信息请参考项目README.md文件。
