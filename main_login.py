"""
Main Application dengan Login Support
Untuk menganalisis halaman yang memerlukan authentication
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
from src.utils.login_handler import LoginHandler, analyze_page_after_login


def main_with_login():
    """CLI dengan support untuk login"""
    parser = argparse.ArgumentParser(
        description="UI Test Generator dengan Login Support",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
CARA PENGGUNAAN:

1. TANPA LOGIN (Halaman Publik):
   python main_login.py --url https://example.com/page

2. DENGAN LOGIN (Otomatis Login):
   python main_login.py \\
       --login-url https://example.com/login \\
       --target-url https://example.com/dashboard \\
       --username your_username \\
       --password your_password

3. DENGAN LOGIN (Custom Selectors):
   python main_login.py \\
       --login-url https://example.com/login \\
       --target-url https://example.com/dashboard \\
       --username your_username \\
       --password your_password \\
       --username-selector "#email" \\
       --password-selector "#pwd" \\
       --submit-selector "button.login-btn"

4. SAVE SESSION (Login sekali, pakai berkali-kali):
   python main_login.py \\
       --save-session \\
       --login-url https://example.com/login \\
       --username your_username \\
       --password your_password \\
       --session-file my_session.json

5. USE SAVED SESSION:
   python main_login.py \\
       --use-session my_session.json \\
       --target-url https://example.com/dashboard

CONTOH REAL:
   # Login ke sistem Al-Azhar
   python main_login.py \\
       --login-url https://dev-alazharpontianak.pintro.id/login \\
       --target-url https://dev-alazharpontianak.pintro.id/dashboard \\
       --username 202410002 \\
       --password 09091997 \\
       --username-selector "input[name='username']" \\
       --password-selector "input[name='password']"
        """
    )
    
    # Login options
    parser.add_argument('--login-url', type=str, help='URL halaman login')
    parser.add_argument('--target-url', type=str, help='URL halaman yang ingin dianalisis (setelah login)')
    parser.add_argument('--username', type=str, help='Username untuk login')
    parser.add_argument('--password', type=str, help='Password untuk login')
    
    # Selector customization
    parser.add_argument('--username-selector', type=str, default='#username',
                       help='CSS selector untuk input username (default: #username)')
    parser.add_argument('--password-selector', type=str, default='#password',
                       help='CSS selector untuk input password (default: #password)')
    parser.add_argument('--submit-selector', type=str, default='button[type="submit"]',
                       help='CSS selector untuk tombol submit (default: button[type="submit"])')
    
    # Session management
    parser.add_argument('--save-session', action='store_true',
                       help='Save session cookies untuk digunakan nanti')
    parser.add_argument('--use-session', type=str,
                       help='Gunakan saved session file')
    parser.add_argument('--session-file', type=str, default='session_cookies.json',
                       help='File untuk save/load session (default: session_cookies.json)')
    
    # Standard options
    parser.add_argument('--url', type=str, help='URL untuk analisis langsung (tanpa login)')
    parser.add_argument('--html', type=str, help='Path ke HTML file')
    parser.add_argument('--output', type=str, default='./output',
                       help='Output directory (default: ./output)')
    parser.add_argument('--language', type=str, choices=['javascript', 'python'],
                       default='javascript', help='Bahasa script automation')
    parser.add_argument('--journey', type=str,
                       help='User journey steps (comma-separated)')
    
    args = parser.parse_args()
    
    # Initialize
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    print("=" * 70)
    print("🔐 UI TEST GENERATOR - WITH LOGIN SUPPORT")
    print("=" * 70)
    
    html_content = None
    page_url = None
    
    # Mode 1: Save session
    if args.save_session:
        if not all([args.login_url, args.username, args.password]):
            parser.error("--save-session requires --login-url, --username, and --password")
        
        print("\n💾 Mode: SAVE SESSION")
        handler = LoginHandler()
        success = handler.save_session(
            login_url=args.login_url,
            username=args.username,
            password=args.password,
            username_selector=args.username_selector,
            password_selector=args.password_selector,
            submit_selector=args.submit_selector,
            output_file=args.session_file
        )
        
        if success:
            print(f"\n✅ Session saved successfully!")
            print(f"   File: {args.session_file}")
            print(f"\n💡 Gunakan session ini dengan:")
            print(f"   python main_login.py --use-session {args.session_file} --target-url YOUR_URL")
        else:
            print("\n❌ Failed to save session")
        
        return 0 if success else 1
    
    # Mode 2: Use saved session
    elif args.use_session:
        if not args.target_url:
            parser.error("--use-session requires --target-url")
        
        print(f"\n🔑 Mode: USE SAVED SESSION")
        print(f"   Session file: {args.use_session}")
        print(f"   Target URL: {args.target_url}")
        
        handler = LoginHandler()
        cookies = handler.load_session(args.use_session)
        
        if not cookies:
            print("❌ Failed to load session")
            return 1
        
        result = handler.analyze_with_cookies(args.target_url, cookies)
        
        if result['success']:
            html_content = result['html']
            page_url = result['url']
            print(f"✅ Page loaded successfully!")
        else:
            print(f"❌ Failed to load page")
            return 1
    
    # Mode 3: Login and analyze
    elif args.login_url and args.target_url:
        if not all([args.username, args.password]):
            parser.error("Login mode requires --username and --password")
        
        print(f"\n🔐 Mode: LOGIN AND ANALYZE")
        print(f"   Login URL: {args.login_url}")
        print(f"   Target URL: {args.target_url}")
        print(f"   Username: {args.username}")
        
        try:
            html_content = analyze_page_after_login(
                login_url=args.login_url,
                target_url=args.target_url,
                username=args.username,
                password=args.password,
                username_selector=args.username_selector,
                password_selector=args.password_selector,
                submit_selector=args.submit_selector
            )
            page_url = args.target_url
            
        except Exception as e:
            print(f"\n❌ Login failed: {str(e)}")
            print("\n💡 Tips:")
            print("   - Periksa username dan password")
            print("   - Periksa selector (gunakan browser DevTools)")
            print("   - Coba save HTML manual dari browser")
            return 1
    
    # Mode 4: Direct URL (no login)
    elif args.url:
        print(f"\n🌐 Mode: DIRECT URL (No Login)")
        print(f"   URL: {args.url}")
        
        analyzer = DOMAnalyzer()
        analysis = analyzer.analyze_url(args.url)
        page_url = args.url
        
    # Mode 5: HTML file
    elif args.html:
        print(f"\n📄 Mode: HTML FILE")
        print(f"   File: {args.html}")
        
        with open(args.html, 'r', encoding='utf-8') as f:
            html_content = f.read()
    
    else:
        parser.error("Specify one of: --url, --html, --login-url + --target-url, or --use-session")
    
    # Analyze HTML if we got it from login
    if html_content:
        print("\n📊 Analyzing page content...")
        analyzer = DOMAnalyzer()
        analysis = analyzer.analyze_html(html_content)
        if page_url:
            analysis['url'] = page_url
    
    # Generate test cases
    print(f"\n✅ Found {analysis['total_elements']} testable elements")
    print(f"✅ Found {len(analysis['forms'])} forms")
    print(f"✅ Found {len(analysis['navigation'])} navigation links")
    
    # Save analysis
    analysis_file = output_dir / f"analysis_report_{timestamp}.json"
    with open(analysis_file, 'w', encoding='utf-8') as f:
        json.dump(analysis, f, indent=2)
    print(f"\n📄 Analysis saved: {analysis_file}")
    
    # Generate test cases
    print("\n🧪 Generating test cases...")
    generator = TestCaseGenerator(analysis)
    test_cases = generator.generate_all_test_cases()
    
    print(f"✅ Generated {len(test_cases)} test cases")
    
    # Count by type
    type_counts = {}
    for tc in test_cases:
        test_type = tc.test_type.value
        type_counts[test_type] = type_counts.get(test_type, 0) + 1
    
    for test_type, count in type_counts.items():
        print(f"   - {test_type}: {count}")
    
    # Export to Excel
    print("\n📝 Exporting to Excel...")
    excel_exporter = ExcelExporter()
    excel_file = output_dir / f"manual_test_cases_{timestamp}.xlsx"
    excel_exporter.export_test_cases(test_cases, str(excel_file))
    print(f"✅ Excel file: {excel_file}")
    
    # Generate Playwright scripts
    print(f"\n🎭 Generating Playwright scripts ({args.language})...")
    playwright_gen = PlaywrightGenerator(language=args.language)
    
    script = playwright_gen.generate_script(test_cases, analysis, page_url or "")
    script_ext = "spec.js" if args.language == "javascript" else "py"
    script_file = output_dir / f"playwright_tests_{timestamp}.{script_ext}"
    
    with open(script_file, 'w', encoding='utf-8') as f:
        f.write(script)
    print(f"✅ Test script: {script_file}")
    
    # Summary
    print("\n" + "=" * 70)
    print("✨ TEST CASE GENERATION COMPLETE!")
    print("=" * 70)
    print(f"\n📁 Output directory: {output_dir.absolute()}")
    print(f"\n📊 Summary:")
    print(f"   • Elements Analyzed: {analysis['total_elements']}")
    print(f"   • Test Cases Generated: {len(test_cases)}")
    print(f"   • Forms: {len(analysis['forms'])}")
    print(f"   • Language: {args.language.title()}")
    
    return 0


if __name__ == "__main__":
    exit(main_with_login())
