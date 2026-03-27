/**
 * ============================================================
 * PAGE 3 JAVASCRIPT
 * ============================================================
 * Handles:
 *   - Reading exam type from sessionStorage
 *   - Dynamically rendering question slots for each Part (A, B, C)
 *   - Each question slot has a Bloom's Taxonomy dropdown
 *   - Quick Fill: Set all questions in a part to the same level
 *   - Auto Fill: Automatically assign appropriate levels
 *   - Sending configuration to backend for question generation
 *   - Navigation
 * 
 * Exam Structures:
 * University (75 marks): Part A=10×1, Part B=5×5, Part C=5×8
 *   Internal (30 marks):   Part A=4×1,  Part B=5×2, Part C=2×8
 * ============================================================
 */

// -------------------------------------------------------
// EXAM STRUCTURE DEFINITIONS (must match backend exactly)
// -------------------------------------------------------
const EXAM_STRUCTURES = {
    university: {
        totalMarks: 75,
        parts: {
            A: { numQuestions: 10, marksPerQ: 1, totalMarks: 10, type: 'MCQ' },
            B: { numQuestions: 5, marksPerQ: 5, totalMarks: 25, type: 'Short Answer' },
            C: { numQuestions: 5, marksPerQ: 8, totalMarks: 40, type: 'Long Answer' }
        }
    },
    internal: {
        totalMarks: 30,
        parts: {
            A: { numQuestions: 4, marksPerQ: 1, totalMarks: 4, type: 'MCQ' },
            B: { numQuestions: 2, marksPerQ: 5, totalMarks: 10, type: 'Short Answer' },
            C: { numQuestions: 2, marksPerQ: 8, totalMarks: 16, type: 'Long Answer' }
        }
    }
};

// Bloom's Taxonomy Levels (in order from lowest to highest)
const BLOOM_LEVELS = ['Remember', 'Understand', 'Apply', 'Analyze', 'Evaluate', 'Create'];

// Default Bloom's levels for auto-fill (natural progression)
const DEFAULT_BLOOM = {
    A: ['Remember', 'Understand', 'Remember', 'Understand', 'Remember',
        'Understand', 'Remember', 'Understand', 'Remember', 'Understand'],
    B: ['Understand', 'Apply', 'Analyze', 'Understand', 'Apply'],
    C: ['Analyze', 'Evaluate', 'Create', 'Analyze', 'Evaluate']
};

// -------------------------------------------------------
// INITIALIZATION
// Called when the page loads
// -------------------------------------------------------
document.addEventListener('DOMContentLoaded', function() {
    // Read data from sessionStorage
    const basicDetails = JSON.parse(sessionStorage.getItem('qpg_basicDetails') || '{}');
    const examType = basicDetails.examType || 'university';

    // Get the exam structure
    const structure = EXAM_STRUCTURES[examType];

    // Render the marks summary at the top
    renderMarksSummary(structure);

    // Render question configuration for all parts (A, B, C)
    renderPartQuestions('A', structure.parts.A);
    renderPartQuestions('B', structure.parts.B);
    renderPartQuestions('C', structure.parts.C);
});


// -------------------------------------------------------
// RENDER MARKS SUMMARY
// Shows Part A, B, C marks and total at the top
// -------------------------------------------------------
function renderMarksSummary(structure) {
    const container = document.getElementById('marksSummary');

    let html = '';
    ['A', 'B', 'C'].forEach(function(part) {
        const p = structure.parts[part];
        html += `
            <div class="marks-summary-item">
                <div class="ms-label">Part ${part}</div>
                <div class="ms-value">${p.totalMarks}</div>
                <div class="ms-detail">${p.numQuestions} Q × ${p.marksPerQ} Mark</div>
            </div>
        `;
    });

    // Total
    html += `
        <div class="marks-summary-item" style="background:#fff5f7; border-left:2px solid #e94560; border-radius:0 8px 8px 0;">
            <div class="ms-label" style="color:#e94560;">Total</div>
            <div class="ms-value" style="color:#e94560;">${structure.totalMarks}</div>
            <div class="ms-detail">Marks</div>
        </div>
    `;

    container.innerHTML = html;
}


