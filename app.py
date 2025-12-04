from flask import Flask, render_template, request, jsonify, send_file
import os
import json
from datetime import datetime
from xhtml2pdf import pisa
from io import BytesIO

app = Flask(__name__)
app.config['SECRET_KEY'] = 'cv-builder-secret-key-2024'

# Ensure directories exist
os.makedirs('templates', exist_ok=True)
os.makedirs('static', exist_ok=True)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/register')
def register():
    return render_template('register.html')

@app.route('/login')
def login():
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@app.route('/create_cv')
def create_cv():
    return render_template('create_cv.html')

@app.route('/cv_writer')
def cv_writer():
    return render_template('cv_writer.html')

@app.route('/view_cv')
def view_cv():
    return render_template('view_cv.html')

@app.route('/preview-cv', methods=['POST'])
def preview_cv():
    try:
        cv_data = request.get_json()
        print("Received CV data for preview")
        
        # Generate HTML preview using the cv_preview template
        html_content = render_template('cv_preview.html', cv=cv_data)
        return jsonify({'success': True, 'html': html_content})
        
    except Exception as e:
        print("Error in preview-cv:", str(e))
        return jsonify({'success': False, 'error': str(e)})

@app.route('/save-cv', methods=['POST'])
def save_cv():
    try:
        cv_data = request.get_json()
        print("Saving CV:", cv_data.get('title', 'Untitled'))
        
        # Here you would normally save to database
        # For now, we'll just return success
        return jsonify({
            'success': True, 
            'message': 'CV saved successfully!',
            'cv_id': 1  # Mock ID
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/download-pdf', methods=['POST'])
def download_pdf():
    try:
        cv_data = request.get_json()
        print("Generating PDF...")
        
        # Generate HTML for PDF
        html_content = generate_cv_html(cv_data)
        
        # Create PDF in memory
        pdf_buffer = BytesIO()
        pisa_status = pisa.CreatePDF(
            html_content, 
            dest=pdf_buffer,
            encoding='UTF-8'
        )
        
        if pisa_status.err:
            print("PDF generation error:", pisa_status.err)
            return jsonify({'success': False, 'error': 'PDF generation failed'})
        
        pdf_buffer.seek(0)
        
        # Get filename
        name = cv_data.get('personal_info', {}).get('full_name', 'CV').replace(' ', '_')
        filename = f"{name}_Resume.pdf"
        
        return send_file(
            pdf_buffer,
            as_attachment=True,
            download_name=filename,
            mimetype='application/pdf'
        )
        
    except Exception as e:
        print("Error in download-pdf:", str(e))
        return jsonify({'success': False, 'error': str(e)})

def generate_cv_html(cv_data):
    """Generate CV HTML content for PDF"""
    
    personal_info = cv_data.get('personal_info', {})
    summary = cv_data.get('summary', '')
    skills = cv_data.get('skills', [])
    experience = cv_data.get('experience', [])
    education = cv_data.get('education', [])
    referees = cv_data.get('referees', [])
    
    # Start building HTML
    html = f'''
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>CV - {escape_html(personal_info.get('full_name', 'Your Name'))}</title>
        <style>
            @page {{
                margin: 0.4in 0.5in 0.5in 0.4in;
                size: A4;
            }}
            body {{
                font-family: "Times New Roman", Times, serif;
                line-height: 1.4;
                color: #000000;
                margin: 0;
                padding: 0;
                font-size: 11pt;
            }}
            .cv-wrapper {{
                max-width: 100%;
                margin: 0;
                padding-left: 5pt;
            }}
            .cv-header {{
                text-align: center;
                margin-bottom: 10pt;
                padding-bottom: 5pt;
            }}
            .cv-header h1 {{
                margin: 0 0 3pt 0;
                font-size: 16pt;
                font-weight: bold;
                color: #000000;
            }}
            .cv-header h2 {{
                margin: 2pt 0;
                font-size: 12pt;
                font-weight: normal;
                color: #000000;
            }}
            .contact-info {{
                font-size: 10pt;
                color: #000000;
                margin: 3pt 0;
            }}
            .section {{
                margin-bottom: 15pt;
                page-break-inside: avoid;
            }}
            .section h3 {{
                border-bottom: 1.5pt solid #000000;
                padding-bottom: 4pt;
                margin-bottom: 10pt;
                font-size: 12pt;
                color: #000000;
                font-weight: bold;
            }}
            .item {{
                margin-bottom: 10pt;
                page-break-inside: avoid;
            }}
            .item-header {{
                display: flex;
                justify-content: space-between;
                font-weight: bold;
                color: #000000;
                margin-bottom: 2pt;
            }}
            .item-subtitle {{
                font-style: italic;
                color: #000000;
                margin: 1pt 0 2pt 0;
            }}
            .item-description {{
                color: #000000;
                margin: 2pt 0;
            }}
            .skills-list, .role-list {{
                padding-left: 15pt;
                margin: 3pt 0;
            }}
            .skills-list li, .role-list li {{
                margin-bottom: 2pt;
                color: #000000;
            }}
            .role-title {{
                font-weight: bold;
                margin: 4pt 0 2pt 0;
                color: #000000;
                text-decoration: underline;
                font-size: 10.5pt;
            }}
            .summary-text {{
                text-align: justify;
            }}
            ul {{
                margin: 2pt 0;
                padding-left: 15pt;
            }}
            li {{
                margin-bottom: 1pt;
            }}
            .referee-gap {{
                margin-bottom: 15pt;
            }}
            .date-format {{
                margin: 0 3pt;
            }}
        </style>
    </head>
    <body>
        <div class="cv-wrapper">
            <div class="cv-header">
                <h1>{escape_html(personal_info.get('full_name', 'Your Name'))}</h1>
                <h2>{escape_html(personal_info.get('job_title', 'Professional Title'))}</h2>
                <div class="contact-info">
                    {escape_html(personal_info.get('email', ''))} | 
                    {escape_html(personal_info.get('phone', ''))} | 
                    {escape_html(personal_info.get('location', ''))}
                </div>
            </div>
    '''
    
    # Professional Summary Section
    if summary:
        html += f'''
            <div class="section">
                <h3>PROFESSIONAL SUMMARY</h3>
                <p class="summary-text">{escape_html(summary)}</p>
            </div>
        '''
    
    # Experience Section
    if experience:
        html += '<div class="section"><h3>WORK EXPERIENCE</h3>'
        for exp in experience:
            if exp.get('company') or exp.get('title'):
                roles = exp.get('roles', '').split('\n') if exp.get('roles') else []
                # Format dates with brackets and hyphen
                start_date = escape_html(exp.get('start_date', ''))
                end_date = escape_html(exp.get('end_date', ''))
                date_display = f"({start_date} - {end_date})" if start_date or end_date else ""
                
                html += f'''
                <div class="item">
                    <div class="item-header">
                        <span>{escape_html(exp.get('company', 'Company'))}</span>
                        <span>{date_display}</span>
                    </div>
                    <div class="item-subtitle">{escape_html(exp.get('title', 'Position'))}</div>
                '''
                if roles and any(role.strip() for role in roles):
                    html += '<div class="role-title">Roles & Responsibilities</div>'
                    html += '<ul class="role-list">'
                    for role in roles:
                        if role.strip():
                            html += f'<li>{escape_html(role.strip())}</li>'
                    html += '</ul>'
                html += '</div>'
        html += '</div>'
    
    # Education Section
    if education:
        html += '<div class="section"><h3>EDUCATION</h3>'
        for edu in education:
            if edu.get('institution') or edu.get('degree'):
                # Format duration with brackets if it contains dates
                duration = escape_html(edu.get('duration', ''))
                # Check if duration looks like it contains years/dates and format accordingly
                if any(char.isdigit() for char in duration) and ('-' in duration or 'to' in duration.lower()):
                    duration_display = f"({duration})"
                else:
                    duration_display = duration
                
                html += f'''
                <div class="item">
                    <div class="item-header">
                        <span>{escape_html(edu.get('institution', 'Institution'))}</span>
                        <span>{duration_display}</span>
                    </div>
                    <div class="item-subtitle">{escape_html(edu.get('degree', 'Degree'))}</div>
                    <div class="item-description">{escape_html(edu.get('description', ''))}</div>
                </div>
                '''
        html += '</div>'
    
    # Skills Section
    if skills:
        html += '<div class="section"><h3>ADDITIONAL SKILLS</h3><ul class="skills-list">'
        for skill in skills:
            if skill.strip():
                html += f'<li>{escape_html(skill.strip())}</li>'
        html += '</ul></div>'
    
    # Referees Section
    if referees:
        html += '<div class="section"><h3>REFEREES</h3>'
        for ref in referees:
            if ref.get('name'):
                html += f'''
                <div class="item referee-gap">
                    <div class="item-subtitle">{escape_html(ref.get('name', ''))}</div>
                    <div class="item-description">
                        {escape_html(ref.get('position', ''))}{', ' + escape_html(ref.get('company', '')) if ref.get('company') else ''}
                    </div>
                    <div class="item-description">
                        {escape_html(ref.get('contact', ''))}
                    </div>
                </div>
                '''
        html += '</div>'
    
    html += '''
        </div>
    </body>
    </html>
    '''
    
    return html

def escape_html(text):
    """Escape HTML special characters"""
    if not text:
        return ""
    return (str(text)
            .replace('&', '&amp;')
            .replace('<', '&lt;')
            .replace('>', '&gt;')
            .replace('"', '&quot;')
            .replace("'", '&#39;'))

if __name__ == '__main__':
    print("Starting CV Generator Application...")
    print("Access the application at: http://127.0.0.1:5000")
    app.run(debug=True, host='127.0.0.1', port=5000)