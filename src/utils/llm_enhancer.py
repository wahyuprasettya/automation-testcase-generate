"""
LLM Integration Module
Menggunakan LLM untuk meningkatkan akurasi test case generation
"""
import os
import json
from typing import List, Dict, Optional
from dataclasses import dataclass

try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

try:
    import anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False


@dataclass
class LLMConfig:
    """Configuration for LLM"""
    provider: str = "gemini"  # gemini, openai, anthropic, ollama
    model: str = "gemini-1.5-flash"
    api_key: Optional[str] = None
    temperature: float = 0.7
    max_tokens: int = 2000


class LLMEnhancer:
    """Enhance test case generation using LLM"""
    
    def __init__(self, config: Optional[LLMConfig] = None):
        self.config = config or LLMConfig()
        self._setup_client()
    
    def _setup_client(self):
        """Setup LLM client based on provider"""
        if self.config.provider == "gemini":
            if not GEMINI_AVAILABLE:
                raise ImportError("google-generativeai not installed. Run: pip install google-generativeai")
            
            api_key = self.config.api_key or os.getenv("GEMINI_API_KEY")
            if not api_key:
                raise ValueError("GEMINI_API_KEY not found in environment")
            
            genai.configure(api_key=api_key)
            self.client = genai.GenerativeModel(self.config.model)
            
        elif self.config.provider == "openai":
            if not OPENAI_AVAILABLE:
                raise ImportError("openai not installed. Run: pip install openai")
            
            api_key = self.config.api_key or os.getenv("OPENAI_API_KEY")
            self.client = openai.OpenAI(api_key=api_key)
            
        elif self.config.provider == "anthropic":
            if not ANTHROPIC_AVAILABLE:
                raise ImportError("anthropic not installed. Run: pip install anthropic")
            
            api_key = self.config.api_key or os.getenv("ANTHROPIC_API_KEY")
            self.client = anthropic.Anthropic(api_key=api_key)
    
    def enhance_test_cases(self, analysis: Dict, test_cases: List) -> List:
        """
        Enhance test cases using LLM
        
        Args:
            analysis: DOM analysis result
            test_cases: Generated test cases
        
        Returns:
            Enhanced test cases with better descriptions and test data
        """
        print("\n🤖 Enhancing test cases with LLM...")
        
        # Prepare context for LLM
        context = self._prepare_context(analysis)
        
        enhanced_cases = []
        for tc in test_cases:
            try:
                enhanced = self._enhance_single_test_case(tc, context)
                enhanced_cases.append(enhanced)
            except Exception as e:
                print(f"   ⚠️  Failed to enhance {tc.test_id}: {str(e)}")
                enhanced_cases.append(tc)  # Use original if enhancement fails
        
        print(f"   ✅ Enhanced {len(enhanced_cases)} test cases")
        return enhanced_cases
    
    def _prepare_context(self, analysis: Dict) -> str:
        """Prepare context about the page for LLM"""
        context = f"""
Page Analysis:
- Total Elements: {analysis.get('total_elements', 0)}
- Forms: {len(analysis.get('forms', []))}
- Page Title: {analysis.get('title', 'Unknown')}
- URL: {analysis.get('url', 'Unknown')}

Form Details:
"""
        for idx, form in enumerate(analysis.get('forms', []), 1):
            context += f"\nForm {idx}:\n"
            for field in form.get('fields', []):
                context += f"  - {field.get('type', 'unknown')}: {field.get('name', 'unnamed')}"
                if field.get('required'):
                    context += " (required)"
                context += "\n"
        
        return context
    
    def _enhance_single_test_case(self, test_case, context: str):
        """Enhance a single test case"""
        prompt = f"""
You are a QA expert. Enhance this test case to be more specific and realistic.

{context}

Current Test Case:
- ID: {test_case.test_id}
- Title: {test_case.title}
- Type: {test_case.test_type.value}
- Priority: {test_case.priority.value}
- Steps: {json.dumps(test_case.steps, indent=2)}
- Expected Result: {test_case.expected_result}

Please provide:
1. A more descriptive title
2. More specific and realistic test steps with actual test data
3. A more detailed expected result
4. Suggested additional edge cases (if applicable)

Return ONLY a JSON object with this structure:
{{
    "enhanced_title": "...",
    "enhanced_steps": ["step 1", "step 2", ...],
    "enhanced_expected_result": "...",
    "suggested_test_data": {{"field_name": "realistic_value"}},
    "additional_edge_cases": ["edge case 1", "edge case 2"]
}}
"""
        
        response = self._call_llm(prompt)
        
        try:
            enhancements = json.loads(response)
            
            # Update test case with enhancements
            if enhancements.get('enhanced_title'):
                test_case.title = enhancements['enhanced_title']
            
            if enhancements.get('enhanced_steps'):
                test_case.steps = enhancements['enhanced_steps']
            
            if enhancements.get('enhanced_expected_result'):
                test_case.expected_result = enhancements['enhanced_expected_result']
            
            # Store additional suggestions as tags
            if enhancements.get('additional_edge_cases'):
                if not test_case.tags:
                    test_case.tags = []
                test_case.tags.append('llm_enhanced')
            
        except json.JSONDecodeError:
            print(f"   ⚠️  Failed to parse LLM response for {test_case.test_id}")
        
        return test_case
    
    def generate_realistic_test_data(self, field_info: Dict) -> str:
        """Generate realistic test data for a field using LLM"""
        prompt = f"""
Generate realistic test data for this form field:

Field Type: {field_info.get('type', 'text')}
Field Name: {field_info.get('name', 'unknown')}
Required: {field_info.get('required', False)}
Validations: {json.dumps(field_info.get('validations', []))}

Provide realistic test data that would be used in a real application.
Return ONLY the test data value, nothing else.

Examples:
- For email: john.doe@example.com
- For phone: +62 812-3456-7890
- For name: John Doe
- For address: Jl. Sudirman No. 123, Jakarta
"""
        
        return self._call_llm(prompt).strip()
    
    def infer_additional_validations(self, field_info: Dict) -> List[Dict]:
        """Use LLM to infer additional validation rules"""
        prompt = f"""
Analyze this form field and suggest additional validation rules:

Field Type: {field_info.get('type', 'text')}
Field Name: {field_info.get('name', 'unknown')}
Current Validations: {json.dumps(field_info.get('validations', []))}

Suggest additional validation rules that should be tested.
Return ONLY a JSON array of validation objects.

Example format:
[
    {{"type": "format", "description": "Should accept international phone format"}},
    {{"type": "length", "description": "Should not exceed 100 characters"}}
]
"""
        
        response = self._call_llm(prompt)
        
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return []
    
    def generate_edge_cases(self, element_info: Dict) -> List[str]:
        """Generate edge cases using LLM"""
        prompt = f"""
Generate edge case scenarios for testing this UI element:

Element Type: {element_info.get('element_type', 'unknown')}
Attributes: {json.dumps(element_info.get('attributes', {}))}
Validations: {json.dumps(element_info.get('validations', []))}

Suggest edge cases that should be tested.
Return ONLY a JSON array of edge case descriptions.

Example:
[
    "Test with maximum allowed characters",
    "Test with special characters (emoji, unicode)",
    "Test with SQL injection attempt",
    "Test with XSS payload"
]
"""
        
        response = self._call_llm(prompt)
        
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return []
    
    def improve_test_description(self, test_case) -> str:
        """Improve test case description using LLM"""
        prompt = f"""
Improve this test case description to be more clear and professional:

Current Title: {test_case.title}
Type: {test_case.test_type.value}
Steps: {json.dumps(test_case.steps)}

Provide a clear, concise, and professional test case title.
Return ONLY the improved title, nothing else.
"""
        
        return self._call_llm(prompt).strip()
    
    def _call_llm(self, prompt: str) -> str:
        """Call LLM API based on provider"""
        try:
            if self.config.provider == "gemini":
                response = self.client.generate_content(
                    prompt,
                    generation_config=genai.GenerationConfig(
                        temperature=self.config.temperature,
                        max_output_tokens=self.config.max_tokens,
                    )
                )
                return response.text
            
            elif self.config.provider == "openai":
                response = self.client.chat.completions.create(
                    model=self.config.model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=self.config.temperature,
                    max_tokens=self.config.max_tokens
                )
                return response.choices[0].message.content
            
            elif self.config.provider == "anthropic":
                response = self.client.messages.create(
                    model=self.config.model,
                    max_tokens=self.config.max_tokens,
                    temperature=self.config.temperature,
                    messages=[{"role": "user", "content": prompt}]
                )
                return response.content[0].text
            
            else:
                raise ValueError(f"Unsupported provider: {self.config.provider}")
        
        except Exception as e:
            print(f"   ⚠️  LLM call failed: {str(e)}")
            return ""