// -------------------------------------------------------
// RENDER PART QUESTIONS
// Creates the question configuration grid for a given part
// For Parts B & C: Shows EITHER/OR with separate Bloom's dropdowns for (a) and (b)
// For Part A: Shows single Bloom's dropdown per question
// -------------------------------------------------------
function renderPartQuestions(partName, partConfig) {
    const gridId = 'part' + partName + '-grid';
    const marksId = 'part' + partName + '-marks';
    const grid = document.getElementById(gridId);
    const marksEl = document.getElementById(marksId);

    if (!grid || !marksEl) return;

    // Show marks info in the part header
    marksEl.textContent = partConfig.numQuestions + ' Q × ' + partConfig.marksPerQ + ' Mark = ' + partConfig.totalMarks + ' Marks';

    // Clear existing content
    grid.innerHTML = '';

    // Check if this is Part B or C (EITHER/OR format)
    const isEitherOr = (partName === 'B' || partName === 'C');

    if (isEitherOr) {
        // EITHER/OR format for Parts B and C
        for (let i = 0; i < partConfig.numQuestions; i++) {
            const item = document.createElement('div');
            item.className = 'question-config-item either-or-item';
            
            item.innerHTML = `
                <div class="either-or-header">
                    <div class="q-number">Q${i + 1}</div>
                    <div class="q-marks">${partConfig.marksPerQ} Marks</div>
                    <div class="either-or-badge">EITHER / OR</div>
                </div>
                <div class="either-or-body">
                    <div class="either-or-option">
                        <div class="option-label">(a)</div>
                        <div class="option-bloom-select">
                            <label>Bloom's Level for (a):</label>
                            <select class="bloom-select" id="part${partName}_${i}_a" onchange="onBloomChange('part${partName}_${i}_a')">
                                ${BLOOM_LEVELS.map(level => `<option value="${level}">${level}</option>`).join('')}
                            </select>
                        </div>
                    </div>
                    <div class="or-separator-line">OR</div>
                    <div class="either-or-option">
                        <div class="option-label">(b)</div>
                        <div class="option-bloom-select">
                            <label>Bloom's Level for (b):</label>
                            <select class="bloom-select" id="part${partName}_${i}_b" onchange="onBloomChange('part${partName}_${i}_b')">
                                ${BLOOM_LEVELS.map(level => `<option value="${level}">${level}</option>`).join('')}
                            </select>
                        </div>
                    </div>
                </div>
            `;

            // Set default values for both (a) and (b)
            const defaultLevelA = DEFAULT_BLOOM[partName][i] || 'Understand';
            const defaultLevelB = DEFAULT_BLOOM[partName][i] || 'Apply';
            
            grid.appendChild(item);
            
            // Set defaults after adding to DOM
            setTimeout(() => {
                const selectA = document.getElementById('part' + partName + '_' + i + '_a');
                const selectB = document.getElementById('part' + partName + '_' + i + '_b');
                if (selectA) {
                    selectA.value = defaultLevelA;
                    onBloomChange('part' + partName + '_' + i + '_a');
                }
                if (selectB) {
                    selectB.value = defaultLevelB;
                    onBloomChange('part' + partName + '_' + i + '_b');
                }
            }, 10);
        }
    } else {
        // Standard format for Part A (single dropdown)
        for (let i = 0; i < partConfig.numQuestions; i++) {
            const questionId = 'part' + partName + '_' + i;

            const item = document.createElement('div');
            item.className = 'question-config-item';
            item.innerHTML = `
                <div class="q-number">${i + 1}</div>
                <div class="q-marks">${partConfig.marksPerQ} Mk</div>
                <select class="bloom-select" id="${questionId}" onchange="onBloomChange('${questionId}')">
                    ${BLOOM_LEVELS.map(level => `<option value="${level}">${level}</option>`).join('')}
                </select>
            `;

            // Set default value
            const defaultLevel = DEFAULT_BLOOM[partName][i] || 'Remember';
            item.querySelector('select').value = defaultLevel;

            grid.appendChild(item);
        }
    }
}


