"""
Excel Exporter Module
Exports test cases to Excel format
"""
try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False
    
from typing import List
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils.dataframe import dataframe_to_rows


class ExcelExporter:
    """Exports test cases to Excel format"""
    
    def __init__(self):
        self.workbook = None
        
    def export_test_cases(self, test_cases: List, output_path: str):
        """Export test cases to Excel file"""
        # Convert test cases to list of dicts
        test_case_dicts = [tc.to_dict() for tc in test_cases]
        
        # Create Excel workbook with formatting (without pandas)
        self._create_formatted_excel_direct(test_case_dicts, output_path)
        
    def _create_formatted_excel_direct(self, test_case_dicts: List[dict], output_path: str):
        """Create formatted Excel file without pandas"""
        wb = Workbook()
        ws = wb.active
        ws.title = "Test Cases"
        
        if not test_case_dicts:
            wb.save(output_path)
            return
        
        # Define styles
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF", size=12)
        
        priority_colors = {
            'Critical': 'FF0000',
            'High': 'FFA500',
            'Medium': 'FFFF00',
            'Low': '90EE90'
        }
        
        type_colors = {
            'Smoke': 'E6E6FA',
            'Positive': 'D4EDDA',
            'Negative': 'F8D7DA',
            'Edge Case': 'FFF3CD'
        }
        
        # Get headers from first test case
        headers = list(test_case_dicts[0].keys())
        
        # Write headers
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_num, value=header)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        
        # Write data
        for row_num, test_case in enumerate(test_case_dicts, 2):
            for col_num, header in enumerate(headers, 1):
                value = test_case.get(header, '')
                cell = ws.cell(row=row_num, column=col_num, value=value)
                cell.alignment = Alignment(vertical='top', wrap_text=True)
                
                # Apply conditional formatting
                if header == 'Priority' and value in priority_colors:
                    cell.fill = PatternFill(start_color=priority_colors[value], 
                                          end_color=priority_colors[value], 
                                          fill_type="solid")
                
                if header == 'Type' and value in type_colors:
                    cell.fill = PatternFill(start_color=type_colors[value], 
                                          end_color=type_colors[value], 
                                          fill_type="solid")
        
        # Adjust column widths
        column_widths = {
            'Test Case ID': 15,
            'Title': 40,
            'Preconditions': 30,
            'Steps': 50,
            'Expected Result': 40,
            'Priority': 12,
            'Type': 15,
            'Tags': 25
        }
        
        for col_num, header in enumerate(headers, 1):
            if header in column_widths:
                ws.column_dimensions[chr(64 + col_num)].width = column_widths[header]
        
        # Add borders
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        for row in ws.iter_rows(min_row=1, max_row=ws.max_row, min_col=1, max_col=ws.max_column):
            for cell in row:
                cell.border = thin_border
        
        # Freeze header row
        ws.freeze_panes = 'A2'
        
        # Add auto-filter
        ws.auto_filter.ref = ws.dimensions
        
        # Save workbook
        wb.save(output_path)
    
    def _create_formatted_excel(self, df, output_path: str):
        """Create formatted Excel file"""
        wb = Workbook()
        ws = wb.active
        ws.title = "Test Cases"
        
        # Define styles
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF", size=12)
        
        priority_colors = {
            'Critical': 'FF0000',
            'High': 'FFA500',
            'Medium': 'FFFF00',
            'Low': '90EE90'
        }
        
        type_colors = {
            'Smoke': 'E6E6FA',
            'Positive': 'D4EDDA',
            'Negative': 'F8D7DA',
            'Edge Case': 'FFF3CD'
        }
        
        # Write headers
        headers = list(df.columns)
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_num, value=header)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        
        # Write data
        for row_num, row_data in enumerate(df.values, 2):
            for col_num, value in enumerate(row_data, 1):
                cell = ws.cell(row=row_num, column=col_num, value=value)
                cell.alignment = Alignment(vertical='top', wrap_text=True)
                
                # Apply conditional formatting
                header = headers[col_num - 1]
                
                if header == 'Priority' and value in priority_colors:
                    cell.fill = PatternFill(start_color=priority_colors[value], 
                                          end_color=priority_colors[value], 
                                          fill_type="solid")
                
                if header == 'Type' and value in type_colors:
                    cell.fill = PatternFill(start_color=type_colors[value], 
                                          end_color=type_colors[value], 
                                          fill_type="solid")
        
        # Adjust column widths
        column_widths = {
            'Test Case ID': 15,
            'Title': 40,
            'Preconditions': 30,
            'Steps': 50,
            'Expected Result': 40,
            'Priority': 12,
            'Type': 15,
            'Tags': 25
        }
        
        for col_num, header in enumerate(headers, 1):
            if header in column_widths:
                ws.column_dimensions[chr(64 + col_num)].width = column_widths[header]
        
        # Add borders
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        for row in ws.iter_rows(min_row=1, max_row=ws.max_row, min_col=1, max_col=ws.max_column):
            for cell in row:
                cell.border = thin_border
        
        # Freeze header row
        ws.freeze_panes = 'A2'
        
        # Add auto-filter
        ws.auto_filter.ref = ws.dimensions
        
        # Save workbook
        wb.save(output_path)
        
    def export_analysis_summary(self, analysis: dict, output_path: str):
        """Export DOM analysis summary to Excel"""
        wb = Workbook()
        
        # Summary sheet
        ws_summary = wb.active
        ws_summary.title = "Analysis Summary"
        
        summary = analysis.get('summary', {})
        summary_data = [
            ['Metric', 'Value'],
            ['Total Elements', summary.get('total_elements', 0)],
            ['Total Forms', summary.get('total_forms', 0)],
            ['Total Navigation Links', summary.get('total_navigation', 0)],
            ['Forms with Validation', summary.get('forms_with_validation', 0)]
        ]
        
        for row_num, row_data in enumerate(summary_data, 1):
            for col_num, value in enumerate(row_data, 1):
                cell = ws_summary.cell(row=row_num, column=col_num, value=value)
                if row_num == 1:
                    cell.font = Font(bold=True)
                    cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
                    cell.font = Font(bold=True, color="FFFFFF")
        
        # Element breakdown sheet
        ws_breakdown = wb.create_sheet("Element Breakdown")
        breakdown = summary.get('element_breakdown', {})
        breakdown_data = [['Element Type', 'Count']]
        breakdown_data.extend([[k, v] for k, v in breakdown.items()])
        
        for row_num, row_data in enumerate(breakdown_data, 1):
            for col_num, value in enumerate(row_data, 1):
                cell = ws_breakdown.cell(row=row_num, column=col_num, value=value)
                if row_num == 1:
                    cell.font = Font(bold=True)
                    cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
                    cell.font = Font(bold=True, color="FFFFFF")
        
        # Forms detail sheet
        if analysis.get('forms'):
            ws_forms = wb.create_sheet("Forms Detail")
            forms_data = [['Form ID', 'Field Count', 'Required Fields', 'Submit Buttons']]
            
            for idx, form in enumerate(analysis['forms']):
                form_id = form['attributes'].get('id', f'form_{idx}')
                field_count = len(form['fields'])
                required_count = sum(1 for f in form['fields'] if f.get('required'))
                submit_count = len(form['submit_buttons'])
                
                forms_data.append([form_id, field_count, required_count, submit_count])
            
            for row_num, row_data in enumerate(forms_data, 1):
                for col_num, value in enumerate(row_data, 1):
                    cell = ws_forms.cell(row=row_num, column=col_num, value=value)
                    if row_num == 1:
                        cell.font = Font(bold=True)
                        cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
                        cell.font = Font(bold=True, color="FFFFFF")
        
        wb.save(output_path)


