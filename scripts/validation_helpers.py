#!/usr/bin/env python3
"""
验证辅助工具
提供各种自动化验证功能
"""

import os
import re
import json
import subprocess
import requests
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
import time

@dataclass
class ValidationResult:
    success: bool
    message: str
    details: Optional[Dict] = None
    suggestions: Optional[List[str]] = None

class ProjectValidator:
    """项目验证器"""

    def __init__(self, project_root: str = "."):
        self.project_root = Path(project_root)

    def validate_project_structure(self) -> ValidationResult:
        """验证项目结构"""
        findings = {
            "project_type": None,
            "main_files": [],
            "config_files": [],
            "doc_files": [],
            "build_files": []
        }

        # 检测项目类型
        type_indicators = {
            "Node.js": ["package.json", "node_modules"],
            "Python": ["requirements.txt", "setup.py", "pyproject.toml", "__pycache__"],
            "Java": ["pom.xml", "build.gradle", "src/main/java"],
            "C#": ["*.csproj", "*.sln", "bin", "obj"],
            "Go": ["go.mod", "go.sum", "main.go"],
            "Rust": ["Cargo.toml", "Cargo.lock", "src"],
            "PHP": ["composer.json", "vendor"],
            "Ruby": ["Gemfile", "Gemfile.lock"],
        }

        detected_types = []
        for proj_type, indicators in type_indicators.items():
            if any(self._file_exists(indicator) for indicator in indicators):
                detected_types.append(proj_type)

        if detected_types:
            findings["project_type"] = detected_types[0]  # 取第一个匹配的

        # 收集各类文件
        main_files = ["README.md", "LICENSE", "CHANGELOG.md"]
        findings["main_files"] = [f for f in main_files if self._file_exists(f)]

        config_patterns = ["*.config", "*.conf", "*.ini", "*.yaml", "*.yml", "*.json", ".env*"]
        findings["config_files"] = self._find_files_by_patterns(config_patterns)

        doc_patterns = ["docs/*", "documentation/*", "*.md"]
        findings["doc_files"] = self._find_files_by_patterns(doc_patterns)

        build_patterns = ["Dockerfile", "docker-compose.yml", "Makefile", "*.sh"]
        findings["build_files"] = self._find_files_by_patterns(build_patterns)

        # 评估结果
        if not findings["project_type"]:
            return ValidationResult(
                False,
                "无法识别项目类型",
                findings,
                ["检查是否缺少关键配置文件", "确认项目是否完整clone"]
            )

        if not findings["main_files"]:
            return ValidationResult(
                False,
                "缺少基础文档文件",
                findings,
                ["添加README.md文件", "检查是否在正确的项目根目录"]
            )

        return ValidationResult(
            True,
            f"项目结构正常，识别为{findings['project_type']}项目",
            findings
        )

    def validate_dependencies(self) -> ValidationResult:
        """验证依赖安装"""
        findings = {"installed": [], "missing": [], "errors": []}

        # 根据项目类型检查依赖
        if self._file_exists("package.json"):
            result = self._check_npm_dependencies()
            findings.update(result)
        elif self._file_exists("requirements.txt"):
            result = self._check_pip_dependencies()
            findings.update(result)
        elif self._file_exists("pom.xml"):
            result = self._check_maven_dependencies()
            findings.update(result)
        elif self._file_exists("go.mod"):
            result = self._check_go_dependencies()
            findings.update(result)
        else:
            return ValidationResult(
                False,
                "未找到依赖管理文件",
                findings,
                ["检查项目类型", "查看README中的安装说明"]
            )

        success = len(findings["missing"]) == 0 and len(findings["errors"]) == 0
        message = "依赖验证通过" if success else f"发现{len(findings['missing'])}个缺失依赖"

        return ValidationResult(success, message, findings)

    def validate_configuration(self) -> ValidationResult:
        """验证配置文件"""
        findings = {"config_files": [], "issues": [], "env_vars": []}

        # 查找配置文件
        config_files = self._find_config_files()
        findings["config_files"] = config_files

        # 检查每个配置文件
        for config_file in config_files:
            try:
                issues = self._validate_config_file(config_file)
                findings["issues"].extend(issues)
            except Exception as e:
                findings["issues"].append({
                    "file": str(config_file),
                    "error": str(e),
                    "type": "parse_error"
                })

        # 检查环境变量
        env_vars = self._find_required_env_vars()
        findings["env_vars"] = env_vars

        success = len(findings["issues"]) == 0
        message = "配置验证通过" if success else f"发现{len(findings['issues'])}个配置问题"

        return ValidationResult(success, message, findings)

    def validate_services(self) -> ValidationResult:
        """验证外部服务连接"""
        findings = {"services": [], "accessible": [], "failed": []}

        # 从配置中提取服务地址
        services = self._extract_service_endpoints()
        findings["services"] = services

        # 测试每个服务
        for service in services:
            try:
                if self._test_service_connection(service):
                    findings["accessible"].append(service)
                else:
                    findings["failed"].append(service)
            except Exception as e:
                findings["failed"].append({**service, "error": str(e)})

        success = len(findings["failed"]) == 0
        message = "服务连接验证通过" if success else f"有{len(findings['failed'])}个服务连接失败"

        return ValidationResult(success, message, findings)

    def validate_startup(self) -> ValidationResult:
        """验证项目启动"""
        findings = {"startup_commands": [], "logs": [], "status": None}

        # 查找启动命令
        startup_commands = self._find_startup_commands()
        findings["startup_commands"] = startup_commands

        if not startup_commands:
            return ValidationResult(
                False,
                "未找到启动命令",
                findings,
                ["查看README.md中的启动说明", "检查package.json中的scripts", "查找启动脚本文件"]
            )

        # 尝试启动项目
        for command in startup_commands[:1]:  # 只测试第一个命令
            try:
                result = self._test_startup(command)
                findings["logs"].append(result)
                if result["success"]:
                    findings["status"] = "success"
                    break
                else:
                    findings["status"] = "failed"
            except Exception as e:
                findings["logs"].append({
                    "command": command,
                    "error": str(e),
                    "success": False
                })
                findings["status"] = "error"

        success = findings["status"] == "success"
        message = "项目启动验证通过" if success else "项目启动失败"

        return ValidationResult(success, message, findings)

    # 辅助方法
    def _file_exists(self, path_pattern: str) -> bool:
        """检查文件是否存在（支持通配符）"""
        if "*" in path_pattern:
            return len(list(self.project_root.glob(path_pattern))) > 0
        else:
            return (self.project_root / path_pattern).exists()

    def _find_files_by_patterns(self, patterns: List[str]) -> List[str]:
        """根据模式查找文件"""
        files = []
        for pattern in patterns:
            files.extend([str(p.relative_to(self.project_root)) for p in self.project_root.glob(pattern)])
        return files

    def _check_npm_dependencies(self) -> Dict:
        """检查NPM依赖"""
        result = {"type": "npm", "installed": [], "missing": [], "errors": []}

        try:
            # 检查node_modules是否存在
            if not (self.project_root / "node_modules").exists():
                result["missing"].append("node_modules目录不存在，需要运行npm install")
                return result

            # 运行npm list检查依赖
            cmd_result = subprocess.run(
                ["npm", "list", "--depth=0"],
                cwd=self.project_root,
                capture_output=True,
                text=True
            )

            if cmd_result.returncode == 0:
                result["installed"] = ["依赖安装正常"]
            else:
                result["errors"].append(f"npm list错误: {cmd_result.stderr}")

        except Exception as e:
            result["errors"].append(f"检查NPM依赖失败: {e}")

        return result

    def _check_pip_dependencies(self) -> Dict:
        """检查Python依赖"""
        result = {"type": "pip", "installed": [], "missing": [], "errors": []}

        try:
            # 读取requirements.txt
            req_file = self.project_root / "requirements.txt"
            if req_file.exists():
                with open(req_file) as f:
                    requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]

                # 检查每个依赖
                for req in requirements:
                    package_name = re.split('[>=<]', req)[0].strip()
                    try:
                        subprocess.check_output(["python", "-c", f"import {package_name}"])
                        result["installed"].append(package_name)
                    except subprocess.CalledProcessError:
                        result["missing"].append(package_name)

        except Exception as e:
            result["errors"].append(f"检查Python依赖失败: {e}")

        return result

    def _check_maven_dependencies(self) -> Dict:
        """检查Maven依赖"""
        result = {"type": "maven", "installed": [], "missing": [], "errors": []}

        try:
            cmd_result = subprocess.run(
                ["mvn", "dependency:tree"],
                cwd=self.project_root,
                capture_output=True,
                text=True
            )

            if cmd_result.returncode == 0:
                result["installed"] = ["Maven依赖正常"]
            else:
                result["errors"].append(f"Maven依赖检查失败: {cmd_result.stderr}")

        except Exception as e:
            result["errors"].append(f"检查Maven依赖失败: {e}")

        return result

    def _check_go_dependencies(self) -> Dict:
        """检查Go依赖"""
        result = {"type": "go", "installed": [], "missing": [], "errors": []}

        try:
            cmd_result = subprocess.run(
                ["go", "mod", "verify"],
                cwd=self.project_root,
                capture_output=True,
                text=True
            )

            if cmd_result.returncode == 0:
                result["installed"] = ["Go模块验证通过"]
            else:
                result["errors"].append(f"Go模块验证失败: {cmd_result.stderr}")

        except Exception as e:
            result["errors"].append(f"检查Go依赖失败: {e}")

        return result

    def _find_config_files(self) -> List[Path]:
        """查找配置文件"""
        config_patterns = [
            "*.json", "*.yaml", "*.yml", "*.toml", "*.ini", "*.conf",
            ".env*", "config/*", "configs/*"
        ]

        config_files = []
        for pattern in config_patterns:
            config_files.extend(self.project_root.glob(pattern))

        # 过滤掉一些非配置文件
        excluded = ["package.json", "package-lock.json", "tsconfig.json"]
        return [f for f in config_files if f.name not in excluded]

    def _validate_config_file(self, config_file: Path) -> List[Dict]:
        """验证单个配置文件"""
        issues = []

        try:
            content = config_file.read_text()

            # JSON文件验证
            if config_file.suffix == '.json':
                try:
                    json.loads(content)
                except json.JSONDecodeError as e:
                    issues.append({
                        "file": str(config_file),
                        "type": "json_syntax",
                        "message": f"JSON语法错误: {e}"
                    })

            # 检查敏感信息
            sensitive_patterns = [
                r'password\s*[:=]\s*["\']?[^"\'\s]+',
                r'secret\s*[:=]\s*["\']?[^"\'\s]+',
                r'key\s*[:=]\s*["\']?[^"\'\s]+',
                r'token\s*[:=]\s*["\']?[^"\'\s]+'
            ]

            for pattern in sensitive_patterns:
                if re.search(pattern, content, re.IGNORECASE):
                    issues.append({
                        "file": str(config_file),
                        "type": "security",
                        "message": "配置文件可能包含敏感信息"
                    })
                    break

        except Exception as e:
            issues.append({
                "file": str(config_file),
                "type": "read_error",
                "message": f"读取文件失败: {e}"
            })

        return issues

    def _find_required_env_vars(self) -> List[Dict]:
        """查找必需的环境变量"""
        env_vars = []

        # 搜索代码中的环境变量使用
        code_files = list(self.project_root.rglob("*.py")) + \
                    list(self.project_root.rglob("*.js")) + \
                    list(self.project_root.rglob("*.java"))

        env_pattern = r'(?:process\.env\.|os\.environ\.|System\.getenv\()\[?\s*["\']([^"\']+)["\']'

        for code_file in code_files:
            try:
                content = code_file.read_text()
                matches = re.findall(env_pattern, content)
                for match in matches:
                    if match not in [v["name"] for v in env_vars]:
                        env_vars.append({
                            "name": match,
                            "file": str(code_file),
                            "set": match in os.environ
                        })
            except Exception:
                continue

        return env_vars

    def _extract_service_endpoints(self) -> List[Dict]:
        """从配置中提取服务端点"""
        services = []

        # 查找配置文件中的URL
        config_files = self._find_config_files()
        url_patterns = [
            r'https?://[^\s"\']+',
            r'jdbc:[^\s"\']+',
            r'redis://[^\s"\']+',
            r'mongodb://[^\s"\']+'
        ]

        for config_file in config_files:
            try:
                content = config_file.read_text()
                for pattern in url_patterns:
                    matches = re.findall(pattern, content)
                    for match in matches:
                        services.append({
                            "url": match,
                            "type": self._identify_service_type(match),
                            "source": str(config_file)
                        })
            except Exception:
                continue

        return services

    def _identify_service_type(self, url: str) -> str:
        """识别服务类型"""
        if url.startswith('http'):
            return 'http'
        elif 'jdbc:' in url:
            return 'database'
        elif 'redis://' in url:
            return 'redis'
        elif 'mongodb://' in url:
            return 'mongodb'
        else:
            return 'unknown'

    def _test_service_connection(self, service: Dict) -> bool:
        """测试服务连接"""
        url = service["url"]
        service_type = service["type"]

        try:
            if service_type == 'http':
                response = requests.get(url, timeout=5)
                return response.status_code < 500
            # 其他类型的连接测试可以在这里添加
            return True
        except Exception:
            return False

    def _find_startup_commands(self) -> List[str]:
        """查找启动命令"""
        commands = []

        # 检查package.json中的scripts
        package_json = self.project_root / "package.json"
        if package_json.exists():
            try:
                with open(package_json) as f:
                    data = json.load(f)
                    scripts = data.get("scripts", {})
                    for script_name in ["start", "dev", "serve"]:
                        if script_name in scripts:
                            commands.append(f"npm run {script_name}")
            except Exception:
                pass

        # 检查启动脚本
        script_files = ["start.sh", "run.sh", "dev.sh"]
        for script in script_files:
            if (self.project_root / script).exists():
                commands.append(f"./{script}")

        # 检查常见的启动命令
        common_commands = [
            "python manage.py runserver",
            "python app.py",
            "java -jar target/*.jar",
            "go run main.go"
        ]
        commands.extend(common_commands)

        return commands

    def _test_startup(self, command: str) -> Dict:
        """测试启动命令"""
        result = {"command": command, "success": False, "logs": []}

        try:
            # 启动进程
            process = subprocess.Popen(
                command.split(),
                cwd=self.project_root,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )

            # 等待几秒钟收集日志
            time.sleep(5)

            # 检查进程是否还在运行
            if process.poll() is None:
                result["success"] = True
                result["logs"].append("进程启动成功")
                process.terminate()  # 终止测试进程
            else:
                stdout, stderr = process.communicate()
                result["logs"].append(f"进程退出，返回码: {process.returncode}")
                if stdout:
                    result["logs"].append(f"stdout: {stdout[:500]}")
                if stderr:
                    result["logs"].append(f"stderr: {stderr[:500]}")

        except Exception as e:
            result["logs"].append(f"启动失败: {e}")

        return result

