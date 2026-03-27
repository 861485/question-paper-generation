/**
 * ============================================================
 * RESULT PAGE JAVASCRIPT
 * ============================================================
 * Handles:
 *   - Reading the generated question paper from sessionStorage
 *   - Rendering the complete question paper on the page:
 *       - Header (subject, department, marks, duration)
 *       - Part A (MCQ with options)
 *       - Part B (Short answer questions)
 *       - Part C (Long descriptive questions)
 *   - Displaying Bloom's Taxonomy badge next to each question
 *   - Exporting the question paper as PDF via backend API
 *   - Navigation (regenerate, start over)
 * ============================================================
 */

// -------------------------------------------------------
// INITIALIZATION
// -------------------------------------------------------
document.addEventListener('DOMContentLoaded', function() {
    // Load the FINAL question paper (after user selection) from sessionStorage
    const paperData = sessionStorage.getItem('qpg_finalQuestionPaper');

    if (!paperData) {
        // If no final paper, redirect back to Page 4
        alert('No final question paper found. Please select questions first.');
        window.location.href = '/page4';
        return;
    }

    const questionPaper = JSON.parse(paperData);

    // Render the paper
    renderHeader(questionPaper);
    renderPaperBody(questionPaper);
    renderMarksSummary(questionPaper);
});


// -------------------------------------------------------
// RENDER HEADER
// Fills in the paper header info (subject, department, etc.)
// -------------------------------------------------------
function renderHeader(paper) {
    document.getElementById('paperTitle').textContent = paper.subject;
    document.getElementById('resultExamType').textContent = paper.exam_label;
    document.getElementById('resultSubject').textContent = paper.subject;
    document.getElementById('resultDept').textContent = paper.department;
    document.getElementById('resultMarks').textContent = paper.total_marks;
    document.getElementById('resultDuration').textContent = paper.duration;
    document.getElementById('examBadge').textContent = paper.exam_label + ' – ' + paper.total_marks + ' Marks';
}


// -------------------------------------------------------
// RENDER PAPER BODY
// Renders Part A, Part B, Part C with all questions
// -------------------------------------------------------
function renderPaperBody(paper) {
    const bodyDiv = document.getElementById('paperBody');
    let html = '';

    // Part descriptions for display
    const partTypes = {
        A: 'Multiple Choice Questions (MCQ)',
        B: 'Short Answer Questions',
        C: 'Long Descriptive Questions'
    };

    // Render each part in order: A, B, C
    ['A', 'B', 'C'].forEach(function(partName) {
        const part = paper.parts[partName];
        if (!part) return;

        // Part Header
        html += `
            <div class="result-part-header">
                <span class="result-part-name">PART ${partName}</span>
                <span class="result-part-type">${part.description}</span>
                <span class="result-part-marks">${part.num_questions} Q × ${part.marks_per_question} Mark = ${part.total_marks} Marks</span>
            </div>
        `;

        // Render each question
        part.questions.forEach(function(question, index) {
            // Check if this is an EITHER/OR question
            if (question.type === 'EITHER_OR' && question.choices) {
                // Render EITHER/OR format
                html += `<div class="result-question either-or-question">`;
                html += `<div class="result-question-header">`;
                html += `<span class="result-q-number">Q${question.question_number}.</span>`;
                html += `<span class="result-q-marks">[${question.marks} Mark${question.marks > 1 ? 's' : ''}]</span>`;
                html += `</div>`;
                
                // Render (a) and (b)
                question.choices.forEach(function(choice) {
                    const bloomLevel = choice.bloom_level;
                    const bloomClass = bloomLevel.toLowerCase();
                    
                    html += `<div class="either-or-choice">`;
                    html += `<div class="choice-label">(${choice.sub_question})</div>`;
                    html += `<div class="choice-content">`;
                    html += `<span class="bloom-badge ${bloomClass}">${bloomLevel}</span>`;
                    html += `<div class="result-question-text">${escapeHtml(choice.question)}</div>`;
                    html += `</div>`;
                    html += `</div>`;
                    
                    // Add OR separator between (a) and (b)
                    if (choice.sub_question === 'a') {
                        html += `<div class="or-separator">OR</div>`;
                    }
                });
                
                html += `</div>`; // close either-or-question
            } else {
                // Regular question format (Part A)
                const bloomLevel = question.bloom_level;
                const bloomClass = bloomLevel.toLowerCase();

                // Question header
                html += `
                    <div class="result-question">
                        <div class="result-question-header">
                            <span class="result-q-number">Q${question.question_number}.</span>
                            <span class="bloom-badge ${bloomClass}">${bloomLevel}</span>
                            <span class="result-q-marks">[${question.marks} Mark${question.marks > 1 ? 's' : ''}]</span>
                        </div>
                `;

                // Question text
                html += `<div class="result-question-text">${escapeHtml(question.question)}</div>`;

                // If MCQ, render options
                if (question.type === 'MCQ' && question.options) {
                    html += '<div class="result-options">';
                    ['A', 'B', 'C', 'D'].forEach(function(optLabel) {
                        if (question.options[optLabel]) {
                            html += `
                                <div class="result-option">
                                    <span class="opt-label">${optLabel})</span>
                                    ${escapeHtml(question.options[optLabel])}
                                </div>
                            `;
                        }
                    });
                    html += '</div>';
                }

                html += '</div>'; // close result-question
            }
        });
    });

    bodyDiv.innerHTML = html;
    
    // Add additional note if present (Internal exams)
    if (paper.additional_note) {
        const noteDiv = document.createElement('div');
        noteDiv.className = 'additional-note';
        noteDiv.innerHTML = `<strong>Note:</strong> ${escapeHtml(paper.additional_note)}`;
        bodyDiv.appendChild(noteDiv);
    }
}


