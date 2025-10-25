# 简单Web应用设置指南

## 🎯 **正确的架构**

- **前端** → 直接调用 `main.py`
- **main.py** → 真正的后端逻辑
- **不需要** → 复杂的Flask服务器

## 🚀 **快速启动**

### **方法1: 使用Python脚本**
```bash
# 1. 激活conda环境
conda activate open_manus

# 2. 进入web_interface目录
cd web_interface

# 3. 启动简单Web应用
python start_simple.py
```

### **方法2: 直接启动**
```bash
# 1. 激活conda环境
conda activate open_manus

# 2. 进入web_interface目录
cd web_interface

# 3. 直接启动
python simple_app.py
```

## 🔧 **工作原理**

### **前端 → 后端通信**
1. **前端** 发送请求到 `/api/run-main`
2. **Flask服务器** 接收请求
3. **Flask服务器** 直接调用 `main.py`
4. **main.py** 执行文件整理
5. **Flask服务器** 返回结果给前端

### **API接口**
```python
POST /api/run-main
{
    "target_path": "C:\\Users\\Desktop\\test",
    "strategy": "ai_tools",
    "prompt": "智能整理文件",
    "backup": true,
    "dry_run": false
}
```

## 📋 **使用步骤**

### **1. 环境准备**
```bash
# 确保在正确的conda环境中
conda activate open_manus

# 检查main.py是否存在
ls ../main.py
```

### **2. 启动Web应用**
```bash
# 进入web_interface目录
cd web_interface

# 启动简单Web应用
python start_simple.py
```

### **3. 访问Web界面**
- 打开浏览器访问：http://127.0.0.1:5000
- 使用AI对话模式或AI工具调用模式
- 输入文件路径和整理需求

## 🎮 **使用方式**

### **AI对话模式**
```
输入: "智能整理 C:\Users\Desktop\casual_feelings"
系统: 直接调用main.py执行整理
```

### **AI工具调用模式**
```
输入: 目标路径 + 任务描述
系统: 直接调用main.py执行整理
```

## 🔍 **故障排除**

### **问题1: main.py找不到**
```
❌ main.py不存在
```
**解决方案：**
```bash
# 确保在正确的目录中
cd file-organizer/web_interface
ls ../main.py
```

### **问题2: Flask依赖未安装**
```
❌ Flask依赖未安装
```
**解决方案：**
```bash
pip install flask flask-cors
```

### **问题3: 端口被占用**
```
❌ 端口5000被占用
```
**解决方案：**
```bash
# 查看端口占用
netstat -ano | findstr :5000

# 杀死进程
taskkill /PID <PID> /F
```

## 🧪 **测试功能**

### **测试后端**
```bash
# 测试健康检查
curl http://127.0.0.1:5000/api/health

# 测试main.py调用
curl -X POST http://127.0.0.1:5000/api/run-main \
  -H "Content-Type: application/json" \
  -d '{"target_path": "C:\\Users\\Desktop\\test", "strategy": "ai_tools", "prompt": "整理文件"}'
```

## 📊 **优势**

1. **简单直接** - 直接调用main.py
2. **无复杂依赖** - 只需要Flask
3. **易于调试** - 清晰的错误信息
4. **快速启动** - 无需复杂配置

## 🎯 **总结**

现在前端可以真正调用main.py进行文件整理了！🎉