def main():
    """命令行入口"""
    import sys

    if len(sys.argv) > 1:
        project_root = sys.argv[1]
    else:
        project_root = "."

    validator = ProjectValidator(project_root)

    print("🔍 项目验证开始...")
    print("=" * 50)

    validations = [
        ("项目结构", validator.validate_project_structure),
        ("依赖安装", validator.validate_dependencies),
        ("配置文件", validator.validate_configuration),
        ("外部服务", validator.validate_services),
        ("项目启动", validator.validate_startup),
    ]

    all_success = True
    for name, validation_func in validations:
        print(f"\n📋 验证 {name}...")
        result = validation_func()

        status = "✅" if result.success else "❌"
        print(f"{status} {result.message}")

        if result.details:
            print("📊 详细信息:")
            for key, value in result.details.items():
                if isinstance(value, list) and value:
                    print(f"  {key}: {len(value)} 项")
                elif value:
                    print(f"  {key}: {value}")

        if result.suggestions:
            print("💡 建议:")
            for suggestion in result.suggestions:
                print(f"  - {suggestion}")

        if not result.success:
            all_success = False

    print("\n" + "=" * 50)
    if all_success:
        print("🎉 所有验证通过！项目环境配置正确。")
    else:
        print("⚠️  部分验证失败，请根据上述建议进行修复。")

if __name__ == "__main__":
    main()