// -------------------------------------------------------
// RENDER MARKS SUMMARY TABLE (footer)
// Shows Part A, B, C marks and the total
// -------------------------------------------------------
function renderMarksSummary(paper) {
    const container = document.getElementById('marksSummaryTable');
    let html = '';

    ['A', 'B', 'C'].forEach(function(partName) {
        const part = paper.parts[partName];
        if (!part) return;
        html += `
            <div class="mst-item">
                <div class="mst-label">Part ${partName}</div>
                <div class="mst-value">${part.total_marks}</div>
            </div>
        `;
    });

    // Total
    html += `
        <div class="mst-item total">
            <div class="mst-label">TOTAL</div>
            <div class="mst-value">${paper.total_marks}</div>
        </div>
    `;

    container.innerHTML = html;
}


// -------------------------------------------------------
// ESCAPE HTML
// Prevents XSS by escaping special characters in text
// -------------------------------------------------------
function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.appendChild(document.createTextNode(text));
    return div.innerHTML;
}


// -------------------------------------------------------
// EXPORT PDF
// Sends the question paper data to the backend,
// which generates a PDF and returns it for download
// -------------------------------------------------------
function exportPDF() {
    const paperData = sessionStorage.getItem('qpg_questionPaper');
    if (!paperData) {
        alert('No question paper data to export.');
        return;
    }

    const questionPaper = JSON.parse(paperData);

    // Show loading state on buttons
    const buttons = document.querySelectorAll('.btn-export-pdf, .btn-export-pdf-top');
    buttons.forEach(function(btn) {
        btn.textContent = '⏳ Generating PDF...';
        btn.disabled = true;
    });

    // Send to backend API
    fetch('/api/export-pdf', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ question_paper: questionPaper })
    })
    .then(function(response) {
        if (!response.ok) {
            throw new Error('PDF generation failed');
        }
        // The response is a PDF file (blob)
        return response.blob();
    })
    .then(function(blob) {
        // Create a download link for the PDF
        const url = URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = questionPaper.subject.replace(/\s+/g, '_') + '_Question_Paper.pdf';
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        URL.revokeObjectURL(url);

        // Reset button state
        resetExportButtons();
    })
    .catch(function(error) {
        console.error('PDF export error:', error);
        alert('Failed to generate PDF. Please try again.');
        resetExportButtons();
    });
}


// -------------------------------------------------------
// RESET EXPORT BUTTONS to their original state
// -------------------------------------------------------
function resetExportButtons() {
    const exportBtn = document.querySelector('.btn-export-pdf');
    const exportBtnTop = document.querySelector('.btn-export-pdf-top');

    if (exportBtn) {
        exportBtn.innerHTML = '📄 Export as PDF';
        exportBtn.disabled = false;
    }
    if (exportBtnTop) {
        exportBtnTop.innerHTML = '📄 Export PDF';
        exportBtnTop.disabled = false;
    }
}


// -------------------------------------------------------
// NAVIGATION
// -------------------------------------------------------
function goToPage3() {
    // Go back to question selection page
    window.location.href = '/page4';
}

function startOver() {
    // Clear all sessionStorage data
    sessionStorage.removeItem('qpg_basicDetails');
    sessionStorage.removeItem('qpg_topics');
    sessionStorage.removeItem('qpg_filename');
    sessionStorage.removeItem('qpg_questionPaper');
    sessionStorage.removeItem('qpg_finalQuestionPaper');

    // Go back to Page 1
    window.location.href = '/';
}