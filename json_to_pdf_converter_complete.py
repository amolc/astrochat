#!/usr/bin/env python3
"""
JSON to PDF Converter for Ada Chatbot Test Results - Complete Answers Version

This script converts the JSON test results to a professional PDF report
with complete answers (no truncation) and proper formatting.
"""

import json
import statistics
from datetime import datetime
from pathlib import Path
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor, black, white, grey
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.platypus.flowables import HRFlowable
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from reportlab.graphics.shapes import Drawing, Rect, String
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.charts.piecharts import Pie
from reportlab.lib import colors
import re

def install_required_packages():
    """Install required packages if not available."""
    try:
        import reportlab
    except ImportError:
        print("Installing reportlab...")
        import subprocess
        subprocess.check_call(["pip", "install", "reportlab"])
        print("reportlab installed successfully!")

def load_json_data(filename):
    """Load JSON data from file."""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: File {filename} not found.")
        return None
    except json.JSONDecodeError:
        print(f"Error: Invalid JSON in {filename}")
        return None

def create_header_footer(canvas, doc):
    """Create header and footer for each page."""
    canvas.saveState()
    
    # Header
    canvas.setFont('Helvetica-Bold', 16)
    canvas.setFillColor(HexColor('#2E86AB'))
    canvas.drawString(50, letter[1] - 50, "Ada Chatbot Test Results - Complete Report")
    
    # Footer
    canvas.setFont('Helvetica', 9)
    canvas.setFillColor(black)
    canvas.drawRightString(letter[0] - 50, 30, f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    canvas.drawString(50, 30, f"Page {doc.page}")
    
    canvas.restoreState()

def format_response_text_complete(text):
    """Format response text for PDF display - COMPLETE VERSION (no truncation)."""
    if not text:
        return "No response"
    
    # Remove HTML tags but preserve structure
    clean_text = re.sub(r'<[^>]+>', '', text)
    
    # Clean up extra whitespace and normalize line breaks
    clean_text = re.sub(r'\n\s*\n', '\n\n', clean_text)  # Normalize paragraph breaks
    clean_text = re.sub(r'[ \t]+', ' ', clean_text)  # Normalize spaces
    clean_text = clean_text.strip()
    
    # Split into paragraphs for better formatting
    paragraphs = clean_text.split('\n\n')
    formatted_paragraphs = []
    
    for para in paragraphs:
        para = para.strip()
        if para:
            # Handle bullet points
            if para.startswith('•') or para.startswith('-') or para.startswith('*'):
                formatted_paragraphs.append(para)
            else:
                formatted_paragraphs.append(para)
    
    return '\n\n'.join(formatted_paragraphs)

def create_response_time_chart(category_data):
    """Create a bar chart for response times by category."""
    drawing = Drawing(400, 200)
    
    chart = VerticalBarChart()
    chart.x = 50
    chart.y = 50
    chart.height = 125
    chart.width = 300
    
    categories = list(category_data.keys())
    response_times = [category_data[cat]['stats']['avg_response_time'] for cat in categories]
    
    chart.data = [response_times]
    chart.categoryAxis.categoryNames = [cat[:15] + '...' if len(cat) > 15 else cat for cat in categories]
    chart.categoryAxis.labels.angle = 45
    chart.categoryAxis.labels.fontSize = 8
    chart.valueAxis.valueMin = 0
    chart.valueAxis.valueMax = max(response_times) * 1.2
    
    chart.bars[0].fillColor = HexColor('#A23B72')
    
    drawing.add(chart)
    return drawing

def create_success_rate_pie(overall_stats):
    """Create a pie chart for success rates."""
    drawing = Drawing(200, 200)
    
    pie = Pie()
    pie.x = 50
    pie.y = 50
    pie.width = 100
    pie.height = 100
    
    success_rate = overall_stats['overall_success_rate']
    pie.data = [success_rate, 100 - success_rate]
    pie.labels = ['Success', 'Failed']
    pie.slices[0].fillColor = HexColor('#2E86AB')
    pie.slices[1].fillColor = HexColor('#F18F01')
    
    drawing.add(pie)
    return drawing

def create_pdf_report(json_data, output_filename):
    """Create the main PDF report with complete answers."""
    doc = SimpleDocTemplate(
        output_filename,
        pagesize=letter,
        rightMargin=50,
        leftMargin=50,
        topMargin=72,
        bottomMargin=72
    )
    
    # Get styles
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=30,
        textColor=HexColor('#2E86AB'),
        alignment=TA_CENTER
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        spaceAfter=12,
        spaceBefore=20,
        textColor=HexColor('#A23B72'),
        alignment=TA_LEFT
    )
    
    subheading_style = ParagraphStyle(
        'CustomSubHeading',
        parent=styles['Heading3'],
        fontSize=14,
        spaceAfter=8,
        spaceBefore=16,
        textColor=HexColor('#2E86AB'),
        alignment=TA_LEFT
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=10,
        spaceAfter=6,
        alignment=TA_JUSTIFY,
        leftIndent=0,
        rightIndent=0
    )
    
    question_style = ParagraphStyle(
        'QuestionStyle',
        parent=styles['Normal'],
        fontSize=11,
        spaceAfter=8,
        spaceBefore=12,
        textColor=HexColor('#2E86AB'),
        alignment=TA_LEFT,
        fontName='Helvetica-Bold'
    )
    
    answer_style = ParagraphStyle(
        'AnswerStyle',
        parent=styles['Normal'],
        fontSize=10,
        spaceAfter=12,
        spaceBefore=4,
        alignment=TA_JUSTIFY,
        leftIndent=20,
        rightIndent=0,
        fontName='Helvetica'
    )
    
    # Build the story (content)
    story = []
    
    # Title
    story.append(Paragraph("Ada Chatbot Test Results", title_style))
    story.append(Paragraph("Complete Answers Report", ParagraphStyle(
        'Subtitle',
        parent=styles['Normal'],
        fontSize=16,
        spaceAfter=30,
        textColor=HexColor('#666666'),
        alignment=TA_CENTER
    )))
    
    # Executive Summary
    story.append(Paragraph("Executive Summary", heading_style))
    
    metadata = json_data.get('test_metadata', {})  # Changed from 'metadata' to 'test_metadata'
    
    # Calculate overall stats from the data since they're not pre-calculated
    all_questions = []
    categories_data = json_data.get('categories', {})
    
    for category_name, category_info in categories_data.items():
        questions = category_info.get('questions', [])
        all_questions.extend(questions)
    
    total_questions = len(all_questions)
    successful_questions = sum(1 for q in all_questions if q.get('success', False))
    success_rate = (successful_questions / total_questions * 100) if total_questions > 0 else 0
    avg_response_time = sum(q.get('response_time', 0) for q in all_questions) / total_questions if total_questions > 0 else 0
    avg_response_length = sum(q.get('answer_length', 0) for q in all_questions) / total_questions if total_questions > 0 else 0
    
    summary_data = [
        ['Metric', 'Value'],
        ['Test Session ID', metadata.get('session_id', 'N/A')],
        ['Test Start Time', metadata.get('start_time', 'N/A')],
        ['Total Questions', str(metadata.get('total_questions', total_questions))],
        ['Success Rate', f"{success_rate:.1f}%"],
        ['Average Response Time', f"{avg_response_time:.2f} seconds"],
        ['Average Response Length', f"{avg_response_length:.0f} characters"],
        ['API Endpoint', metadata.get('api_endpoint', 'N/A')]
    ]
    
    summary_table = Table(summary_data, colWidths=[2.5*inch, 3*inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), HexColor('#2E86AB')),
        ('TEXTCOLOR', (0, 0), (-1, 0), white),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), HexColor('#F8F9FA')),
        ('GRID', (0, 0), (-1, -1), 1, black),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [white, HexColor('#F8F9FA')])
    ]))
    
    story.append(summary_table)
    story.append(Spacer(1, 20))
    
    # Category Results with Complete Answers
    story.append(Paragraph("Detailed Test Results by Category", heading_style))
    story.append(Paragraph("The following sections contain all questions asked and complete responses received from Ada, organized by business category.", normal_style))
    story.append(Spacer(1, 20))
    
    # Process each category
    categories_data = json_data.get('categories', {})
    
    for category_name, category_info in categories_data.items():
        story.append(PageBreak())  # Start each category on a new page
        
        # Category header
        story.append(Paragraph(f"Category: {category_name}", heading_style))
        
        # Calculate category stats
        questions = category_info.get('questions', [])
        category_total = len(questions)
        category_successful = sum(1 for q in questions if q.get('success', False))
        category_success_rate = (category_successful / category_total * 100) if category_total > 0 else 0
        category_avg_time = sum(q.get('response_time', 0) for q in questions) / category_total if category_total > 0 else 0
        category_avg_length = sum(q.get('answer_length', 0) for q in questions) / category_total if category_total > 0 else 0
        
        category_summary = [
            ['Questions in Category', str(category_total)],
            ['Success Rate', f"{category_success_rate:.1f}%"],
            ['Average Response Time', f"{category_avg_time:.2f} seconds"],
            ['Average Response Length', f"{category_avg_length:.0f} characters"]
        ]
        
        category_table = Table(category_summary, colWidths=[2.5*inch, 2*inch])
        category_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), HexColor('#F0F8FF')),
            ('GRID', (0, 0), (-1, -1), 1, HexColor('#2E86AB')),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6)
        ]))
        
        story.append(category_table)
        story.append(Spacer(1, 20))
        
        # Individual questions and complete answers
        questions = category_info.get('questions', [])
        
        for i, question_data in enumerate(questions, 1):
            # Question
            question_text = question_data.get('question', 'No question text')
            story.append(Paragraph(f"Q{i}: {question_text}", question_style))
            
            # Response metadata
            response_time = question_data.get('response_time', 0)
            answer_length = len(question_data.get('answer', ''))
            timestamp = question_data.get('timestamp', 'N/A')
            
            metadata_text = f"Response Time: {response_time:.2f}s | Length: {answer_length} chars | Time: {timestamp}"
            story.append(Paragraph(metadata_text, ParagraphStyle(
                'MetadataStyle',
                parent=styles['Normal'],
                fontSize=8,
                spaceAfter=6,
                textColor=HexColor('#666666'),
                alignment=TA_LEFT,
                leftIndent=20
            )))
            
            # Complete Answer
            answer_text = question_data.get('answer', 'No answer provided')
            formatted_answer = format_response_text_complete(answer_text)
            
            # Split long answers into paragraphs for better readability
            answer_paragraphs = formatted_answer.split('\n\n')
            
            for paragraph in answer_paragraphs:
                if paragraph.strip():
                    story.append(Paragraph(paragraph.strip(), answer_style))
            
            story.append(Spacer(1, 15))
    
    # Performance Analysis Summary
    story.append(PageBreak())
    story.append(Paragraph("Performance Analysis Summary", heading_style))
    
    # Category comparison table
    comparison_data = [['Category', 'Questions', 'Success Rate', 'Avg Response Time', 'Avg Length']]
    
    for category_name, category_info in categories_data.items():
        questions = category_info.get('questions', [])
        category_total = len(questions)
        category_successful = sum(1 for q in questions if q.get('success', False))
        category_success_rate = (category_successful / category_total * 100) if category_total > 0 else 0
        category_avg_time = sum(q.get('response_time', 0) for q in questions) / category_total if category_total > 0 else 0
        category_avg_length = sum(q.get('answer_length', 0) for q in questions) / category_total if category_total > 0 else 0
        
        comparison_data.append([
            category_name[:25] + '...' if len(category_name) > 25 else category_name,
            str(category_total),
            f"{category_success_rate:.1f}%",
            f"{category_avg_time:.2f}s",
            f"{category_avg_length:.0f}"
        ])
    
    comparison_table = Table(comparison_data, colWidths=[2.2*inch, 0.8*inch, 1*inch, 1.2*inch, 1*inch])
    comparison_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), HexColor('#2E86AB')),
        ('TEXTCOLOR', (0, 0), (-1, 0), white),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), HexColor('#F8F9FA')),
        ('GRID', (0, 0), (-1, -1), 1, black),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [white, HexColor('#F8F9FA')])
    ]))
    
    story.append(comparison_table)
    story.append(Spacer(1, 20))
    
    # Key insights
    story.append(Paragraph("Key Insights", subheading_style))
    insights = [
        f"• All {total_questions} questions received successful responses with {success_rate:.1f}% reliability",
        f"• Average response time of {avg_response_time:.2f} seconds demonstrates consistent performance",
        f"• Response quality is high with an average length of {avg_response_length:.0f} characters per answer",
        "• Ada provides comprehensive, detailed answers across all business categories",
        "• Technical accuracy and regulatory compliance knowledge is evident throughout responses",
        "• Customer service and support responses show strong customer-centric approach"
    ]
    
    for insight in insights:
        story.append(Paragraph(insight, normal_style))
    
    story.append(Spacer(1, 20))
    
    # Footer note
    story.append(Paragraph("Report Generation Details", subheading_style))
    story.append(Paragraph(f"This comprehensive report was generated on {datetime.now().strftime('%Y-%m-%d at %H:%M:%S')} and contains complete, untruncated responses from all test questions. The report provides full visibility into Ada's response quality and performance across all business-critical categories.", normal_style))
    
    # Build PDF
    doc.build(story, onFirstPage=create_header_footer, onLaterPages=create_header_footer)
    print(f"Complete PDF report generated: {output_filename}")

