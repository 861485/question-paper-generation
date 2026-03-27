/**
 * ============================================================
 * PAGE 4 JAVASCRIPT - QUESTION SELECTION
 * ============================================================
 * Handles:
 *   - Loading all auto-generated questions from sessionStorage
 *   - Displaying questions grouped by Part A, B, C
 *   - Checkbox selection/deselection for each question
 *   - Real-time marks tracking and validation
 *   - Individual question regeneration
 *   - Select All / Deselect All for each part
 *   - Generating final question paper from selected questions
 *   - Navigation to result page
 * 
 * Data Flow:
 *   Load questions → Render with checkboxes → User selects →
 *   Track marks → Validate → Generate final paper → Save to storage
 * ============================================================
 */

// -------------------------------------------------------
// GLOBAL VARIABLES
// -------------------------------------------------------
let questionPaper = null;      // The complete generated question paper
let requiredMarks = 0;         // Total marks required (30 or 75)
let currentMarks = 0;          // Currently selected marks
let selectedQuestions = {};    // Track which questions are selected

// Bloom's color mapping for badges
const BLOOM_COLORS = {
    'Remember': '#3498db',
    'Understand': '#2ecc71',
    'Apply': '#f39c12',
    'Analyze': '#9b59b6',
    'Evaluate': '#e74c3c',
    'Create': '#e91e63'
};

// -------------------------------------------------------
// INITIALIZATION
// -------------------------------------------------------
document.addEventListener('DOMContentLoaded', function() {
    // Load the generated question paper from sessionStorage
    const paperData = sessionStorage.getItem('qpg_questionPaper');

    if (!paperData) {
        alert('No question paper found. Please go back and generate questions first.');
        window.location.href = '/page3';
        return;
    }

    // Parse the question paper
    questionPaper = JSON.parse(paperData);
    requiredMarks = questionPaper.total_marks;

    // Debug: Log the question paper structure
    console.log('Question Paper Loaded:', questionPaper);
    
    // Debug: Check Parts B and C for EITHER/OR format
    ['B', 'C'].forEach(partName => {
        const part = questionPaper.parts[partName];
        if (part && part.questions) {
            console.log(`Part ${partName} questions:`, part.questions);
            part.questions.forEach((q, idx) => {
                if (q.type === 'EITHER_OR') {
                    console.log(`Q${idx + 1} is EITHER/OR with ${q.choices ? q.choices.length : 0} choices`);
                } else {
                    console.log(`Q${idx + 1} is regular type: ${q.type}`);
                }
            });
        }
    });

    // Initialize selection tracking
    initializeSelections();

    // Render the page
    renderMarksTracker();
    renderAllParts();

    // Initial marks calculation (all selected by default)
    calculateMarks();
});

// -------------------------------------------------------
// INITIALIZE SELECTIONS
// All questions are SELECTED by default
// -------------------------------------------------------
function initializeSelections() {
    selectedQuestions = {};

    ['A', 'B', 'C'].forEach(function(partName) {
        const part = questionPaper.parts[partName];
        if (!part) return;

        selectedQuestions[partName] = {};

        part.questions.forEach(function(question, index) {
            // By default, all questions are selected (checked)
            selectedQuestions[partName][index] = true;
        });
    });
}

// -------------------------------------------------------
// RENDER MARKS TRACKER
// Updates the top bar showing required/current/remaining marks
// -------------------------------------------------------
function renderMarksTracker() {
    document.getElementById('requiredMarks').textContent = requiredMarks;
    document.getElementById('sidebarRequiredMarks').textContent = requiredMarks;
}

// -------------------------------------------------------
// RENDER ALL PARTS
// Displays questions for Part A, B, C with checkboxes
// -------------------------------------------------------
function renderAllParts() {
    // Render all parts: A, B, C
    ['A', 'B', 'C'].forEach(function(partName) {
        renderPartQuestions(partName);
    });
}

