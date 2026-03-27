"""
============================================================
AUTOMATIC QUESTION PAPER GENERATION SYSTEM
Using Bloom's Taxonomy
============================================================
Main Flask Application File
This file handles:
  - All page routes (Page 1, 2, 3, Result)
  - File upload handling
  - API endpoints for question generation
  - PDF export trigger
============================================================
"""

from flask import Flask, render_template, request, jsonify, send_file
import os
import json
import uuid

# Import our custom utility modules
from utils.file_extractor import extract_text_from_file
from utils.topic_extractor import extract_topics_and_keywords, extract_units_and_topics
from utils.question_generator import generate_question_paper
from utils.pdf_generator import generate_pdf

# -------------------------------------------------------
# Initialize Flask App
# -------------------------------------------------------
app = Flask(__name__)

# Upload folder path
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Allowed file extensions for syllabus upload
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx', 'jpg', 'jpeg', 'png'}

def allowed_file(filename):
    """Check if the uploaded file has an allowed extension."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# -------------------------------------------------------
# PAGE ROUTES
# -------------------------------------------------------

@app.route('/')
def index():
    """Page 1: Basic Details Form"""
    return render_template('page1.html')

@app.route('/page2')
def page2():
    """Page 2: Syllabus Upload"""
    return render_template('page2.html')

@app.route('/page3')
def page3():
    """Page 3: Bloom's Taxonomy Configuration"""
    return render_template('page3.html')

@app.route('/page4')
def page4():
    """Page 4: Question Selection and Customization"""
    return render_template('page4.html')

@app.route('/result')
def result():
    """Result Page: Display Generated Question Paper"""
    return render_template('result.html')


# -------------------------------------------------------
# API ENDPOINTS
# -------------------------------------------------------

@app.route('/api/upload', methods=['POST'])
def upload_file():
    """
    API: Handle syllabus file upload
    Steps:
      1. Receive the uploaded file
      2. Save it to the uploads folder
      3. Extract text from the file
      4. Extract topics and keywords from the text
      5. Return topics to the frontend
    """
    # Check if a file was included in the request
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['file']

    # Check if the file has a name
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    # Check if the file type is allowed
    if not allowed_file(file.filename):
        return jsonify({'error': 'File type not allowed. Use PDF, DOC, DOCX, JPG, or PNG.'}), 400

    # Generate a unique filename to avoid conflicts
    unique_name = str(uuid.uuid4()) + '_' + file.filename
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_name)

    # Save the file
    file.save(filepath)

    try:
        # Step 1: Extract raw text from the uploaded file
        raw_text = extract_text_from_file(filepath)

        if not raw_text or len(raw_text.strip()) < 10:
            return jsonify({'error': 'Could not extract text from file. Try a different format.'}), 400

        # Step 2: Extract unit-wise topics from the text
        topics_data = extract_topics_and_keywords(raw_text)  # Fallback method
        units_data = extract_units_and_topics(raw_text)      # New unit-wise method
        
        # Use unit-wise structure if units were found, otherwise use flat topics
        if units_data['units']:
            return jsonify({
                'success': True,
                'structure_type': 'units',
                'units': units_data['units'],
                'filename': unique_name
            })
        else:
            # No units found - use standalone topics
            return jsonify({
                'success': True,
                'structure_type': 'flat',
                'topics': topics_data if topics_data else units_data['standalone_topics'],
                'filename': unique_name
            })

    except Exception as e:
        return jsonify({'error': f'Error processing file: {str(e)}'}), 500


@app.route('/api/generate', methods=['POST'])
def generate():
    """
    API: Generate the complete question paper
    Receives:
      - subject: Subject name
      - department: Selected department
      - exam_type: 'internal' (30 marks) or 'university' (75 marks)
      - topics: List of topics extracted from syllabus
      - bloom_config: Bloom's taxonomy level for each question
    Returns:
      - Complete question paper in structured JSON format
    """
    data = request.get_json()

    if not data:
        return jsonify({'error': 'No data received'}), 400

    # Extract all needed fields
    subject = data.get('subject', 'Unknown Subject')
    department = data.get('department', 'Unknown Department')
    exam_type = data.get('exam_type', 'university')  # 'internal' or 'university'
    topics = data.get('topics', [])
    bloom_config = data.get('bloom_config', {})  # e.g., {"partA_0": "Remember", "partB_2": "Apply"}

    # Validate that we have topics
    if not topics or len(topics) == 0:
        return jsonify({'error': 'No topics available. Please upload a syllabus first.'}), 400

    try:
        # Generate the question paper using our question generator
        question_paper = generate_question_paper(
            subject=subject,
            department=department,
            exam_type=exam_type,
            topics=topics,
            bloom_config=bloom_config
        )

        return jsonify({
            'success': True,
            'question_paper': question_paper
        })

    except Exception as e:
        return jsonify({'error': f'Error generating questions: {str(e)}'}), 500