class MarkdownExporter:
    """Exports test cases to Markdown format"""
    
    @staticmethod
    def export_test_cases(test_cases: List, output_path: str):
        """Export test cases to Markdown file"""
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("# Test Cases\n\n")
            f.write(f"**Total Test Cases:** {len(test_cases)}\n\n")
            
            # Group by type
            test_types = {}
            for tc in test_cases:
                test_type = tc.test_type.value
                if test_type not in test_types:
                    test_types[test_type] = []
                test_types[test_type].append(tc)
            
            for test_type, cases in test_types.items():
                f.write(f"## {test_type} Tests ({len(cases)})\n\n")
                
                for tc in cases:
                    f.write(f"### {tc.test_id}: {tc.title}\n\n")
                    f.write(f"**Priority:** {tc.priority.value}  \n")
                    f.write(f"**Type:** {tc.test_type.value}  \n")
                    if tc.tags:
                        f.write(f"**Tags:** {', '.join(tc.tags)}  \n")
                    f.write(f"\n**Preconditions:**  \n{tc.preconditions}\n\n")
                    
                    f.write("**Steps:**\n")
                    for i, step in enumerate(tc.steps, 1):
                        f.write(f"{i}. {step}\n")
                    
                    f.write(f"\n**Expected Result:**  \n{tc.expected_result}\n\n")
                    f.write("---\n\n")


if __name__ == "__main__":
    # Example usage
    from src.generator.test_case_generator import TestCase, TestType, Priority
    
    sample_test_cases = [
        TestCase(
            test_id="TC_001",
            title="Verify login with valid credentials",
            preconditions="User is on login page",
            steps=[
                "Navigate to login page",
                "Enter valid email",
                "Enter valid password",
                "Click login button"
            ],
            expected_result="User is logged in successfully",
            priority=Priority.CRITICAL,
            test_type=TestType.POSITIVE,
            tags=['login', 'smoke']
        )
    ]
    
    exporter = ExcelExporter()
    exporter.export_test_cases(sample_test_cases, "test_cases.xlsx")
    print("Excel file created successfully!")
