#!/usr/bin/env python3
"""
动态工作流生成器
根据项目分析结果生成个性化的上手工作流
"""

import yaml
from pathlib import Path
from typing import Dict, List, Any
from dataclasses import dataclass, asdict
import copy

@dataclass
class ChecklistItem:
    id: str
    description: str
    category: str
    evidence_required: bool = True
    priority: str = "normal"  # low, normal, high, critical

@dataclass
class WorkflowPhase:
    id: str
    name: str
    description: str
    estimated_hours: int
    checklist: List[ChecklistItem]
    deliverables: List[str]
    focus_areas: List[str]
    prerequisites: List[str]
    success_criteria: List[str]

@dataclass
class CustomWorkflow:
    project_type: str
    complexity_level: str
    phases: List[WorkflowPhase]
    total_estimated_hours: int
    special_instructions: List[str]
    recommended_tools: List[str]
    learning_resources: List[str]

class WorkflowGenerator:
    """动态工作流生成器"""

    def __init__(self, config_path: str = None):
        if config_path is None:
            config_path = Path(__file__).parent.parent / "config" / "workflow_rules.yaml"

        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)

        self.base_workflow = self.config['base_workflow']
        self.project_rules = self.config['project_specific_rules']
        self.complexity_rules = self.config['complexity_adjustments']
        self.team_rules = self.config['team_size_adjustments']
        self.experience_rules = self.config['experience_level_adjustments']

    def generate_workflow(self,
                         project_analysis: Dict,
                         user_profile: Dict = None) -> CustomWorkflow:
        """
        根据项目分析结果和用户画像生成定制工作流

        Args:
            project_analysis: 项目分析结果
            user_profile: 用户画像 {experience_level, team_size, available_time, etc.}
        """
        if user_profile is None:
            user_profile = {"experience_level": "intermediate", "team_size": "medium"}

        # 1. 获取基础工作流
        workflow_phases = self._get_base_phases()

        # 2. 应用项目特定规则
        workflow_phases = self._apply_project_specific_rules(
            workflow_phases, project_analysis['project_type']
        )

        # 3. 应用复杂度调整
        workflow_phases = self._apply_complexity_adjustments(
            workflow_phases, project_analysis['complexity_score']
        )

        # 4. 应用团队规模调整
        workflow_phases = self._apply_team_size_adjustments(
            workflow_phases, user_profile.get('team_size', 'medium')
        )

        # 5. 应用经验水平调整
        workflow_phases = self._apply_experience_adjustments(
            workflow_phases, user_profile.get('experience_level', 'intermediate')
        )

        # 6. 生成特殊指导和工具推荐
        special_instructions = self._generate_special_instructions(
            project_analysis, user_profile
        )
        recommended_tools = self._recommend_tools(project_analysis)
        learning_resources = self._recommend_learning_resources(project_analysis)

        # 7. 计算总时间
        total_hours = sum(phase.estimated_hours for phase in workflow_phases)

        return CustomWorkflow(
            project_type=project_analysis['project_type'],
            complexity_level=self._get_complexity_level(project_analysis['complexity_score']),
            phases=workflow_phases,
            total_estimated_hours=total_hours,
            special_instructions=special_instructions,
            recommended_tools=recommended_tools,
            learning_resources=learning_resources
        )

    def _get_base_phases(self) -> List[WorkflowPhase]:
        """获取基础工作流阶段"""
        phases = []

        for phase_id, phase_config in self.base_workflow['phases'].items():
            checklist = [
                ChecklistItem(
                    id=item['id'],
                    description=item['description'],
                    category=item['category']
                )
                for item in phase_config['base_checklist']
            ]

            phase = WorkflowPhase(
                id=phase_id,
                name=phase_config['name'],
                description=phase_config['description'],
                estimated_hours=phase_config['estimated_hours'],
                checklist=checklist,
                deliverables=phase_config['base_deliverables'].copy(),
                focus_areas=[],
                prerequisites=[],
                success_criteria=[]
            )

            phases.append(phase)

        return phases

    def _apply_project_specific_rules(self, phases: List[WorkflowPhase], project_type: str) -> List[WorkflowPhase]:
        """应用项目特定规则"""
        if project_type not in self.project_rules:
            return phases

        project_config = self.project_rules[project_type]

        for phase in phases:
            phase_config = project_config.get(phase.id, {})

            # 添加额外的检查项
            additional_checklist = phase_config.get('additional_checklist', [])
            for item in additional_checklist:
                phase.checklist.append(ChecklistItem(
                    id=item['id'],
                    description=item['description'],
                    category=item['category']
                ))

            # 添加额外的交付物
            additional_deliverables = phase_config.get('additional_deliverables', [])
            phase.deliverables.extend(additional_deliverables)

            # 设置重点关注领域
            focus_areas = phase_config.get('focus_areas', [])
            phase.focus_areas.extend(focus_areas)

            # 调整时间估算
            time_adjustment = phase_config.get('time_adjustment', 0)
            phase.estimated_hours += time_adjustment

        return phases

    def _apply_complexity_adjustments(self, phases: List[WorkflowPhase], complexity_score: int) -> List[WorkflowPhase]:
        """应用复杂度调整"""
        complexity_level = self._get_complexity_level(complexity_score)
        complexity_config = self.complexity_rules.get(complexity_level, {})

        # 调整时间
        time_multiplier = complexity_config.get('time_multiplier', 1.0)
        for phase in phases:
            phase.estimated_hours = int(phase.estimated_hours * time_multiplier)

        # 添加额外阶段（高复杂度项目）
        additional_phases = complexity_config.get('additional_phases', {})
        for phase_id, phase_config in additional_phases.items():
            checklist = [
                ChecklistItem(
                    id=item['id'],
                    description=item['description'],
                    category=item['category']
                )
                for item in phase_config['checklist']
            ]

            additional_phase = WorkflowPhase(
                id=phase_id,
                name=phase_config['name'],
                description=phase_config['description'],
                estimated_hours=phase_config['estimated_hours'],
                checklist=checklist,
                deliverables=[],
                focus_areas=[],
                prerequisites=[],
                success_criteria=[]
            )

            phases.append(additional_phase)

        return phases

    def _apply_team_size_adjustments(self, phases: List[WorkflowPhase], team_size: str) -> List[WorkflowPhase]:
        """应用团队规模调整"""
        team_config = self.team_rules.get(team_size, {})

        # 添加协作相关的检查项
        additional_checklist = team_config.get('additional_checklist', {})
        for phase in phases:
            phase_additions = additional_checklist.get(phase.id, [])
            for item in phase_additions:
                phase.checklist.append(ChecklistItem(
                    id=item['id'],
                    description=item['description'],
                    category=item['category']
                ))

        return phases

    def _apply_experience_adjustments(self, phases: List[WorkflowPhase], experience_level: str) -> List[WorkflowPhase]:
        """应用经验水平调整"""
        experience_config = self.experience_rules.get(experience_level, {})

        # 调整检查项的优先级
        if experience_level == 'beginner':
            for phase in phases:
                # 简化检查项，突出重点
                for item in phase.checklist:
                    if item.category in ['analysis', 'architecture']:
                        item.priority = 'low'
                    elif item.category in ['setup', 'validation']:
                        item.priority = 'high'

        elif experience_level == 'advanced':
            # 添加高级检查项
            additional_deliverables = experience_config.get('additional_deliverables', [])
            for phase in phases:
                if phase.id in ['phase2', 'phase5']:  # 架构理解和知识沉淀阶段
                    phase.deliverables.extend(additional_deliverables)

        return phases

    def _generate_special_instructions(self, project_analysis: Dict, user_profile: Dict) -> List[str]:
        """生成特殊指导"""
        instructions = []

        # 基于项目风险的指导
        for risk in project_analysis.get('potential_risks', []):
            if '复杂度' in risk:
                instructions.append("⚠️ 项目复杂度较高，建议分阶段学习，每个阶段都要有明确的成果验证")
            elif '微服务' in risk:
                instructions.append("🔗 微服务架构项目，重点关注服务间通信、配置管理和部署流程")
            elif '测试' in risk:
                instructions.append("🧪 项目缺少测试，在修改代码时要格外小心，建议先补充测试")

        # 基于技术栈的指导
        tech_stack = project_analysis.get('tech_stack', [])
        if any('react' in tech.lower() for tech in tech_stack):
            instructions.append("⚛️ React项目，重点理解组件生命周期、状态管理和Hook使用")
        if any('spring' in tech.lower() for tech in tech_stack):
            instructions.append("🌱 Spring项目，重点理解依赖注入、AOP和自动配置机制")

        # 基于用户经验的指导
        experience_level = user_profile.get('experience_level', 'intermediate')
        if experience_level == 'beginner':
            instructions.append("🎯 初学者建议：多动手实践，少纸上谈兵，遇到问题及时求助")
        elif experience_level == 'advanced':
            instructions.append("🚀 高级开发者建议：在理解现有架构的基础上，思考优化和改进机会")

        return instructions

    def _recommend_tools(self, project_analysis: Dict) -> List[str]:
        """推荐工具"""
        tools = []

        project_type = project_analysis['project_type']
        tech_stack = project_analysis.get('tech_stack', [])

        # 基于项目类型推荐工具
        if 'frontend' in project_type:
            tools.extend([
                "React Developer Tools (浏览器插件)",
                "VS Code + ES7+ React/Redux/RN snippets",
                "Chrome DevTools"
            ])
        elif 'backend' in project_type:
            tools.extend([
                "Postman/Insomnia (API测试)",
                "数据库管理工具 (DBeaver/Navicat)",
                "日志查看工具"
            ])

        # 基于技术栈推荐工具
        if any('docker' in tech.lower() for tech in tech_stack):
            tools.append("Docker Desktop")
        if any('git' in tech.lower() for tech in tech_stack):
            tools.append("Git GUI工具 (SourceTree/GitKraken)")

        # 通用工具
        tools.extend([
            "代码搜索工具 (ripgrep/ag)",
            "文档工具 (Typora/Obsidian)",
            "思维导图工具 (XMind/MindMeister)"
        ])

        return tools

    def _recommend_learning_resources(self, project_analysis: Dict) -> List[str]:
        """推荐学习资源"""
        resources = []

        project_type = project_analysis['project_type']
        tech_stack = project_analysis.get('tech_stack', [])

        # 基于项目类型推荐资源
        if 'react' in project_type:
            resources.extend([
                "React官方文档: https://react.dev/",
                "React Patterns: https://reactpatterns.com/",
                "Awesome React: https://github.com/enaqx/awesome-react"
            ])
        elif 'spring' in project_type:
            resources.extend([
                "Spring Boot官方指南: https://spring.io/guides",
                "Spring Boot实战教程",
                "Spring源码解析"
            ])

        # 基于架构模式推荐资源
        architecture = project_analysis.get('architecture_pattern', '')
        if 'microservices' in architecture:
            resources.extend([
                "微服务架构设计模式",
                "Martin Fowler微服务文章系列",
                "Microservices.io"
            ])

        # 通用资源
        resources.extend([
            "项目README和官方文档",
            "团队内部知识库",
            "相关技术社区和论坛"
        ])

        return resources

    def _get_complexity_level(self, complexity_score: int) -> str:
        """获取复杂度级别"""
        if complexity_score < 40:
            return "low_complexity"
        elif complexity_score < 70:
            return "medium_complexity"
        else:
            return "high_complexity"

    def export_workflow_to_markdown(self, workflow: CustomWorkflow) -> str:
        """将工作流导出为Markdown格式"""
        md_content = f"""# {workflow.project_type.title()} 项目上手工作流

## 📊 工作流概览

- **项目类型**: {workflow.project_type}
- **复杂度等级**: {workflow.complexity_level}
- **预计总时间**: {workflow.total_estimated_hours}小时
- **阶段数量**: {len(workflow.phases)}个

## 🎯 特殊指导

"""
        for instruction in workflow.special_instructions:
            md_content += f"- {instruction}\n"

        md_content += f"""
## 🛠️ 推荐工具

"""
        for tool in workflow.recommended_tools:
            md_content += f"- {tool}\n"

        md_content += f"""
## 📚 学习资源

"""
        for resource in workflow.learning_resources:
            md_content += f"- {resource}\n"

        md_content += f"""
## 📋 详细工作流

"""

        for i, phase in enumerate(workflow.phases, 1):
            md_content += f"""
### Phase {i}: {phase.name}

**描述**: {phase.description}
**预计时间**: {phase.estimated_hours}小时

#### 检查清单
"""
            for item in phase.checklist:
                priority_icon = "🔴" if item.priority == "critical" else "🟡" if item.priority == "high" else ""
                md_content += f"- [ ] {priority_icon} {item.description}\n"

            if phase.focus_areas:
                md_content += f"""
#### 重点关注领域
"""
                for area in phase.focus_areas:
                    md_content += f"- {area}\n"

            md_content += f"""
#### 交付物
"""
            for deliverable in phase.deliverables:
                md_content += f"- {deliverable}\n"

        md_content += f"""
## ✅ 完成标准

每个阶段完成时，请确保：
1. 所有检查清单项都已完成
2. 所有交付物都已创建
3. 有足够的证据支撑你的理解
4. 能够向他人解释该阶段的核心内容

## 🆘 获取帮助

遇到问题时：
1. 检查项目文档和README
2. 搜索相关技术文档
3. 询问有经验的团队成员
4. 在技术社区寻求帮助

---

*此工作流由项目上手助手自动生成，根据项目特征定制*
"""

        return md_content

    def export_workflow_to_json(self, workflow: CustomWorkflow) -> Dict:
        """将工作流导出为JSON格式"""
        return {
            "project_type": workflow.project_type,
            "complexity_level": workflow.complexity_level,
            "total_estimated_hours": workflow.total_estimated_hours,
            "special_instructions": workflow.special_instructions,
            "recommended_tools": workflow.recommended_tools,
            "learning_resources": workflow.learning_resources,
            "phases": [
                {
                    "id": phase.id,
                    "name": phase.name,
                    "description": phase.description,
                    "estimated_hours": phase.estimated_hours,
                    "checklist": [asdict(item) for item in phase.checklist],
                    "deliverables": phase.deliverables,
                    "focus_areas": phase.focus_areas,
                    "prerequisites": phase.prerequisites,
                    "success_criteria": phase.success_criteria
                }
                for phase in workflow.phases
            ]
        }