@app.route('/api/export-pdf', methods=['POST'])
def export_pdf():
    """
    API: Export the generated question paper as a PDF file
    Receives the complete question paper data and generates a PDF
    """
    data = request.get_json()

    if not data or 'question_paper' not in data:
        return jsonify({'error': 'No question paper data provided'}), 400

    question_paper = data['question_paper']

    try:
        # Generate PDF file
        pdf_path = generate_pdf(question_paper)

        # Send the PDF file to the user for download
        return send_file(
            pdf_path,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f"{question_paper['subject']}_Question_Paper.pdf"
        )

    except Exception as e:
        return jsonify({'error': f'Error generating PDF: {str(e)}'}), 500


@app.route('/api/regenerate-question', methods=['POST'])
def regenerate_question():
    """
    API: Regenerate a single question
    Handles both regular questions and EITHER/OR pairs.
    
    For EITHER/OR questions (Parts B & C):
      - Regenerates BOTH (a) and (b) options
      - Each with potentially different Bloom's levels
      - Each with different topics
    
    Receives:
      - subject, department, exam_type
      - topics list
      - part_name (A, B, or C)
      - question_index (position in the part)
      - question_type ('MCQ', 'Short Answer', 'Long Answer', or 'EITHER_OR')
      - For EITHER/OR: bloom_levels_ab (dict with 'a' and 'b' keys)
      - marks (must match original)
    
    Returns:
      - A newly generated question (single or EITHER/OR pair)
    """
    data = request.get_json()

    if not data:
        return jsonify({'error': 'No data received'}), 400

    # Extract parameters
    subject = data.get('subject', 'Unknown Subject')
    department = data.get('department', 'Unknown')
    exam_type = data.get('exam_type', 'university')
    topics = data.get('topics', [])
    part_name = data.get('part_name', 'A')
    question_index = data.get('question_index', 0)
    marks = data.get('marks', 1)
    question_type = data.get('question_type', 'MCQ')

    if not topics or len(topics) == 0:
        return jsonify({'error': 'No topics available'}), 400

    try:
        from utils.question_generator import (
            generate_mcq, 
            generate_short_answer, 
            generate_long_answer
        )
        import random

        # Check if this is an EITHER/OR question
        if question_type == 'EITHER_OR':
            # Regenerate BOTH (a) and (b) options
            bloom_levels_ab = data.get('bloom_levels_ab', {'a': 'Understand', 'b': 'Apply'})
            
            choices = []
            for sub_q in ['a', 'b']:
                # Get different topic for each option
                topic = random.choice(topics)
                bloom_level = bloom_levels_ab.get(sub_q, 'Understand')
                
                # Determine question type from part
                if part_name == 'B':
                    sub_question = generate_short_answer(topic, bloom_level, subject)
                else:  # Part C
                    sub_question = generate_long_answer(topic, bloom_level, subject)
                
                # Add metadata
                sub_question['sub_question'] = sub_q
                sub_question['bloom_level'] = bloom_level
                sub_question['marks'] = marks
                sub_question['topic'] = topic
                
                choices.append(sub_question)
            
            # Build EITHER/OR question structure
            new_question = {
                'question_number': question_index + 1,
                'type': 'EITHER_OR',
                'marks': marks,
                'choices': choices
            }
        else:
            # Regular single question (Part A)
            bloom_level = data.get('bloom_level', 'Remember')
            topic = random.choice(topics)
            
            if question_type == 'MCQ':
                new_question = generate_mcq(topic, bloom_level, topics)
            elif question_type == 'Short Answer':
                new_question = generate_short_answer(topic, bloom_level, subject)
            else:  # Long Answer
                new_question = generate_long_answer(topic, bloom_level, subject)
            
            # Add metadata
            new_question['question_number'] = question_index + 1
            new_question['bloom_level'] = bloom_level
            new_question['marks'] = marks
            new_question['topic'] = topic

        return jsonify({
            'success': True,
            'new_question': new_question
        })

    except Exception as e:
        return jsonify({'error': f'Error regenerating question: {str(e)}'}), 500


# -------------------------------------------------------
# RUN THE APPLICATION
# -------------------------------------------------------
if __name__ == '__main__':
    # Create uploads folder if it does not exist
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    # Run in debug mode for development
    app.run(debug=True, port=5000)