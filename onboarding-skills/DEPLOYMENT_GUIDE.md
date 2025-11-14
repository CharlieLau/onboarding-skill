# Project Onboarding Assistant 部署指南

## 🎯 部署概览

这个Claude Code Skill可以通过多种方式部署和使用：

1. **Claude Code Skills** - 推荐方式，集成到Claude Code中
2. **独立使用** - 作为命令行工具使用
3. **团队部署** - 在团队内部共享使用

## 📦 Claude Code Skills 部署

### 自动安装 (推荐)

```bash
# 克隆仓库
git clone <repository-url>
cd onboarding-skills

# 运行安装脚本
./install.sh
```

### 手动安装

1. **创建Skills目录**
   ```bash
   mkdir -p ~/.claude/skills/onboarding
   ```

2. **复制文件**
   ```bash
   cp -r . ~/.claude/skills/onboarding/
   ```

3. **安装Python依赖**
   ```bash
   pip3 install PyYAML requests
   ```

4. **验证安装**
   ```bash
   cd ~/.claude/skills/onboarding
   python3 analyzers/project_detector.py --help
   ```

### 在Claude Code中使用

安装完成后，在Claude Code中可以通过以下方式调用：

1. **自然语言调用**
   ```
   我需要快速上手这个新项目，请帮我生成个性化的学习工作流
   ```

2. **直接调用Skills**
   ```
   /skill onboarding
   ```

## 🛠️ 独立部署

### 环境要求

- Python 3.7+
- PyYAML
- requests (可选，用于网络功能)

### 安装步骤

```bash
# 克隆项目
git clone <repository-url>
cd onboarding-skills

# 安装依赖
pip3 install -r requirements.txt

# 测试运行
python3 analyzers/project_detector.py /path/to/your/project
```

### 使用方法

```bash
# 分析项目
python3 analyzers/project_detector.py /path/to/project

# 生成工作流
python3 generators/workflow_generator.py /path/to/project

# 生成检查清单
python3 templates/generic/checklist_generator.py
```

## 🏢 团队部署

### 共享服务器部署

1. **在共享服务器上安装**
   ```bash
   # 在服务器上
   git clone <repository-url> /opt/onboarding-assistant
   cd /opt/onboarding-assistant
   pip3 install -r requirements.txt
   ```

2. **创建团队配置**
   ```bash
   # 复制并自定义配置
   cp config/project_types.yaml config/project_types_team.yaml
   # 根据团队项目类型进行定制
   ```

3. **设置访问脚本**
   ```bash
   # 创建全局访问脚本
   cat > /usr/local/bin/onboarding-assistant << 'EOF'
   #!/bin/bash
   cd /opt/onboarding-assistant
   python3 analyzers/project_detector.py "$@"
   EOF
   chmod +x /usr/local/bin/onboarding-assistant
   ```

### Docker部署

1. **创建Dockerfile**
   ```dockerfile
   FROM python:3.9-slim

   WORKDIR /app
   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt

   COPY . .
   RUN chmod +x install.sh

   CMD ["python3", "analyzers/project_detector.py", "--help"]
   ```

2. **构建和运行**
   ```bash
   # 构建镜像
   docker build -t onboarding-assistant .

   # 运行分析
   docker run -v $(pwd):/workspace onboarding-assistant \
     python3 analyzers/project_detector.py /workspace
   ```

## ⚙️ 配置定制

### 项目类型定制

编辑 `config/project_types.yaml` 添加团队特定的项目类型：

```yaml
project_types:
  custom:
    my_framework:
      indicators:
        files:
          - "my-config.json"
          - "src/main/my-app.js"
        dependencies:
          - "my-framework"
      characteristics:
        complexity_factors:
          - "src/modules"
          - "src/plugins"
        architecture_patterns:
          - "plugin-based"
      learning_focus:
        - "插件系统"
        - "模块加载"
        - "配置管理"
```

### 工作流定制

编辑 `config/workflow_rules.yaml` 调整工作流规则：

