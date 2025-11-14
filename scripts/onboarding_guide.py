#!/usr/bin/env python3
"""
新项目上手自动化指导脚本
提供交互式指导和自动化验证功能
"""

import os
import sys
import json
import subprocess
import time
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass
from enum import Enum

class PhaseStatus(Enum):
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    BLOCKED = "blocked"

@dataclass
class ChecklistItem:
    id: str
    description: str
    completed: bool = False
    evidence: Optional[str] = None
    notes: Optional[str] = None

@dataclass
class Phase:
    id: str
    name: str
    description: str
    estimated_hours: int
    status: PhaseStatus = PhaseStatus.NOT_STARTED
    checklist: List[ChecklistItem] = None
    deliverables: List[str] = None
    start_time: Optional[float] = None
    end_time: Optional[float] = None

class OnboardingGuide:
    def __init__(self, project_root: str = "."):
        self.project_root = Path(project_root)
        self.progress_file = self.project_root / ".onboarding_progress.json"
        self.phases = self._initialize_phases()
        self.load_progress()

    def _initialize_phases(self) -> Dict[str, Phase]:
        return {
            "phase0": Phase(
                id="phase0",
                name="环境准备",
                description="建立基础工作环境，获取项目访问权限",
                estimated_hours=4,
                checklist=[
                    ChecklistItem("git_access", "Git仓库访问权限已获得"),
                    ChecklistItem("code_clone", "代码已成功clone到本地"),
                    ChecklistItem("deps_install", "项目依赖安装成功"),
                    ChecklistItem("project_start", "项目能正常启动"),
                    ChecklistItem("db_access", "数据库连接正常"),
                ],
                deliverables=[
                    "ENVIRONMENT_CHECK.md",
                    "DEPENDENCIES.md",
                    "ACCESS_PERMISSIONS.md"
                ]
            ),
            "phase1": Phase(
                id="phase1",
                name="基础诊断",
                description="让项目开口说话，建立基础交互能力",
                estimated_hours=8,
                checklist=[
                    ChecklistItem("entry_point", "程序主入口点已找到"),
                    ChecklistItem("config_understand", "配置文件结构已理解"),
                    ChecklistItem("logging_verify", "日志框架和输出已确认"),
                    ChecklistItem("deps_mapping", "主要外部依赖已识别"),
                    ChecklistItem("health_check", "基础功能健康检查通过"),
                ],
                deliverables=[
                    "PROJECT_DIAGNOSIS.md",
                    "CONFIG_GUIDE.md",
                    "dependencies.png"
                ]
            ),
            "phase2": Phase(
                id="phase2",
                name="架构理解",
                description="理解系统架构和技术栈，绘制技术全景图",
                estimated_hours=8,
                checklist=[
                    ChecklistItem("tech_stack", "技术栈已完全识别"),
                    ChecklistItem("arch_pattern", "架构模式已理解"),
                    ChecklistItem("module_boundary", "模块边界和职责已理解"),
                    ChecklistItem("data_flow", "数据流向已追踪"),
                    ChecklistItem("integration_points", "所有外部集成点已找出"),
                ],
                deliverables=[
                    "TECH_ARCHITECTURE.md",
                    "modules.png",
                    "data_flow.png",
                    "INTEGRATIONS.md"
                ]
            ),
            "phase3": Phase(
                id="phase3",
                name="业务理解",
                description="理解核心业务流程，选择端到端场景分析",
                estimated_hours=8,
                checklist=[
                    ChecklistItem("business_scenarios", "3-5个核心业务场景已识别"),
                    ChecklistItem("scenario_select", "已选择一个完整场景深入分析"),
                    ChecklistItem("flow_trace", "从请求到响应的完整流程已追踪"),
                    ChecklistItem("business_rules", "关键业务逻辑和规则已识别"),
                    ChecklistItem("exception_handling", "错误处理和边界情况已理解"),
                ],
                deliverables=[
                    "BUSINESS_FLOW.md",
                    "SCENARIO_ANALYSIS.md",
                    "BUSINESS_RULES.md",
                    "sequence_diagram.png"
                ]
            ),
            "phase4": Phase(
                id="phase4",
                name="实战验证",
                description="通过实际修改验证理解程度，建立改动信心",
                estimated_hours=8,
                checklist=[
                    ChecklistItem("task_select", "已选择低风险的小改动任务"),
                    ChecklistItem("impact_assess", "改动的潜在影响范围已评估"),
                    ChecklistItem("test_strategy", "测试和验证计划已制定"),
                    ChecklistItem("implement_change", "代码修改已实施"),
                    ChecklistItem("verify_result", "改动效果已全面验证"),
                ],
                deliverables=[
                    "CHANGE_PLAN.md",
                    "IMPACT_ASSESSMENT.md",
                    "TEST_REPORT.md",
                    "Pull Request"
                ]
            ),
            "phase5": Phase(
                id="phase5",
                name="知识沉淀",
                description="整理学习成果，为后续新人提供参考",
                estimated_hours=4,
                checklist=[
                    ChecklistItem("docs_organize", "所有阶段文档已整理"),
                    ChecklistItem("experience_summary", "踩坑经验和最佳实践已总结"),
                    ChecklistItem("knowledge_share", "向团队分享学习成果"),
                    ChecklistItem("improvement_suggest", "对项目和流程提出改进建议"),
                    ChecklistItem("next_plan", "深入学习计划已制定"),
                ],
                deliverables=[
                    "ONBOARDING_SUMMARY.md",
                    "PITFALLS_GUIDE.md",
                    "IMPROVEMENT_SUGGESTIONS.md",
                    "知识分享PPT"
                ]
            )
        }

    def save_progress(self):
        """保存进度到文件"""
        progress_data = {}
        for phase_id, phase in self.phases.items():
            progress_data[phase_id] = {
                "status": phase.status.value,
                "start_time": phase.start_time,
                "end_time": phase.end_time,
                "checklist": [
                    {
                        "id": item.id,
                        "description": item.description,
                        "completed": item.completed,
                        "evidence": item.evidence,
                        "notes": item.notes
                    }
                    for item in phase.checklist
                ]
            }

        with open(self.progress_file, 'w', encoding='utf-8') as f:
            json.dump(progress_data, f, ensure_ascii=False, indent=2)

    def load_progress(self):
        """从文件加载进度"""
        if not self.progress_file.exists():
            return

        try:
            with open(self.progress_file, 'r', encoding='utf-8') as f:
                progress_data = json.load(f)

            for phase_id, data in progress_data.items():
                if phase_id in self.phases:
                    phase = self.phases[phase_id]
                    phase.status = PhaseStatus(data.get("status", "not_started"))
                    phase.start_time = data.get("start_time")
                    phase.end_time = data.get("end_time")

                    # 更新检查清单
                    checklist_data = {item["id"]: item for item in data.get("checklist", [])}
                    for item in phase.checklist:
                        if item.id in checklist_data:
                            saved_item = checklist_data[item.id]
                            item.completed = saved_item.get("completed", False)
                            item.evidence = saved_item.get("evidence")
                            item.notes = saved_item.get("notes")
        except Exception as e:
            print(f"⚠️  加载进度文件失败: {e}")

    def start_phase(self, phase_id: str):
        """开始某个阶段"""
        if phase_id not in self.phases:
            print(f"❌ 阶段 {phase_id} 不存在")
            return

        phase = self.phases[phase_id]
        phase.status = PhaseStatus.IN_PROGRESS
        phase.start_time = time.time()
        self.save_progress()

        print(f"🚀 开始阶段: {phase.name}")
        print(f"📝 描述: {phase.description}")
        print(f"⏱️  预计耗时: {phase.estimated_hours}小时")
        print(f"📋 检查清单: {len(phase.checklist)}项")
        print(f"📄 交付物: {len(phase.deliverables)}个")
        print()

        self.show_checklist(phase_id)

    def complete_phase(self, phase_id: str):
        """完成某个阶段"""
        if phase_id not in self.phases:
            print(f"❌ 阶段 {phase_id} 不存在")
            return

        phase = self.phases[phase_id]

        # 检查是否所有检查项都已完成
        incomplete_items = [item for item in phase.checklist if not item.completed]
        if incomplete_items:
            print(f"⚠️  还有 {len(incomplete_items)} 项未完成:")
            for item in incomplete_items:
                print(f"   - {item.description}")

            response = input("是否强制完成这个阶段? (y/N): ")
            if response.lower() != 'y':
                return

        # 检查交付物是否存在
        missing_deliverables = []
        for deliverable in phase.deliverables:
            if not (self.project_root / deliverable).exists():
                missing_deliverables.append(deliverable)

        if missing_deliverables:
            print(f"⚠️  缺少交付物:")
            for deliverable in missing_deliverables:
                print(f"   - {deliverable}")

            response = input("是否继续完成? (y/N): ")
            if response.lower() != 'y':
                return

        phase.status = PhaseStatus.COMPLETED
        phase.end_time = time.time()
        self.save_progress()

        elapsed_hours = (phase.end_time - phase.start_time) / 3600
        print(f"✅ 阶段 {phase.name} 已完成!")
        print(f"⏱️  实际耗时: {elapsed_hours:.1f}小时 (预计: {phase.estimated_hours}小时)")

        # 显示下一阶段
        next_phase_id = self._get_next_phase(phase_id)
        if next_phase_id:
            print(f"➡️  下一阶段: {self.phases[next_phase_id].name}")

    def show_progress(self):
        """显示整体进度"""
        print("📊 新项目上手进度")
        print("=" * 50)

        total_phases = len(self.phases)
        completed_phases = sum(1 for p in self.phases.values() if p.status == PhaseStatus.COMPLETED)

        print(f"整体进度: {completed_phases}/{total_phases} ({completed_phases/total_phases*100:.0f}%)")
        print()

        for phase_id, phase in self.phases.items():
            status_icon = {
                PhaseStatus.NOT_STARTED: "⭕",
                PhaseStatus.IN_PROGRESS: "🔄",
                PhaseStatus.COMPLETED: "✅",
                PhaseStatus.BLOCKED: "🚫"
            }[phase.status]

            completed_items = sum(1 for item in phase.checklist if item.completed)
            total_items = len(phase.checklist)

            elapsed_time = ""
            if phase.start_time:
                if phase.end_time:
                    elapsed = (phase.end_time - phase.start_time) / 3600
                    elapsed_time = f" ({elapsed:.1f}h)"
                else:
                    elapsed = (time.time() - phase.start_time) / 3600
                    elapsed_time = f" ({elapsed:.1f}h进行中)"

            print(f"{status_icon} {phase.name}: {completed_items}/{total_items} 项{elapsed_time}")

        print()

    def show_checklist(self, phase_id: str):
        """显示某个阶段的检查清单"""
        if phase_id not in self.phases:
            print(f"❌ 阶段 {phase_id} 不存在")
            return

        phase = self.phases[phase_id]
        print(f"📋 {phase.name} - 检查清单")
        print("-" * 30)

        for i, item in enumerate(phase.checklist, 1):
            status = "✅" if item.completed else "⭕"
            print(f"{status} {i}. {item.description}")
            if item.evidence:
                print(f"    💡 证据: {item.evidence}")
            if item.notes:
                print(f"    📝 备注: {item.notes}")
        print()

    def update_checklist_item(self, phase_id: str, item_index: int, completed: bool = True, evidence: str = None, notes: str = None):
        """更新检查清单项"""
        if phase_id not in self.phases:
            print(f"❌ 阶段 {phase_id} 不存在")
            return

        phase = self.phases[phase_id]
        if item_index < 1 or item_index > len(phase.checklist):
            print(f"❌ 检查项索引 {item_index} 无效")
            return

        item = phase.checklist[item_index - 1]
        item.completed = completed
        if evidence:
            item.evidence = evidence
        if notes:
            item.notes = notes

        self.save_progress()
        print(f"✅ 已更新: {item.description}")

    def auto_verify_environment(self):
        """自动验证环境设置"""
        print("🔍 自动验证环境设置...")

        checks = [
            ("Git安装", self._check_git),
            ("项目目录", self._check_project_structure),
            ("依赖文件", self._check_dependency_files),
            ("启动脚本", self._check_start_scripts),
        ]

        results = {}
        for name, check_func in checks:
            try:
                result = check_func()
                results[name] = result
                status = "✅" if result["success"] else "❌"
                print(f"{status} {name}: {result['message']}")
            except Exception as e:
                results[name] = {"success": False, "message": f"检查失败: {e}"}
                print(f"❌ {name}: 检查失败: {e}")

        return results

    def _check_git(self) -> Dict:
        """检查Git安装和仓库状态"""
        try:
            # 检查git命令
            result = subprocess.run(['git', '--version'], capture_output=True, text=True)
            if result.returncode != 0:
                return {"success": False, "message": "Git未安装"}

            # 检查是否在git仓库中
            result = subprocess.run(['git', 'status'], capture_output=True, text=True, cwd=self.project_root)
            if result.returncode != 0:
                return {"success": False, "message": "当前目录不是Git仓库"}

            return {"success": True, "message": "Git环境正常"}
        except Exception as e:
            return {"success": False, "message": f"检查失败: {e}"}

    def _check_project_structure(self) -> Dict:
        """检查项目结构"""
        common_files = ['README.md', 'package.json', 'pom.xml', 'requirements.txt', 'Cargo.toml', 'go.mod']
        found_files = [f for f in common_files if (self.project_root / f).exists()]

        if found_files:
            return {"success": True, "message": f"发现项目文件: {', '.join(found_files)}"}
        else:
            return {"success": False, "message": "未发现常见的项目配置文件"}

    def _check_dependency_files(self) -> Dict:
        """检查依赖文件"""
        dep_files = {
            'package.json': 'Node.js项目',
            'requirements.txt': 'Python项目',
            'pom.xml': 'Maven项目',
            'build.gradle': 'Gradle项目',
            'Cargo.toml': 'Rust项目',
            'go.mod': 'Go项目'
        }

        found = []
        for file, desc in dep_files.items():
            if (self.project_root / file).exists():
                found.append(f"{file} ({desc})")

        if found:
            return {"success": True, "message": f"发现依赖文件: {', '.join(found)}"}
        else:
            return {"success": False, "message": "未发现依赖管理文件"}

    def _check_start_scripts(self) -> Dict:
        """检查启动脚本"""
        start_files = ['start.sh', 'run.sh', 'serve.sh', 'dev.sh']
        found_files = [f for f in start_files if (self.project_root / f).exists()]

        if found_files:
            return {"success": True, "message": f"发现启动脚本: {', '.join(found_files)}"}
        else:
            return {"success": False, "message": "未发现启动脚本，需要查看README或package.json"}

    def _get_next_phase(self, current_phase_id: str) -> Optional[str]:
        """获取下一个阶段ID"""
        phase_order = ["phase0", "phase1", "phase2", "phase3", "phase4", "phase5"]
        try:
            current_index = phase_order.index(current_phase_id)
            if current_index < len(phase_order) - 1:
                return phase_order[current_index + 1]
        except ValueError:
            pass
        return None

    def interactive_mode(self):
        """交互式模式"""
        print("🎯 新项目上手指导助手")
        print("=" * 30)

        while True:
            print("\n可用命令:")
            print("1. progress - 查看整体进度")
            print("2. start <phase> - 开始某个阶段 (phase0-phase5)")
            print("3. complete <phase> - 完成某个阶段")
            print("4. checklist <phase> - 查看检查清单")
            print("5. update <phase> <item> - 更新检查项")
            print("6. verify - 自动验证环境")
            print("7. help - 显示帮助")
            print("8. quit - 退出")

            command = input("\n请输入命令: ").strip().split()
            if not command:
                continue

            cmd = command[0].lower()

            if cmd == 'quit' or cmd == 'q':
                print("👋 再见!")
                break
            elif cmd == 'progress':
                self.show_progress()
            elif cmd == 'start' and len(command) > 1:
                self.start_phase(command[1])
            elif cmd == 'complete' and len(command) > 1:
                self.complete_phase(command[1])
            elif cmd == 'checklist' and len(command) > 1:
                self.show_checklist(command[1])
            elif cmd == 'update' and len(command) >= 3:
                try:
                    phase_id = command[1]
                    item_index = int(command[2])
                    evidence = input("证据 (可选): ").strip() or None
                    notes = input("备注 (可选): ").strip() or None
                    self.update_checklist_item(phase_id, item_index, True, evidence, notes)
                except ValueError:
                    print("❌ 项目索引必须是数字")
            elif cmd == 'verify':
                self.auto_verify_environment()
            elif cmd == 'help':
                print("\n📖 使用说明:")
                print("- 按照 phase0 -> phase5 的顺序进行")
                print("- 每个阶段都有检查清单和交付物")
                print("- 完成检查项时记录证据和备注")
                print("- 遇到问题时寻求同事帮助")
            else:
                print("❌ 无效命令，输入 'help' 查看帮助")

def main():
    if len(sys.argv) > 1:
        project_root = sys.argv[1]
    else:
        project_root = "."

    guide = OnboardingGuide(project_root)

    # 如果有命令行参数，直接执行
    if len(sys.argv) > 2:
        command = sys.argv[2:]
        if command[0] == 'progress':
            guide.show_progress()
        elif command[0] == 'verify':
            guide.auto_verify_environment()
        elif command[0] == 'start' and len(command) > 1:
            guide.start_phase(command[1])
        else:
            print(f"❌ 未知命令: {' '.join(command)}")
    else:
        # 进入交互模式
        guide.interactive_mode()

if __name__ == "__main__":
    main()