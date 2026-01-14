"""
Demo: Menggunakan URL untuk analisis
Contoh penggunaan dengan URL langsung
"""
from src.analyzer.dom_analyzer import DOMAnalyzer, PLAYWRIGHT_AVAILABLE
from src.generator.test_case_generator import TestCaseGenerator
from src.exporter.excel_exporter import ExcelExporter

def demo_with_url():
    """Demo menggunakan URL langsung"""
    
    if not PLAYWRIGHT_AVAILABLE:
        print("⚠️  Playwright belum terinstall!")
        print("\nUntuk menggunakan URL, install Playwright dulu:")
        print("  pip install playwright")
        print("  playwright install chromium")
        print("\nAtau gunakan HTML file:")
        print("  python main.py --html examples/sample_login.html")
        return
    
    print("=" * 70)
    print("DEMO: Analisis dengan URL")
    print("=" * 70)
    
    # Contoh URL yang bisa diakses publik
    url = "https://api.rschooltoday.com/"
    
    print(f"\n📊 Menganalisis URL: {url}")
    print("   (Mohon tunggu, sedang membuka browser...)\n")
    
    try:
        # Analisis URL
        analyzer = DOMAnalyzer()
        analysis = analyzer.analyze_url(url)
        
        print(f"✅ Analisis selesai!")
        print(f"   - Judul halaman: {analysis.get('title', 'N/A')}")
        print(f"   - Total elemen: {analysis['total_elements']}")
        print(f"   - Total form: {len(analysis['forms'])}")
        print(f"   - Total link: {len(analysis['navigation'])}")
        
        # Generate test cases
        print("\n🧪 Generating test cases...")
        generator = TestCaseGenerator(analysis)
        test_cases = generator.generate_all_test_cases()
        
        print(f"✅ Generated {len(test_cases)} test cases")
        
        # Show sample test cases
        print("\n📋 Sample Test Cases:")
        for i, tc in enumerate(test_cases[:3], 1):
            print(f"\n   {i}. {tc.test_id}: {tc.title}")
            print(f"      Priority: {tc.priority.value}")
            print(f"      Type: {tc.test_type.value}")
        
        # Export to Excel
        print("\n💾 Exporting to Excel...")
        exporter = ExcelExporter()
        output_file = "examples/url_demo_test_cases.xlsx"
        exporter.export_test_cases(test_cases, output_file)
        
        print(f"✅ Excel file created: {output_file}")
        
        print("\n" + "=" * 70)
        print("DEMO SELESAI!")
        print("=" * 70)
        print(f"\nBuka file: {output_file}")
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        print("\nTips:")
        print("- Pastikan URL bisa diakses")
        print("- Pastikan Playwright sudah terinstall")
        print("- Coba gunakan HTML file sebagai alternatif")


def demo_url_vs_html():
    """Perbandingan URL vs HTML"""
    print("\n" + "=" * 70)
    print("PERBANDINGAN: URL vs HTML File")
    print("=" * 70)
    
    print("\n✅ KELEBIHAN URL:")
    print("   1. Bisa handle dynamic content (JavaScript)")
    print("   2. Selalu mendapat versi terbaru")
    print("   3. Tidak perlu save HTML manual")
    
    print("\n✅ KELEBIHAN HTML File:")
    print("   1. Lebih cepat (tidak perlu load browser)")
    print("   2. Konsisten (tidak berubah)")
    print("   3. Tidak perlu Playwright")
    print("   4. Bisa untuk halaman yang perlu login")
    
    print("\n💡 REKOMENDASI:")
    print("   - Gunakan URL: Untuk halaman publik, development")
    print("   - Gunakan HTML: Untuk production, halaman dengan auth")
    
    print("\n📝 CARA SAVE HTML dari Browser:")
    print("   1. Buka halaman di browser")
    print("   2. Login jika perlu")
    print("   3. Klik kanan → Save As → 'Webpage, Complete'")
    print("   4. Gunakan file HTML tersebut")


if __name__ == "__main__":
    # Cek apakah Playwright tersedia
    if PLAYWRIGHT_AVAILABLE:
        print("✅ Playwright tersedia - bisa gunakan URL!")
        demo_with_url()
    else:
        print("⚠️  Playwright tidak tersedia")
        print("\nOpsi 1: Install Playwright")
        print("  pip install playwright")
        print("  playwright install chromium")
        print("\nOpsi 2: Gunakan HTML file")
        print("  python main.py --html examples/sample_login.html")
    
    # Tampilkan perbandingan
    demo_url_vs_html()
