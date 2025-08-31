# Drive2iCloud Development Tasks
# Install just: brew install just

# Default recipe (shows available commands)
default:
    @just --list

# Install dependencies
install:
    source venv/bin/activate && pip install -r requirements.txt

# Run the application
run:
    source venv/bin/activate && python -m drive2icloud

# Development mode
dev: run

# Clean cache files
clean:
    find . -type d -name "__pycache__" -exec rm -rf {} +
    find . -type f -name "*.pyc" -delete
    find . -type f -name "*.pyo" -delete
    find . -type f -name "*.pyd" -delete
    find . -type d -name "*.egg-info" -exec rm -rf {} +
    find . -type d -name ".pytest_cache" -exec rm -rf {} +
    find . -type d -name ".coverage" -exec rm -rf {} +

# Run tests
test:
    source venv/bin/activate && python -m pytest

# Run linter
lint:
    source venv/bin/activate && python -m flake8 drive2icloud

# Format code
format:
    source venv/bin/activate && python -m black drive2icloud
    source venv/bin/activate && python -m isort drive2icloud

# Start Python shell
shell:
    source venv/bin/activate && python

# Run theme demo
demo:
    source venv/bin/activate && python theme_demo.py

# Setup development environment
setup: install
    @echo "Development environment setup complete!"

# Full clean and reinstall
reset: clean
    rm -rf venv
    python3 -m venv venv
    @just install
