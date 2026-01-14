# Automated UI Test Case Generator - User Guide

## 📚 Table of Contents
1. [Installation](#installation)
2. [Quick Start](#quick-start)
3. [Usage Examples](#usage-examples)
4. [Understanding the Output](#understanding-the-output)
5. [Customization Guide](#customization-guide)
6. [Best Practices](#best-practices)
7. [Troubleshooting](#troubleshooting)

---

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Setup Steps

1. **Clone or navigate to the project directory:**
```bash
cd d:/learn/selenium/Qa
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Install Playwright browsers (for URL analysis):**
```bash
playwright install chromium
```

---

## ⚡ Quick Start

### Run the Demo
```bash
python demo.py
```

This will:
- Analyze the sample login page
- Generate test cases
- Create Excel output
- Show Playwright script samples

### Analyze Your First Page

**Option 1: Analyze a Live URL**
```bash
python main.py --url https://example.com/login
```

**Option 2: Analyze HTML Snapshot**
```bash
python main.py --html path/to/your/page.html
```

---

## 📖 Usage Examples

### Example 1: Basic URL Analysis
```bash
python main.py --url https://example.com/login
```

**Output:**
- `manual_test_cases_YYYYMMDD_HHMMSS.xlsx` - Manual test cases
- `playwright_tests_YYYYMMDD_HHMMSS.spec.js` - Automated tests
- `analysis_report_YYYYMMDD_HHMMSS.json` - DOM analysis
- `summary_report_YYYYMMDD_HHMMSS.md` - Summary report

### Example 2: Generate Python Playwright Scripts
```bash
python main.py --url https://example.com --language python
```

### Example 3: Custom Output Directory
```bash
python main.py --url https://example.com --output ./my-test-cases
```

### Example 4: With User Journey
```bash
python main.py --url https://example.com --journey "login,dashboard,profile,logout"
```

### Example 5: Analyze HTML Snapshot
```bash
python main.py --html examples/sample_login.html --language python
```

---

## 📊 Understanding the Output

### 1. Manual Test Cases (Excel)

**File:** `manual_test_cases_YYYYMMDD_HHMMSS.xlsx`

**Columns:**
- **Test Case ID**: Unique identifier (e.g., TC_001, SMOKE_001)
- **Title**: Descriptive test case name
- **Preconditions**: What must be true before executing
- **Steps**: Numbered list of actions to perform
- **Expected Result**: What should happen
- **Priority**: Critical, High, Medium, Low (color-coded)
- **Type**: Positive, Negative, Edge Case, Smoke (color-coded)
- **Tags**: Searchable keywords

**Features:**
- ✅ Color-coded priorities (Red=Critical, Orange=High, Yellow=Medium, Green=Low)
- ✅ Color-coded test types
- ✅ Auto-filter enabled
- ✅ Frozen header row
- ✅ Optimized column widths

### 2. Playwright Test Scripts

**JavaScript File:** `playwright_tests_YYYYMMDD_HHMMSS.spec.js`

**Features:**
- ✅ Ready-to-run Playwright tests
- ✅ Multiple selector strategies (fallback logic)
- ✅ Helper functions for common actions
- ✅ Basic assertions included
- ✅ Comments explaining each step

**Python File:** `playwright_tests_YYYYMMDD_HHMMSS.py`

**Features:**
- ✅ Pytest-compatible test functions
- ✅ Type hints included
- ✅ Page fixture usage
- ✅ Reusable helper functions

### 3. Analysis Report (JSON)

**File:** `analysis_report_YYYYMMDD_HHMMSS.json`

**Contains:**
- Complete DOM analysis
- All detected elements with attributes
- Form structures
- Navigation links
- Inferred validations
- Element selectors

### 4. Summary Report (Markdown)

**File:** `summary_report_YYYYMMDD_HHMMSS.md`

**Contains:**
- Analysis overview
- Element breakdown
- Test case summary
- Recommendations
- Next steps

### 5. Analysis Summary (Excel)

**File:** `analysis_summary_YYYYMMDD_HHMMSS.xlsx`

**Sheets:**
- **Analysis Summary**: High-level metrics
- **Element Breakdown**: Count by element type
- **Forms Detail**: Form-specific analysis

---

## 🎨 Customization Guide

### Modify Test Case Generation

**File:** `src/generator/test_case_generator.py`

**Add Custom Test Types:**
```python
# In TestCaseGenerator class
def _generate_custom_test(self, form_name, fields):
    test_case = TestCase(
        test_id=self._generate_test_id("CUSTOM"),
        title=f"Custom test for {form_name}",
        # ... your logic
    )
    self.test_cases.append(test_case)
```

### Customize Playwright Scripts

**File:** `src/generator/playwright_generator.py`

**Modify Template:**
```python
# Edit the Jinja2 template in _generate_javascript() or _generate_python()
template = Template('''
    // Your custom template
''')
```

### Add New Selectors

**File:** `src/analyzer/dom_analyzer.py`

**In ElementInfo._generate_selector():**
```python
# Add custom selector strategy
if 'custom-attr' in self.attributes:
    selectors['custom'] = f"[custom-attr='{self.attributes['custom-attr']}']"
```

### Customize Excel Formatting

**File:** `src/exporter/excel_exporter.py`

**Modify colors, fonts, or add new sheets:**
```python
# In _create_formatted_excel()
header_fill = PatternFill(start_color="YOUR_COLOR", ...)
```

---

## 🎯 Best Practices

### 1. **Analyzing Web Pages**

✅ **DO:**
- Wait for page to fully load before analysis
- Use HTML snapshots for consistent results
- Analyze one page/flow at a time
- Review generated selectors for stability

❌ **DON'T:**
- Analyze dynamic SPAs without waiting for content
- Mix multiple unrelated pages in one analysis
- Rely solely on auto-generated tests without review

### 2. **Test Case Review**

✅ **DO:**
- Review all Critical and High priority tests
- Customize test data for your application
- Add application-specific assertions
- Group related test cases

❌ **DON'T:**
- Run generated tests without review
- Use generic test data in production
- Skip negative test cases

### 3. **Playwright Scripts**

✅ **DO:**
- Update selectors if page structure changes
- Add explicit waits for dynamic content
- Implement proper error handling
- Use Page Object Model for complex apps

❌ **DON'T:**
- Use brittle XPath selectors
- Hard-code sensitive data
- Skip setup/teardown steps

### 4. **Maintenance**

✅ **DO:**
- Re-generate tests when UI changes significantly
- Keep test data separate from test logic
- Version control your test cases
- Document custom modifications

❌ **DON'T:**
- Manually edit generated files without tracking changes
- Let tests become outdated

---

## 🔧 Troubleshooting

### Issue: "Module not found" errors

**Solution:**
```bash
# Ensure you're in the project root
cd d:/learn/selenium/Qa

# Reinstall dependencies
pip install -r requirements.txt
```

### Issue: Playwright browser not found

**Solution:**
```bash
playwright install chromium
```

### Issue: No elements detected

**Possible causes:**
- Page requires JavaScript to render (use `--url` instead of `--html`)
- Page is behind authentication
- Page content is dynamically loaded

**Solution:**
- For authenticated pages, save HTML after login
- Add wait time for dynamic content
- Use browser DevTools to verify HTML structure

### Issue: Generated selectors don't work

**Solution:**
1. Check if elements have stable IDs or data-testid attributes
2. Review the `analysis_report.json` for available selectors
3. Manually update selectors in generated scripts
4. Consider adding data-testid attributes to your application

### Issue: Too many/too few test cases

**Solution:**
Customize `src/generator/test_case_generator.py`:
```python
# Limit button tests
for button in buttons[:5]:  # Change this number

# Skip certain element types
if element_type in ['hidden', 'submit']:
    continue
```

### Issue: Excel file formatting issues

**Solution:**
```bash
# Ensure openpyxl is installed
pip install --upgrade openpyxl
```

---

## 📞 Support & Contribution

### Getting Help
1. Check this guide first
2. Review example files in `examples/`
3. Run `python demo.py` to verify setup
4. Check the analysis report JSON for insights

### Extending the Tool

**Add new features:**
1. Create new modules in `src/`
2. Update `main.py` to integrate
3. Add examples and documentation
4. Test with various page types

**Common extensions:**
- API test generation
- Visual regression testing
- Performance test scenarios
- Accessibility checks
- Security test cases

---

## 🎓 Advanced Usage

### Programmatic Usage

```python
from src.analyzer.dom_analyzer import DOMAnalyzer
from src.generator.test_case_generator import TestCaseGenerator
from src.exporter.excel_exporter import ExcelExporter

# Analyze
analyzer = DOMAnalyzer()
analysis = analyzer.analyze_url("https://example.com")

# Generate
generator = TestCaseGenerator(analysis)
test_cases = generator.generate_all_test_cases()

# Export
exporter = ExcelExporter()
exporter.export_test_cases(test_cases, "my_tests.xlsx")
```

### Batch Processing

```python
urls = [
    "https://example.com/login",
    "https://example.com/register",
    "https://example.com/checkout"
]

for url in urls:
    app = TestCaseGeneratorApp(output_dir=f"./output/{url.split('/')[-1]}")
    app.run(url=url)
```

---

## 📝 License & Credits

This tool is designed for QA automation engineers to accelerate test case creation and improve test coverage.

**Technologies Used:**
- Playwright - Browser automation
- BeautifulSoup - HTML parsing
- openpyxl - Excel generation
- Jinja2 - Template engine
- pandas - Data manipulation

---

**Happy Testing! 🚀**
