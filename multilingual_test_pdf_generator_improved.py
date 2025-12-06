#!/usr/bin/env python3
"""
Improved PDF generator for multilingual test results
Handles character encoding properly and includes full responses
"""

import json
from datetime import datetime
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
import re

def load_json_data(filename):
    """Load JSON data with proper UTF-8 encoding"""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading JSON file: {e}")
        return None

def clean_text_for_pdf(text):
    """Clean text for PDF generation, handling special characters"""
    if not text:
        return ""
    
    # Replace problematic characters
    text = text.replace('**', '')  # Remove markdown bold
    text = text.replace('*', '•')  # Replace asterisks with bullets
    text = text.replace('[', '(').replace(']', ')')  # Replace brackets
    text = text.replace('Discover now', 'Discover now')  # Clean up links
    
    # Handle HTML tags more carefully
    text = re.sub(r'<strong[^>]*>(.*?)</strong>', r'\1', text, flags=re.DOTALL)
    text = re.sub(r'<br[^>]*>', '\n', text)
    text = re.sub(r'<[^>]+>', '', text)  # Remove any remaining HTML tags
    
    # Clean up extra whitespace
    text = re.sub(r'\n\s*\n', '\n\n', text)
    text = re.sub(r'[ \t]+', ' ', text)
    text = text.strip()
    
    # Truncate very long responses for PDF
    if len(text) > 2000:
        text = text[:2000] + "... (response truncated for PDF display)"
    
    return text

