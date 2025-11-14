#!/usr/bin/env python3
"""
项目类型检测器
自动分析项目文件结构，识别技术栈和架构模式
"""

import os
import json
import yaml
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
import re

@dataclass
class ProjectAnalysis:
    """项目分析结果"""
    project_type: str
    tech_stack: List[str]
    architecture_pattern: str
    complexity_score: int
    confidence: float
    characteristics: Dict
    learning_focus: List[str]
    potential_risks: List[str]

class ProjectDetector:
    """项目类型检测器"""

    def __init__(self, config_path: str = None):
        if config_path is None:
            config_path = Path(__file__).parent.parent / "config" / "project_types.yaml"

        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)

        self.project_types = self.config['project_types']
        self.complexity_rules = self.config['complexity_assessment']

    def analyze_project(self, project_path: str) -> ProjectAnalysis:
        """分析项目并返回详细信息"""
        project_path = Path(project_path)

        # 收集项目信息
        file_structure = self._scan_file_structure(project_path)
        dependencies = self._extract_dependencies(project_path)
        file_count = self._count_files(project_path)

        # 检测项目类型
        detection_results = self._detect_project_types(file_structure, dependencies)

        # 选择最佳匹配
        best_match = self._select_best_match(detection_results)

        if not best_match:
            return self._create_unknown_project_analysis()

        # 分析复杂度
        complexity = self._assess_complexity(file_structure, dependencies, file_count)

        # 识别架构模式
        architecture = self._identify_architecture_pattern(best_match, file_structure)

        # 评估风险点
        risks = self._identify_risks(best_match, file_structure, complexity)

        return ProjectAnalysis(
            project_type=best_match['type'],
            tech_stack=best_match['tech_stack'],
            architecture_pattern=architecture,
            complexity_score=complexity,
            confidence=best_match['confidence'],
            characteristics=best_match['characteristics'],
            learning_focus=best_match['learning_focus'],
            potential_risks=risks
        )

    def _scan_file_structure(self, project_path: Path) -> Dict:
        """扫描项目文件结构"""
        structure = {
            'files': [],
            'directories': [],
            'config_files': [],
            'source_files': [],
            'test_files': []
        }

        try:
            for root, dirs, files in os.walk(project_path):
                # 跳过隐藏目录和常见的忽略目录
                dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['node_modules', '__pycache__', 'target', 'build', 'dist']]

                rel_root = Path(root).relative_to(project_path)

                for file in files:
                    if file.startswith('.'):
                        continue

                    file_path = rel_root / file
                    structure['files'].append(str(file_path))

                    # 分类文件
                    if self._is_config_file(file):
                        structure['config_files'].append(str(file_path))
                    elif self._is_source_file(file):
                        structure['source_files'].append(str(file_path))
                    elif self._is_test_file(file):
                        structure['test_files'].append(str(file_path))

                for dir_name in dirs:
                    dir_path = rel_root / dir_name
                    structure['directories'].append(str(dir_path))

        except Exception as e:
            print(f"扫描文件结构时出错: {e}")

        return structure

    def _extract_dependencies(self, project_path: Path) -> Dict:
        """提取项目依赖信息"""
        dependencies = {
            'npm': [],
            'pip': [],
            'maven': [],
            'gradle': [],
            'go': [],
            'nuget': [],
            'composer': []
        }

        # NPM dependencies
        package_json = project_path / "package.json"
        if package_json.exists():
            try:
                with open(package_json, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    deps = list(data.get('dependencies', {}).keys())
                    dev_deps = list(data.get('devDependencies', {}).keys())
                    dependencies['npm'] = deps + dev_deps
            except Exception:
                pass

        # Python dependencies
        requirements_txt = project_path / "requirements.txt"
        if requirements_txt.exists():
            try:
                with open(requirements_txt, 'r', encoding='utf-8') as f:
                    deps = []
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith('#'):
                            # 提取包名（去掉版本号）
                            pkg_name = re.split('[>=<]', line)[0].strip()
                            deps.append(pkg_name)
                    dependencies['pip'] = deps
            except Exception:
                pass

        # Maven dependencies
        pom_xml = project_path / "pom.xml"
        if pom_xml.exists():
            try:
                with open(pom_xml, 'r', encoding='utf-8') as f:
                    content = f.read()
                    # 简单的依赖提取（实际应该用XML解析）
                    artifactId_pattern = r'<artifactId>([^<]+)</artifactId>'
                    matches = re.findall(artifactId_pattern, content)
                    dependencies['maven'] = matches
            except Exception:
                pass

        # Go dependencies
        go_mod = project_path / "go.mod"
        if go_mod.exists():
            try:
                with open(go_mod, 'r', encoding='utf-8') as f:
                    content = f.read()
                    # 提取require部分的依赖
                    require_section = re.search(r'require \((.*?)\)', content, re.DOTALL)
                    if require_section:
                        deps = []
                        for line in require_section.group(1).split('\n'):
                            line = line.strip()
                            if line and not line.startswith('//'):
                                parts = line.split()
                                if parts:
                                    deps.append(parts[0])
                        dependencies['go'] = deps
            except Exception:
                pass

        return dependencies

    def _count_files(self, project_path: Path) -> Dict:
        """统计文件数量"""
        counts = {
            'total_files': 0,
            'source_files': 0,
            'config_files': 0,
            'test_files': 0,
            'directories': 0
        }

        try:
            for root, dirs, files in os.walk(project_path):
                # 跳过常见的忽略目录
                dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['node_modules', '__pycache__', 'target', 'build', 'dist']]

                counts['directories'] += len(dirs)

                for file in files:
                    if file.startswith('.'):
                        continue

                    counts['total_files'] += 1

                    if self._is_source_file(file):
                        counts['source_files'] += 1
                    elif self._is_config_file(file):
                        counts['config_files'] += 1
                    elif self._is_test_file(file):
                        counts['test_files'] += 1

        except Exception as e:
            print(f"统计文件时出错: {e}")

        return counts

    def _detect_project_types(self, file_structure: Dict, dependencies: Dict) -> List[Dict]:
        """检测可能的项目类型"""
        results = []

        for category, types in self.project_types.items():
            for type_name, config in types.items():
                score = self._calculate_type_score(config, file_structure, dependencies)

                if score > 0:
                    results.append({
                        'category': category,
                        'type': f"{category}_{type_name}",
                        'name': type_name,
                        'score': score,
                        'confidence': min(score / 100.0, 1.0),
                        'config': config,
                        'tech_stack': self._extract_tech_stack(config, dependencies),
                        'characteristics': self._extract_characteristics(config, file_structure),
                        'learning_focus': config.get('learning_focus', [])
                    })

        return sorted(results, key=lambda x: x['score'], reverse=True)

    def _calculate_type_score(self, type_config: Dict, file_structure: Dict, dependencies: Dict) -> int:
        """计算项目类型匹配分数"""
        score = 0

        # 检查必需文件
        required_files = type_config.get('indicators', {}).get('files', [])
        for file_pattern in required_files:
            if self._file_pattern_exists(file_pattern, file_structure['files']):
                score += 20

        # 检查依赖项
        required_deps = type_config.get('indicators', {}).get('dependencies', [])
        all_deps = []
        for dep_list in dependencies.values():
            all_deps.extend(dep_list)

        for dep in required_deps:
            if any(dep.lower() in d.lower() for d in all_deps):
                score += 15

        # 检查可选依赖项
        optional_deps = type_config.get('indicators', {}).get('optional_dependencies', [])
        for dep in optional_deps:
            if any(dep.lower() in d.lower() for d in all_deps):
                score += 5

        # 检查复杂度因子（目录结构）
        complexity_factors = type_config.get('characteristics', {}).get('complexity_factors', [])
        for factor in complexity_factors:
            if self._directory_pattern_exists(factor, file_structure['directories']):
                score += 10

        return score

    def _file_pattern_exists(self, pattern: str, files: List[str]) -> bool:
        """检查文件模式是否存在"""
        for file in files:
            if pattern in file or file.endswith(pattern.split('/')[-1]):
                return True
        return False

    def _directory_pattern_exists(self, pattern: str, directories: List[str]) -> bool:
        """检查目录模式是否存在"""
        for directory in directories:
            if pattern in directory:
                return True
        return False

    def _select_best_match(self, detection_results: List[Dict]) -> Optional[Dict]:
        """选择最佳匹配的项目类型"""
        if not detection_results:
            return None

        # 选择分数最高的
        best = detection_results[0]

        # 如果分数太低，认为无法确定
        if best['score'] < 30:
            return None

        return best

    def _assess_complexity(self, file_structure: Dict, dependencies: Dict, file_count: Dict) -> int:
        """评估项目复杂度 (0-100)"""
        complexity = 0

        # 基于文件数量
        total_files = file_count['total_files']
        if total_files > 200:
            complexity += 30
        elif total_files > 50:
            complexity += 20
        else:
            complexity += 10

        # 基于依赖数量
        total_deps = sum(len(deps) for deps in dependencies.values())
        if total_deps > 30:
            complexity += 25
        elif total_deps > 10:
            complexity += 15
        else:
            complexity += 5

        # 基于目录结构复杂度
        directories = file_structure['directories']
        if len(directories) > 20:
            complexity += 25
        elif len(directories) > 10:
            complexity += 15
        else:
            complexity += 5

        # 基于配置文件数量
        config_files = len(file_structure['config_files'])
        if config_files > 10:
            complexity += 20
        elif config_files > 5:
            complexity += 10
        else:
            complexity += 5

        return min(complexity, 100)

    def _identify_architecture_pattern(self, project_match: Dict, file_structure: Dict) -> str:
        """识别架构模式"""
        patterns = project_match['config'].get('characteristics', {}).get('architecture_patterns', [])

        if not patterns:
            return "unknown"

        # 根据文件结构进一步确定具体的架构模式
        directories = file_structure['directories']

        # MVC模式检测
        if 'mvc' in patterns:
            mvc_indicators = ['controllers', 'models', 'views']
            if all(any(indicator in d.lower() for d in directories) for indicator in mvc_indicators):
                return "mvc"

        # 微服务模式检测
        if 'microservices' in patterns:
            microservice_indicators = ['services', 'api', 'gateway']
            if any(indicator in d.lower() for d in directories):
                return "microservices"

        # 组件化模式检测
        if 'component-based' in patterns:
            component_indicators = ['components', 'widgets']
            if any(indicator in d.lower() for d in directories):
                return "component-based"

        return patterns[0] if patterns else "unknown"

    def _identify_risks(self, project_match: Dict, file_structure: Dict, complexity: int) -> List[str]:
        """识别潜在风险点"""
        risks = []

        # 复杂度相关风险
        if complexity > 80:
            risks.append("项目复杂度很高，建议分阶段学习")
        elif complexity > 60:
            risks.append("项目复杂度中等，需要充分的准备时间")

        # 依赖相关风险
        if not file_structure['config_files']:
            risks.append("缺少配置文件，可能存在环境搭建困难")

        # 文档相关风险
        readme_exists = any('readme' in f.lower() for f in file_structure['files'])
        if not readme_exists:
            risks.append("缺少README文档，可能缺乏项目说明")

        # 测试相关风险
        if not file_structure['test_files']:
            risks.append("缺少测试文件，代码质量可能需要关注")

        # 项目类型特定风险
        project_type = project_match['type']
        if 'microservices' in project_match.get('config', {}).get('characteristics', {}).get('architecture_patterns', []):
            risks.append("微服务架构，需要理解服务间通信和部署复杂性")

        if project_type.startswith('frontend') and len(file_structure['source_files']) > 100:
            risks.append("前端项目文件较多，需要重点理解组件结构和状态管理")

        return risks

    def _extract_tech_stack(self, config: Dict, dependencies: Dict) -> List[str]:
        """提取技术栈信息"""
        tech_stack = []

        # 从配置中获取主要技术
        main_deps = config.get('indicators', {}).get('dependencies', [])
        tech_stack.extend(main_deps)

        # 从可选依赖中获取使用的技术
        optional_deps = config.get('indicators', {}).get('optional_dependencies', [])
        all_deps = []
        for dep_list in dependencies.values():
            all_deps.extend(dep_list)

        for dep in optional_deps:
            if any(dep.lower() in d.lower() for d in all_deps):
                tech_stack.append(dep)

        return tech_stack

    def _extract_characteristics(self, config: Dict, file_structure: Dict) -> Dict:
        """提取项目特征"""
        characteristics = {}

        complexity_factors = config.get('characteristics', {}).get('complexity_factors', [])
        found_factors = []

        for factor in complexity_factors:
            if self._directory_pattern_exists(factor, file_structure['directories']):
                found_factors.append(factor)

        characteristics['found_complexity_factors'] = found_factors
        characteristics['architecture_patterns'] = config.get('characteristics', {}).get('architecture_patterns', [])

        return characteristics

    def _create_unknown_project_analysis(self) -> ProjectAnalysis:
        """创建未知项目类型的分析结果"""
        return ProjectAnalysis(
            project_type="unknown",
            tech_stack=[],
            architecture_pattern="unknown",
            complexity_score=50,
            confidence=0.0,
            characteristics={},
            learning_focus=["项目结构分析", "技术栈识别", "核心功能理解"],
            potential_risks=["无法自动识别项目类型，需要手动分析"]
        )

    def _is_config_file(self, filename: str) -> bool:
        """判断是否为配置文件"""
        config_extensions = ['.json', '.yaml', '.yml', '.toml', '.ini', '.conf', '.config', '.properties']
        config_names = ['dockerfile', 'makefile', 'package.json', 'requirements.txt', 'pom.xml', 'build.gradle']

        return (any(filename.lower().endswith(ext) for ext in config_extensions) or
                filename.lower() in config_names or
                filename.startswith('.env'))

    def _is_source_file(self, filename: str) -> bool:
        """判断是否为源代码文件"""
        source_extensions = ['.js', '.jsx', '.ts', '.tsx', '.py', '.java', '.go', '.cs', '.php', '.rb', '.cpp', '.c', '.h', '.dart', '.kt', '.swift', '.vue', '.html', '.css', '.scss', '.less']

        return any(filename.lower().endswith(ext) for ext in source_extensions)

    def _is_test_file(self, filename: str) -> bool:
        """判断是否为测试文件"""
        test_patterns = ['test_', '_test.', '.test.', '.spec.', 'tests.', 'spec_']
        test_directories = ['test', 'tests', 'spec', '__tests__']

        return (any(pattern in filename.lower() for pattern in test_patterns) or
                any(test_dir in filename.lower() for test_dir in test_directories))

def main():
    """命令行入口"""
    import sys

    if len(sys.argv) > 1:
        project_path = sys.argv[1]
    else:
        project_path = "."

    detector = ProjectDetector()
    analysis = detector.analyze_project(project_path)

    print("🔍 项目分析结果")
    print("=" * 50)
    print(f"项目类型: {analysis.project_type}")
    print(f"技术栈: {', '.join(analysis.tech_stack)}")
    print(f"架构模式: {analysis.architecture_pattern}")
    print(f"复杂度评分: {analysis.complexity_score}/100")
    print(f"识别置信度: {analysis.confidence:.2%}")

    print(f"\n📚 学习重点:")
    for focus in analysis.learning_focus:
        print(f"  - {focus}")

    if analysis.potential_risks:
        print(f"\n⚠️  潜在风险:")
        for risk in analysis.potential_risks:
            print(f"  - {risk}")

    print(f"\n🔧 项目特征:")
    for key, value in analysis.characteristics.items():
        if isinstance(value, list) and value:
            print(f"  {key}: {', '.join(value)}")
        elif value:
            print(f"  {key}: {value}")

if __name__ == "__main__":
    main()