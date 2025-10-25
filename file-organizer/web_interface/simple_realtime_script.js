// 简化的实时反馈JavaScript - 等待后端返回结果

// 全局状态管理
const AppState = {
    currentMode: null,
    isProcessing: false,
    currentStep: 0,
    totalSteps: 4
};

// DOM元素引用
const elements = {
    home: document.getElementById('home'),
    organizer: document.getElementById('organizer'),
    progress: document.getElementById('progress'),
    results: document.getElementById('results'),
    aiChatInterface: document.getElementById('ai-chat-interface'),
    aiToolsInterface: document.getElementById('ai-tools-interface'),
    chatMessages: document.getElementById('chatMessages'),
    chatInput: document.getElementById('chatInput'),
    targetPath: document.getElementById('targetPath'),
    taskDescription: document.getElementById('taskDescription'),
    createBackup: document.getElementById('createBackup'),
    dryRun: document.getElementById('dryRun'),
    progressFill: document.getElementById('progressFill'),
    progressText: document.getElementById('progressText'),
    foldersCreated: document.getElementById('foldersCreated'),
    filesMoved: document.getElementById('filesMoved'),
    filesDeleted: document.getElementById('filesDeleted')
};

// 初始化应用
document.addEventListener('DOMContentLoaded', function () {
    initializeApp();
    setupEventListeners();
    setupNavigation();
});

// 初始化应用
function initializeApp() {
    console.log('AI文件整理系统已启动（简化实时模式）');

    // 检查浏览器兼容性
    if (!window.fetch) {
        showError('您的浏览器不支持现代Web功能，请升级浏览器');
        return;
    }

    // 初始化动画
    animateElements();
}

// 设置事件监听器
function setupEventListeners() {
    // 聊天输入框回车发送
    if (elements.chatInput) {
        elements.chatInput.addEventListener('keypress', function (e) {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                sendMessage();
            }
        });
    }

    // 路径输入框变化
    if (elements.targetPath) {
        elements.targetPath.addEventListener('input', function () {
            validatePath();
        });
    }

    // 任务描述变化
    if (elements.taskDescription) {
        elements.taskDescription.addEventListener('input', function () {
            validateTaskDescription();
        });
    }
}

// 设置导航
function setupNavigation() {
    const navLinks = document.querySelectorAll('.nav-link');
    navLinks.forEach(link => {
        link.addEventListener('click', function (e) {
            e.preventDefault();
            const target = this.getAttribute('href').substring(1);
            navigateTo(target);
        });
    });
}

// 导航到指定部分
function navigateTo(section) {
    // 更新导航状态
    document.querySelectorAll('.nav-link').forEach(link => {
        link.classList.remove('active');
    });
    document.querySelector(`[href="#${section}"]`).classList.add('active');

    // 滚动到目标部分
    if (section === 'home') {
        showHome();
    } else if (section === 'features') {
        showFeatures();
    }
}

// 显示文件整理器
function showFileOrganizer() {
    hideAllSections();
    elements.organizer.style.display = 'block';
    elements.organizer.scrollIntoView({ behavior: 'smooth' });
}

// 显示演示
function showDemo() {
    showModal('功能演示', `
        <div class="demo-content">
            <h4>AI智能文件整理演示（简化实时模式）</h4>
            <div class="demo-steps">
                <div class="demo-step">
                    <i class="fas fa-comments"></i>
                    <span>1. 用自然语言描述需求</span>
                </div>
                <div class="demo-step">
                    <i class="fas fa-brain"></i>
                    <span>2. AI分析并制定计划</span>
                </div>
                <div class="demo-step">
                    <i class="fas fa-cogs"></i>
                    <span>3. 实时执行整理操作</span>
                </div>
                <div class="demo-step">
                    <i class="fas fa-chart-bar"></i>
                    <span>4. 生成详细报告</span>
                </div>
            </div>
            <p>支持轮询方式获取实时状态</p>
        </div>
    `);
}

// 选择模式
function selectMode(mode) {
    AppState.currentMode = mode;

    // 隐藏所有界面
    elements.aiChatInterface.style.display = 'none';
    elements.aiToolsInterface.style.display = 'none';

    // 显示选中的界面
    if (mode === 'ai-chat') {
        elements.aiChatInterface.style.display = 'block';
        elements.chatInput.focus();
    } else if (mode === 'ai-tools') {
        elements.aiToolsInterface.style.display = 'block';
        elements.targetPath.focus();
    }

    // 添加选中效果
    document.querySelectorAll('.mode-card').forEach(card => {
        card.classList.remove('selected');
    });
    event.currentTarget.classList.add('selected');
}