# Helper function for easy integration
def enhance_with_llm(analysis: Dict, test_cases: List, 
                     provider: str = "gemini", 
                     api_key: Optional[str] = None) -> List:
    """
    Convenience function to enhance test cases with LLM
    
    Args:
        analysis: DOM analysis result
        test_cases: Generated test cases
        provider: LLM provider (gemini, openai, anthropic)
        api_key: API key (optional, will use env var if not provided)
    
    Returns:
        Enhanced test cases
    """
    config = LLMConfig(provider=provider, api_key=api_key)
    enhancer = LLMEnhancer(config)
    return enhancer.enhance_test_cases(analysis, test_cases)


if __name__ == "__main__":
    print("=" * 70)
    print("LLM ENHANCER - Example Usage")
    print("=" * 70)
    
    print("\n📝 Setup:")
    print("1. Set API key:")
    print("   export GEMINI_API_KEY='your-api-key'")
    print("   # or")
    print("   export OPENAI_API_KEY='your-api-key'")
    print("   # or")
    print("   export ANTHROPIC_API_KEY='your-api-key'")
    
    print("\n2. Install dependencies:")
    print("   pip install google-generativeai  # For Gemini")
    print("   pip install openai               # For OpenAI")
    print("   pip install anthropic            # For Claude")
    
    print("\n📝 Usage in code:")
    print("""
from src.utils.llm_enhancer import enhance_with_llm

# After generating test cases
enhanced_test_cases = enhance_with_llm(
    analysis=analysis,
    test_cases=test_cases,
    provider='gemini'  # or 'openai', 'anthropic'
)
""")
    
    print("\n" + "=" * 70)