// -------------------------------------------------------
// BLOOM LEVEL CHANGE HANDLER
// Called when user changes a Bloom's level dropdown
// Updates the dropdown border color to match the Bloom's color
// -------------------------------------------------------
function onBloomChange(questionId) {
    const select = document.getElementById(questionId);
    const level = select.value;

    // Color mapping
    const colors = {
        Remember: '#3498db',
        Understand: '#2ecc71',
        Apply: '#f39c12',
        Analyze: '#9b59b6',
        Evaluate: '#e74c3c',
        Create: '#e91e63'
    };

    // Apply border color
    select.style.borderColor = colors[level] || '#ccc';
    select.style.boxShadow = '0 0 0 2px ' + colors[level] + '30';
}


// -------------------------------------------------------
// QUICK FILL: Set all questions in a part to the same Bloom's level
// -------------------------------------------------------
function quickFillPart(partName, level) {
    const basicDetails = JSON.parse(sessionStorage.getItem('qpg_basicDetails') || '{}');
    const examType = basicDetails.examType || 'university';
    const structure = EXAM_STRUCTURES[examType];
    const numQ = structure.parts[partName].numQuestions;
    const isEitherOr = (partName === 'B' || partName === 'C');

    if (isEitherOr) {
        // For Parts B and C: Set both (a) and (b) to the same level
        for (let i = 0; i < numQ; i++) {
            const selectIdA = 'part' + partName + '_' + i + '_a';
            const selectIdB = 'part' + partName + '_' + i + '_b';
            const selectA = document.getElementById(selectIdA);
            const selectB = document.getElementById(selectIdB);
            
            if (selectA) {
                selectA.value = level;
                onBloomChange(selectIdA);
            }
            if (selectB) {
                selectB.value = level;
                onBloomChange(selectIdB);
            }
        }
    } else {
        // For Part A: Standard single selection
        for (let i = 0; i < numQ; i++) {
            const selectId = 'part' + partName + '_' + i;
            const select = document.getElementById(selectId);
            if (select) {
                select.value = level;
                onBloomChange(selectId);  // Update styling
            }
        }
    }
}


// -------------------------------------------------------
// AUTO FILL: Assign default Bloom's levels based on natural progression
// Part A: Remember/Understand (lower levels)
// Part B: Understand/Apply/Analyze (middle levels)
// Part C: Apply/Analyze/Evaluate/Create (higher levels)
// -------------------------------------------------------
function autoFillAll() {
    const basicDetails = JSON.parse(sessionStorage.getItem('qpg_basicDetails') || '{}');
    const examType = basicDetails.examType || 'university';
    const structure = EXAM_STRUCTURES[examType];

    ['A', 'B', 'C'].forEach(function(partName) {
        const numQ = structure.parts[partName].numQuestions;
        const isEitherOr = (partName === 'B' || partName === 'C');
        
        if (isEitherOr) {
            // For Parts B and C: Set both (a) and (b)
            for (let i = 0; i < numQ; i++) {
                const selectIdA = 'part' + partName + '_' + i + '_a';
                const selectIdB = 'part' + partName + '_' + i + '_b';
                const selectA = document.getElementById(selectIdA);
                const selectB = document.getElementById(selectIdB);
                
                const defaults = DEFAULT_BLOOM[partName];
                
                if (selectA) {
                    selectA.value = defaults[i % defaults.length];
                    onBloomChange(selectIdA);
                }
                if (selectB) {
                    // Use different default for (b) to ensure variety
                    const offsetIndex = (i + 1) % defaults.length;
                    selectB.value = defaults[offsetIndex];
                    onBloomChange(selectIdB);
                }
            }
        } else {
            // For Part A: Single selection
            for (let i = 0; i < numQ; i++) {
                const selectId = 'part' + partName + '_' + i;
                const select = document.getElementById(selectId);
                if (select) {
                    const defaults = DEFAULT_BLOOM[partName];
                    select.value = defaults[i % defaults.length];
                    onBloomChange(selectId);
                }
            }
        }
    });
}


