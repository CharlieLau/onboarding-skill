#!/usr/bin/env python3
"""
动态检查清单生成器
根据项目类型和特征生成个性化的检查清单
"""

from typing import Dict, List, Any
from dataclasses import dataclass

@dataclass
class ChecklistItem:
    id: str
    description: str
    category: str
    priority: str = "normal"
    evidence_examples: List[str] = None
    validation_script: str = None
    help_text: str = None

class ChecklistGenerator:
    """检查清单生成器"""

    def __init__(self):
        self.templates = {
            "frontend_react": self._get_react_checklists,
            "backend_nodejs": self._get_nodejs_checklists,
            "java_spring": self._get_spring_checklists,
            "python_django": self._get_django_checklists,
            "generic": self._get_generic_checklists
        }

    def generate_checklist(self, project_type: str, phase: str, project_analysis: Dict = None) -> List[ChecklistItem]:
        """生成指定阶段的检查清单"""
        generator = self.templates.get(project_type, self.templates["generic"])
        return generator(phase, project_analysis or {})

    def _get_react_checklists(self, phase: str, analysis: Dict) -> List[ChecklistItem]:
        """React项目检查清单"""
        if phase == "phase0":
            return [
                ChecklistItem(
                    id="node_version",
                    description="Node.js版本兼容性已确认",
                    category="setup",
                    priority="high",
                    evidence_examples=["node --version 输出截图", "package.json engines字段"],
                    validation_script="node --version && npm --version",
                    help_text="确保Node.js版本满足项目要求，通常需要14.0.0以上版本"
                ),
                ChecklistItem(
                    id="react_app_start",
                    description="React应用能正常启动",
                    category="validation",
                    priority="critical",
                    evidence_examples=["npm start 成功截图", "浏览器访问localhost:3000截图"],
                    validation_script="npm start",
                    help_text="确保开发服务器能正常启动，页面能正常显示"
                ),
                ChecklistItem(
                    id="dev_tools_install",
                    description="React Developer Tools已安装",
                    category="setup",
                    priority="normal",
                    evidence_examples=["浏览器插件截图", "DevTools中React标签截图"],
                    help_text="安装React Developer Tools浏览器插件用于调试"
                )
            ]
        elif phase == "phase1":
            return [
                ChecklistItem(
                    id="component_structure",
                    description="组件结构和层次已理解",
                    category="analysis",
                    priority="high",
                    evidence_examples=["组件树图", "主要组件文件路径列表"],
                    help_text="理解应用的组件组织方式和层次结构"
                ),
                ChecklistItem(
                    id="state_management",
                    description="状态管理方案已识别",
                    category="analysis",
                    priority="high",
                    evidence_examples=["状态管理库名称", "全局状态结构图"],
                    help_text="确定项目使用的状态管理方案：Context、Redux、Zustand等"
                ),
                ChecklistItem(
                    id="routing_config",
                    description="路由配置已分析",
                    category="analysis",
                    priority="normal",
                    evidence_examples=["路由配置文件路径", "路由结构图"],
                    help_text="理解应用的路由配置和页面导航逻辑"
                )
            ]
        return []

    def _get_nodejs_checklists(self, phase: str, analysis: Dict) -> List[ChecklistItem]:
        """Node.js项目检查清单"""
        if phase == "phase0":
            return [
                ChecklistItem(
                    id="node_version",
                    description="Node.js版本兼容性已确认",
                    category="setup",
                    priority="high",
                    evidence_examples=["node --version 输出", "package.json engines字段"],
                    validation_script="node --version",
                    help_text="确保Node.js版本满足项目要求"
                ),
                ChecklistItem(
                    id="database_connection",
                    description="数据库连接已配置",
                    category="setup",
                    priority="critical",
                    evidence_examples=["数据库连接成功日志", "数据库查询测试结果"],
                    validation_script="npm run db:test",
                    help_text="确保能成功连接到数据库"
                ),
                ChecklistItem(
                    id="env_variables",
                    description="环境变量已配置",
                    category="setup",
                    priority="high",
                    evidence_examples=[".env文件内容", "环境变量加载成功日志"],
                    help_text="配置必要的环境变量，如数据库URL、JWT密钥等"
                )
            ]
        elif phase == "phase1":
            return [
                ChecklistItem(
                    id="api_routes",
                    description="API路由结构已分析",
                    category="analysis",
                    priority="high",
                    evidence_examples=["路由列表", "API端点文档"],
                    help_text="理解API的路由组织和端点设计"
                ),
                ChecklistItem(
                    id="middleware_chain",
                    description="中间件链已理解",
                    category="analysis",
                    priority="high",
                    evidence_examples=["中间件执行顺序图", "关键中间件代码位置"],
                    help_text="理解请求处理的中间件执行流程"
                ),
                ChecklistItem(
                    id="database_schema",
                    description="数据库模式已了解",
                    category="analysis",
                    priority="normal",
                    evidence_examples=["数据表结构", "模型关系图"],
                    help_text="了解数据库的表结构和关系设计"
                )
            ]
        return []

    def _get_spring_checklists(self, phase: str, analysis: Dict) -> List[ChecklistItem]:
        """Spring项目检查清单"""
        if phase == "phase0":
            return [
                ChecklistItem(
                    id="java_version",
                    description="Java版本兼容性已确认",
                    category="setup",
                    priority="high",
                    evidence_examples=["java -version 输出", "pom.xml java.version"],
                    validation_script="java -version",
                    help_text="确保Java版本满足Spring Boot要求"
                ),
                ChecklistItem(
                    id="maven_build",
                    description="Maven构建成功",
                    category="setup",
                    priority="critical",
                    evidence_examples=["mvn clean compile 成功日志", "target目录生成"],
                    validation_script="mvn clean compile",
                    help_text="确保项目能正常编译"
                ),
                ChecklistItem(
                    id="application_start",
                    description="Spring Boot应用能正常启动",
                    category="validation",
                    priority="critical",
                    evidence_examples=["应用启动日志", "端口监听确认"],
                    validation_script="mvn spring-boot:run",
                    help_text="确保Spring Boot应用能正常启动"
                )
            ]
        elif phase == "phase1":
            return [
                ChecklistItem(
                    id="spring_context",
                    description="Spring IoC容器配置已理解",
                    category="analysis",
                    priority="high",
                    evidence_examples=["Bean定义列表", "依赖注入配置"],
                    help_text="理解Spring的依赖注入和Bean管理"
                ),
                ChecklistItem(
                    id="mvc_structure",
                    description="MVC架构结构已分析",
                    category="analysis",
                    priority="high",
                    evidence_examples=["Controller列表", "Service层结构"],
                    help_text="理解Spring MVC的分层架构"
                )
            ]
        return []

    def _get_django_checklists(self, phase: str, analysis: Dict) -> List[ChecklistItem]:
        """Django项目检查清单"""
        if phase == "phase0":
            return [
                ChecklistItem(
                    id="python_version",
                    description="Python版本兼容性已确认",
                    category="setup",
                    priority="high",
                    evidence_examples=["python --version 输出", "requirements.txt Python版本"],
                    validation_script="python --version",
                    help_text="确保Python版本满足Django要求"
                ),
                ChecklistItem(
                    id="virtual_env",
                    description="虚拟环境已创建并激活",
                    category="setup",
                    priority="high",
                    evidence_examples=["虚拟环境激活截图", "pip list 输出"],
                    help_text="创建并激活Python虚拟环境"
                ),
                ChecklistItem(
                    id="django_migrate",
                    description="数据库迁移已执行",
                    category="setup",
                    priority="critical",
                    evidence_examples=["python manage.py migrate 输出", "数据库表创建确认"],
                    validation_script="python manage.py migrate",
                    help_text="执行数据库迁移创建必要的表"
                )
            ]
        elif phase == "phase1":
            return [
                ChecklistItem(
                    id="django_apps",
                    description="Django应用结构已理解",
                    category="analysis",
                    priority="high",
                    evidence_examples=["应用列表", "INSTALLED_APPS配置"],
                    help_text="理解Django的应用组织结构"
                ),
                ChecklistItem(
                    id="url_patterns",
                    description="URL路由模式已分析",
                    category="analysis",
                    priority="high",
                    evidence_examples=["URL配置文件", "路由映射图"],
                    help_text="理解Django的URL路由配置"
                ),
                ChecklistItem(
                    id="models_structure",
                    description="模型结构已理解",
                    category="analysis",
                    priority="normal",
                    evidence_examples=["模型定义列表", "数据库关系图"],
                    help_text="理解Django ORM模型设计"
                )
            ]
        return []

    def _get_generic_checklists(self, phase: str, analysis: Dict) -> List[ChecklistItem]:
        """通用检查清单"""
        if phase == "phase0":
            return [
                ChecklistItem(
                    id="git_access",
                    description="Git仓库访问权限已获得",
                    category="access",
                    priority="critical",
                    evidence_examples=["git status 成功输出", "git log 显示提交历史"],
                    validation_script="git status",
                    help_text="确保能够访问Git仓库并查看代码历史"
                ),
                ChecklistItem(
                    id="code_clone",
                    description="代码已成功clone到本地",
                    category="setup",
                    priority="critical",
                    evidence_examples=["项目目录结构截图", "README文件存在"],
                    help_text="将项目代码克隆到本地开发环境"
                ),
                ChecklistItem(
                    id="deps_install",
                    description="项目依赖安装成功",
                    category="setup",
                    priority="critical",
                    evidence_examples=["依赖安装成功日志", "node_modules/vendor目录存在"],
                    help_text="安装项目所需的所有依赖包"
                ),
                ChecklistItem(
                    id="project_start",
                    description="项目能正常启动",
                    category="validation",
                    priority="critical",
                    evidence_examples=["启动成功日志", "服务监听端口确认"],
                    help_text="确保项目能在本地环境正常启动运行"
                )
            ]
        elif phase == "phase1":
            return [
                ChecklistItem(
                    id="entry_point",
                    description="程序主入口点已找到",
                    category="analysis",
                    priority="high",
                    evidence_examples=["入口文件路径", "启动流程图"],
                    help_text="找到并理解应用程序的启动入口"
                ),
                ChecklistItem(
                    id="config_files",
                    description="配置文件结构已理解",
                    category="analysis",
                    priority="high",
                    evidence_examples=["配置文件列表", "配置项说明"],
                    help_text="理解项目的配置文件组织和主要配置项"
                ),
                ChecklistItem(
                    id="logging_system",
                    description="日志系统已确认",
                    category="analysis",
                    priority="normal",
                    evidence_examples=["日志输出示例", "日志配置文件"],
                    help_text="了解项目的日志框架和输出格式"
                )
            ]
        return []

    def export_checklist_to_markdown(self, checklist: List[ChecklistItem], phase_name: str) -> str:
        """将检查清单导出为Markdown格式"""
        md_content = f"""# {phase_name} 检查清单

## 使用说明
- ✅ 完成项目后打勾
- 📝 在"证据"栏记录具体的文件路径、截图或其他证明
- 💡 查看"帮助"了解检查项的具体要求

---

"""

        # 按类别分组
        categories = {}
        for item in checklist:
            if item.category not in categories:
                categories[item.category] = []
            categories[item.category].append(item)

        category_names = {
            "access": "🔑 访问权限",
            "setup": "⚙️ 环境配置",
            "validation": "✅ 功能验证",
            "analysis": "🔍 结构分析",
            "architecture": "🏗️ 架构理解",
            "business": "💼 业务理解",
            "implementation": "🛠️ 实现开发",
            "documentation": "📚 文档整理",
            "collaboration": "🤝 团队协作",
            "planning": "📋 规划制定"
        }

        for category, items in categories.items():
            category_display = category_names.get(category, category.title())
            md_content += f"## {category_display}\n\n"

            for item in items:
                priority_icon = "🔴" if item.priority == "critical" else "🟡" if item.priority == "high" else ""
                md_content += f"### {priority_icon} {item.description}\n\n"
                md_content += f"- [ ] **已完成**\n"
                md_content += f"- **证据**: ________________\n"
                md_content += f"- **备注**: ________________\n\n"

                if item.help_text:
                    md_content += f"💡 **帮助**: {item.help_text}\n\n"

                if item.evidence_examples:
                    md_content += f"📋 **证据示例**:\n"
                    for example in item.evidence_examples:
                        md_content += f"- {example}\n"
                    md_content += "\n"

                if item.validation_script:
                    md_content += f"🔧 **验证命令**: `{item.validation_script}`\n\n"

                md_content += "---\n\n"

        md_content += f"""
## 完成标准

当所有检查项都完成时，你应该能够：
- 清楚地解释每个检查项的具体内容
- 为每个检查项提供具体的证据
- 向他人演示或说明相关功能

## 问题记录

如果遇到问题，请在此记录：

| 问题描述 | 尝试的解决方法 | 最终解决方案 | 耗时 |
|---------|-------------|-------------|------|
|         |             |             |      |

---

*检查清单生成时间: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""

        return md_content

def main():
    """测试检查清单生成器"""
    generator = ChecklistGenerator()

    # 测试React项目的Phase 0检查清单
    react_checklist = generator.generate_checklist("frontend_react", "phase0")
    md_content = generator.export_checklist_to_markdown(react_checklist, "Phase 0: 环境准备")

    print("生成的检查清单:")
    print(md_content[:500] + "...")

    # 保存到文件
    with open("test_checklist.md", "w", encoding="utf-8") as f:
        f.write(md_content)
    print("\n✅ 检查清单已保存到 test_checklist.md")

if __name__ == "__main__":
    main()