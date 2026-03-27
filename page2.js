/**
 * ============================================================
 * PAGE 2 JAVASCRIPT
 * ============================================================
 * Handles:
 *   - Drag & Drop file upload
 *   - Click-to-browse file upload
 *   - File type validation (PDF, DOC, DOCX, JPG, PNG)
 *   - Sending file to backend API (/api/upload)
 *   - Displaying extracted topics from the response
 *   - Navigation between pages
 * 
 * Data Flow:
 *   User uploads file → Send to Flask API → 
 *   Receive extracted topics → Display topics → 
 *   Save topics to sessionStorage → Go to Page 3
 * ============================================================
 */

// -------------------------------------------------------
// VARIABLES
// -------------------------------------------------------
let selectedFile = null;  // Stores the selected File object

// -------------------------------------------------------
// DOM REFERENCES
// -------------------------------------------------------
const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const filePreview = document.getElementById('filePreview');
const uploadProgress = document.getElementById('uploadProgress');
const topicsPreview = document.getElementById('topicsPreview');
const btnNext = document.getElementById('btnNext');


// -------------------------------------------------------
// DRAG & DROP EVENT LISTENERS
// -------------------------------------------------------
document.addEventListener('DOMContentLoaded', function() {

    // When user clicks the upload area, trigger file input
    uploadArea.addEventListener('click', function() {
        fileInput.click();
    });

    // Drag Over: Prevent default and add visual highlight
    uploadArea.addEventListener('dragover', function(e) {
        e.preventDefault();
        e.stopPropagation();
        uploadArea.classList.add('dragover');
    });

    // Drag Leave: Remove highlight
    uploadArea.addEventListener('dragleave', function(e) {
        e.preventDefault();
        e.stopPropagation();
        uploadArea.classList.remove('dragover');
    });

    // Drop: Handle the dropped file
    uploadArea.addEventListener('drop', function(e) {
        e.preventDefault();
        e.stopPropagation();
        uploadArea.classList.remove('dragover');

        // Get the dropped file (only the first one)
        const file = e.dataTransfer.files[0];
        if (file) {
            handleFileSelect(file);
        }
    });

    // File Input Change: When user selects a file via browse dialog
    fileInput.addEventListener('change', function(e) {
        const file = e.target.files[0];
        if (file) {
            handleFileSelect(file);
        }
    });
});


// -------------------------------------------------------
// HANDLE FILE SELECTION
// Called when a file is selected via drag-drop or browse
// -------------------------------------------------------
function handleFileSelect(file) {
    // Validate file type
    const allowedTypes = ['pdf', 'doc', 'docx', 'jpg', 'jpeg', 'png'];
    const extension = file.name.split('.').pop().toLowerCase();

    if (!allowedTypes.includes(extension)) {
        showError('Invalid file type. Please upload PDF, DOC, DOCX, JPG, or PNG.');
        return;
    }

    // Validate file size (max 10 MB)
    const maxSize = 10 * 1024 * 1024; // 10 MB in bytes
    if (file.size > maxSize) {
        showError('File size exceeds 10 MB limit.');
        return;
    }

    // Store the file
    selectedFile = file;

    // Show file preview
    showFilePreview(file);

    // Hide previous error/success messages
    hideError();
    hideSuccess();
    hideTopics();

    // Auto-upload the file
    uploadFile();
}


// -------------------------------------------------------
// SHOW FILE PREVIEW
// Displays the file name, size, and an appropriate icon
// -------------------------------------------------------
function showFilePreview(file) {
    const ext = file.name.split('.').pop().toLowerCase();

    // Set icon based on file type
    let icon = '📄';
    if (ext === 'pdf') icon = '📕';
    else if (ext === 'doc' || ext === 'docx') icon = '📘';
    else if (ext === 'jpg' || ext === 'jpeg' || ext === 'png') icon = '🖼️';

    document.getElementById('fileIcon').textContent = icon;
    document.getElementById('fileName').textContent = file.name;

    // Format file size
    const size = file.size;
    let sizeStr = '';
    if (size < 1024) sizeStr = size + ' B';
    else if (size < 1024 * 1024) sizeStr = (size / 1024).toFixed(1) + ' KB';
    else sizeStr = (size / (1024 * 1024)).toFixed(1) + ' MB';

    document.getElementById('fileSize').textContent = sizeStr;

    // Show the preview section
    filePreview.style.display = 'flex';
}


