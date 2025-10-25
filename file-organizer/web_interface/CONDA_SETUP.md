# Conda环境Web服务器设置指南

## 🎯 问题说明

前端无法直接调用在conda环境中的main.py，需要特殊的设置来确保Web服务器在正确的conda环境中运行。

## 🛠️ 解决方案

### **方案1: 使用Python启动脚本（推荐）**

```bash
# 1. 激活conda环境
conda activate open_manus

# 2. 进入web_interface目录
cd web_interface

# 3. 启动Web服务器
python start_conda_server.py
```

### **方案2: 使用批处理脚本（Windows）**

```cmd
# 双击运行
start_web.bat
```

### **方案3: 手动启动**

```bash
# 1. 激活conda环境
conda activate open_manus

# 2. 进入web_interface目录
cd web_interface

# 3. 直接启动conda_app.py
python conda_app.py
```

## 🔧 技术原理

### **环境隔离问题**
- **前端** → 运行在浏览器中
- **Flask后端** → 运行在Python环境中
- **main.py** → 需要在conda的open_manus环境中运行

### **解决方案**
1. **在conda环境中启动Flask服务器**
2. **Flask服务器直接调用main.py**
3. **继承conda环境变量**

## 📋 使用步骤

### **1. 环境准备**
```bash
# 确保在正确的conda环境中
conda activate open_manus

# 检查环境
echo $CONDA_DEFAULT_ENV  # Linux/Mac
echo %CONDA_DEFAULT_ENV%  # Windows
```

### **2. 启动Web服务器**
```bash
# 进入web_interface目录
cd web_interface

# 启动服务器
python start_conda_server.py
```

### **3. 访问Web界面**
- 打开浏览器访问：http://127.0.0.1:5000
- 使用AI对话模式或AI工具调用模式
- 输入文件路径和整理需求

## 🔍 故障排除

### **问题1: 环境未激活**
```
❌ 未检测到conda环境
```
**解决方案：**
```bash
conda activate open_manus
```

### **问题2: main.py找不到**
```
❌ 未找到main.py文件
```
**解决方案：**
```bash
# 确保在正确的目录中
cd file-organizer/web_interface
```

### **问题3: main.py运行失败**
```
❌ main.py运行失败
```
**解决方案：**
```bash
# 测试main.py
python ../main.py --help

# 检查依赖
pip install -r ../requirements-simple.txt
```

## 🚀 高级配置

### **自定义端口**
```bash
python conda_app.py --port 8080
```

### **调试模式**
```bash
python conda_app.py --debug
```

### **指定主机**
```bash
python conda_app.py --host 0.0.0.0
```

## 📊 监控和日志

### **查看日志**
```bash
# 启动时查看详细日志
python conda_app.py --debug
```

### **健康检查**
```bash
# 检查服务器状态
curl http://127.0.0.1:5000/api/health
```

## 🔧 开发模式

### **开发环境设置**
```bash
# 1. 激活conda环境
conda activate open_manus

# 2. 安装开发依赖
pip install flask flask-cors

# 3. 启动开发服务器
python conda_app.py --debug
```

### **测试API**
```bash
# 测试AI对话
curl -X POST http://127.0.0.1:5000/api/ai-chat \
  -H "Content-Type: application/json" \
  -d '{"message": "智能整理 C:\\Users\\Desktop\\test"}'

# 测试AI工具调用
curl -X POST http://127.0.0.1:5000/api/ai-tools \
  -H "Content-Type: application/json" \
  -d '{"target_path": "C:\\Users\\Desktop\\test", "task_description": "整理文件"}'
```

## 📝 注意事项

1. **确保在conda环境中运行**
2. **main.py必须在项目根目录**
3. **Web服务器继承conda环境变量**
4. **超时设置为5分钟**
5. **支持异步处理**

## 🎯 总结

通过这种方式，前端可以真正调用在conda环境中的main.py，实现完整的AI文件整理功能！
