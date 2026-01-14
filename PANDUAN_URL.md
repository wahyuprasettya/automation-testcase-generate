# 🌐 Panduan Menggunakan URL untuk Testing

## ✅ **Ya, Bisa Menggunakan URL Langsung!**

Tool ini mendukung 2 cara:
1. **Analisis dari URL** (perlu Playwright)
2. **Analisis dari HTML file** (tidak perlu Playwright)

---

## 🚀 **Cara 1: Menggunakan URL (Recommended untuk Development)**

### **Langkah 1: Install Playwright**

```bash
# Install Playwright
pip install playwright

# Install browser Chromium
playwright install chromium
```

### **Langkah 2: Jalankan dengan URL**

```bash
# Format dasar
python main.py --url https://alamat-website.com

# Contoh konkret
python main.py --url https://dev-alazharpontianak.pintro.id/login

# Dengan opsi tambahan
python main.py --url https://example.com/login --language python --output ./login-tests
```

### **Langkah 3: Lihat Hasil**

Tool akan generate:
- ✅ `manual_test_cases_*.xlsx` - Test cases dalam Excel
- ✅ `playwright_tests_*.spec.js` - Script automation
- ✅ `analysis_report_*.json` - Laporan analisis
- ✅ `summary_report_*.md` - Ringkasan

---

## 📝 **Cara 2: Menggunakan HTML File (Recommended untuk Production)**

### **Langkah 1: Save HTML dari Browser**

**Opsi A: Manual Save**
1. Buka halaman di browser (Chrome/Firefox)
2. Login jika diperlukan
3. Klik kanan → **Save As** → **Webpage, Complete**
4. Simpan sebagai `mypage.html`

**Opsi B: Menggunakan Browser DevTools**
1. Tekan `F12` untuk buka DevTools
2. Klik tab **Elements**
3. Klik kanan pada `<html>` → **Copy** → **Copy outerHTML**
4. Paste ke text editor dan save sebagai `.html`

### **Langkah 2: Jalankan Analisis**

```bash
python main.py --html mypage.html
```

---

## 🎯 **Contoh Penggunaan Real-World**

### **Contoh 1: Test Login Page**

```bash
# Menggunakan URL
python main.py --url https://your-app.com/login --output ./login-tests

# Atau menggunakan HTML
python main.py --html login_page.html --output ./login-tests
```

**Output:**
```
📊 Step 1: Analyzing DOM Structure...
   Target URL: https://your-app.com/login
   ✅ Found 8 testable elements
   ✅ Found 1 forms
   ✅ Found 3 navigation links

🧪 Step 2: Generating Test Cases...
   ✅ Generated 12 test cases
      - Smoke: 1
      - Positive: 3
      - Negative: 6
      - Edge Case: 2

📝 Step 3: Exporting Manual Test Cases...
   ✅ Excel file: ./login-tests/manual_test_cases_*.xlsx

🎭 Step 4: Generating Playwright Scripts...
   ✅ Test script: ./login-tests/playwright_tests_*.spec.js

✨ TEST CASE GENERATION COMPLETE!
```

### **Contoh 2: Test Registration Form**

```bash
python main.py --url https://your-app.com/register --language python
```

### **Contoh 3: Test dengan User Journey**

```bash
python main.py --url https://your-app.com/checkout --journey "login,add-to-cart,checkout,payment"
```

---

## ⚙️ **Opsi Command Line Lengkap**

```bash
python main.py [OPTIONS]

OPTIONS:
  --url URL              URL halaman yang akan dianalisis
  --html FILE            Path ke HTML file
  --output DIR           Folder output (default: ./output)
  --language LANG        Bahasa script: javascript atau python (default: javascript)
  --journey STEPS        User journey (comma-separated)

CONTOH:
  python main.py --url https://example.com
  python main.py --html mypage.html
  python main.py --url https://example.com --language python
  python main.py --html login.html --output ./my-tests
  python main.py --url https://example.com --journey "login,dashboard,logout"
```

---

## 🔍 **Perbandingan: URL vs HTML File**

| Kriteria | URL (Live) | HTML File |
|----------|------------|-----------|
| **Kecepatan** | 🐢 Lambat (2-5 detik) | 🚀 Cepat (< 1 detik) |
| **Setup** | Perlu install Playwright | Tidak perlu dependency tambahan |
| **Dynamic Content** | ✅ Bisa handle JavaScript | ❌ Hanya static HTML |
| **Konsistensi** | ⚠️ Bisa berubah tiap run | ✅ Selalu sama |
| **Authentication** | ❌ Sulit untuk halaman login | ✅ Save HTML setelah login |
| **Best For** | Development, public pages | Production, authenticated pages |

---

## 💡 **Rekomendasi Penggunaan**

### **Gunakan URL Jika:**
- ✅ Halaman bisa diakses tanpa login
- ✅ Sedang development/testing
- ✅ Ingin selalu mendapat versi terbaru
- ✅ Halaman menggunakan banyak JavaScript