def main():
    """测试工作流生成器"""
    # 模拟项目分析结果
    project_analysis = {
        "project_type": "frontend_react",
        "tech_stack": ["react", "redux", "react-router"],
        "architecture_pattern": "component-based",
        "complexity_score": 65,
        "confidence": 0.85,
        "characteristics": {
            "found_complexity_factors": ["src/components", "src/store"],
            "architecture_patterns": ["component-based", "hooks"]
        },
        "learning_focus": ["组件生命周期", "状态管理", "路由系统", "Hook使用"],
        "potential_risks": ["项目复杂度中等，需要充分的准备时间"]
    }

    # 模拟用户画像
    user_profile = {
        "experience_level": "intermediate",
        "team_size": "medium",
        "available_time": 40
    }

    generator = WorkflowGenerator()
    workflow = generator.generate_workflow(project_analysis, user_profile)

    # 输出结果
    print("🔧 生成的工作流:")
    print(f"项目类型: {workflow.project_type}")
    print(f"复杂度: {workflow.complexity_level}")
    print(f"总时间: {workflow.total_estimated_hours}小时")
    print(f"阶段数: {len(workflow.phases)}个")

    print("\n📋 阶段概览:")
    for phase in workflow.phases:
        print(f"  {phase.name}: {phase.estimated_hours}h, {len(phase.checklist)}项检查")

    # 导出为Markdown
    md_content = generator.export_workflow_to_markdown(workflow)
    with open("custom_workflow.md", "w", encoding="utf-8") as f:
        f.write(md_content)
    print("\n✅ 工作流已导出到 custom_workflow.md")

if __name__ == "__main__":
    main()