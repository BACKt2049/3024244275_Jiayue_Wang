根据我们之前的成功配置，以下是运行该ChatBot项目的完整步骤：

## 🚀 运行ChatBot项目步骤

### 1. 激活Conda环境

```bash
conda activate chatbot-java
```

### 2. 设置环境变量（如果需要）

```bash
set DEEPSEEK_API_KEY=sk-7570d46e98b847aea07a1fd513f08f9c
```

### 3. 启动后端服务

```bash
cd KsanaChatBot/KsanaChatBotService
java -jar target/ksana-chatbot-service.jar
```

### 4. 启动前端服务（新开一个终端窗口）

```bash
cd KsanaChatBot/frontend
python -m http.server 3000
```

### 5. 访问应用

- 前端界面：http://localhost:3000
- 后端API：http://localhost:8080

## 📋 项目功能

✅ **已配置完成的功能**：

- AI聊天对话（通过DeepSeek API）
- 用户管理
- 联系人管理
- 聊天历史记录
- 心理测试功能
- 个人资料管理

## 🔧 如果遇到问题

1. **端口被占用**：使用 `netstat -an | findstr ":8080"` 检查端口
2. **Java进程冲突**：使用 `taskkill /f /im java.exe` 关闭所有Java进程
3. **数据库连接**：确保MySQL服务正在运行


我来分析这个ChatBot项目所需的环境和依赖。

Ran tool
Ran tool
Ran tool
Ran tool

## 📋 ChatBot项目环境需求分析

基于对项目代码的详细分析，以下是该ChatBot项目所需的完整环境：

### 🖥️ **系统环境要求**

#### **必需环境**

1. **Java 8+** (项目配置为Java 1.8)
2. **Maven 3.6+** (用于构建Java项目)
3. **MySQL 8.0+** (数据库服务)
4. **Python 3.6+** (用于前端HTTP服务器)

#### **可选环境**

5. **Conda** (环境管理，推荐)
6. **Docker** (容器化部署，可选)

### 🗄️ **数据库环境**

#### **MySQL配置**

- **版本**: MySQL 8.0+
- **数据库名**: `chatbot_db`
- **字符集**: `utf8mb4`
- **排序规则**: `utf8mb4_unicode_ci`
- **端口**: 3306 (默认)
- **用户**: root (或自定义用户)
- **密码**: 根据配置设置

#### **数据库表结构**

1. `ai_profile` - 用户资料表
2. `big5_personality` - 大五人格测试表
3. `chat_message` - 聊天消息表
4. `chat_contact` - 聊天联系人表

### 🔧 **后端环境 (Spring Boot)**

#### **核心依赖**

- **Spring Boot**: 2.7.0
- **MyBatis Plus**: 3.5.2 (ORM框架)
- **MySQL Connector**: 8.0+ (数据库驱动)
- **Lombok**: 1.18.20 (代码简化)
- **FastJSON**: 1.2.83 (JSON处理)
- **Hutool**: 5.8.20 (工具库)

#### **可选依赖**

- **阿里云OSS SDK**: 3.15.1 (文件存储)
- **Jackson JSR310**: 时间处理
- **Spring Validation**: 数据验证
- **AspectJ**: 切面编程

#### **环境变量**

- `DEEPSEEK_API_KEY`: DeepSeek API密钥
- `JWT_SECRET`: JWT密钥
- `FILE_UPLOAD_PATH`: 文件上传路径
- `ALIYUN_OSS_*`: 阿里云OSS配置 (可选)

### 🌐 **前端环境**

#### **技术栈**

- **HTML5**: 页面结构
- **CSS3**: 样式设计
- **JavaScript ES6+**: 交互逻辑
- **Font Awesome**: 图标库

#### **服务器要求**

- **Python HTTP Server**: 用于静态文件服务
- **端口**: 3000 (默认)
- **CORS支持**: 跨域请求

### 🔌 **外部服务依赖**

#### **必需服务**

1. **DeepSeek API**: AI聊天服务
   - 端点: `https://api.deepseek.com`
   - 认证: API Key
   - 功能: 文本生成、对话

#### **可选服务**

2. **阿里云OSS**: 文件存储 (可选)
3. **Ollama**: 本地AI服务 (可选)

### 📦 **部署环境**

#### **方案一: 传统部署**

```bash
# 1. 安装MySQL并导入数据库
mysql -u root -p < database_init.sql

# 2. 启动后端
cd KsanaChatBotService
mvn clean package
java -jar target/ksana-chatbot-service.jar

# 3. 启动前端
cd frontend
python -m http.server 3000
```

#### **方案二: Docker容器化**

```bash
# 使用docker-compose一键部署
docker-compose up -d
```

#### **方案三: Conda环境管理**

```bash
# 创建专用环境
conda create -n chatbot-java python=3.8 openjdk=8 maven
conda activate chatbot-java
```

### 🔧 **配置要点**

1. **数据库连接**: 确保MySQL服务运行，连接参数正确
2. **API密钥**: 设置有效的DeepSeek API密钥
3. **端口配置**: 后端8080，前端3000，MySQL 3306
4. **跨域设置**: 前端需要访问后端API
5. **文件权限**: 确保上传目录有写权限

### 📊 **系统资源要求**

- **内存**: 最少2GB，推荐4GB+
- **存储**: 最少1GB，推荐5GB+
- **CPU**: 双核以上推荐
- **网络**: 需要访问DeepSeek API

这个项目是一个完整的全栈AI聊天应用，包含了用户管理、聊天功能、心理测试等模块，需要Java、MySQL、Python等环境支持。