// -------------------------------------------------------
// RENDER PART QUESTIONS
// Creates the question cards for a specific part
// -------------------------------------------------------
function renderPartQuestions(partName) {
    const part = questionPaper.parts[partName];
    if (!part) return;

    const container = document.getElementById('part' + partName + '-questions');
    const infoEl = document.getElementById('part' + partName + '-info');

    // Update part info
    infoEl.textContent = `${part.num_questions} Questions × ${part.marks_per_question} Mark${part.marks_per_question > 1 ? 's' : ''} = ${part.total_marks} Marks`;

    // Clear container
    container.innerHTML = '';

    // Render each question
    part.questions.forEach(function(question, index) {
        const questionCard = createQuestionCard(partName, question, index);
        container.appendChild(questionCard);
    });
}

// -------------------------------------------------------
// CREATE QUESTION CARD
// Builds the HTML for a single question with checkbox, text, and regenerate button
// -------------------------------------------------------
function createQuestionCard(partName, question, index) {
    const card = document.createElement('div');
    card.className = 'question-selection-card';
    card.id = `question-${partName}-${index}`;

    // Determine if this question is currently selected
    const isSelected = selectedQuestions[partName][index];
    if (isSelected) {
        card.classList.add('selected');
    }

    // Check if this is an EITHER/OR question
    if (question.type === 'EITHER_OR' && question.choices) {
        // EITHER/OR format
        const marks = question.marks;
        
        // Build choices HTML with proper OR placement
        let choicesHTML = '';
        question.choices.forEach((choice, idx) => {
            const bloomColor = BLOOM_COLORS[choice.bloom_level] || '#888888';
            
            choicesHTML += `
                <div class="either-or-choice-card">
                    <div class="choice-header">
                        <span class="choice-label">(${choice.sub_question})</span>
                        <span class="qsc-bloom-badge" style="background-color: ${bloomColor}">
                            ${choice.bloom_level}
                        </span>
                    </div>
                    <div class="qsc-question-text">${escapeHtml(choice.question)}</div>
                </div>
            `;
            
            // Add OR divider between (a) and (b) only
            if (idx === 0 && question.choices.length > 1) {
                choicesHTML += '<div class="or-divider">OR</div>';
            }
        });
        
        card.innerHTML = `
            <div class="qsc-header">
                <div class="qsc-checkbox-wrapper">
                    <input 
                        type="checkbox" 
                        class="qsc-checkbox" 
                        id="cb-${partName}-${index}"
                        ${isSelected ? 'checked' : ''}
                        onchange="toggleQuestion('${partName}', ${index})"
                    >
                    <label for="cb-${partName}-${index}" class="qsc-checkbox-label">
                        <span class="qsc-q-number">Q${question.question_number}</span>
                    </label>
                </div>
                <div class="qsc-meta">
                    <span class="qsc-marks">${marks} Mark${marks > 1 ? 's' : ''}</span>
                </div>
                <button class="qsc-regenerate-btn" onclick="regenerateQuestion('${partName}', ${index})" title="Generate different questions">
                    🔄
                </button>
            </div>
            <div class="qsc-body">
                ${choicesHTML}
            </div>
        `;
    } else {
        // Regular question format (Part A)
        const bloomColor = BLOOM_COLORS[question.bloom_level] || '#888888';

        // Build the HTML
        card.innerHTML = `
            <div class="qsc-header">
                <div class="qsc-checkbox-wrapper">
                    <input 
                        type="checkbox" 
                        class="qsc-checkbox" 
                        id="cb-${partName}-${index}"
                        ${isSelected ? 'checked' : ''}
                        onchange="toggleQuestion('${partName}', ${index})"
                    >
                    <label for="cb-${partName}-${index}" class="qsc-checkbox-label">
                        <span class="qsc-q-number">Q${question.question_number}</span>
                    </label>
                </div>
                <div class="qsc-meta">
                    <span class="qsc-bloom-badge" style="background-color: ${bloomColor}">
                        ${question.bloom_level}
                    </span>
                </div>
                <button class="qsc-regenerate-btn" onclick="regenerateQuestion('${partName}', ${index})" title="Generate a different question">
                    🔄
                </button>
            </div>
            <div class="qsc-body">
                <div class="qsc-question-text" id="qtext-${partName}-${index}">
                    ${escapeHtml(question.question)}
                </div>
                ${question.type === 'MCQ' ? renderMCQOptions(question) : ''}
            </div>
        `;
    }

    return card;
}

