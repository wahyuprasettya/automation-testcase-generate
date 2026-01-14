# Automated UI Test Case Generator

## Overview
An intelligent automation system that analyzes web application UI and automatically generates:
- Manual test cases (Excel-compatible format)
- Automated Playwright test scripts (JavaScript/Python)

## Features
- ✅ DOM structure analysis
- ✅ Smart element detection (inputs, buttons, forms, links)
- ✅ Validation rule inference
- ✅ Test case generation (smoke, positive, negative, edge cases)
- ✅ Stable selector generation (id, name, role, data-testid)
- ✅ Excel export for manual test cases
- ✅ Playwright script generation
- ✅ **Login/Authentication support** 🔐 NEW!
- ✅ **Session management** 💾 NEW!
- ✅ **Works with or without Playwright**

## Quick Start

### Without Login (Public Pages)
```bash
# Analyze HTML file (no Playwright needed)
python main.py --html yourpage.html

# Analyze live URL (requires Playwright)
python main.py --url https://example.com
```

### With Login/Authentication 🔐

**Option 1: Save HTML Manual (Easiest)**
```bash
# 1. Login manually in browser
# 2. Save HTML (Ctrl+S)
# 3. Run:
python main.py --html saved_page.html
```

**Option 2: Automatic Login**
```bash
python main_login.py \
    --login-url https://example.com/login \
    --target-url https://example.com/dashboard \
    --username your_username \
    --password your_password
```

**Option 3: Session Management**
```bash
# Save session once
python main_login.py --save-session \
    --login-url https://example.com/login \
    --username user --password pass

# Use session multiple times
python main_login.py \
    --use-session session_cookies.json \
    --target-url https://example.com/page
```

## Architecture
```
ui-test-generator/
├── src/
│   ├── analyzer/          # DOM analysis engine
│   ├── generator/         # Test case generation
│   ├── exporter/          # Output formatters
│   └── utils/             # Helper functions (login handler)
├── output/                # Generated test cases
├── examples/              # Sample inputs/outputs
├── main.py                # Main CLI (no login)
└── main_login.py          # CLI with login support
```

## Output
- `manual_test_cases.xlsx` - Manual test case table
- `playwright_tests.spec.js` - Automated Playwright scripts
- `analysis_report.json` - Detailed DOM analysis
- `summary_report.md` - Summary and recommendations

## Documentation
- 📖 **GETTING_STARTED.md** - Quick start guide
- 📖 **USER_GUIDE.md** - Comprehensive user guide
- 📖 **PANDUAN_LOGIN.md** - Login guide (Bahasa Indonesia)
- 📖 **PANDUAN_URL.md** - URL vs HTML guide (Bahasa Indonesia)
- 📖 **QUICK_REFERENCE.md** - Quick command reference
- 📖 **PROJECT_OVERVIEW.md** - Technical documentation

## Demo
```bash
# Run demo
python demo.py

# Run URL demo
python demo_url.py
```

## Installation
```bash
# Install dependencies
pip install -r requirements.txt

# Optional: Install Playwright for URL analysis
pip install playwright
playwright install chromium
```

## Examples

### Example 1: Test Login Page
```bash
python main.py --html login.html --output ./login-tests
```

### Example 2: Test with Authentication
```bash
python main_login.py \
    --login-url https://app.com/login \
    --target-url https://app.com/dashboard \
    --username testuser \
    --password testpass \
    --output ./dashboard-tests
```

### Example 3: Generate Python Scripts
```bash
python main.py --html page.html --language python
```

---

**Built with ❤️ for QA Engineers**

*Accelerate your testing, improve your coverage, ship with confidence.*
