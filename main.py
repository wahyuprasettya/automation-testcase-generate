"""
Main Application
Orchestrates the entire test case generation process
"""
import argparse
import json
import os
from datetime import datetime
from pathlib import Path

from src.analyzer.dom_analyzer import DOMAnalyzer
from src.generator.test_case_generator import TestCaseGenerator
from src.generator.playwright_generator import PlaywrightGenerator
from src.exporter.excel_exporter import ExcelExporter, MarkdownExporter

# LLM Enhancement (optional)
try:
    from src.utils.llm_enhancer import enhance_with_llm, LLMConfig, LLMEnhancer
    LLM_AVAILABLE = True
except ImportError:
    LLM_AVAILABLE = False


class TestCaseGeneratorApp:
    """Main application orchestrator"""
    
    def __init__(self, output_dir: str = "./output", use_llm: bool = False, llm_provider: str = "gemini"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.analyzer = DOMAnalyzer()
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.use_llm = use_llm and LLM_AVAILABLE
        self.llm_provider = llm_provider
        
    def run(self, url: str = None, html_file: str = None, 
            journey: list = None, language: str = "javascript"):
        """
        Run the complete test case generation process
        
        Args:
            url: Target URL to analyze
            html_file: Path to HTML snapshot file
            journey: List of user journey steps
            language: Programming language for automation (javascript/python)
        """
        print("=" * 70)
        print("🚀 AUTOMATED UI TEST CASE GENERATOR")
        print("=" * 70)
        
        # Step 1: Analyze DOM
        print("\n📊 Step 1: Analyzing DOM Structure...")
        if url:
            print(f"   Target URL: {url}")
            analysis = self.analyzer.analyze_url(url)
        elif html_file:
            print(f"   HTML File: {html_file}")
            with open(html_file, 'r', encoding='utf-8') as f:
                html_content = f.read()
            analysis = self.analyzer.analyze_html(html_content)
        else:
            raise ValueError("Either URL or HTML file must be provided")
        
        print(f"   ✅ Found {analysis['total_elements']} testable elements")
        print(f"   ✅ Found {len(analysis['forms'])} forms")
        print(f"   ✅ Found {len(analysis['navigation'])} navigation links")
        
        # Save analysis report
        analysis_file = self.output_dir / f"analysis_report_{self.timestamp}.json"
        with open(analysis_file, 'w', encoding='utf-8') as f:
            json.dump(analysis, f, indent=2)
        print(f"   📄 Analysis saved to: {analysis_file}")
        
        # Step 2: Generate Test Cases
        print("\n🧪 Step 2: Generating Test Cases...")
        generator = TestCaseGenerator(analysis)
        test_cases = generator.generate_all_test_cases()
        
        print(f"   ✅ Generated {len(test_cases)} test cases")
        
        # Count by type
        type_counts = {}
        for tc in test_cases:
            test_type = tc.test_type.value
            type_counts[test_type] = type_counts.get(test_type, 0) + 1
        
        for test_type, count in type_counts.items():
            print(f"      - {test_type}: {count}")
        
        # Step 3: Export Manual Test Cases
        print("\n📝 Step 3: Exporting Manual Test Cases...")
        
        # Excel export
        excel_exporter = ExcelExporter()
        excel_file = self.output_dir / f"manual_test_cases_{self.timestamp}.xlsx"
        excel_exporter.export_test_cases(test_cases, str(excel_file))
        print(f"   ✅ Excel file: {excel_file}")
        
        # Analysis summary Excel
        summary_file = self.output_dir / f"analysis_summary_{self.timestamp}.xlsx"
        excel_exporter.export_analysis_summary(analysis, str(summary_file))
        print(f"   ✅ Summary file: {summary_file}")
        
        # Markdown export
        md_file = self.output_dir / f"test_cases_{self.timestamp}.md"
        MarkdownExporter.export_test_cases(test_cases, str(md_file))
        print(f"   ✅ Markdown file: {md_file}")
        
        # Step 4: Generate Playwright Scripts
        print(f"\n🎭 Step 4: Generating Playwright Scripts ({language})...")
        playwright_gen = PlaywrightGenerator(language=language)
        
        script = playwright_gen.generate_script(
            test_cases, 
            analysis, 
            url or ""
        )
        
        script_ext = "spec.js" if language == "javascript" else "py"
        script_file = self.output_dir / f"playwright_tests_{self.timestamp}.{script_ext}"
        with open(script_file, 'w', encoding='utf-8') as f:
            f.write(script)
        print(f"   ✅ Test script: {script_file}")
        
        # Generate Page Object Model
        pom_script = playwright_gen.generate_page_object_model(analysis, "TestPage")
        pom_ext = "js" if language == "javascript" else "py"
        pom_file = self.output_dir / f"page_object_{self.timestamp}.{pom_ext}"
        with open(pom_file, 'w', encoding='utf-8') as f:
            f.write(pom_script)
        print(f"   ✅ Page Object: {pom_file}")
        
        # Step 5: Generate Summary Report
        print("\n📋 Step 5: Generating Summary Report...")
        self._generate_summary_report(analysis, test_cases, journey)
        
        print("\n" + "=" * 70)
        print("✨ TEST CASE GENERATION COMPLETE!")
        print("=" * 70)
        print(f"\n📁 All outputs saved to: {self.output_dir.absolute()}")
        print("\n📊 Summary:")
        print(f"   • Total Elements Analyzed: {analysis['total_elements']}")
        print(f"   • Test Cases Generated: {len(test_cases)}")
        print(f"   • Forms Analyzed: {len(analysis['forms'])}")
        print(f"   • Automation Language: {language.title()}")
        
        return {
            'analysis': analysis,
            'test_cases': test_cases,
            'output_dir': str(self.output_dir)
        }
    
    def _generate_summary_report(self, analysis: dict, test_cases: list, journey: list = None):
        """Generate a comprehensive summary report"""
        report_file = self.output_dir / f"summary_report_{self.timestamp}.md"
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("# Test Case Generation Summary Report\n\n")
            f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            if analysis.get('url'):
                f.write(f"**Target URL:** {analysis['url']}\n")
            if analysis.get('title'):
                f.write(f"**Page Title:** {analysis['title']}\n")
            
            f.write("\n## Analysis Overview\n\n")
            summary = analysis.get('summary', {})
            f.write(f"- **Total Elements:** {summary.get('total_elements', 0)}\n")
            f.write(f"- **Forms:** {summary.get('total_forms', 0)}\n")
            f.write(f"- **Navigation Links:** {summary.get('total_navigation', 0)}\n")
            f.write(f"- **Forms with Validation:** {summary.get('forms_with_validation', 0)}\n")
            
            f.write("\n### Element Breakdown\n\n")
            breakdown = summary.get('element_breakdown', {})
            for element_type, count in breakdown.items():
                f.write(f"- **{element_type}:** {count}\n")
            
            f.write("\n## Test Case Summary\n\n")
            f.write(f"**Total Test Cases Generated:** {len(test_cases)}\n\n")
            
            # Group by type
            type_counts = {}
            priority_counts = {}
            for tc in test_cases:
                test_type = tc.test_type.value
                priority = tc.priority.value
                type_counts[test_type] = type_counts.get(test_type, 0) + 1
                priority_counts[priority] = priority_counts.get(priority, 0) + 1
            
            f.write("### By Test Type\n\n")
            for test_type, count in type_counts.items():
                f.write(f"- **{test_type}:** {count}\n")
            
            f.write("\n### By Priority\n\n")
            for priority, count in priority_counts.items():
                f.write(f"- **{priority}:** {count}\n")
            
            if journey:
                f.write("\n## User Journey\n\n")
                for i, step in enumerate(journey, 1):
                    f.write(f"{i}. {step}\n")
            
            f.write("\n## Recommendations\n\n")
            f.write("1. **Review Critical Priority Tests First:** Focus on smoke and critical tests\n")
            f.write("2. **Customize Selectors:** Update selectors in generated scripts if needed\n")
            f.write("3. **Add Assertions:** Enhance generated scripts with specific assertions\n")
            f.write("4. **Data-Driven Testing:** Consider parameterizing tests with multiple data sets\n")
            f.write("5. **CI/CD Integration:** Integrate Playwright tests into your pipeline\n")
            
            f.write("\n## Next Steps\n\n")
            f.write("1. Review manual test cases in Excel\n")
            f.write("2. Customize Playwright scripts as needed\n")
            f.write("3. Set up test data and environment\n")
            f.write("4. Execute tests and report results\n")
            f.write("5. Maintain tests as application evolves\n")
        
        print(f"   ✅ Summary report: {report_file}")


def main():
    """CLI entry point"""
    parser = argparse.ArgumentParser(
        description="Automated UI Test Case Generator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Analyze a live URL
  python main.py --url https://example.com/login
  
  # Analyze HTML snapshot
  python main.py --html snapshot.html
  
  # Specify output directory
  python main.py --url https://example.com --output ./my-tests
  
  # Generate Python Playwright scripts
  python main.py --url https://example.com --language python
  
  # With user journey
  python main.py --url https://example.com --journey "login,dashboard,submit"
        """
    )
    
    parser.add_argument('--url', type=str, help='Target URL to analyze')
    parser.add_argument('--html', type=str, help='Path to HTML snapshot file')
    parser.add_argument('--output', type=str, default='./output', 
                       help='Output directory (default: ./output)')
    parser.add_argument('--language', type=str, choices=['javascript', 'python'], 
                       default='javascript', help='Automation script language')
    parser.add_argument('--journey', type=str, 
                       help='User journey steps (comma-separated)')
    
    args = parser.parse_args()
    
    # Validate inputs
    if not args.url and not args.html:
        parser.error("Either --url or --html must be provided")
    
    # Parse journey
    journey = None
    if args.journey:
        journey = [step.strip() for step in args.journey.split(',')]
    
    # Run application
    app = TestCaseGeneratorApp(output_dir=args.output)
    
    try:
        app.run(
            url=args.url,
            html_file=args.html,
            journey=journey,
            language=args.language
        )
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
