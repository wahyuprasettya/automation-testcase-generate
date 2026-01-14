"""
DOM Analyzer Module
Analyzes web page DOM structure to identify testable elements
"""
from typing import List, Dict, Optional
from bs4 import BeautifulSoup

try:
    from playwright.sync_api import sync_playwright, Page
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    
import json


class ElementInfo:
    """Represents a testable UI element"""
    def __init__(self, element_type: str, tag: str, attributes: Dict, text: str = ""):
        self.element_type = element_type  # input, button, link, form, etc.
        self.tag = tag
        self.attributes = attributes
        self.text = text
        self.selector = self._generate_selector()
        self.validations = []
        
    def _generate_selector(self) -> Dict[str, str]:
        """Generate stable selectors for the element"""
        selectors = {}
        
        # Priority order: data-testid > id > name > aria-label > role
        if 'data-testid' in self.attributes:
            selectors['testid'] = f"[data-testid='{self.attributes['data-testid']}']"
        if 'id' in self.attributes:
            selectors['id'] = f"#{self.attributes['id']}"
        if 'name' in self.attributes:
            selectors['name'] = f"[name='{self.attributes['name']}']"
        if 'aria-label' in self.attributes:
            selectors['aria'] = f"[aria-label='{self.attributes['aria-label']}']"
        if 'role' in self.attributes:
            selectors['role'] = f"[role='{self.attributes['role']}']"
        if self.text:
            selectors['text'] = f"text={self.text}"
            
        # Fallback to CSS selector
        if not selectors:
            selectors['css'] = self.tag
            
        return selectors
    
    def get_best_selector(self) -> str:
        """Return the most stable selector"""
        priority = ['testid', 'id', 'name', 'aria', 'role', 'text', 'css']
        for key in priority:
            if key in self.selector:
                return self.selector[key]
        return self.tag
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization"""
        return {
            'element_type': self.element_type,
            'tag': self.tag,
            'attributes': self.attributes,
            'text': self.text,
            'selectors': self.selector,
            'validations': self.validations
        }


class DOMAnalyzer:
    """Analyzes DOM structure and identifies testable elements"""
    
    def __init__(self):
        self.elements: List[ElementInfo] = []
        self.forms: List[Dict] = []
        self.navigation: List[ElementInfo] = []
        
    def analyze_url(self, url: str, wait_for_load: bool = True) -> Dict:
        """Analyze a live URL using Playwright"""
        if not PLAYWRIGHT_AVAILABLE:
            raise ImportError(
                "Playwright is not installed. Install it with: pip install playwright && playwright install chromium\n"
                "Or use analyze_html() with an HTML snapshot instead."
            )
            
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto(url)
            
            if wait_for_load:
                page.wait_for_load_state('networkidle')
            
            # Get page content
            html_content = page.content()
            
            # Analyze the page
            result = self._analyze_html(html_content)
            result['url'] = url
            result['title'] = page.title()
            
            browser.close()
            
        return result
    
    def analyze_html(self, html_content: str) -> Dict:
        """Analyze HTML content"""
        return self._analyze_html(html_content)
    
    def _analyze_html(self, html_content: str) -> Dict:
        """Internal method to analyze HTML"""
        soup = BeautifulSoup(html_content, 'lxml')
        
        # Reset state
        self.elements = []
        self.forms = []
        self.navigation = []
        
        # Analyze different element types
        self._analyze_inputs(soup)
        self._analyze_buttons(soup)
        self._analyze_links(soup)
        self._analyze_forms(soup)
        self._analyze_selects(soup)
        self._analyze_textareas(soup)
        
        return {
            'total_elements': len(self.elements),
            'elements': [el.to_dict() for el in self.elements],
            'forms': self.forms,
            'navigation': [el.to_dict() for el in self.navigation],
            'summary': self._generate_summary()
        }
    
    def _analyze_inputs(self, soup: BeautifulSoup):
        """Analyze input elements"""
        inputs = soup.find_all('input')
        
        for inp in inputs:
            attrs = dict(inp.attrs)
            input_type = attrs.get('type', 'text')
            
            element = ElementInfo(
                element_type=f'input_{input_type}',
                tag='input',
                attributes=attrs
            )
            
            # Infer validations
            element.validations = self._infer_input_validations(attrs, input_type)
            
            self.elements.append(element)
    
    def _analyze_buttons(self, soup: BeautifulSoup):
        """Analyze button elements"""
        buttons = soup.find_all(['button', 'input'])
        
        for btn in buttons:
            if btn.name == 'input' and btn.get('type') not in ['button', 'submit', 'reset']:
                continue
                
            attrs = dict(btn.attrs)
            text = btn.get_text(strip=True) or attrs.get('value', '')
            
            element = ElementInfo(
                element_type='button',
                tag=btn.name,
                attributes=attrs,
                text=text
            )
            
            self.elements.append(element)
    
    def _analyze_links(self, soup: BeautifulSoup):
        """Analyze link elements"""
        links = soup.find_all('a')
        
        for link in links:
            attrs = dict(link.attrs)
            text = link.get_text(strip=True)
            
            element = ElementInfo(
                element_type='link',
                tag='a',
                attributes=attrs,
                text=text
            )
            
            self.navigation.append(element)
    
    def _analyze_forms(self, soup: BeautifulSoup):
        """Analyze form structures"""
        forms = soup.find_all('form')
        
        for form in forms:
            form_info = {
                'attributes': dict(form.attrs),
                'fields': [],
                'submit_buttons': []
            }
            
            # Find all form fields
            fields = form.find_all(['input', 'select', 'textarea'])
            for field in fields:
                field_type = field.name
                if field_type == 'input':
                    field_type = f"input_{field.get('type', 'text')}"
                
                form_info['fields'].append({
                    'type': field_type,
                    'attributes': dict(field.attrs),
                    'name': field.get('name', ''),
                    'required': field.has_attr('required')
                })
            
            # Find submit buttons
            submit_btns = form.find_all(['button', 'input'], type=['submit', 'button'])
            for btn in submit_btns:
                form_info['submit_buttons'].append({
                    'tag': btn.name,
                    'text': btn.get_text(strip=True) or btn.get('value', ''),
                    'attributes': dict(btn.attrs)
                })
            
            self.forms.append(form_info)
    
    def _analyze_selects(self, soup: BeautifulSoup):
        """Analyze select/dropdown elements"""
        selects = soup.find_all('select')
        
        for select in selects:
            attrs = dict(select.attrs)
            options = [opt.get_text(strip=True) for opt in select.find_all('option')]
            
            element = ElementInfo(
                element_type='select',
                tag='select',
                attributes=attrs
            )
            element.validations = [
                {'type': 'options', 'values': options}
            ]
            
            self.elements.append(element)
    
    def _analyze_textareas(self, soup: BeautifulSoup):
        """Analyze textarea elements"""
        textareas = soup.find_all('textarea')
        
        for textarea in textareas:
            attrs = dict(textarea.attrs)
            
            element = ElementInfo(
                element_type='textarea',
                tag='textarea',
                attributes=attrs
            )
            
            element.validations = self._infer_textarea_validations(attrs)
            
            self.elements.append(element)
    
    def _infer_input_validations(self, attrs: Dict, input_type: str) -> List[Dict]:
        """Infer validation rules from input attributes"""
        validations = []
        
        # Required validation
        if 'required' in attrs:
            validations.append({'type': 'required', 'message': 'Field is required'})
        
        # Type-based validations
        if input_type == 'email':
            validations.append({'type': 'email', 'pattern': r'^[^\s@]+@[^\s@]+\.[^\s@]+$'})
        elif input_type == 'url':
            validations.append({'type': 'url', 'pattern': r'^https?://.+'})
        elif input_type == 'number':
            if 'min' in attrs:
                validations.append({'type': 'min', 'value': attrs['min']})
            if 'max' in attrs:
                validations.append({'type': 'max', 'value': attrs['max']})
        
        # Pattern validation
        if 'pattern' in attrs:
            validations.append({'type': 'pattern', 'value': attrs['pattern']})
        
        # Length validations
        if 'minlength' in attrs:
            validations.append({'type': 'minlength', 'value': attrs['minlength']})
        if 'maxlength' in attrs:
            validations.append({'type': 'maxlength', 'value': attrs['maxlength']})
        
        return validations
    
    def _infer_textarea_validations(self, attrs: Dict) -> List[Dict]:
        """Infer validation rules from textarea attributes"""
        validations = []
        
        if 'required' in attrs:
            validations.append({'type': 'required', 'message': 'Field is required'})
        if 'minlength' in attrs:
            validations.append({'type': 'minlength', 'value': attrs['minlength']})
        if 'maxlength' in attrs:
            validations.append({'type': 'maxlength', 'value': attrs['maxlength']})
        
        return validations
    
    def _generate_summary(self) -> Dict:
        """Generate analysis summary"""
        element_types = {}
        for el in self.elements:
            element_types[el.element_type] = element_types.get(el.element_type, 0) + 1
        
        return {
            'total_elements': len(self.elements),
            'total_forms': len(self.forms),
            'total_navigation': len(self.navigation),
            'element_breakdown': element_types,
            'forms_with_validation': sum(1 for form in self.forms if any(f['required'] for f in form['fields']))
        }


if __name__ == "__main__":
    # Example usage
    analyzer = DOMAnalyzer()
    
    # Test with a sample HTML
    sample_html = """
    <html>
        <body>
            <form id="login-form">
                <input type="email" name="email" id="email" required placeholder="Email">
                <input type="password" name="password" id="password" required minlength="8">
                <button type="submit" id="login-btn">Login</button>
            </form>
        </body>
    </html>
    """
    
    result = analyzer.analyze_html(sample_html)
    print(json.dumps(result, indent=2))