```yaml
project_specific_rules:
  custom_my_framework:
    phase0:
      additional_checklist:
        - id: "framework_version"
          description: "框架版本兼容性已确认"
          category: "setup"
      time_adjustment: 2
    phase1:
      focus_areas:
        - "框架核心概念"
        - "插件开发模式"
```

### 模板定制

在 `templates/` 目录下创建项目特定的模板：

```
templates/
└── my_framework/
    ├── project_diagnosis_template.md
    ├── phase0_checklist.md
    └── setup_guide.md
```

## 🔧 高级配置

### 集成到CI/CD

```yaml
# .github/workflows/onboarding.yml
name: Generate Onboarding Guide

on:
  push:
    branches: [ main ]

jobs:
  onboarding:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2

    - name: Setup Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.9'

    - name: Install dependencies
      run: |
        pip install PyYAML requests

    - name: Generate onboarding guide
      run: |
        python3 analyzers/project_detector.py .
        python3 generators/workflow_generator.py .

    - name: Commit generated files
      run: |
        git config --local user.email "action@github.com"
        git config --local user.name "GitHub Action"
        git add ONBOARDING_*.md
        git commit -m "Auto-generate onboarding guide" || exit 0
        git push
```

### VS Code集成

创建VS Code扩展配置：

```json
// .vscode/tasks.json
{
    "version": "2.0.0",
    "tasks": [
        {
            "label": "Generate Onboarding Guide",
            "type": "shell",
            "command": "python3",
            "args": [
                "~/.claude/skills/onboarding/generators/workflow_generator.py",
                "${workspaceFolder}"
            ],
            "group": "build",
            "presentation": {
                "echo": true,
                "reveal": "always",
                "focus": false,
                "panel": "shared"
            },
            "problemMatcher": []
        }
    ]
}
```

## 📊 监控和维护

### 使用统计

添加使用统计功能：

```python
# 在项目检测器中添加
import json
from datetime import datetime

def log_usage(project_type, analysis_result):
    log_file = Path.home() / ".claude" / "skills" / "onboarding" / "usage.log"

    usage_data = {
        "timestamp": datetime.now().isoformat(),
        "project_type": project_type,
        "complexity_score": analysis_result.complexity_score,
        "confidence": analysis_result.confidence
    }

    with open(log_file, "a") as f:
        f.write(json.dumps(usage_data) + "\n")
```

### 更新维护

```bash
# 检查更新
cd ~/.claude/skills/onboarding
git fetch origin
git log HEAD..origin/main --oneline

# 更新到最新版本
git pull origin main
pip3 install -r requirements.txt --upgrade
```

### 备份配置

```bash
# 备份自定义配置
tar -czf onboarding-config-backup.tar.gz \
  ~/.claude/skills/onboarding/config/ \
  ~/.claude/skills/onboarding/templates/custom/
```

## 🐛 故障排除

### 常见问题

1. **Skills无法调用**
   ```bash
   # 检查Skills目录
   ls -la ~/.claude/skills/onboarding/

   # 检查skill.md文件
   cat ~/.claude/skills/onboarding/skill.md
   ```

2. **Python依赖问题**
   ```bash
   # 重新安装依赖
   pip3 install --force-reinstall PyYAML requests
   ```

3. **权限问题**
   ```bash
   # 修复权限
   chmod -R 755 ~/.claude/skills/onboarding/
   find ~/.claude/skills/onboarding/ -name "*.py" -exec chmod +x {} \;
   ```

4. **项目检测失败**
   ```bash
   # 调试模式运行
   cd ~/.claude/skills/onboarding
   python3 -c "
   from analyzers.project_detector import ProjectDetector
   detector = ProjectDetector()
   result = detector.analyze_project('.')
   print(result)
   "
   ```

### 日志调试

启用详细日志：

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### 性能优化

1. **缓存项目分析结果**
2. **优化文件扫描性能**
3. **减少依赖包大小**

## 📞 支持

- **文档**: [README.md](README.md)
- **问题反馈**: 项目Issues
- **功能建议**: 项目Discussions
- **技术支持**: 查看故障排除部分

---

**部署成功后，享受智能的项目上手体验！** 🚀