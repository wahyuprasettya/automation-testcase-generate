"""
Test Case Generator Module
Generates manual and automated test cases from DOM analysis
"""
from typing import List, Dict, Optional
from dataclasses import dataclass
from enum import Enum


class TestType(Enum):
    POSITIVE = "Positive"
    NEGATIVE = "Negative"
    EDGE = "Edge Case"
    SMOKE = "Smoke"


class Priority(Enum):
    CRITICAL = "Critical"
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"


@dataclass
class TestCase:
    """Represents a manual test case"""
    test_id: str
    title: str
    preconditions: str
    steps: List[str]
    expected_result: str
    priority: Priority
    test_type: TestType
    tags: List[str] = None
    
    def to_dict(self) -> Dict:
        return {
            'Test Case ID': self.test_id,
            'Title': self.title,
            'Preconditions': self.preconditions,
            'Steps': '\n'.join(f"{i+1}. {step}" for i, step in enumerate(self.steps)),
            'Expected Result': self.expected_result,
            'Priority': self.priority.value,
            'Type': self.test_type.value,
            'Tags': ', '.join(self.tags) if self.tags else ''
        }


class TestCaseGenerator:
    """Generates test cases from DOM analysis"""
    
    def __init__(self, analysis_result: Dict):
        self.analysis = analysis_result
        self.test_cases: List[TestCase] = []
        self.test_counter = 1
        
    def generate_all_test_cases(self) -> List[TestCase]:
        """Generate all test cases"""
        self.test_cases = []
        self.test_counter = 1
        
        # Generate form-based test cases
        for idx, form in enumerate(self.analysis.get('forms', [])):
            self._generate_form_test_cases(form, idx)
        
        # Generate button test cases
        self._generate_button_test_cases()
        
        # Generate navigation test cases
        self._generate_navigation_test_cases()
        
        # Generate input validation test cases
        self._generate_input_validation_test_cases()
        
        return self.test_cases
    
    def _generate_test_id(self, prefix: str = "TC") -> str:
        """Generate unique test case ID"""
        test_id = f"{prefix}_{self.test_counter:03d}"
        self.test_counter += 1
        return test_id
    
    def _generate_form_test_cases(self, form: Dict, form_idx: int):
        """Generate test cases for a form"""
        form_name = form['attributes'].get('id', f'form_{form_idx}')
        fields = form['fields']
        
        # Smoke test - successful form submission
        self._add_form_smoke_test(form_name, fields, form)
        
        # Positive test - valid data
        self._add_form_positive_test(form_name, fields, form)
        
        # Negative tests - validation failures
        self._add_form_negative_tests(form_name, fields, form)
        
        # Edge cases
        self._add_form_edge_cases(form_name, fields, form)
    
    def _add_form_smoke_test(self, form_name: str, fields: List[Dict], form: Dict):
        """Add smoke test for form"""
        steps = ["Navigate to the page"]
        
        for field in fields:
            field_name = field.get('name', field['type'])
            steps.append(f"Enter valid data in '{field_name}' field")
        
        submit_btn = form['submit_buttons'][0] if form['submit_buttons'] else {'text': 'Submit'}
        steps.append(f"Click '{submit_btn['text']}' button")
        
        test_case = TestCase(
            test_id=self._generate_test_id("SMOKE"),
            title=f"Verify {form_name} form submission with valid data",
            preconditions="User is on the page with the form",
            steps=steps,
            expected_result="Form is submitted successfully and user receives success confirmation",
            priority=Priority.CRITICAL,
            test_type=TestType.SMOKE,
            tags=['form', 'smoke', form_name]
        )
        
        self.test_cases.append(test_case)
    
    def _add_form_positive_test(self, form_name: str, fields: List[Dict], form: Dict):
        """Add positive test cases for form"""
        # Test with all valid data
        steps = ["Navigate to the page"]
        
        for field in fields:
            field_name = field.get('name', field['type'])
            field_type = field['type']
            
            # Generate appropriate test data
            if 'email' in field_type:
                test_data = "test@example.com"
            elif 'password' in field_type:
                test_data = "ValidPass123!"
            elif 'number' in field_type:
                test_data = "100"
            elif 'url' in field_type:
                test_data = "https://example.com"
            else:
                test_data = "Valid Test Data"
            
            steps.append(f"Enter '{test_data}' in '{field_name}' field")
        
        submit_btn = form['submit_buttons'][0] if form['submit_buttons'] else {'text': 'Submit'}
        steps.append(f"Click '{submit_btn['text']}' button")
        
        test_case = TestCase(
            test_id=self._generate_test_id(),
            title=f"Verify {form_name} accepts all valid inputs",
            preconditions="User is on the page with the form",
            steps=steps,
            expected_result="All fields accept valid data and form submits successfully",
            priority=Priority.HIGH,
            test_type=TestType.POSITIVE,
            tags=['form', 'positive', form_name]
        )
        
        self.test_cases.append(test_case)
    
    def _add_form_negative_tests(self, form_name: str, fields: List[Dict], form: Dict):
        """Add negative test cases for form validation"""
        required_fields = [f for f in fields if f.get('required')]
        
        # Test 1: Submit empty form
        if required_fields:
            test_case = TestCase(
                test_id=self._generate_test_id(),
                title=f"Verify {form_name} validation for empty required fields",
                preconditions="User is on the page with the form",
                steps=[
                    "Navigate to the page",
                    "Leave all required fields empty",
                    f"Click submit button"
                ],
                expected_result="Form shows validation errors for required fields and does not submit",
                priority=Priority.HIGH,
                test_type=TestType.NEGATIVE,
                tags=['form', 'validation', 'negative', form_name]
            )
            self.test_cases.append(test_case)
        
        # Test 2: Invalid email format
        email_fields = [f for f in fields if 'email' in f['type']]
        for field in email_fields:
            field_name = field.get('name', 'email')
            test_case = TestCase(
                test_id=self._generate_test_id(),
                title=f"Verify {form_name} rejects invalid email format",
                preconditions="User is on the page with the form",
                steps=[
                    "Navigate to the page",
                    f"Enter 'invalid-email' in '{field_name}' field",
                    "Click submit button"
                ],
                expected_result="Form shows email validation error and does not submit",
                priority=Priority.MEDIUM,
                test_type=TestType.NEGATIVE,
                tags=['form', 'validation', 'email', 'negative', form_name]
            )
            self.test_cases.append(test_case)
        
        # Test 3: Password minimum length
        password_fields = [f for f in fields if 'password' in f['type']]
        for field in password_fields:
            field_name = field.get('name', 'password')
            min_length = field['attributes'].get('minlength', '8')
            
            test_case = TestCase(
                test_id=self._generate_test_id(),
                title=f"Verify {form_name} enforces password minimum length",
                preconditions="User is on the page with the form",
                steps=[
                    "Navigate to the page",
                    f"Enter '123' (less than {min_length} characters) in '{field_name}' field",
                    "Click submit button"
                ],
                expected_result=f"Form shows error indicating minimum {min_length} characters required",
                priority=Priority.MEDIUM,
                test_type=TestType.NEGATIVE,
                tags=['form', 'validation', 'password', 'negative', form_name]
            )
            self.test_cases.append(test_case)
    
    def _add_form_edge_cases(self, form_name: str, fields: List[Dict], form: Dict):
        """Add edge case test cases"""
        # Test with maximum length inputs
        for field in fields:
            if 'maxlength' in field.get('attributes', {}):
                field_name = field.get('name', field['type'])
                max_length = field['attributes']['maxlength']
                
                test_case = TestCase(
                    test_id=self._generate_test_id(),
                    title=f"Verify {form_name} handles maximum length input for {field_name}",
                    preconditions="User is on the page with the form",
                    steps=[
                        "Navigate to the page",
                        f"Enter exactly {max_length} characters in '{field_name}' field",
                        "Attempt to enter one more character",
                        "Click submit button"
                    ],
                    expected_result=f"Field accepts exactly {max_length} characters and prevents additional input",
                    priority=Priority.LOW,
                    test_type=TestType.EDGE,
                    tags=['form', 'edge-case', 'maxlength', form_name]
                )
                self.test_cases.append(test_case)
        
        # Test with special characters
        text_fields = [f for f in fields if 'text' in f['type'] or f['type'] == 'input_text']
        if text_fields:
            field = text_fields[0]
            field_name = field.get('name', 'text_field')
            
            test_case = TestCase(
                test_id=self._generate_test_id(),
                title=f"Verify {form_name} handles special characters in {field_name}",
                preconditions="User is on the page with the form",
                steps=[
                    "Navigate to the page",
                    f"Enter special characters '<script>alert(1)</script>' in '{field_name}' field",
                    "Click submit button"
                ],
                expected_result="Form either sanitizes input or shows appropriate error message",
                priority=Priority.MEDIUM,
                test_type=TestType.EDGE,
                tags=['form', 'edge-case', 'security', 'xss', form_name]
            )
            self.test_cases.append(test_case)
    
    def _generate_button_test_cases(self):
        """Generate test cases for standalone buttons"""
        elements = self.analysis.get('elements', [])
        buttons = [el for el in elements if el['element_type'] == 'button']
        
        for button in buttons[:5]:  # Limit to first 5 buttons to avoid overwhelming output
            button_text = button.get('text', 'Button')
            button_id = button['attributes'].get('id', 'button')
            
            # Skip submit buttons (already covered in form tests)
            if button['attributes'].get('type') == 'submit':
                continue
            
            test_case = TestCase(
                test_id=self._generate_test_id(),
                title=f"Verify '{button_text}' button functionality",
                preconditions="User is on the page",
                steps=[
                    "Navigate to the page",
                    f"Locate '{button_text}' button",
                    "Click the button"
                ],
                expected_result="Button performs expected action (navigation, modal open, etc.)",
                priority=Priority.MEDIUM,
                test_type=TestType.POSITIVE,
                tags=['button', 'interaction', button_id]
            )
            self.test_cases.append(test_case)
    
    def _generate_navigation_test_cases(self):
        """Generate test cases for navigation links"""
        navigation = self.analysis.get('navigation', [])
        
        # Group links by common patterns
        important_links = []
        for link in navigation[:10]:  # Limit to first 10 links
            href = link['attributes'].get('href', '')
            text = link.get('text', '')
            
            # Skip empty links and anchors
            if not href or href.startswith('#'):
                continue
            
            important_links.append(link)
        
        if important_links:
            # Create a smoke test for navigation
            test_case = TestCase(
                test_id=self._generate_test_id("SMOKE"),
                title="Verify main navigation links are functional",
                preconditions="User is on the homepage",
                steps=[
                    "Navigate to the page",
                    "Identify all navigation links",
                    "Click each navigation link",
                    "Verify page loads successfully"
                ],
                expected_result="All navigation links lead to valid pages without errors",
                priority=Priority.CRITICAL,
                test_type=TestType.SMOKE,
                tags=['navigation', 'smoke', 'links']
            )
            self.test_cases.append(test_case)
    
    def _generate_input_validation_test_cases(self):
        """Generate validation-specific test cases"""
        elements = self.analysis.get('elements', [])
        
        for element in elements:
            validations = element.get('validations', [])
            
            for validation in validations:
                val_type = validation.get('type')
                
                if val_type == 'pattern':
                    field_name = element['attributes'].get('name', 'field')
                    pattern = validation.get('value', '')
                    
                    test_case = TestCase(
                        test_id=self._generate_test_id(),
                        title=f"Verify pattern validation for {field_name}",
                        preconditions="User is on the page",
                        steps=[
                            "Navigate to the page",
                            f"Enter data that doesn't match pattern '{pattern}' in '{field_name}'",
                            "Attempt to submit or move to next field"
                        ],
                        expected_result="Validation error is displayed for pattern mismatch",
                        priority=Priority.MEDIUM,
                        test_type=TestType.NEGATIVE,
                        tags=['validation', 'pattern', field_name]
                    )
                    self.test_cases.append(test_case)


if __name__ == "__main__":
    # Example usage
    sample_analysis = {
        'forms': [{
            'attributes': {'id': 'login-form'},
            'fields': [
                {'type': 'input_email', 'name': 'email', 'required': True, 'attributes': {}},
                {'type': 'input_password', 'name': 'password', 'required': True, 'attributes': {'minlength': '8'}}
            ],
            'submit_buttons': [{'text': 'Login', 'attributes': {}}]
        }],
        'elements': [],
        'navigation': []
    }
    
    generator = TestCaseGenerator(sample_analysis)
    test_cases = generator.generate_all_test_cases()
    
    for tc in test_cases:
        print(f"\n{tc.test_id}: {tc.title}")
        print(f"Type: {tc.test_type.value}, Priority: {tc.priority.value}")
