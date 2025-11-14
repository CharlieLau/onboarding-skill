# Project Onboarding Assistant - Claude Code Skill

一个智能的新项目上手指导助手，能够根据不同项目类型自动生成个性化的上手工作流和指导方案。

## 🌟 功能特色

### 🔍 智能项目分析
- 自动检测项目类型（React、Node.js、Spring Boot、Django等）
- 分析技术栈和架构模式
- 评估项目复杂度和潜在风险
- 识别关键学习重点

### 📋 动态工作流生成
- 基于项目特征生成定制化的6阶段工作流
- 根据用户经验水平调整内容深度
- 提供项目特定的检查清单和验证标准
- 生成个性化的学习路径

### 🎯 个性化指导
- 针对不同技术栈的专门模板
- 基于团队规模的协作指导
- 适应不同经验水平的学习建议
- 提供具体的验证工具和脚本

## 🚀 使用方法

### 在Claude Code中调用

1. **基础使用**
   ```
   我需要快速上手这个新项目，请帮我生成个性化的学习工作流
   ```

2. **指定项目类型**
   ```
   这是一个React项目，我是中级开发者，请为我生成上手指导
   ```

3. **团队协作场景**
   ```
   我刚加入一个10人的团队，需要上手他们的Spring Boot项目
   ```

### 生成的文件

Skills会自动生成以下文件：
- `ONBOARDING_WORKFLOW_CUSTOM.md` - 完整的个性化工作流
- `checklists/phase_*.md` - 分阶段的详细检查清单
- `scripts/validation_tools.py` - 自动化验证脚本
- `scripts/progress_tracker.py` - 进度追踪工具

## 📁 项目结构

```
onboarding-skills/
├── skill.md                    # Skills主文件
├── config/
│   ├── project_types.yaml     # 项目类型配置
│   └── workflow_rules.yaml    # 工作流规则
├── analyzers/
│   └── project_detector.py    # 项目类型检测器
├── generators/
│   └── workflow_generator.py  # 工作流生成器
└── templates/
    ├── react/                 # React项目模板
    ├── nodejs/                # Node.js项目模板
    ├── java_spring/           # Spring Boot模板
    ├── python_django/         # Django模板
    └── generic/               # 通用模板
```

## 🎯 支持的项目类型

### 前端项目
- **React/Next.js**: 组件架构、状态管理、路由系统
- **Vue/Nuxt.js**: 组件生命周期、Vuex、路由配置
- **Angular**: 模块系统、依赖注入、RxJS

### 后端项目
- **Node.js/Express**: 中间件、路由、数据库集成
- **Python/Django**: MVT架构、ORM、中间件系统
- **Java/Spring**: IoC容器、AOP、数据访问层
- **Go**: 包管理、并发模式、HTTP服务
- **C#/.NET**: 依赖注入、EF Core、Web API

### 移动端项目
- **React Native**: 组件开发、原生模块集成
- **Flutter**: Widget系统、状态管理

### DevOps项目
- **Docker**: 容器化、镜像构建
- **Kubernetes**: 服务部署、配置管理

## 🔧 技术实现

### 项目检测算法
- 基于文件特征识别项目类型
- 分析依赖配置和目录结构
- 评估项目复杂度和架构模式

### 工作流生成引擎
- 模板化的工作流基础框架
- 基于规则的动态内容调整
- 用户画像驱动的个性化定制

### 验证和追踪机制
- 自动化环境验证脚本
- 交互式进度追踪工具
- 证据收集和验证标准

## 📋 工作流阶段

### Phase 0: 环境准备 (4小时)
- 建立基础工作环境
- 获取项目访问权限
- 配置开发工具

### Phase 1: 基础诊断 (1天)
- 让项目"开口说话"
- 建立基础交互能力
- 理解项目结构

### Phase 2: 架构理解 (1天)
- 理解系统架构
- 分析技术栈
- 绘制技术全景图

### Phase 3: 业务理解 (1天)
- 理解核心业务流程
- 选择端到端场景分析
- 掌握业务逻辑

### Phase 4: 实战验证 (1天)
- 通过实际修改验证理解
- 建立改动信心
- 完成小功能开发

### Phase 5: 知识沉淀 (半天)
- 整理学习成果
- 为后续新人提供参考
- 建立知识传承机制

## 🛠️ 安装和配置

### 作为Claude Code Skill安装

1. **下载Skills包**
   ```bash
   git clone <this-repo>
   cd onboarding-skills
   ```

2. **复制到Claude配置目录**
   ```bash
   cp -r . ~/.claude/skills/onboarding/
   ```

3. **验证安装**
   在Claude Code中输入：
   ```
   /skills onboarding
   ```

### 独立使用

```bash
# 安装依赖
pip install pyyaml

# 运行项目检测
python analyzers/project_detector.py /path/to/project

# 生成工作流
python generators/workflow_generator.py /path/to/project
```

## 📊 使用效果

### 预期收益
- **上手时间缩短**: 从2-3周降至1周
- **错误率降低**: 减少70%的新人常见错误
- **知识传承**: 建立标准化的项目知识库
- **团队效率**: 减轻老员工的指导负担

### 适用场景
- 新员工入职项目上手
- 跨团队项目支援
- 技术栈迁移学习
- 项目重构理解

## 🤝 贡献指南

### 添加新项目类型支持

1. **更新配置文件**
   - 在 `config/project_types.yaml` 添加项目类型定义
   - 在 `config/workflow_rules.yaml` 添加工作流规则

2. **创建项目模板**
   - 在 `templates/` 下创建项目特定目录
   - 添加诊断报告模板和检查清单

3. **扩展检测器**
   - 在 `analyzers/project_detector.py` 添加检测逻辑
   - 更新复杂度评估规则

### 改进工作流

1. **优化阶段划分**
   - 基于实际使用反馈调整阶段内容
   - 优化时间估算和成功标准

2. **增强验证工具**
   - 添加更多自动化验证脚本
   - 改进错误检测和修复建议

## 📄 许可证

MIT License - 详见 [LICENSE](LICENSE) 文件

## 📞 支持和反馈

- **问题反馈**: 在项目Issues中提交
- **功能建议**: 通过Discussions讨论
- **使用问题**: 查看文档或寻求社区帮助

---

**让每个程序员都能快速上手新项目！** 🚀