// 发送聊天消息
async function sendMessage() {
    const input = elements.chatInput;
    const message = input.value.trim();

    if (!message) return;

    // 添加用户消息
    addMessage(message, 'user');
    input.value = '';

    // 显示AI正在思考
    const thinkingMessage = addMessage('AI正在分析您的需求...', 'ai');

    try {
        // 检查是否包含路径信息
        const pathMatch = message.match(/([A-Za-z]:[^\s]*)/);
        if (pathMatch) {
            let targetPath = pathMatch[1];

            // 智能路径修复
            if (targetPath.includes('\\Users\\Desktop\\') && !targetPath.includes('\\Users\\Lenovo\\')) {
                targetPath = targetPath.replace('\\Users\\Desktop\\', '\\Users\\Lenovo\\Desktop\\');
            }

            // 验证路径是否存在
            console.log(`提取的路径: ${targetPath}`);

            // 直接调用main.py
            const response = await fetch('/api/run-main', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    target_path: targetPath,
                    strategy: 'ai_tools',
                    prompt: message,
                    backup: true,
                    dry_run: false
                })
            });

            if (!response.ok) {
                throw new Error('网络请求失败');
            }

            const data = await response.json();

            // 移除思考消息
            thinkingMessage.remove();

            if (data.success) {
                addMessage(`✅ 文件整理完成: ${targetPath}`, 'ai');
                addMessage(`处理时间: ${data.processing_time}`, 'ai');

                // 显示main.py的所有输出
                if (data.stdout) {
                    const outputLines = data.stdout.split('\n');
                    for (const line of outputLines) {
                        if (line.trim()) {
                            addMessage(`[输出] ${line.trim()}`, 'ai');
                        }
                    }
                }

                // 显示错误输出
                if (data.stderr) {
                    const errorLines = data.stderr.split('\n');
                    for (const line of errorLines) {
                        if (line.trim()) {
                            addMessage(`[错误] ${line.trim()}`, 'ai');
                        }
                    }
                }

                // 显示完成结果
                showCompletedResult(data);
            } else {
                addMessage(`❌ 文件整理失败: ${data.error}`, 'ai');

                // 显示错误输出
                if (data.stderr) {
                    const errorLines = data.stderr.split('\n');
                    for (const line of errorLines) {
                        if (line.trim()) {
                            addMessage(`[错误] ${line.trim()}`, 'ai');
                        }
                    }
                }
            }
            return;
        }

        // 普通对话
        addMessage('请提供具体的文件路径，我将为您执行智能整理。', 'ai');
        thinkingMessage.remove();

    } catch (error) {
        console.error('发送消息失败:', error);
        thinkingMessage.remove();
        addMessage('抱歉，处理您的请求时出现错误。请稍后重试。', 'ai');
    }
}