// -------------------------------------------------------
// RENDER MCQ OPTIONS
// Shows the 4 options for MCQ questions
// -------------------------------------------------------
function renderMCQOptions(question) {
    if (!question.options) return '';

    let html = '<div class="qsc-options">';
    ['A', 'B', 'C', 'D'].forEach(function(optLabel) {
        if (question.options[optLabel]) {
            html += `
                <div class="qsc-option">
                    <span class="qsc-opt-label">${optLabel})</span>
                    ${escapeHtml(question.options[optLabel])}
                </div>
            `;
        }
    });
    html += '</div>';
    return html;
}

// -------------------------------------------------------
// TOGGLE QUESTION SELECTION
// Called when a checkbox is clicked
// -------------------------------------------------------
function toggleQuestion(partName, index) {
    const checkbox = document.getElementById(`cb-${partName}-${index}`);
    const card = document.getElementById(`question-${partName}-${index}`);

    // Update selection state
    selectedQuestions[partName][index] = checkbox.checked;

    // Update card styling
    if (checkbox.checked) {
        card.classList.add('selected');
    } else {
        card.classList.remove('selected');
    }

    // Recalculate marks
    calculateMarks();
}

// -------------------------------------------------------
// SELECT ALL / DESELECT ALL
// -------------------------------------------------------
function selectAllPart(partName) {
    const part = questionPaper.parts[partName];
    if (!part) return;

    part.questions.forEach(function(question, index) {
        selectedQuestions[partName][index] = true;
        const checkbox = document.getElementById(`cb-${partName}-${index}`);
        const card = document.getElementById(`question-${partName}-${index}`);
        if (checkbox) checkbox.checked = true;
        if (card) card.classList.add('selected');
    });

    calculateMarks();
}

function deselectAllPart(partName) {
    const part = questionPaper.parts[partName];
    if (!part) return;

    part.questions.forEach(function(question, index) {
        selectedQuestions[partName][index] = false;
        const checkbox = document.getElementById(`cb-${partName}-${index}`);
        const card = document.getElementById(`question-${partName}-${index}`);
        if (checkbox) checkbox.checked = false;
        if (card) card.classList.remove('selected');
    });

    calculateMarks();
}

// -------------------------------------------------------
// CALCULATE MARKS
// Sums up marks of all selected questions and updates UI
// -------------------------------------------------------
function calculateMarks() {
    currentMarks = 0;

    // Sum marks from all selected questions (Part A, B, and C)
    ['A', 'B', 'C'].forEach(function(partName) {
        const part = questionPaper.parts[partName];
        if (!part) return;

        part.questions.forEach(function(question, index) {
            if (selectedQuestions[partName][index]) {
                currentMarks += question.marks;
            }
        });
    });

    // Calculate remaining
    const remaining = requiredMarks - currentMarks;

    // Update UI
    document.getElementById('currentMarks').textContent = currentMarks;
    document.getElementById('remainingMarks').textContent = remaining;
    document.getElementById('sidebarCurrentMarks').textContent = currentMarks;

    // Update status badge
    updateStatusBadge(remaining);

    // Enable/disable generate button
    updateGenerateButton(remaining);
}

