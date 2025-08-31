# Drive2iCloud Development Commands
.PHONY: help install run dev clean test lint format

# Default target
help:
	@echo "Available commands:"
	@echo "  install    - Install dependencies"
	@echo "  run        - Run the application"
	@echo "  dev        - Run in development mode"
	@echo "  clean      - Clean cache files"
	@echo "  test       - Run tests"
	@echo "  lint       - Run linter"
	@echo "  format     - Format code"
	@echo "  shell      - Start Python shell with venv"
	@echo "  demo       - Run theme demo"

# Install dependencies
install:
	source venv/bin/activate && pip install -r requirements.txt

# Run the application
run:
	source venv/bin/activate && python -m drive2icloud

# Development mode (with auto-restart if you add it later)
dev:
	source venv/bin/activate && python -m drive2icloud

# Clean cache files
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.pyd" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".coverage" -exec rm -rf {} +

# Run tests (when you add them)
test:
	source venv/bin/activate && python -m pytest

# Run linter (when you add it)
lint:
	source venv/bin/activate && python -m flake8 drive2icloud

# Format code (when you add black/isort)
format:
	source venv/bin/activate && python -m black drive2icloud
	source venv/bin/activate && python -m isort drive2icloud

# Start Python shell with venv activated
shell:
	source venv/bin/activate && python

# Run theme demo
demo:
	source venv/bin/activate && python theme_demo.py