// 添加消息到聊天界面
function addMessage(content, type) {
    const messagesContainer = elements.chatMessages;
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}-message`;

    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.innerHTML = type === 'ai' ? '<i class="fas fa-robot"></i>' : '<i class="fas fa-user"></i>';

    const messageContent = document.createElement('div');
    messageContent.className = 'message-content';
    messageContent.innerHTML = `<p>${content}</p>`;

    messageDiv.appendChild(avatar);
    messageDiv.appendChild(messageContent);
    messagesContainer.appendChild(messageDiv);

    // 滚动到底部
    messagesContainer.scrollTop = messagesContainer.scrollHeight;

    return messageDiv;
}

// 开始AI工具调用
async function startAITools() {
    const targetPath = elements.targetPath.value.trim();
    const taskDescription = elements.taskDescription.value.trim();
    const createBackup = elements.createBackup.checked;
    const dryRun = elements.dryRun.checked;

    // 验证输入
    if (!targetPath) {
        showError('请输入目标目录路径');
        return;
    }

    if (!taskDescription) {
        showError('请输入任务描述');
        return;
    }

    try {
        // 显示进度界面
        showProgress();

        // 直接调用main.py
        const response = await fetch('/api/run-main', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                target_path: targetPath,
                strategy: 'ai_tools',
                prompt: taskDescription,
                backup: createBackup,
                dry_run: dryRun
            })
        });

        if (!response.ok) {
            throw new Error('网络请求失败');
        }

        const data = await response.json();

        // 显示结果
        if (data.success) {
            addMessage('✅ 文件整理完成！', 'ai');
            addMessage(`处理时间: ${data.processing_time}`, 'ai');

            // 显示main.py的所有输出
            if (data.stdout) {
                const outputLines = data.stdout.split('\n');
                for (const line of outputLines) {
                    if (line.trim()) {
                        addMessage(`[输出] ${line.trim()}`, 'ai');
                    }
                }
            }

            // 显示错误输出
            if (data.stderr) {
                const errorLines = data.stderr.split('\n');
                for (const line of errorLines) {
                    if (line.trim()) {
                        addMessage(`[错误] ${line.trim()}`, 'ai');
                    }
                }
            }

            showCompletedResult(data);
        } else {
            showError(`文件整理失败: ${data.error}`);

            // 显示错误输出
            if (data.stderr) {
                const errorLines = data.stderr.split('\n');
                for (const line of errorLines) {
                    if (line.trim()) {
                        addMessage(`[错误] ${line.trim()}`, 'ai');
                    }
                }
            }

            showHome();
        }

    } catch (error) {
        console.error('AI工具调用失败:', error);
        showError('处理请求时出现错误：' + error.message);
        showHome();
    }
}

// 显示进度界面
function showProgress() {
    hideAllSections();
    elements.progress.style.display = 'block';
    elements.progress.scrollIntoView({ behavior: 'smooth' });

    // 开始进度动画
    startProgressAnimation();
}

// 开始进度动画
function startProgressAnimation() {
    AppState.isProcessing = true;
    AppState.currentStep = 0;

    const steps = ['分析文件', 'AI决策', '执行整理', '生成报告'];
    const stepElements = document.querySelectorAll('.step');

    const progressInterval = setInterval(() => {
        if (AppState.currentStep < AppState.totalSteps) {
            // 更新进度条
            const progress = ((AppState.currentStep + 1) / AppState.totalSteps) * 100;
            elements.progressFill.style.width = progress + '%';

            // 更新步骤
            elements.progressText.textContent = steps[AppState.currentStep];

            // 更新步骤状态
            stepElements[AppState.currentStep].classList.add('active');
            if (AppState.currentStep > 0) {
                stepElements[AppState.currentStep - 1].classList.remove('active');
                stepElements[AppState.currentStep - 1].classList.add('completed');
            }

            AppState.currentStep++;
        } else {
            clearInterval(progressInterval);
            AppState.isProcessing = false;
        }
    }, 1000);
}

// 显示结果
function showResults(data) {
    hideAllSections();
    elements.results.style.display = 'block';
    elements.results.scrollIntoView({ behavior: 'smooth' });

    // 更新统计数据
    if (data.stats) {
        elements.foldersCreated.textContent = data.stats.folders_created || 0;
        elements.filesMoved.textContent = data.stats.files_moved || 0;
        elements.filesDeleted.textContent = data.stats.files_deleted || 0;
    }

    // 保存结果数据
    AppState.lastResults = data;
}

// 显示完成结果
function showCompletedResult(data) {
    // 更新统计信息
    if (data.stats) {
        if (elements.foldersCreated) elements.foldersCreated.textContent = data.stats.folders_created || 0;
        if (elements.filesMoved) elements.filesMoved.textContent = data.stats.files_moved || 0;
        if (elements.filesDeleted) elements.filesDeleted.textContent = data.stats.files_deleted || 0;
    }

    // 显示结果界面
    showResults({
        success: true,
        stats: data.stats || {},
        report: data.output || '',
        processing_time: data.processing_time || '0秒'
    });

    // 保存结果数据
    AppState.lastResults = data;
}

// 查看报告
function viewReport() {
    if (AppState.lastResults && AppState.lastResults.report) {
        showModal('整理报告', `
            <div class="report-content">
                <h4>文件整理报告</h4>
                <div class="report-stats">
                    <div class="stat-item">
                        <strong>处理时间：</strong> ${AppState.lastResults.processing_time || '未知'}
                    </div>
                    <div class="stat-item">
                        <strong>创建文件夹：</strong> ${AppState.lastResults.stats?.folders_created || 0} 个
                    </div>
                    <div class="stat-item">
                        <strong>移动文件：</strong> ${AppState.lastResults.stats?.files_moved || 0} 个
                    </div>
                    <div class="stat-item">
                        <strong>删除文件：</strong> ${AppState.lastResults.stats?.files_deleted || 0} 个
                    </div>
                </div>
                <div class="report-details">
                    <h5>详细报告：</h5>
                    <pre>${AppState.lastResults.report}</pre>
                </div>
            </div>
        `);
    } else {
        showError('没有可用的报告数据');
    }
}

// 开始新任务
function startNewTask() {
    // 重置状态
    AppState.currentMode = null;
    AppState.isProcessing = false;
    AppState.currentStep = 0;
    AppState.lastResults = null;


    // 清空表单
    if (elements.chatInput) elements.chatInput.value = '';
    if (elements.targetPath) elements.targetPath.value = '';
    if (elements.taskDescription) elements.taskDescription.value = '';

    // 清空聊天消息
    if (elements.chatMessages) {
        elements.chatMessages.innerHTML = `
            <div class="message ai-message">
                <div class="message-avatar">
                    <i class="fas fa-robot"></i>
                </div>
                <div class="message-content">
                    <p>您好！我是AI文件整理助手（简化实时模式）。请告诉我您想要整理的文件路径和具体需求。</p>
                </div>
            </div>
        `;
    }

    // 显示首页
    showHome();
}

// 浏览目录
function browseDirectory() {
    showModal('选择目录', `
        <div class="directory-browser">
            <p>由于浏览器安全限制，请手动输入目录路径。</p>
            <div class="path-examples">
                <h5>示例路径：</h5>
                <ul>
                    <li>Windows: C:\\Users\\Username\\Desktop</li>
                    <li>Mac: /Users/Username/Desktop</li>
                    <li>Linux: /home/username/Desktop</li>
                </ul>
            </div>
        </div>
    `);
}

// 验证路径
function validatePath() {
    const path = elements.targetPath.value.trim();
    if (path) {
        // 简单的路径格式验证
        const isValid = /^[A-Za-z]:\\.*|^\/.*/.test(path);
        if (!isValid) {
            showError('请输入有效的路径格式');
        }
    }
}

// 验证任务描述
function validateTaskDescription() {
    const description = elements.taskDescription.value.trim();
    if (description && description.length < 10) {
        showError('请提供更详细的任务描述（至少10个字符）');
    }
}

// 显示模态框
function showModal(title, content) {
    const modal = document.getElementById('modal');
    const modalTitle = document.getElementById('modalTitle');
    const modalBody = document.getElementById('modalBody');

    modalTitle.textContent = title;
    modalBody.innerHTML = content;
    modal.style.display = 'flex';
}

// 关闭模态框
function closeModal() {
    const modal = document.getElementById('modal');
    modal.style.display = 'none';
}

// 显示错误
function showError(message) {
    showModal('错误', `
        <div class="error-content">
            <i class="fas fa-exclamation-triangle" style="color: #dc3545; font-size: 2rem; margin-bottom: 1rem;"></i>
            <p>${message}</p>
        </div>
    `);
}

// 显示成功消息
function showSuccess(message) {
    showModal('成功', `
        <div class="success-content">
            <i class="fas fa-check-circle" style="color: #28a745; font-size: 2rem; margin-bottom: 1rem;"></i>
            <p>${message}</p>
        </div>
    `);
}

// 隐藏所有部分
function hideAllSections() {
    const sections = [elements.organizer, elements.progress, elements.results];
    sections.forEach(section => {
        if (section) section.style.display = 'none';
    });
}

// 显示首页
function showHome() {
    hideAllSections();
    elements.home.style.display = 'block';
    elements.home.scrollIntoView({ behavior: 'smooth' });
}

// 显示功能特性
function showFeatures() {
    const featuresSection = document.getElementById('features');
    if (featuresSection) {
        featuresSection.scrollIntoView({ behavior: 'smooth' });
    }
}

// 动画元素
function animateElements() {
    // 为浮动卡片添加动画
    const cards = document.querySelectorAll('.card');
    cards.forEach((card, index) => {
        card.style.animationDelay = `${index * 0.5}s`;
    });

    // 为功能卡片添加动画
    const featureCards = document.querySelectorAll('.feature-card');
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.animation = 'fadeInUp 0.6s ease-out';
            }
        });
    });

    featureCards.forEach(card => {
        observer.observe(card);
    });
}

// 导出函数供全局使用
window.showFileOrganizer = showFileOrganizer;
window.showDemo = showDemo;
window.selectMode = selectMode;
window.sendMessage = sendMessage;
window.startAITools = startAITools;
window.viewReport = viewReport;
window.startNewTask = startNewTask;
window.browseDirectory = browseDirectory;
window.closeModal = closeModal;
