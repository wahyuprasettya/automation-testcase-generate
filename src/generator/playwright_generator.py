"""
Playwright Script Generator
Generates automated Playwright test scripts from test cases
"""
from typing import List, Dict
from jinja2 import Template


class PlaywrightGenerator:
    """Generates Playwright test scripts"""
    
    def __init__(self, language: str = "javascript"):
        self.language = language  # javascript or python
        
    def generate_script(self, test_cases: List, analysis: Dict, url: str = "") -> str:
        """Generate complete Playwright test script"""
        if self.language == "javascript":
            return self._generate_javascript(test_cases, analysis, url)
        else:
            return self._generate_python(test_cases, analysis, url)
    
    def _generate_javascript(self, test_cases: List, analysis: Dict, url: str) -> str:
        """Generate JavaScript/TypeScript Playwright script"""
        
        template = Template('''const { test, expect } = require('@playwright/test');

/**
 * Auto-generated Playwright Test Suite
 * Generated from DOM analysis
 * URL: {{ url }}
 * Total Test Cases: {{ test_cases|length }}
 */

{% for test_case in test_cases %}
test('{{ test_case.test_id }}: {{ test_case.title }}', async ({ page }) => {
  // Preconditions: {{ test_case.preconditions }}
  
  {% if url %}
  // Navigate to the page
  await page.goto('{{ url }}');
  await page.waitForLoadState('networkidle');
  {% endif %}
  
  {% for step in test_case.steps %}
  // Step {{ loop.index }}: {{ step }}
  {% if 'Navigate to' in step %}
  // Navigation step (already handled above)
  {% elif 'Enter' in step and 'field' in step %}
  {{ generate_input_action(step, analysis) }}
  {% elif 'Click' in step and 'button' in step %}
  {{ generate_button_action(step, analysis) }}
  {% elif 'Select' in step %}
  {{ generate_select_action(step, analysis) }}
  {% else %}
  // TODO: Implement step - {{ step }}
  {% endif %}
  {% endfor %}
  
  // Expected Result: {{ test_case.expected_result }}
  {% if test_case.test_type.value == 'Positive' or test_case.test_type.value == 'Smoke' %}
  // Verify successful action (customize based on your app)
  await expect(page).toHaveURL(/.*success|dashboard|home.*/);
  {% elif test_case.test_type.value == 'Negative' %}
  // Verify error message is displayed
  const errorMessage = page.locator('.error, .alert, [role="alert"]').first();
  await expect(errorMessage).toBeVisible();
  {% endif %}
});

{% endfor %}

// Helper Functions
async function fillFormField(page, fieldName, value) {
  // Try multiple selector strategies
  const selectors = [
    `[name="${fieldName}"]`,
    `#${fieldName}`,
    `[data-testid="${fieldName}"]`,
    `[aria-label*="${fieldName}" i]`
  ];
  
  for (const selector of selectors) {
    try {
      await page.fill(selector, value);
      return;
    } catch (e) {
      continue;
    }
  }
  
  console.warn(`Could not find field: ${fieldName}`);
}

async function clickButton(page, buttonText) {
  // Try multiple selector strategies
  const selectors = [
    `button:has-text("${buttonText}")`,
    `[type="submit"]:has-text("${buttonText}")`,
    `[role="button"]:has-text("${buttonText}")`,
    `a:has-text("${buttonText}")`
  ];
  
  for (const selector of selectors) {
    try {
      await page.click(selector);
      return;
    } catch (e) {
      continue;
    }
  }
  
  console.warn(`Could not find button: ${buttonText}`);
}
''')
        
        # Custom filters for template
        def generate_input_action(step, analysis):
            # Parse step to extract field name and value
            # Example: "Enter 'test@example.com' in 'email' field"
            import re
            match = re.search(r"Enter '([^']+)' in '([^']+)'", step)
            if match:
                value, field_name = match.groups()
                return f"await fillFormField(page, '{field_name}', '{value}');"
            return f"// TODO: {step}"
        
        def generate_button_action(step, analysis):
            # Parse step to extract button text
            # Example: "Click 'Login' button"
            import re
            match = re.search(r"Click '([^']+)'", step)
            if match:
                button_text = match.group(1)
                return f"await clickButton(page, '{button_text}');"
            return f"// TODO: {step}"
        
        def generate_select_action(step, analysis):
            return f"// TODO: Implement select - {step}"
        
        # Add custom functions to template globals
        template.globals['generate_input_action'] = generate_input_action
        template.globals['generate_button_action'] = generate_button_action
        template.globals['generate_select_action'] = generate_select_action
        
        return template.render(
            test_cases=test_cases,
            analysis=analysis,
            url=url
        )
    
    def _generate_python(self, test_cases: List, analysis: Dict, url: str) -> str:
        """Generate Python Playwright script"""
        
        template = Template('''import pytest
from playwright.sync_api import Page, expect

"""
Auto-generated Playwright Test Suite
Generated from DOM analysis
URL: {{ url }}
Total Test Cases: {{ test_cases|length }}
"""

{% for test_case in test_cases %}
def test_{{ test_case.test_id|lower|replace('-', '_') }}(page: Page):
    """
    {{ test_case.title }}
    
    Preconditions: {{ test_case.preconditions }}
    Priority: {{ test_case.priority.value }}
    Type: {{ test_case.test_type.value }}
    """
    
    {% if url %}
    # Navigate to the page
    page.goto("{{ url }}")
    page.wait_for_load_state("networkidle")
    {% endif %}
    
    {% for step in test_case.steps %}
    # Step {{ loop.index }}: {{ step }}
    {% if 'Navigate to' in step %}
    # Navigation step (already handled above)
    pass
    {% elif 'Enter' in step and 'field' in step %}
    {{ generate_input_action_python(step, analysis) }}
    {% elif 'Click' in step and 'button' in step %}
    {{ generate_button_action_python(step, analysis) }}
    {% elif 'Select' in step %}
    {{ generate_select_action_python(step, analysis) }}
    {% else %}
    # TODO: Implement step - {{ step }}
    pass
    {% endif %}
    {% endfor %}
    
    # Expected Result: {{ test_case.expected_result }}
    {% if test_case.test_type.value == 'Positive' or test_case.test_type.value == 'Smoke' %}
    # Verify successful action (customize based on your app)
    expect(page).to_have_url(re.compile(r".*(success|dashboard|home).*"))
    {% elif test_case.test_type.value == 'Negative' %}
    # Verify error message is displayed
    error_message = page.locator(".error, .alert, [role='alert']").first
    expect(error_message).to_be_visible()
    {% endif %}

{% endfor %}

# Helper Functions
def fill_form_field(page: Page, field_name: str, value: str):
    """Fill form field using multiple selector strategies"""
    selectors = [
        f'[name="{field_name}"]',
        f'#{field_name}',
        f'[data-testid="{field_name}"]',
        f'[aria-label*="{field_name}" i]'
    ]
    
    for selector in selectors:
        try:
            page.fill(selector, value)
            return
        except Exception:
            continue
    
    print(f"Warning: Could not find field: {field_name}")


def click_button(page: Page, button_text: str):
    """Click button using multiple selector strategies"""
    selectors = [
        f'button:has-text("{button_text}")',
        f'[type="submit"]:has-text("{button_text}")',
        f'[role="button"]:has-text("{button_text}")',
        f'a:has-text("{button_text}")'
    ]
    
    for selector in selectors:
        try:
            page.click(selector)
            return
        except Exception:
            continue
    
    print(f"Warning: Could not find button: {button_text}")
''')
        
        # Custom filters for Python template
        def generate_input_action_python(step, analysis):
            import re
            match = re.search(r"Enter '([^']+)' in '([^']+)'", step)
            if match:
                value, field_name = match.groups()
                return f'fill_form_field(page, "{field_name}", "{value}")'
            return f"# TODO: {step}"
        
        def generate_button_action_python(step, analysis):
            import re
            match = re.search(r"Click '([^']+)'", step)
            if match:
                button_text = match.group(1)
                return f'click_button(page, "{button_text}")'
            return f"# TODO: {step}"
        
        def generate_select_action_python(step, analysis):
            return f"# TODO: Implement select - {step}"
        
        template.globals['generate_input_action_python'] = generate_input_action_python
        template.globals['generate_button_action_python'] = generate_button_action_python
        template.globals['generate_select_action_python'] = generate_select_action_python
        
        return template.render(
            test_cases=test_cases,
            analysis=analysis,
            url=url
        )
    
    def generate_page_object_model(self, analysis: Dict, page_name: str = "LoginPage") -> str:
        """Generate Page Object Model class"""
        if self.language == "javascript":
            return self._generate_pom_javascript(analysis, page_name)
        else:
            return self._generate_pom_python(analysis, page_name)
    
    def _generate_pom_javascript(self, analysis: Dict, page_name: str) -> str:
        """Generate JavaScript Page Object Model"""
        elements = analysis.get('elements', [])
        forms = analysis.get('forms', [])
        
        template = Template('''class {{ page_name }} {
  constructor(page) {
    this.page = page;
    
    // Locators
    {% for element in elements[:10] %}
    {% if element.get('attributes', {}).get('id') %}
    this.{{ element['attributes']['id']|replace('-', '_') }} = page.locator('#{{ element['attributes']['id'] }}');
    {% elif element.get('attributes', {}).get('name') %}
    this.{{ element['attributes']['name']|replace('-', '_') }} = page.locator('[name="{{ element['attributes']['name'] }}"]');
    {% endif %}
    {% endfor %}
  }
  
  async navigate(url) {
    await this.page.goto(url);
    await this.page.waitForLoadState('networkidle');
  }
  
  {% if forms %}
  async fillForm(data) {
    {% for form in forms[:1] %}
    {% for field in form['fields'] %}
    {% if field.get('name') %}
    if (data.{{ field['name'] }}) {
      await this.{{ field['name']|replace('-', '_') }}.fill(data.{{ field['name'] }});
    }
    {% endif %}
    {% endfor %}
    {% endfor %}
  }
  
  async submit() {
    await this.page.click('[type="submit"]');
  }
  {% endif %}
}

module.exports = { {{ page_name }} };
''')
        
        return template.render(
            page_name=page_name,
            elements=elements,
            forms=forms
        )
    
    def _generate_pom_python(self, analysis: Dict, page_name: str) -> str:
        """Generate Python Page Object Model"""
        elements = analysis.get('elements', [])
        forms = analysis.get('forms', [])
        
        template = Template('''from playwright.sync_api import Page

class {{ page_name }}:
    """Page Object Model for {{ page_name }}"""
    
    def __init__(self, page: Page):
        self.page = page
        
        # Locators
        {% for element in elements[:10] %}
        {% if element.get('attributes', {}).get('id') %}
        self.{{ element['attributes']['id']|replace('-', '_') }} = page.locator('#{{ element['attributes']['id'] }}')
        {% elif element.get('attributes', {}).get('name') %}
        self.{{ element['attributes']['name']|replace('-', '_') }} = page.locator('[name="{{ element['attributes']['name'] }}"]')
        {% endif %}
        {% endfor %}
    
    def navigate(self, url: str):
        """Navigate to the page"""
        self.page.goto(url)
        self.page.wait_for_load_state("networkidle")
    
    {% if forms %}
    def fill_form(self, data: dict):
        """Fill form with provided data"""
        {% for form in forms[:1] %}
        {% for field in form['fields'] %}
        {% if field.get('name') %}
        if "{{ field['name'] }}" in data:
            self.{{ field['name']|replace('-', '_') }}.fill(data["{{ field['name'] }}"])
        {% endif %}
        {% endfor %}
        {% endfor %}
    
    def submit(self):
        """Submit the form"""
        self.page.click('[type="submit"]')
    {% endif %}
''')
        
        return template.render(
            page_name=page_name,
            elements=elements,
            forms=forms
        )


if __name__ == "__main__":
    # Example usage
    from src.generator.test_case_generator import TestCase, TestType, Priority
    
    sample_test_cases = [
        TestCase(
            test_id="TC_001",
            title="Verify login with valid credentials",
            preconditions="User is on login page",
            steps=[
                "Navigate to the page",
                "Enter 'test@example.com' in 'email' field",
                "Enter 'password123' in 'password' field",
                "Click 'Login' button"
            ],
            expected_result="User is logged in successfully",
            priority=Priority.CRITICAL,
            test_type=TestType.POSITIVE,
            tags=['login', 'positive']
        )
    ]
    
    generator = PlaywrightGenerator(language="javascript")
    script = generator.generate_script(sample_test_cases, {}, "https://example.com/login")
    print(script)
