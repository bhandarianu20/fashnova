const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const browseButton = document.getElementById('browseButton');
const uploadStatus = document.getElementById('uploadStatus');
const previewGrid = document.getElementById('previewGrid');

const pendingUploads = [];

browseButton.addEventListener('click', () => {
    fileInput.click();
});

uploadArea.addEventListener('click', (e) => {
    if (e.target !== browseButton) {
        fileInput.click();
    }
});

uploadArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadArea.classList.add('dragover');
});

uploadArea.addEventListener('dragleave', () => {
    uploadArea.classList.remove('dragover');
});

uploadArea.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadArea.classList.remove('dragover');
    
    const files = Array.from(e.dataTransfer.files).filter(file => 
        file.type.startsWith('image/')
    );
    
    if (files.length > 0) {
        handleFiles(files);
    }
});

fileInput.addEventListener('change', (e) => {
    const files = Array.from(e.target.files);
    if (files.length > 0) {
        handleFiles(files);
    }
});

function handleFiles(files) {
    files.forEach(file => {
        if (file.size > 10 * 1024 * 1024) {
            showError(`${file.name} is too large (max 10MB)`);
            return;
        }
        
        const uploadId = Date.now() + Math.random();
        pendingUploads.push({ id: uploadId, file });
        
        createPreview(file, uploadId);
        uploadFile(file, uploadId);
    });
}

function createPreview(file, uploadId) {
    const reader = new FileReader();
    
    reader.onload = (e) => {
        const previewItem = document.createElement('div');
        previewItem.className = 'preview-item';
        previewItem.id = `preview-${uploadId}`;
        
        previewItem.innerHTML = `
            <img src="${e.target.result}" alt="${file.name}" class="preview-image">
            <div class="preview-status">Uploading...</div>
        `;
        
        previewGrid.appendChild(previewItem);
    };
    
    reader.readAsDataURL(file);
}

async function uploadFile(file, uploadId) {
    try {
        const result = await API.uploadImage(file);
        
        updatePreviewStatus(uploadId, 'success', '✓ Uploaded');
        
        showSuccess(`${file.name} uploaded successfully!`);
        
        const uploadIndex = pendingUploads.findIndex(u => u.id === uploadId);
        if (uploadIndex !== -1) {
            pendingUploads.splice(uploadIndex, 1);
        }
        
    } catch (error) {
        console.error('Upload error:', error);
        updatePreviewStatus(uploadId, 'error', '✗ Failed');
        showError(`Failed to upload ${file.name}: ${error.message}`);
    }
}

function updatePreviewStatus(uploadId, status, message) {
    const preview = document.getElementById(`preview-${uploadId}`);
    if (preview) {
        const statusElement = preview.querySelector('.preview-status');
        if (statusElement) {
            statusElement.textContent = message;
            statusElement.style.background = status === 'success' 
                ? 'rgba(34, 197, 94, 0.9)' 
                : 'rgba(239, 68, 68, 0.9)';
        }
    }
}

function showSuccess(message) {
    const successDiv = document.createElement('div');
    successDiv.style.cssText = `
        background: #d1fae5;
        border: 1px solid #6ee7b7;
        color: #065f46;
        padding: 16px;
        border-radius: 12px;
        margin: 10px 0;
    `;
    successDiv.textContent = message;
    
    uploadStatus.appendChild(successDiv);
    
    setTimeout(() => {
        successDiv.remove();
    }, 5000);
}

function showError(message) {
    const errorDiv = document.createElement('div');
    errorDiv.className = 'error-message';
    errorDiv.textContent = message;
    
    uploadStatus.appendChild(errorDiv);
    
    setTimeout(() => {
        errorDiv.remove();
    }, 5000);
}