def create_header_footer(canvas, doc):
    """Create header and footer for PDF pages"""
    canvas.saveState()
    
    # Header
    canvas.setFont('Helvetica-Bold', 12)
    canvas.drawString(inch, doc.height + inch + 0.2*inch, "IvyBears Multilingual Chatbot Test Report")
    
    # Footer
    canvas.setFont('Helvetica', 9)
    canvas.drawString(inch, 0.5*inch, f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    canvas.drawRightString(doc.width + inch, 0.5*inch, f"Page {doc.page}")
    
    canvas.restoreState()

def create_pdf_report(json_data, output_filename):
    """Create comprehensive PDF report"""
    if not json_data:
        print("No data to generate PDF")
        return False
    
    try:
        doc = SimpleDocTemplate(
            output_filename,
            pagesize=A4,
            rightMargin=inch,
            leftMargin=inch,
            topMargin=inch + 0.5*inch,
            bottomMargin=inch + 0.5*inch
        )
        
        # Get styles
        styles = getSampleStyleSheet()
        
        # Create custom styles with better character support
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=HexColor('#2E86AB')
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=14,
            spaceAfter=12,
            textColor=HexColor('#A23B72')
        )
        
        subheading_style = ParagraphStyle(
            'CustomSubHeading',
            parent=styles['Heading3'],
            fontSize=12,
            spaceAfter=8,
            textColor=HexColor('#F18F01')
        )
        
        body_style = ParagraphStyle(
            'CustomBody',
            parent=styles['Normal'],
            fontSize=10,
            spaceAfter=6,
            alignment=TA_JUSTIFY,
            leftIndent=0,
            rightIndent=0
        )
        
        story = []
        
        # Title Page
        story.append(Spacer(1, 1*inch))
        story.append(Paragraph("IvyBears Multilingual Chatbot", title_style))
        story.append(Paragraph("Comprehensive Test Report", title_style))
        story.append(Spacer(1, 0.5*inch))
        
        # Test metadata
        test_date = json_data.get('test_metadata', {}).get('date', 'Unknown')
        story.append(Paragraph(f"Test Date: {test_date}", body_style))
        story.append(Spacer(1, 0.3*inch))
        
        # Executive Summary
        story.append(Paragraph("Executive Summary", heading_style))
        summary = json_data.get('summary', {})
        story.append(Paragraph(f"Total Tests: {summary.get('total_tests', 0)}", body_style))
        story.append(Paragraph(f"Success Rate: {summary.get('success_rate', 0)}%", body_style))
        story.append(Paragraph(f"Average Response Time: {summary.get('average_response_time', 0)} seconds", body_style))
        story.append(Spacer(1, 0.3*inch))
        
        # Language Performance Summary
        story.append(Paragraph("Language Performance Summary", heading_style))
        lang_stats = summary.get('language_stats', {})
        
        # Create table for language statistics
        lang_data = [['Language', 'Tests', 'Success Rate', 'Avg Response Time']]
        for lang, stats in lang_stats.items():
            lang_name = {
                'en': 'English',
                'zh': 'Chinese', 
                'de': 'German',
                'es': 'Spanish'
            }.get(lang, lang.upper())
            lang_data.append([
                lang_name,
                str(stats.get('total', 0)),
                f"{stats.get('success_rate', 0)}%",
                f"{stats.get('average_response_time', 0)}s"
            ])
        
        lang_table = Table(lang_data)
        lang_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), HexColor('#2E86AB')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(lang_table)
        story.append(PageBreak())
        
        # Detailed Results by Language
        results = json_data.get('results', {})
        
        for lang_code, lang_name in [('en', 'English'), ('zh', 'Chinese'), ('de', 'German'), ('es', 'Spanish')]:
            if lang_code in results:
                story.append(Paragraph(f"Detailed Results - {lang_name}", heading_style))
                story.append(Spacer(1, 0.2*inch))
                
                for i, test_result in enumerate(results[lang_code], 1):
                    # Question
                    story.append(Paragraph(f"Q{i}: {test_result.get('question', 'Unknown')}", subheading_style))
                    
                    # Response
                    response_text = clean_text_for_pdf(test_result.get('response', ''))
                    story.append(Paragraph("Response:", subheading_style))
                    story.append(Paragraph(response_text, body_style))
                    
                    # Test details
                    story.append(Spacer(1, 0.1*inch))
                    details_data = [
                        ['Response Length', f"{test_result.get('response_length', 0)} characters"],
                        ['Response Time', f"{test_result.get('time', 0)} seconds"],
                        ['Status', test_result.get('status', 'unknown').capitalize()]
                    ]
                    
                    details_table = Table(details_data, colWidths=[2*inch, 3*inch])
                    details_table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (0, -1), HexColor('#F18F01')),
                        ('TEXTCOLOR', (0, 0), (0, -1), colors.whitesmoke),
                        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                        ('BACKGROUND', (1, 0), (1, -1), colors.beige),
                        ('GRID', (0, 0), (-1, -1), 1, colors.black),
                        ('FONTSIZE', (0, 0), (-1, -1), 9)
                    ]))
                    
                    story.append(details_table)
                    story.append(Spacer(1, 0.3*inch))
                
                story.append(PageBreak())
        
        # Build PDF
        doc.build(story, onFirstPage=create_header_footer, onLaterPages=create_header_footer)
        print(f"✅ PDF report generated successfully: {output_filename}")
        return True
        
    except Exception as e:
        print(f"❌ Error generating PDF: {e}")
        return False

def main():
    """Main function"""
    print("📄 Generating multilingual test PDF report...")
    
    # Load JSON data
    json_filename = "suggestions_test_report_full.json"
    json_data = load_json_data(json_filename)
    
    if not json_data:
        print("❌ Failed to load JSON data")
        return
    
    # Generate PDF filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    pdf_filename = f"multilingual_test_report_improved_{timestamp}.pdf"
    
    # Create PDF report
    success = create_pdf_report(json_data, pdf_filename)
    
    if success:
        print(f"\n✅ PDF report generated successfully!")
        print(f"📄 File: {pdf_filename}")
        print(f"📊 Total Tests: {json_data.get('summary', {}).get('total_tests', 0)}")
        print(f"🎯 Success Rate: {json_data.get('summary', {}).get('success_rate', 0)}%")
        print(f"🌍 Languages: {', '.join(json_data.get('results', {}).keys())}")
    else:
        print("❌ Failed to generate PDF report")

if __name__ == "__main__":
    main()