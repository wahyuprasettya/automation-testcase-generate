"""
Quick Start Demo
Demonstrates how to use the test case generator
"""
from src.analyzer.dom_analyzer import DOMAnalyzer
from src.generator.test_case_generator import TestCaseGenerator
from src.generator.playwright_generator import PlaywrightGenerator
from src.exporter.excel_exporter import ExcelExporter
import json


def demo_with_sample_html():
    """Demo using the sample login HTML"""
    print("=" * 70)
    print("QUICK START DEMO - Sample Login Page")
    print("=" * 70)
    
    # Step 1: Analyze the sample HTML
    print("\n1. Analyzing sample login page...")
    analyzer = DOMAnalyzer()
    
    with open('examples/jefferson city.html', 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    analysis = analyzer.analyze_html(html_content)
    print(f"   ✓ Found {analysis['total_elements']} elements")
    print(f"   ✓ Found {len(analysis['forms'])} form(s)")
    
    # Step 2: Generate test cases
    print("\n2. Generating test cases...")
    generator = TestCaseGenerator(analysis)
    test_cases = generator.generate_all_test_cases()
    print(f"   ✓ Generated {len(test_cases)} test cases")
    
    # Display sample test cases
    print("\n3. Sample Test Cases:")
    for i, tc in enumerate(test_cases[:3], 1):
        print(f"\n   Test Case {i}:")
        print(f"   ID: {tc.test_id}")
        print(f"   Title: {tc.title}")
        print(f"   Type: {tc.test_type.value}")
        print(f"   Priority: {tc.priority.value}")
    
    # Step 3: Generate Playwright script
    print("\n4. Generating Playwright script...")
    playwright_gen = PlaywrightGenerator(language="javascript")
    script = playwright_gen.generate_script(test_cases[:3], analysis, "")
    
    print("\n   Sample Playwright Test:")
    print("   " + "-" * 60)
    print("   " + "\n   ".join(script.split('\n')[:30]))
    print("   ...")
    
    # Step 4: Export to Excel
    print("\n5. Exporting to Excel...")
    exporter = ExcelExporter()
    exporter.export_test_cases(test_cases, "examples/demo_test_cases.xlsx")
    print("   ✓ Excel file created: examples/demo_test_cases.xlsx")
    
    print("\n" + "=" * 70)
    print("DEMO COMPLETE!")
    print("=" * 70)
    print("\nNext steps:")
    print("1. Open examples/demo_test_cases.xlsx to view manual test cases")
    print("2. Run: python main.py --html examples/sample_login.html")
    print("3. Try with a live URL: python main.py --url https://example.com")


def demo_analysis_only():
    """Demo showing just the analysis capabilities"""
    print("\n" + "=" * 70)
    print("ANALYSIS DEMO")
    print("=" * 70)
    
    analyzer = DOMAnalyzer()
    
    # Sample HTML with various elements
    sample_html = """
    <html>
        <body>
            <form id="contact-form">
                <input type="text" name="name" id="name" required placeholder="Full Name">
                <input type="email" name="email" id="email" required>
                <input type="tel" name="phone" id="phone" pattern="[0-9]{10}">
                <textarea name="message" id="message" required minlength="10" maxlength="500"></textarea>
                <select name="subject" id="subject">
                    <option value="general">General Inquiry</option>
                    <option value="support">Support</option>
                    <option value="sales">Sales</option>
                </select>
                <button type="submit">Send Message</button>
            </form>
        </body>
    </html>
    """
    
    analysis = analyzer.analyze_html(sample_html)
    
    print("\nAnalysis Results:")
    print(json.dumps(analysis['summary'], indent=2))
    
    print("\nDetected Elements:")
    for element in analysis['elements']:
        print(f"  - {element['element_type']}: {element['attributes'].get('name', 'N/A')}")
        if element.get('validations'):
            print(f"    Validations: {[v['type'] for v in element['validations']]}")


if __name__ == "__main__":
    # Run the demos
    demo_with_sample_html()
    print("\n\n")
    demo_analysis_only()