// -------------------------------------------------------
// COLLECT BLOOM'S CONFIGURATION
// Reads all dropdown values and returns an object like:
//   { "partA_0": "Remember", "partA_1": "Understand", ... }
// -------------------------------------------------------
function collectBloomConfig() {
    const config = {};
    const basicDetails = JSON.parse(sessionStorage.getItem('qpg_basicDetails') || '{}');
    const examType = basicDetails.examType || 'university';
    const structure = EXAM_STRUCTURES[examType];

    ['A', 'B', 'C'].forEach(function(partName) {
        const numQ = structure.parts[partName].numQuestions;
        const isEitherOr = (partName === 'B' || partName === 'C');
        
        if (isEitherOr) {
            // For Parts B and C: Collect both (a) and (b) Bloom's levels
            for (let i = 0; i < numQ; i++) {
                const selectIdA = 'part' + partName + '_' + i + '_a';
                const selectIdB = 'part' + partName + '_' + i + '_b';
                
                const selectA = document.getElementById(selectIdA);
                const selectB = document.getElementById(selectIdB);
                
                if (selectA) config[selectIdA] = selectA.value;
                if (selectB) config[selectIdB] = selectB.value;
            }
        } else {
            // For Part A: Single Bloom's level per question
            for (let i = 0; i < numQ; i++) {
                const selectId = 'part' + partName + '_' + i;
                const select = document.getElementById(selectId);
                if (select) {
                    config[selectId] = select.value;
                }
            }
        }
    });

    return config;
}


// -------------------------------------------------------
// GENERATE QUESTION PAPER
// Collects all data and sends to the backend API
// -------------------------------------------------------
function generatePaper() {
    // Read saved data
    const basicDetails = JSON.parse(sessionStorage.getItem('qpg_basicDetails') || '{}');
    const topics = JSON.parse(sessionStorage.getItem('qpg_topics') || '[]');

    // Validate
    if (!basicDetails.subject || !basicDetails.department || !basicDetails.examType) {
        showError('Basic details are missing. Please go back to Page 1.');
        return;
    }

    if (!topics || topics.length === 0) {
        showError('No topics found. Please go back and upload a syllabus.');
        return;
    }

    // Collect Bloom's configuration from all dropdowns
    const bloomConfig = collectBloomConfig();

    // Prepare the request payload
    const payload = {
        subject: basicDetails.subject,
        department: basicDetails.department,
        exam_type: basicDetails.examType,
        topics: topics,
        bloom_config: bloomConfig
    };

    // Hide error, show loading
    hideError();
    showGenerating();

    // Send to Flask API
    fetch('/api/generate', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(payload)
    })
    .then(function(response) {
        return response.json();
    })
    .then(function(data) {
        hideGenerating();

        if (data.success) {
            // Save the generated question paper to sessionStorage
            sessionStorage.setItem('qpg_questionPaper', JSON.stringify(data.question_paper));

            // Navigate to Page 4 (Question Selection) instead of Result
            window.location.href = '/page4';
        } else {
            showError(data.error || 'Failed to generate questions.');
        }
    })
    .catch(function(error) {
        hideGenerating();
        showError('Network error. Please try again.');
        console.error('Generation error:', error);
    });
}


// -------------------------------------------------------
// SHOW / HIDE ERROR
// -------------------------------------------------------
function showError(message) {
    const errorDiv = document.getElementById('errorMsg');
    document.getElementById('errorText').textContent = message;
    errorDiv.style.display = 'flex';
}

function hideError() {
    document.getElementById('errorMsg').style.display = 'none';
}


// -------------------------------------------------------
// SHOW / HIDE GENERATING STATE
// Changes the button text while API call is in progress
// -------------------------------------------------------
function showGenerating() {
    const btn = document.querySelector('.btn-generate');
    if (btn) {
        btn.textContent = 'Generating... Please wait';
        btn.disabled = true;
        btn.style.opacity = '0.7';
    }
}

function hideGenerating() {
    const btn = document.querySelector('.btn-generate');
    if (btn) {
        btn.innerHTML = 'Generate Paper <span class="btn-arrow">→</span>';
        btn.disabled = false;
        btn.style.opacity = '1';
    }
}


// -------------------------------------------------------
// NAVIGATION
// -------------------------------------------------------
function goToPage2() {
    window.location.href = '/page2';
}