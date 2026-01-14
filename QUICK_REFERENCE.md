# 🚀 QUICK REFERENCE: Testing dengan Login

## 📋 3 Cara Cepat

### 1️⃣ SAVE HTML MANUAL (PALING MUDAH) ⭐
```bash
# 1. Login manual di browser
# 2. Save HTML (Ctrl+S)
# 3. Jalankan:
python main.py --html mypage.html
```

### 2️⃣ OTOMATIS LOGIN
```bash
python main_login.py \
    --login-url https://example.com/login \
    --target-url https://example.com/dashboard \
    --username your_user \
    --password your_pass
```

### 3️⃣ SESSION MANAGEMENT
```bash
# Save session (sekali)
python main_login.py --save-session \
    --login-url https://example.com/login \
    --username user --password pass \
    --session-file session.json

# Gunakan session (berkali-kali)
python main_login.py \
    --use-session session.json \
    --target-url https://example.com/page
```

---

## 🎯 Contoh Real: Al-Azhar

### Cara 1: Manual (Recommended)
```bash
# 1. Buka https://dev-alazharpontianak.pintro.id/login
# 2. Login: 202410002 / 09091997
# 3. Buka dashboard
# 4. Save HTML → dashboard.html
# 5. Run:
python main.py --html dashboard.html
```

### Cara 2: Otomatis
```bash
python main_login.py \
    --login-url https://dev-alazharpontianak.pintro.id/login \
    --target-url https://dev-alazharpontianak.pintro.id/dashboard \
    --username 202410002 \
    --password 09091997 \
    --username-selector "input[name='username']" \
    --password-selector "input[name='password']"
```

---

## 🔍 Cara Cari Selector

1. Buka halaman → **F12** (DevTools)
2. Klik icon **inspect** (Ctrl+Shift+C)
3. Klik element yang ingin di-inspect
4. Lihat di DevTools:
   ```html
   <input id="email" name="username">
   ```
5. Selector: `#email` atau `input[name='username']`

---

## ⚡ Commands Lengkap

```bash
# Tanpa login
python main.py --url https://example.com
python main.py --html mypage.html

# Dengan login (otomatis)
python main_login.py \
    --login-url LOGIN_URL \
    --target-url TARGET_URL \
    --username USER \
    --password PASS

# Dengan custom selector
python main_login.py \
    --login-url LOGIN_URL \
    --target-url TARGET_URL \
    --username USER \
    --password PASS \
    --username-selector "#email" \
    --password-selector "#pwd" \
    --submit-selector "button.login"

# Save session
python main_login.py --save-session \
    --login-url LOGIN_URL \
    --username USER \
    --password PASS \
    --session-file session.json

# Use session
python main_login.py \
    --use-session session.json \
    --target-url TARGET_URL

# Dengan opsi output
python main_login.py ... --output ./my-tests --language python
```

---

## 🆘 Troubleshooting

| Problem | Solution |
|---------|----------|
| Selector not found | Cek dengan DevTools, gunakan selector lebih spesifik |
| Login failed | Verify credentials, cek selector |
| Ada CAPTCHA | Gunakan Save HTML Manual |
| Ada 2FA | Gunakan Save HTML Manual |
| Session expired | Save session lagi |

---

## 💡 Tips

✅ **Production:** Save HTML Manual  
✅ **Development:** Otomatis Login  
✅ **Batch Testing:** Session Management  
✅ **CAPTCHA/2FA:** Save HTML Manual  

---

**Dokumentasi Lengkap:**
- `PANDUAN_LOGIN.md` - Panduan lengkap login
- `PANDUAN_URL.md` - Panduan URL vs HTML
- `USER_GUIDE.md` - User guide lengkap