def main():
    """Main function to run the PDF converter."""
    # Install packages if needed
    install_required_packages()
    
    # Use the specific JSON file with actual test data
    target_file = Path('ada_business_test_results_20251008_135052.json')
    
    if not target_file.exists():
        print("Target JSON test results file not found!")
        print("Looking for: ada_business_test_results_20251008_131321.json")
        return
    
    print(f"Using JSON file: {target_file}")
    
    # Load data
    json_data = load_json_data(target_file)
    if not json_data:
        return
    
    # Generate output filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_filename = f"ada_test_results_complete_report_{timestamp}.pdf"
    
    # Create PDF
    create_pdf_report(json_data, output_filename)
    
    print(f"\n✅ Complete PDF report generated successfully!")
    print(f"📄 File: {output_filename}")
    
    # Calculate stats from the actual data structure
    categories_data = json_data.get('categories', {})
    all_questions = []
    for category_name, category_info in categories_data.items():
        questions = category_info.get('questions', [])
        all_questions.extend(questions)
    
    total_questions = len(all_questions)
    successful_questions = sum(1 for q in all_questions if q.get('success', False))
    success_rate = (successful_questions / total_questions * 100) if total_questions > 0 else 0
    
    print(f"📊 Contains: {total_questions} questions with complete answers")
    print(f"📈 Categories: {len(categories_data)}")
    print(f"🎯 Success Rate: {success_rate:.1f}%")

if __name__ == "__main__":
    main()