// -------------------------------------------------------
// UPDATE STATUS BADGE
// Shows color-coded status based on marks match
// -------------------------------------------------------
function updateStatusBadge(remaining) {
    const badge = document.getElementById('marksStatusBadge');
    const statusText = document.getElementById('statusText');
    const sidebarStatus = document.getElementById('sidebarStatus');

    if (remaining === 0) {
        // Perfect match
        badge.className = 'marks-status-badge status-valid';
        statusText.textContent = '✓ Marks match perfectly!';
        sidebarStatus.textContent = '✓ Perfect match';
        sidebarStatus.style.color = '#2ecc71';
        hideWarning();
    } else if (remaining > 0) {
        // Not enough marks selected
        badge.className = 'marks-status-badge status-warning';
        statusText.textContent = `⚠️ ${remaining} marks remaining`;
        sidebarStatus.textContent = `⚠️ ${remaining} short`;
        sidebarStatus.style.color = '#f39c12';
        showWarning(`You need to select ${remaining} more marks.`);
    } else {
        // Too many marks selected
        badge.className = 'marks-status-badge status-error';
        statusText.textContent = `❌ ${Math.abs(remaining)} marks over limit`;
        sidebarStatus.textContent = `❌ ${Math.abs(remaining)} over`;
        sidebarStatus.style.color = '#e74c3c';
        showWarning(`You have selected ${Math.abs(remaining)} marks too many. Please deselect some questions.`);
    }
}

// -------------------------------------------------------
// UPDATE GENERATE BUTTON
// Enable only when marks match exactly
// -------------------------------------------------------
function updateGenerateButton(remaining) {
    const btn = document.getElementById('btnGenerateFinal');

    if (remaining === 0) {
        btn.disabled = false;
        btn.classList.remove('btn-disabled');
    } else {
        btn.disabled = true;
        btn.classList.add('btn-disabled');
    }
}

// -------------------------------------------------------
// REGENERATE QUESTION
// Generates a new question for the same slot
// For EITHER/OR questions, regenerates BOTH (a) and (b) options
// -------------------------------------------------------
function regenerateQuestion(partName, index) {
    if (!confirm('Generate a new question for this slot?')) return;

    // Show loading
    const card = document.getElementById(`question-${partName}-${index}`);
    const originalHTML = card.innerHTML;
    card.innerHTML = '<div style="padding: 40px; text-align: center; color: #888;">🔄 Generating new question...</div>';

    // Get the original question to preserve its metadata
    const part = questionPaper.parts[partName];
    const originalQuestion = part.questions[index];

    // Prepare request to backend
    const basicDetails = JSON.parse(sessionStorage.getItem('qpg_basicDetails') || '{}');
    const topics = JSON.parse(sessionStorage.getItem('qpg_topics') || '[]');

    // Build payload based on question type
    const payload = {
        subject: basicDetails.subject,
        department: basicDetails.department,
        exam_type: basicDetails.examType,
        topics: topics,
        part_name: partName,
        question_index: index,
        marks: originalQuestion.marks,
        question_type: originalQuestion.type
    };

    // For EITHER/OR questions, send Bloom's levels for both (a) and (b)
    if (originalQuestion.type === 'EITHER_OR' && originalQuestion.choices) {
        payload.bloom_levels_ab = {
            'a': originalQuestion.choices[0] ? originalQuestion.choices[0].bloom_level : 'Understand',
            'b': originalQuestion.choices[1] ? originalQuestion.choices[1].bloom_level : 'Apply'
        };
        console.log('Regenerating EITHER/OR question with Bloom levels:', payload.bloom_levels_ab);
    } else {
        // Regular question
        payload.bloom_level = originalQuestion.bloom_level;
    }

    // Call backend API to regenerate one question
    fetch('/api/regenerate-question', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
    })
    .then(response => {
        if (!response.ok) {
            throw new Error('Network response was not ok');
        }
        return response.json();
    })
    .then(data => {
        if (data.success && data.new_question) {
            console.log('New question received:', data.new_question);
            
            // Verify EITHER/OR structure
            if (data.new_question.type === 'EITHER_OR') {
                console.log('EITHER/OR question has', data.new_question.choices ? data.new_question.choices.length : 0, 'choices');
            }
            
            // Replace the question in our data structure
            part.questions[index] = data.new_question;

            // Update the question paper in sessionStorage
            sessionStorage.setItem('qpg_questionPaper', JSON.stringify(questionPaper));

            // Re-render the question card with new data
            const newCard = createQuestionCard(partName, data.new_question, index);
            card.replaceWith(newCard);

            // Show success message
            showSuccessToast('✓ New question generated!');
        } else {
            throw new Error(data.error || 'Failed to regenerate question');
        }
    })
    .catch(error => {
        console.error('Regenerate error:', error);
        alert('Error: ' + error.message + '\nPlease try again.');
        
        // Restore original card
        card.innerHTML = originalHTML;
    });
}

