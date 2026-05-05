# Contributing to PDFPilot 🎉

First of all, thank you for your interest in contributing to PDFPilot! Your contributions make this project better for everyone.

## 📋 How to Contribute

### Reporting Bugs 🐛

1. Check if the bug has already been reported in [Issues](https://github.com/gitstq/PDFPilot/issues)
2. If not, create a new issue with:
   - A clear title and description
   - Steps to reproduce the bug
   - Expected vs actual behavior
   - Your environment (OS, Python version, backend)
   - Sample PDF file if applicable

### Suggesting Features 💡

1. Open an issue with the `[Feature Request]` label
2. Describe the feature and its use case
3. Explain why it would be useful for other users

### Submitting Pull Requests 🔀

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Write your code with clear comments
4. Add tests for new functionality
5. Ensure all tests pass: `python -m pytest tests/`
6. Commit with conventional commits: `git commit -m "feat: add your feature"`
7. Push to your fork: `git push origin feature/your-feature-name`
8. Create a Pull Request

### Commit Message Convention 📝

We follow the [Conventional Commits](https://www.conventionalcommits.org/) specification:

- `feat:` New features
- `fix:` Bug fixes
- `docs:` Documentation changes
- `style:` Code style changes (formatting, etc.)
- `refactor:` Code refactoring
- `test:` Adding or updating tests
- `chore:` Build process or auxiliary tool changes

### Code Style 🎨

- Follow PEP 8 guidelines
- Use meaningful variable and function names
- Add docstrings to all public functions and classes
- Keep functions focused and small
- Add type hints where possible

## 🧪 Development Setup

```bash
# Clone the repository
git clone https://github.com/gitstq/PDFPilot.git
cd PDFPilot

# Install in development mode with all dependencies
pip install -e ".[full]"

# Run tests
python -m pytest tests/

# Run CLI in development mode
python -m pdfpilot --help
```

## 📜 License

By contributing to PDFPilot, you agree that your contributions will be licensed under the MIT License.
