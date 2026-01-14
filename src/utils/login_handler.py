"""
Login Handler Module
Menangani analisis halaman yang memerlukan authentication
"""
from typing import Dict, Optional
from bs4 import BeautifulSoup
import json

try:
    from playwright.sync_api import sync_playwright, Page
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False


class LoginHandler:
    """Handle page analysis with authentication"""
    
    def __init__(self):
        self.browser = None
        self.context = None
        self.page = None
    
    def analyze_with_login(self, 
                          url: str, 
                          username: str, 
                          password: str,
                          username_selector: str = "#username",
                          password_selector: str = "#password",
                          submit_selector: str = "button[type='submit']",
                          wait_after_login: int = 2000) -> Dict:
        """
        Analyze page after performing login
        
        Args:
            url: Login page URL
            username: Username untuk login
            password: Password untuk login
            username_selector: CSS selector untuk input username
            password_selector: CSS selector untuk input password
            submit_selector: CSS selector untuk tombol submit
            wait_after_login: Waktu tunggu setelah login (ms)
        
        Returns:
            Dict berisi HTML content dan page info
        """
        if not PLAYWRIGHT_AVAILABLE:
            raise ImportError("Playwright required for login functionality")
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)  # headless=False untuk debugging
            context = browser.new_context()
            page = context.new_page()
            
            try:
                # 1. Buka halaman login
                print(f"📱 Opening login page: {url}")
                page.goto(url)
                page.wait_for_load_state('networkidle')
                
                # 2. Isi form login
                print(f"🔑 Filling login credentials...")
                page.fill(username_selector, username)
                page.fill(password_selector, password)
                
                # 3. Submit form
                print(f"✅ Submitting login form...")
                page.click(submit_selector)
                
                # 4. Tunggu redirect/response
                page.wait_for_timeout(wait_after_login)
                page.wait_for_load_state('networkidle')
                
                # 5. Ambil HTML setelah login
                html_content = page.content()
                current_url = page.url
                title = page.title()
                
                print(f"✅ Login successful! Current page: {current_url}")
                
                result = {
                    'html': html_content,
                    'url': current_url,
                    'title': title,
                    'login_url': url,
                    'success': True
                }
                
                browser.close()
                return result
                
            except Exception as e:
                print(f"❌ Login failed: {str(e)}")
                browser.close()
                return {
                    'success': False,
                    'error': str(e)
                }
    
    def analyze_with_cookies(self, url: str, cookies: list) -> Dict:
        """
        Analyze page using saved cookies
        
        Args:
            url: Target URL
            cookies: List of cookie dicts
        
        Returns:
            Dict berisi HTML content
        """
        if not PLAYWRIGHT_AVAILABLE:
            raise ImportError("Playwright required")
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context()
            
            # Add cookies
            context.add_cookies(cookies)
            
            page = context.new_page()
            page.goto(url)
            page.wait_for_load_state('networkidle')
            
            html_content = page.content()
            
            result = {
                'html': html_content,
                'url': page.url,
                'title': page.title(),
                'success': True
            }
            
            browser.close()
            return result
    
    def save_session(self, 
                     login_url: str,
                     username: str,
                     password: str,
                     username_selector: str = "#username",
                     password_selector: str = "#password",
                     submit_selector: str = "button[type='submit']",
                     output_file: str = "session_cookies.json") -> bool:
        """
        Login dan save cookies untuk digunakan nanti
        
        Args:
            login_url: URL halaman login
            username: Username
            password: Password
            username_selector: Selector untuk username field
            password_selector: Selector untuk password field
            submit_selector: Selector untuk submit button
            output_file: File untuk save cookies
        
        Returns:
            True jika berhasil
        """
        if not PLAYWRIGHT_AVAILABLE:
            raise ImportError("Playwright required")
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)
            context = browser.new_context()
            page = context.new_page()
            
            try:
                # Login
                print(f"🔐 Logging in to {login_url}...")
                page.goto(login_url)
                page.wait_for_load_state('networkidle')
                
                page.fill(username_selector, username)
                page.fill(password_selector, password)
                page.click(submit_selector)
                
                page.wait_for_timeout(2000)
                page.wait_for_load_state('networkidle')
                
                # Save cookies
                cookies = context.cookies()
                with open(output_file, 'w') as f:
                    json.dump(cookies, f, indent=2)
                
                print(f"✅ Session saved to {output_file}")
                print(f"   Total cookies: {len(cookies)}")
                
                browser.close()
                return True
                
            except Exception as e:
                print(f"❌ Failed to save session: {str(e)}")
                browser.close()
                return False
    
    def load_session(self, filename: str = "session_cookies.json") -> list:
        """Load saved cookies"""
        try:
            with open(filename, 'r') as f:
                cookies = json.load(f)
            print(f"✅ Loaded {len(cookies)} cookies from {filename}")
            return cookies
        except Exception as e:
            print(f"❌ Failed to load cookies: {str(e)}")
            return []


def analyze_page_after_login(login_url: str,
                             target_url: str,
                             username: str,
                             password: str,
                             username_selector: str = "#username",
                             password_selector: str = "#password",
                             submit_selector: str = "button[type='submit']") -> str:
    """
    Helper function: Login dulu, lalu ambil HTML dari target page
    
    Args:
        login_url: URL halaman login
        target_url: URL halaman yang ingin dianalisis (setelah login)
        username: Username
        password: Password
        username_selector: Selector untuk username field
        password_selector: Selector untuk password field
        submit_selector: Selector untuk submit button
    
    Returns:
        HTML content dari target page
    """
    if not PLAYWRIGHT_AVAILABLE:
        raise ImportError("Playwright required")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        
        try:
            # 1. Login
            print(f"🔐 Step 1: Logging in at {login_url}")
            page.goto(login_url)
            page.wait_for_load_state('networkidle')
            
            page.fill(username_selector, username)
            page.fill(password_selector, password)
            page.click(submit_selector)
            
            page.wait_for_timeout(2000)
            page.wait_for_load_state('networkidle')
            
            # 2. Navigate to target page
            print(f"📄 Step 2: Navigating to {target_url}")
            page.goto(target_url)
            page.wait_for_load_state('networkidle')
            
            # 3. Get HTML
            html_content = page.content()
            print(f"✅ Step 3: HTML retrieved successfully")
            
            # Optional: Save HTML to file
            output_file = "authenticated_page.html"
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(html_content)
            print(f"💾 HTML saved to {output_file}")
            
            browser.close()
            return html_content
            
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            browser.close()
            raise


if __name__ == "__main__":
    # Example usage
    print("=" * 70)
    print("LOGIN HANDLER - Example Usage")
    print("=" * 70)
    
    # Example 1: Simple login and analyze
    print("\n📝 Example 1: Login and Analyze")
    print("   handler = LoginHandler()")
    print("   result = handler.analyze_with_login(")
    print("       url='https://example.com/login',")
    print("       username='your_username',")
    print("       password='your_password'")
    print("   )")
    
    # Example 2: Save session for reuse
    print("\n📝 Example 2: Save Session (Cookies)")
    print("   handler.save_session(")
    print("       login_url='https://example.com/login',")
    print("       username='your_username',")
    print("       password='your_password',")
    print("       output_file='my_session.json'")
    print("   )")
    
    # Example 3: Reuse saved session
    print("\n📝 Example 3: Reuse Saved Session")
    print("   cookies = handler.load_session('my_session.json')")
    print("   result = handler.analyze_with_cookies(")
    print("       url='https://example.com/dashboard',")
    print("       cookies=cookies")
    print("   )")
    
    print("\n" + "=" * 70)