### **Gunakan HTML File Jika:**
- ✅ Halaman perlu authentication
- ✅ Ingin hasil yang konsisten
- ✅ Tidak ingin install Playwright
- ✅ Untuk production testing
- ✅ Halaman sudah stabil

---

## 🎬 **Demo: Test dengan URL**

Jalankan demo untuk melihat cara kerja dengan URL:

```bash
python demo_url.py
```

**Output yang diharapkan:**
```
======================================================================
DEMO: Analisis dengan URL
======================================================================

📊 Menganalisis URL: https://the-internet.herokuapp.com/login
   (Mohon tunggu, sedang membuka browser...)

✅ Analisis selesai!
   - Judul halaman: The Internet
   - Total elemen: 5
   - Total form: 1
   - Total link: 2

🧪 Generating test cases...
✅ Generated 8 test cases

📋 Sample Test Cases:
   1. SMOKE_001: Verify login form submission with valid data
      Priority: Critical
      Type: Smoke

💾 Exporting to Excel...
✅ Excel file created: examples/url_demo_test_cases.xlsx

======================================================================
DEMO SELESAI!
======================================================================
```

---

## 🛠️ **Troubleshooting**

### **Problem 1: Playwright tidak terinstall**

**Error:**
```
ModuleNotFoundError: No module named 'playwright'
```

**Solusi:**
```bash
pip install playwright
playwright install chromium
```

### **Problem 2: Browser tidak terinstall**

**Error:**
```
Executable doesn't exist at ...
```

**Solusi:**
```bash
playwright install chromium
```

### **Problem 3: URL memerlukan login**

**Solusi:**
1. Buka halaman di browser
2. Login secara manual
3. Save HTML (Ctrl+S)
4. Gunakan HTML file:
```bash
python main.py --html saved_page.html
```

### **Problem 4: Halaman terlalu lambat load**

**Solusi:**
Halaman akan otomatis menunggu sampai `networkidle`. Jika terlalu lama, gunakan HTML file.

---

## 📊 **Workflow Recommended**

### **Untuk Development:**
```bash
# 1. Test dengan URL langsung
python main.py --url https://dev.your-app.com/feature

# 2. Review test cases
# Buka: output/manual_test_cases_*.xlsx

# 3. Customize Playwright scripts
# Edit: output/playwright_tests_*.spec.js

# 4. Run automated tests
npx playwright test output/playwright_tests_*.spec.js
```

### **Untuk Production:**
```bash
# 1. Save HTML dari production
# (Buka di browser → Save As)

# 2. Generate test cases
python main.py --html prod_page.html --output ./prod-tests

# 3. Review dan customize
# Buka: prod-tests/manual_test_cases_*.xlsx

# 4. Execute tests
npx playwright test prod-tests/playwright_tests_*.spec.js
```

---

## 🎯 **Best Practices**

### ✅ **DO:**
1. **Untuk public pages**: Gunakan URL
2. **Untuk authenticated pages**: Save HTML setelah login
3. **Review test cases**: Jangan langsung execute
4. **Customize selectors**: Sesuaikan dengan aplikasi Anda
5. **Version control**: Simpan HTML snapshots untuk consistency

### ❌ **DON'T:**
1. **Jangan** gunakan URL untuk halaman yang perlu login
2. **Jangan** expect 100% accuracy tanpa review
3. **Jangan** skip negative test cases
4. **Jangan** hard-code sensitive data di test scripts

---

## 🚀 **Quick Start Commands**

```bash
# 1. Install dependencies (sekali saja)
pip install -r requirements.txt
pip install playwright
playwright install chromium

# 2. Test dengan URL
python main.py --url https://example.com/login

# 3. Test dengan HTML
python main.py --html mypage.html

# 4. Run demo
python demo_url.py

# 5. Lihat hasil
# Buka: output/manual_test_cases_*.xlsx
```

---

## 📞 **Butuh Bantuan?**

### **Cek Status Playwright:**
```bash
python -c "from src.analyzer.dom_analyzer import PLAYWRIGHT_AVAILABLE; print('Playwright:', 'Tersedia ✅' if PLAYWRIGHT_AVAILABLE else 'Tidak tersedia ❌')"
```

### **Test Koneksi:**
```bash
python demo_url.py
```

### **Dokumentasi Lengkap:**
- `USER_GUIDE.md` - Panduan lengkap (English)
- `GETTING_STARTED.md` - Quick start guide
- `PROJECT_OVERVIEW.md` - Technical documentation

---

## ✨ **Kesimpulan**

**Ya, tool ini BISA menggunakan URL langsung!**

**Langkah mudah:**
1. Install Playwright: `pip install playwright && playwright install chromium`
2. Jalankan: `python main.py --url https://your-url.com`
3. Lihat hasil di folder `output/`

**Alternatif tanpa Playwright:**
1. Save HTML dari browser
2. Jalankan: `python main.py --html yourpage.html`
3. Hasil sama bagusnya!

---

**Selamat Testing! 🎉**

*Hemat waktu, tingkatkan kualitas, ship dengan percaya diri!*
