#!/usr/bin/env python3
"""
JSON to PDF Converter for Ada Chatbot Test Results

This script converts the JSON test results to a professional PDF report
with proper formatting, charts, and styling.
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
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.graphics.shapes import Drawing, Rect, String
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.charts.piecharts import Pie
from reportlab.lib import colors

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
    canvas.drawString(50, letter[1] - 50, "Ada Chatbot Test Results Report")
    
    # Footer
    canvas.setFont('Helvetica', 9)
    canvas.setFillColor(black)
    canvas.drawRightString(letter[0] - 50, 30, f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    canvas.drawString(50, 30, f"Page {doc.page}")
    
    canvas.restoreState()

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
    pie.slices[0].fillColor = HexColor('#F18F01')
    pie.slices[1].fillColor = HexColor('#C73E1D')
    
    drawing.add(pie)
    return drawing

def format_response_text(text, max_length=500):
    """Format response text for PDF display."""
    if not text:
        return "No response"
    
    # Remove HTML tags
    import re
    clean_text = re.sub(r'<[^>]+>', '', text)
    
    # Truncate if too long
    if len(clean_text) > max_length:
        clean_text = clean_text[:max_length] + "..."
    
    return clean_text

def create_pdf_report(json_data, output_filename):
    """Create the main PDF report."""
    doc = SimpleDocTemplate(
        output_filename,
        pagesize=letter,
        rightMargin=72,
        leftMargin=72,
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
        textColor=HexColor('#A23B72'),
        spaceBefore=20
    )
    
    subheading_style = ParagraphStyle(
        'CustomSubHeading',
        parent=styles['Heading3'],
        fontSize=14,
        spaceAfter=8,
        textColor=HexColor('#F18F01'),
        spaceBefore=15
    )
    
    # Story elements
    story = []
    
    # Title Page
    story.append(Paragraph("Ada Chatbot Business Questions", title_style))
    story.append(Paragraph("Test Results Report", title_style))
    story.append(Spacer(1, 50))
    
    # Test metadata
    metadata = json_data['test_metadata']
    story.append(Paragraph("Test Information", heading_style))
    
    test_info_data = [
        ['Session ID:', metadata['session_id']],
        ['Start Time:', metadata['start_time']],
        ['Total Questions:', str(metadata['total_questions'])],
        ['API Endpoint:', metadata['api_endpoint']]
    ]
    
    test_info_table = Table(test_info_data, colWidths=[2*inch, 4*inch])
    test_info_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), HexColor('#F0F0F0')),
        ('TEXTCOLOR', (0, 0), (-1, -1), black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 1, black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    
    story.append(test_info_table)
    story.append(Spacer(1, 30))
    
    # Executive Summary
    story.append(Paragraph("Executive Summary", heading_style))
    
    # Calculate overall statistics
    all_response_times = []
    all_lengths = []
    total_questions = 0
    total_successful = 0
    
    for category_data in json_data['categories'].values():
        total_questions += category_data['stats']['total']
        total_successful += category_data['stats']['successful']
        
        for q in category_data['questions']:
            if q['success']:
                all_response_times.append(q['response_time'])
                all_lengths.append(q['answer_length'])
    
    overall_success_rate = (total_successful / total_questions) * 100 if total_questions > 0 else 0
    avg_response_time = statistics.mean(all_response_times) if all_response_times else 0
    avg_response_length = statistics.mean(all_lengths) if all_lengths else 0
    
    summary_data = [
        ['Metric', 'Value'],
        ['Total Questions Tested', str(total_questions)],
        ['Overall Success Rate', f'{overall_success_rate:.1f}%'],
        ['Average Response Time', f'{avg_response_time:.2f} seconds'],
        ['Average Response Length', f'{avg_response_length:.0f} characters'],
        ['Fastest Response', f'{min(all_response_times):.2f}s' if all_response_times else 'N/A'],
        ['Slowest Response', f'{max(all_response_times):.2f}s' if all_response_times else 'N/A']
    ]
    
    summary_table = Table(summary_data, colWidths=[3*inch, 2*inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), HexColor('#2E86AB')),
        ('TEXTCOLOR', (0, 0), (-1, 0), white),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 1, black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [white, HexColor('#F8F8F8')])
    ]))
    
    story.append(summary_table)
    story.append(PageBreak())
    
    # Category Analysis
    story.append(Paragraph("Category Performance Analysis", heading_style))
    
    for category_name, category_data in json_data['categories'].items():
        story.append(Paragraph(category_name, subheading_style))
        
        stats = category_data['stats']
        
        # Category summary table
        cat_summary_data = [
            ['Questions Asked', str(stats['total'])],
            ['Successful Responses', str(stats['successful'])],
            ['Success Rate', f"{(stats['successful']/stats['total']*100):.1f}%"],
            ['Average Response Time', f"{stats['avg_response_time']:.2f}s"],
            ['Total Response Time', f"{stats['total_response_time']:.2f}s"]
        ]
        
        cat_summary_table = Table(cat_summary_data, colWidths=[2.5*inch, 1.5*inch])
        cat_summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), HexColor('#F0F0F0')),
            ('TEXTCOLOR', (0, 0), (-1, -1), black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, black),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        
        story.append(cat_summary_table)
        story.append(Spacer(1, 15))
        
        # Questions and responses
        story.append(Paragraph("Questions and Responses:", ParagraphStyle(
            'QuestionHeader',
            parent=styles['Normal'],
            fontSize=11,
            textColor=HexColor('#A23B72'),
            spaceBefore=10,
            fontName='Helvetica-Bold'
        )))
        
        for i, question_data in enumerate(category_data['questions'], 1):
            # Question
            story.append(Paragraph(f"<b>Q{i}:</b> {question_data['question']}", styles['Normal']))
            
            # Response details
            if question_data['success']:
                response_text = format_response_text(question_data['answer'], 300)
                story.append(Paragraph(f"<b>Response Time:</b> {question_data['response_time']:.2f}s", styles['Normal']))
                story.append(Paragraph(f"<b>Response Length:</b> {question_data['answer_length']} characters", styles['Normal']))
                story.append(Paragraph(f"<b>Answer:</b> {response_text}", styles['Normal']))
            else:
                story.append(Paragraph(f"<b>Error:</b> {question_data.get('error', 'Unknown error')}", styles['Normal']))
            
            story.append(Spacer(1, 10))
        
        story.append(PageBreak())
    
    # Performance Comparison
    story.append(Paragraph("Performance Comparison by Category", heading_style))
    
    comparison_data = [['Category', 'Avg Response Time (s)', 'Success Rate (%)', 'Total Questions']]
    
    for category_name, category_data in json_data['categories'].items():
        stats = category_data['stats']
        comparison_data.append([
            category_name[:25] + '...' if len(category_name) > 25 else category_name,
            f"{stats['avg_response_time']:.2f}",
            f"{(stats['successful']/stats['total']*100):.1f}",
            str(stats['total'])
        ])
    
    comparison_table = Table(comparison_data, colWidths=[2.5*inch, 1.5*inch, 1.2*inch, 1*inch])
    comparison_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), HexColor('#2E86AB')),
        ('TEXTCOLOR', (0, 0), (-1, 0), white),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 1, black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [white, HexColor('#F8F8F8')])
    ]))
    
    story.append(comparison_table)
    
    # Build PDF
    doc.build(story, onFirstPage=create_header_footer, onLaterPages=create_header_footer)

def main():
    """Main function to convert JSON to PDF."""
    # Install required packages
    try:
        install_required_packages()
    except Exception as e:
        print(f"Error installing packages: {e}")
        return
    
    # Find the most recent JSON file
    json_files = list(Path('.').glob('ada_business_test_results_*.json'))
    if not json_files:
        print("No Ada test results JSON files found.")
        return
    
    # Use the most recent file
    latest_file = max(json_files, key=lambda x: x.stat().st_mtime)
    print(f"Converting {latest_file} to PDF...")
    
    # Load JSON data
    json_data = load_json_data(latest_file)
    if not json_data:
        return
    
    # Generate PDF filename
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    pdf_filename = f'ada_test_results_report_{timestamp}.pdf'
    
    try:
        # Create PDF
        create_pdf_report(json_data, pdf_filename)
        print(f"✅ PDF report successfully created: {pdf_filename}")
        print(f"📄 Report contains {json_data['test_metadata']['total_questions']} questions across {len(json_data['categories'])} categories")
        
    except Exception as e:
        print(f"❌ Error creating PDF: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()