// -------------------------------------------------------
// REMOVE FILE
// -------------------------------------------------------
function removeFile() {
    selectedFile = null;
    filePreview.style.display = 'none';
    fileInput.value = '';  // Reset the file input
    hideTopics();
    hideSuccess();
    btnNext.disabled = true;

    // Also clear stored topics
    sessionStorage.removeItem('qpg_topics');
}


// -------------------------------------------------------
// UPLOAD FILE TO BACKEND
// Sends the file to Flask API endpoint /api/upload
// Uses FormData to send as multipart/form-data
// -------------------------------------------------------
function uploadFile() {
    if (!selectedFile) return;

    // Show progress indicator
    showProgress('Uploading file...');

    // Create FormData and append the file
    const formData = new FormData();
    formData.append('file', selectedFile);

    // Send POST request to Flask backend
    fetch('/api/upload', {
        method: 'POST',
        body: formData
        // Note: Don't set Content-Type header manually for FormData
    })
    .then(function(response) {
        // Update progress
        showProgress('Extracting text and topics...');
        return response.json();
    })
    .then(function(data) {
        // Hide progress
        hideProgress();

        if (data.success) {
            // Save extracted topics to sessionStorage
            sessionStorage.setItem('qpg_topics', JSON.stringify(data.topics));
            sessionStorage.setItem('qpg_filename', data.filename);

            // Display the extracted topics
            displayTopics(data.topics);

            // Show success message
            showSuccess('Topics extracted successfully! ' + data.topics.length + ' topics found.');

            // Enable Next button
            btnNext.disabled = false;
        } else {
            // Show error from backend
            showError(data.error || 'Failed to process file.');
            btnNext.disabled = true;
        }
    })
    .catch(function(error) {
        hideProgress();
        showError('Network error. Please check your connection and try again.');
        console.error('Upload error:', error);
        btnNext.disabled = true;
    });
}


// -------------------------------------------------------
// DISPLAY EXTRACTED TOPICS
// Shows the topics as tags in the topics preview section
// -------------------------------------------------------
function displayTopics(topics) {
    const topicsList = document.getElementById('topicsList');
    const topicsCount = document.getElementById('topicsCount');

    // Clear previous topics
    topicsList.innerHTML = '';

    // Update count
    topicsCount.textContent = topics.length + ' topics found';

    // Create a tag for each topic
    topics.forEach(function(topic) {
        const tag = document.createElement('span');
        tag.className = 'topic-tag';
        tag.textContent = topic;
        topicsList.appendChild(tag);
    });

    // Show the topics section
    topicsPreview.style.display = 'block';
}


// -------------------------------------------------------
// SHOW / HIDE PROGRESS
// -------------------------------------------------------
function showProgress(message) {
    document.getElementById('progressText').textContent = message;
    uploadProgress.style.display = 'block';

    // Animate the progress bar
    const fill = document.getElementById('progressFill');
    fill.style.width = '0%';
    setTimeout(function() { fill.style.width = '30%'; }, 100);
    setTimeout(function() { fill.style.width = '60%'; }, 1000);
    setTimeout(function() { fill.style.width = '85%'; }, 2000);
}

function hideProgress() {
    const fill = document.getElementById('progressFill');
    fill.style.width = '100%';
    setTimeout(function() {
        uploadProgress.style.display = 'none';
    }, 400);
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
// SHOW / HIDE SUCCESS
// -------------------------------------------------------
function showSuccess(message) {
    const successDiv = document.getElementById('successMsg');
    document.getElementById('successText').textContent = message;
    successDiv.style.display = 'flex';
}

function hideSuccess() {
    document.getElementById('successMsg').style.display = 'none';
}


// -------------------------------------------------------
// SHOW / HIDE TOPICS
// -------------------------------------------------------
function hideTopics() {
    topicsPreview.style.display = 'none';
}


// -------------------------------------------------------
// NAVIGATION
// -------------------------------------------------------
function goToPage1() {
    window.location.href = '/';
}

function goToPage3() {
    // Validate that topics have been extracted
    const topics = sessionStorage.getItem('qpg_topics');
    if (!topics) {
        showError('Please upload a syllabus file first.');
        return;
    }

    hideError();
    window.location.href = '/page3';
}