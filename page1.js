// Exam card selection
function selectExamType(type) {
    document.getElementById('card-internal').classList.remove('selected');
    document.getElementById('card-university').classList.remove('selected');

    document.getElementById('card-' + type).classList.add('selected');
    document.getElementById('radio-' + type).checked = true;
}

// Radio click sync
document.addEventListener('DOMContentLoaded', function() {
    document.getElementById('radio-internal').addEventListener('change', function() {
        selectExamType('internal');
    });
    document.getElementById('radio-university').addEventListener('change', function() {
        selectExamType('university');
    });

    restoreFormData();

    // Next button listener
    document.getElementById("nextBtn").addEventListener("click", function() {
        if (!validateForm()) return;
        saveFormData();
        window.location.href = "/page2";
    });
});

// Validation
function validateForm() {
    const subject = document.getElementById('subjectName').value.trim();
    const department = document.getElementById('department').value;
    const examType = document.querySelector('input[name="examType"]:checked');

    if (!subject) return showError('Please enter the Subject Name.');
    if (!department) return showError('Please select a Department.');
    if (!examType) return showError('Please select an Examination Type.');

    hideError();
    return true;
}

function showError(message) {
    const errorDiv = document.getElementById('errorMsg');
    document.getElementById('errorText').textContent = message;
    errorDiv.style.display = 'flex';
    return false;
}

function hideError() {
    document.getElementById('errorMsg').style.display = 'none';
}

// Save / Restore
function saveFormData() {
    const data = {
        subject: document.getElementById('subjectName').value.trim(),
        department: document.getElementById('department').value,
        examType: document.querySelector('input[name="examType"]:checked').value
    };
    sessionStorage.setItem('qpg_basicDetails', JSON.stringify(data));
}

function restoreFormData() {
    const saved = sessionStorage.getItem('qpg_basicDetails');
    if (!saved) return;
    const data = JSON.parse(saved);
    if (data.subject) document.getElementById('subjectName').value = data.subject;
    if (data.department) document.getElementById('department').value = data.department;
    if (data.examType) selectExamType(data.examType);
}