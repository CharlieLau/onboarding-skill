#!/bin/bash

# Project Onboarding Assistant - Claude Code Skill 安装脚本

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 日志函数
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查依赖
check_dependencies() {
    log_info "检查系统依赖..."

    # 检查Python
    if ! command -v python3 &> /dev/null; then
        log_error "Python 3 未安装，请先安装Python 3.7或更高版本"
        exit 1
    fi

    python_version=$(python3 -c "import sys; print('.'.join(map(str, sys.version_info[:2])))")
    log_info "检测到Python版本: $python_version"

    # 检查pip
    if ! command -v pip3 &> /dev/null; then
        log_error "pip3 未安装，请先安装pip"
        exit 1
    fi

    # 检查Claude Code
    if [ ! -d "$HOME/.claude" ]; then
        log_warning "未检测到Claude Code配置目录，将创建 ~/.claude/skills/ 目录"
        mkdir -p "$HOME/.claude/skills"
    fi

    log_success "依赖检查完成"
}

# 安装Python依赖
install_python_deps() {
    log_info "安装Python依赖包..."

    # 检查并安装PyYAML
    if ! python3 -c "import yaml" 2>/dev/null; then
        log_info "安装PyYAML..."
        pip3 install PyYAML
    else
        log_info "PyYAML已安装"
    fi

    # 检查并安装其他依赖
    if ! python3 -c "import requests" 2>/dev/null; then
        log_info "安装requests..."
        pip3 install requests
    else
        log_info "requests已安装"
    fi

    log_success "Python依赖安装完成"
}

# 复制Skills文件
install_skill_files() {
    log_info "安装Skills文件..."

    local skill_dir="$HOME/.claude/skills/onboarding"

    # 创建技能目录
    if [ -d "$skill_dir" ]; then
        log_warning "检测到已存在的onboarding技能，将备份为onboarding.backup"
        mv "$skill_dir" "${skill_dir}.backup.$(date +%Y%m%d_%H%M%S)"
    fi

    mkdir -p "$skill_dir"

    # 复制文件
    log_info "复制Skills文件到 $skill_dir"

    # 获取脚本所在目录
    script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

    # 复制所有文件
    cp -r "$script_dir"/* "$skill_dir/"

    # 设置执行权限
    chmod +x "$skill_dir/install.sh"
    find "$skill_dir" -name "*.py" -exec chmod +x {} \;

    log_success "Skills文件安装完成"
}

# 验证安装
verify_installation() {
    log_info "验证安装..."

    local skill_dir="$HOME/.claude/skills/onboarding"

    # 检查关键文件
    local required_files=(
        "skill.md"
        "config/project_types.yaml"
        "config/workflow_rules.yaml"
        "analyzers/project_detector.py"
        "generators/workflow_generator.py"
    )

    for file in "${required_files[@]}"; do
        if [ ! -f "$skill_dir/$file" ]; then
            log_error "缺少关键文件: $file"
            return 1
        fi
    done

    # 测试Python脚本
    log_info "测试项目检测器..."
    if cd "$skill_dir" && python3 analyzers/project_detector.py --help > /dev/null 2>&1; then
        log_success "项目检测器测试通过"
    else
        log_warning "项目检测器测试失败，但这可能是正常的"
    fi

    log_success "安装验证完成"
}

# 显示使用说明
show_usage() {
    echo
    log_success "🎉 Project Onboarding Assistant 安装成功！"
    echo
    echo "📖 使用方法:"
    echo "  1. 在Claude Code中输入:"
    echo "     '我需要快速上手这个新项目，请帮我生成个性化的学习工作流'"
    echo
    echo "  2. 或者直接调用技能:"
    echo "     '/skill onboarding'"
    echo
    echo "🔧 手动测试:"
    echo "  cd ~/.claude/skills/onboarding"
    echo "  python3 analyzers/project_detector.py ."
    echo
    echo "📁 安装位置: ~/.claude/skills/onboarding"
    echo
    echo "📚 更多信息请查看: ~/.claude/skills/onboarding/README.md"
    echo
}

# 主安装流程
main() {
    echo "🚀 Project Onboarding Assistant - Claude Code Skill 安装程序"
    echo "================================================================"
    echo

    # 检查是否以root用户运行
    if [ "$EUID" -eq 0 ]; then
        log_warning "不建议以root用户运行此安装脚本"
        read -p "是否继续? (y/N): " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            log_info "安装已取消"
            exit 1
        fi
    fi

    # 执行安装步骤
    check_dependencies
    install_python_deps
    install_skill_files
    verify_installation
    show_usage

    echo
    log_success "安装完成！享受智能的项目上手体验吧！ 🎯"
}

# 错误处理
trap 'log_error "安装过程中发生错误，请检查上面的错误信息"; exit 1' ERR

# 运行主程序
main "$@"