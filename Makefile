.PHONY: help install format lint check test clean dev run

# 默认目标
help:
	@echo "Available commands:"
	@echo "  install    - Install dependencies"
	@echo "  format     - Format code with black and isort"
	@echo "  lint       - Run linting with flake8"
	@echo "  check      - Run type checking with mypy"

# 安装依赖
install:
	uv sync

# 安装开发依赖
dev:
	uv sync

# 格式化代码
format:
	uv run black app/
	uv run isort app/
	@echo "Code formatted successfully!"

# 代码检查
lint:
	uv run flake8 app/

# 格式化和检查（完整检查）
check-all: format lint
	@echo "All checks completed!"
