# 🔐 Panduan Lengkap: Testing dengan Login/Authentication

## 📚 Daftar Isi
1. [Pengenalan](#pengenalan)
2. [3 Cara Mengakomodasi Login](#3-cara-mengakomodasi-login)
3. [Cara 1: Save HTML Manual](#cara-1-save-html-manual-paling-mudah)
4. [Cara 2: Otomatis Login](#cara-2-otomatis-login-dengan-playwright)
5. [Cara 3: Session Management](#cara-3-session-management-login-sekali-pakai-berkali-kali)
6. [Contoh Real-World](#contoh-real-world)
7. [Troubleshooting](#troubleshooting)

---

## 🎯 Pengenalan

Banyak aplikasi web memerlukan **login/authentication** sebelum bisa mengakses halaman tertentu. Tool ini menyediakan **3 cara** untuk mengatasi hal ini:

| Cara | Kelebihan | Kekurangan | Recommended Untuk |
|------|-----------|------------|-------------------|
| **Save HTML Manual** | ✅ Paling mudah<br>✅ Tidak perlu Playwright<br>✅ Paling stabil | ❌ Manual | Production, Quick Testing |
| **Otomatis Login** | ✅ Otomatis<br>✅ Bisa diulang | ❌ Perlu Playwright<br>❌ Perlu tahu selector | Development, CI/CD |
| **Session Management** | ✅ Login sekali saja<br>✅ Cepat untuk reuse | ❌ Perlu Playwright<br>❌ Session bisa expire | Batch Testing |

---

## 🔐 3 Cara Mengakomodasi Login

### **Cara 1: Save HTML Manual** (Paling Mudah) ⭐

**Langkah-langkah:**

1. **Buka browser** (Chrome/Firefox)
2. **Buka halaman login** Anda
3. **Login** dengan username dan password
4. **Navigate** ke halaman yang ingin di-test
5. **Save HTML:**
   - Klik kanan → **Save As**
   - Pilih **Webpage, Complete**
   - Simpan sebagai `mypage.html`
6. **Jalankan tool:**
   ```bash
   python main.py --html mypage.html
   ```

**Contoh:**
```bash
# 1. Login manual ke https://dev-alazharpontianak.pintro.id/login
# 2. Buka dashboard
# 3. Save HTML sebagai dashboard.html
# 4. Jalankan:
python main.py --html dashboard.html --output ./dashboard-tests
```

**Kelebihan:**
- ✅ **Paling mudah dan cepat**
- ✅ Tidak perlu install Playwright
- ✅ Tidak perlu tahu CSS selector
- ✅ Paling stabil (tidak terpengaruh perubahan selector)
- ✅ Bisa untuk halaman dengan CAPTCHA atau 2FA

---

### **Cara 2: Otomatis Login dengan Playwright**

**Prerequisites:**
```bash
pip install playwright
playwright install chromium
```

**Format Dasar:**
```bash
python main_login.py \
    --login-url https://example.com/login \
    --target-url https://example.com/dashboard \
    --username your_username \
    --password your_password
```

**Dengan Custom Selectors:**
```bash
python main_login.py \
    --login-url https://example.com/login \
    --target-url https://example.com/dashboard \
    --username your_username \
    --password your_password \
    --username-selector "#email" \
    --password-selector "#pwd" \
    --submit-selector "button.login-btn"
```

**Cara Menemukan Selector:**

1. **Buka halaman login di browser**
2. **Tekan F12** (buka DevTools)
3. **Klik icon inspect** (atau Ctrl+Shift+C)
4. **Klik pada input username**, lihat di DevTools:
   ```html
   <input id="email" name="username" type="text">
   ```
   Selector bisa: `#email` atau `input[name="username"]`

5. **Klik pada input password**, lihat:
   ```html
   <input id="password" name="password" type="password">
   ```
   Selector bisa: `#password` atau `input[name="password"]`

6. **Klik pada tombol login**, lihat:
   ```html
   <button type="submit" class="btn-login">Login</button>
   ```
   Selector bisa: `button[type="submit"]` atau `.btn-login`

**Contoh Real:**
```bash
python main_login.py \
    --login-url https://dev-alazharpontianak.pintro.id/login \
    --target-url https://dev-alazharpontianak.pintro.id/dashboard \
    --username 202410002 \
    --password 09091997 \
    --username-selector "input[name='username']" \
    --password-selector "input[name='password']" \
    --submit-selector "button[type='submit']"
```

---

### **Cara 3: Session Management** (Login Sekali, Pakai Berkali-kali)

**Step 1: Save Session (Login sekali)**
```bash
python main_login.py \
    --save-session \
    --login-url https://example.com/login \
    --username your_username \
    --password your_password \
    --session-file my_session.json
```

**Step 2: Gunakan Session (Tidak perlu login lagi)**
```bash
# Untuk dashboard
python main_login.py \
    --use-session my_session.json \
    --target-url https://example.com/dashboard

# Untuk profile
python main_login.py \
    --use-session my_session.json \
    --target-url https://example.com/profile

# Untuk settings
python main_login.py \
    --use-session my_session.json \
    --target-url https://example.com/settings
```

**Kelebihan:**
- ✅ Login hanya sekali
- ✅ Bisa test banyak halaman tanpa login berulang
- ✅ Lebih cepat untuk batch testing

**Catatan:**
- Session bisa expire (biasanya 1-24 jam)
- Jika expire, save session lagi

---

## 🎯 Contoh Real-World

### **Contoh 1: Test Login Page Al-Azhar**

**Opsi A: Save HTML Manual (Recommended)**
```bash
# 1. Buka browser → https://dev-alazharpontianak.pintro.id/login
# 2. Inspect halaman (F12)
# 3. Save HTML (Ctrl+S) → login_page.html
# 4. Jalankan:
python main.py --html login_page.html --output ./login-tests
```

**Opsi B: Otomatis dengan Playwright**
```bash
python main.py --url https://dev-alazharpontianak.pintro.id/login --output ./login-tests
```

### **Contoh 2: Test Dashboard (Setelah Login)**

**Opsi A: Save HTML Manual (Recommended)**
```bash
# 1. Login manual di browser
# 2. Buka dashboard
# 3. Save HTML → dashboard.html
# 4. Jalankan:
python main.py --html dashboard.html --output ./dashboard-tests
```

**Opsi B: Otomatis Login**
```bash
python main_login.py \
    --login-url https://dev-alazharpontianak.pintro.id/login \
    --target-url https://dev-alazharpontianak.pintro.id/dashboard \
    --username 202410002 \
    --password 09091997 \
    --username-selector "input[name='username']" \
    --password-selector "input[name='password']" \
    --output ./dashboard-tests
```

### **Contoh 3: Test Multiple Pages dengan Session**

```bash
# Step 1: Save session (sekali saja)
python main_login.py \
    --save-session \
    --login-url https://dev-alazharpontianak.pintro.id/login \
    --username 202410002 \
    --password 09091997 \
    --session-file alazhar_session.json

# Step 2: Test berbagai halaman
python main_login.py --use-session alazhar_session.json \
    --target-url https://dev-alazharpontianak.pintro.id/dashboard \
    --output ./dashboard-tests

python main_login.py --use-session alazhar_session.json \
    --target-url https://dev-alazharpontianak.pintro.id/profile \
    --output ./profile-tests

python main_login.py --use-session alazhar_session.json \
    --target-url https://dev-alazharpontianak.pintro.id/enrollment \
    --output ./enrollment-tests
```

---

## 🛠️ Troubleshooting

### **Problem 1: Selector tidak ditemukan**

**Error:**
```
Error: Timeout waiting for selector
```

**Solusi:**
1. **Cek selector dengan DevTools:**
   ```bash
   # Di browser console, test selector:
   document.querySelector('#username')  // Harus return element
   ```

2. **Gunakan selector yang lebih spesifik:**
   ```bash
   # Dari:
   --username-selector "#username"
   
   # Ke:
   --username-selector "input[name='username']"
   # atau
   --username-selector "input[type='text']"
   ```

3. **Tunggu element load:**
   Tool sudah otomatis tunggu, tapi jika masih error, gunakan save HTML manual.

### **Problem 2: Login gagal**

**Kemungkinan penyebab:**
- ❌ Username/password salah
- ❌ Selector salah
- ❌ Ada CAPTCHA
- ❌ Ada 2FA (Two-Factor Authentication)
- ❌ Halaman redirect tidak sesuai

**Solusi:**
1. **Verifikasi credentials:**
   ```bash
   # Test login manual di browser dulu
   ```

2. **Cek selector:**
   ```bash
   # Gunakan browser DevTools untuk verify selector
   ```

3. **Jika ada CAPTCHA/2FA:**
   ```bash
   # Gunakan Cara 1: Save HTML Manual
   # Login manual → Save HTML → Jalankan tool
   ```

### **Problem 3: Session expired**

**Error:**
```
Unauthorized / Session expired
```

**Solusi:**
```bash
# Save session lagi
python main_login.py --save-session \
    --login-url https://example.com/login \
    --username your_username \
    --password your_password \
    --session-file my_session.json
```

### **Problem 4: Halaman redirect setelah login**

**Solusi:**
Tool sudah otomatis handle redirect. Jika masih bermasalah:

```bash
# Gunakan --target-url untuk specify halaman akhir
python main_login.py \
    --login-url https://example.com/login \
    --target-url https://example.com/actual-page \
    --username user \
    --password pass
```

---

## 💡 Best Practices

### ✅ **DO:**

1. **Untuk Production:** Gunakan Save HTML Manual
   ```bash
   # Paling stabil dan reliable
   python main.py --html saved_page.html
   ```

2. **Untuk Development:** Gunakan Otomatis Login
   ```bash
   # Bisa diulang dengan mudah
   python main_login.py --login-url ... --target-url ...
   ```

3. **Untuk Batch Testing:** Gunakan Session Management
   ```bash
   # Login sekali, test banyak halaman
   python main_login.py --save-session ...
   python main_login.py --use-session ...
   ```

4. **Simpan Credentials Aman:**
   ```bash
   # Jangan hard-code di script
   # Gunakan environment variables atau config file
   export TEST_USERNAME="your_username"
   export TEST_PASSWORD="your_password"
   ```

5. **Version Control HTML Snapshots:**
   ```bash
   # Save HTML untuk consistency
   git add test_pages/*.html
   ```

### ❌ **DON'T:**

1. **Jangan** commit credentials ke Git
2. **Jangan** gunakan production credentials untuk testing
3. **Jangan** expect 100% automation untuk halaman dengan CAPTCHA
4. **Jangan** skip manual verification

---

## 📊 Perbandingan Metode

| Kriteria | Save HTML Manual | Otomatis Login | Session Management |
|----------|------------------|----------------|-------------------|
| **Kemudahan** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ |
| **Kecepatan Setup** | ⭐⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐ |
| **Automation** | ⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| **Stability** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ |
| **CAPTCHA Support** | ✅ | ❌ | ❌ |
| **2FA Support** | ✅ | ❌ | ❌ |
| **Batch Testing** | ⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |

---

## 🎯 Rekomendasi Berdasarkan Skenario

### **Skenario 1: Quick Testing (Sekali Jalan)**
**Rekomendasi:** Save HTML Manual
```bash
# Paling cepat dan mudah
python main.py --html mypage.html
```

### **Skenario 2: CI/CD Pipeline**
**Rekomendasi:** Otomatis Login
```bash
# Bisa di-automate sepenuhnya
python main_login.py --login-url ... --target-url ...
```

### **Skenario 3: Test Multiple Pages**
**Rekomendasi:** Session Management
```bash
# Login sekali, test banyak halaman
python main_login.py --save-session ...
python main_login.py --use-session ... --target-url page1
python main_login.py --use-session ... --target-url page2
```

### **Skenario 4: Production Testing**
**Rekomendasi:** Save HTML Manual
```bash
# Paling stabil untuk production
python main.py --html prod_page.html
```

---

## 📝 Checklist

Sebelum mulai, pastikan:

- [ ] Tahu URL login page
- [ ] Punya valid username & password
- [ ] (Untuk auto-login) Tahu CSS selector untuk username, password, submit button
- [ ] (Untuk auto-login) Playwright sudah terinstall
- [ ] Halaman tidak menggunakan CAPTCHA (atau gunakan save HTML manual)
- [ ] Halaman tidak menggunakan 2FA (atau gunakan save HTML manual)

---

## ✨ Kesimpulan

**3 Cara Mengakomodasi Login:**

1. **Save HTML Manual** ⭐ (Recommended untuk kebanyakan kasus)
   - Paling mudah
   - Paling stabil
   - Tidak perlu Playwright
   - Bisa handle CAPTCHA/2FA

2. **Otomatis Login**
   - Untuk automation/CI-CD
   - Perlu Playwright
   - Perlu tahu selector

3. **Session Management**
   - Login sekali, pakai berkali-kali
   - Cocok untuk batch testing
   - Session bisa expire

**Untuk kasus Anda (Al-Azhar):**
```bash
# Cara termudah:
# 1. Login manual di browser
# 2. Save HTML
# 3. Jalankan:
python main.py --html dashboard.html

# Atau otomatis:
python main_login.py \
    --login-url https://dev-alazharpontianak.pintro.id/login \
    --target-url https://dev-alazharpontianak.pintro.id/dashboard \
    --username 202410002 \
    --password 09091997
```

---

**Selamat Testing! 🎉**

*Dengan 3 cara ini, tidak ada halaman yang tidak bisa di-test!*