// -------------------------------------------------------
// GENERATE FINAL PAPER
// Creates the final question paper from selected questions only
// -------------------------------------------------------
function generateFinalPaper() {
    // Validate marks
    const remaining = requiredMarks - currentMarks;
    if (remaining !== 0) {
        showError('Selected marks must equal exactly ' + requiredMarks + ' marks.');
        return;
    }

    // Build the final question paper with only selected questions
    const finalPaper = {
        subject: questionPaper.subject,
        department: questionPaper.department,
        exam_type: questionPaper.exam_type,
        exam_label: questionPaper.exam_label,
        total_marks: questionPaper.total_marks,
        duration: questionPaper.duration,
        parts: {}
    };

    // For each part, include only selected questions (Part A, B, and C)
    ['A', 'B', 'C'].forEach(function(partName) {
        const part = questionPaper.parts[partName];
        if (!part) return;

        const selectedQs = [];
        let partMarks = 0;
        let questionCounter = 1;

        part.questions.forEach(function(question, index) {
            if (selectedQuestions[partName][index]) {
                // Clone the question and update its number
                const q = { ...question };
                q.question_number = questionCounter;
                questionCounter++;
                selectedQs.push(q);
                partMarks += q.marks;
            }
        });

        // Add to final paper
        finalPaper.parts[partName] = {
            part_name: partName,
            description: part.description,
            num_questions: selectedQs.length,
            marks_per_question: part.marks_per_question,
            total_marks: partMarks,
            questions: selectedQs
        };
    });

    // Verify final total
    let finalTotal = 0;
    ['A', 'B', 'C'].forEach(p => {
        if (finalPaper.parts[p]) finalTotal += finalPaper.parts[p].total_marks;
    });

    if (finalTotal !== requiredMarks) {
        showError('Internal error: Final marks calculation mismatch. Please try again.');
        return;
    }

    // Save to sessionStorage
    sessionStorage.setItem('qpg_finalQuestionPaper', JSON.stringify(finalPaper));

    // Navigate to result page
    window.location.href = '/result';
}

// -------------------------------------------------------
// UTILITY FUNCTIONS
// -------------------------------------------------------
function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.appendChild(document.createTextNode(text));
    return div.innerHTML;
}

function showError(message) {
    const errorDiv = document.getElementById('errorMsg');
    document.getElementById('errorText').textContent = message;
    errorDiv.style.display = 'flex';
    setTimeout(() => { errorDiv.style.display = 'none'; }, 5000);
}

function showWarning(message) {
    const warnDiv = document.getElementById('warningMsg');
    document.getElementById('warningText').textContent = message;
    warnDiv.style.display = 'flex';
}

function hideWarning() {
    document.getElementById('warningMsg').style.display = 'none';
}

function showSuccessToast(message) {
    // Create a toast notification
    const toast = document.createElement('div');
    toast.className = 'success-toast';
    toast.innerHTML = `<span class="toast-icon">✅</span> ${message}`;
    document.body.appendChild(toast);

    // Animate in
    setTimeout(() => toast.classList.add('show'), 10);

    // Remove after 2.5 seconds
    setTimeout(() => {
        toast.classList.remove('show');
        setTimeout(() => toast.remove(), 300);
    }, 2500);
}

// -------------------------------------------------------
// NAVIGATION
// -------------------------------------------------------
function goToPage3() {
    if (confirm('Go back to configuration? Your selection will be lost.')) {
        window.location.href = '/page3';
    }
}