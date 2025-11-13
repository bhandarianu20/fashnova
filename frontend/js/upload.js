const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const browseButton = document.getElementById('browseButton');
const uploadStatus = document.getElementById('uploadStatus');
const previewGrid = document.getElementById('previewGrid');

let isUploading = false;

browseButton.addEventListener('click', () => {
    fileInput.click();
});

uploadArea.addEventListener('click', (e) => {
    if (e.target !== browseButton && !isUploading) {
        fileInput.click();
    }
});

uploadArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    if (!isUploading) {
        uploadArea.classList.add('dragover');
    }
});

uploadArea.addEventListener('dragleave', () => {
    uploadArea.classList.remove('dragover');
});

uploadArea.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadArea.classList.remove('dragover');
    
    if (isUploading) {
        showWarning('Please wait for current upload to complete');
        return;
    }
    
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
    fileInput.value = '';
});

async function handleFiles(files) {
    if (isUploading) {
        showWarning('Please wait for current upload to complete');
        return;
    }
    
    const validFiles = files.filter(file => {
        if (file.size > 10 * 1024 * 1024) {
            showError(`${file.name} is too large (max 10MB)`);
            return false;
        }
        return true;
    });
    
    if (validFiles.length === 0) {
        return;
    }
    
    isUploading = true;
    browseButton.disabled = true;
    browseButton.textContent = 'Uploading...';
    
    createPreviews(validFiles);
    showLoadingStatus(validFiles.length);
    
    try {
        const result = await API.bulkUploadImages(validFiles);
        
        updatePreviewsWithResults(result.results);
        showResultsSummary(result);
        
    } catch (error) {
        console.error('Bulk upload error:', error);
        showError(`Upload failed: ${error.message}`);
        markAllPreviewsAsFailed();
    } finally {
        isUploading = false;
        browseButton.disabled = false;
        browseButton.textContent = 'Browse Files';
    }
}

function createPreviews(files) {
    previewGrid.innerHTML = '';
    
    files.forEach((file, index) => {
        const reader = new FileReader();
        
        reader.onload = (e) => {
            const previewItem = document.createElement('div');
            previewItem.className = 'preview-item';
            previewItem.id = `preview-${index}`;
            
            previewItem.innerHTML = `
                <img src="${e.target.result}" alt="${file.name}" class="preview-image">
                <div class="preview-status analyzing">
                    <div class="spinner"></div>
                    <span>Analyzing...</span>
                </div>
                <div class="preview-filename">${file.name}</div>
            `;
            
            previewGrid.appendChild(previewItem);
        };
        
        reader.readAsDataURL(file);
    });
}

function showLoadingStatus(count) {
    const loadingDiv = document.createElement('div');
    loadingDiv.id = 'loadingStatus';
    loadingDiv.style.cssText = `
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 20px;
        border-radius: 16px;
        margin: 20px 0;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    `;
    loadingDiv.innerHTML = `
        <div class="loading-spinner"></div>
        <p style="font-size: 18px; font-weight: 600; margin: 15px 0 5px 0;">Processing ${count} image${count > 1 ? 's' : ''}...</p>
        <p style="font-size: 14px; opacity: 0.9;">Using AI to analyze your fashion items</p>
    `;
    
    uploadStatus.innerHTML = '';
    uploadStatus.appendChild(loadingDiv);
}

function updatePreviewsWithResults(results) {
    results.forEach((result, index) => {
        const preview = document.getElementById(`preview-${index}`);
        if (!preview) return;
        
        const statusElement = preview.querySelector('.preview-status');
        if (statusElement) {
            if (result.status === 'success') {
                statusElement.className = 'preview-status success';
                statusElement.innerHTML = `
                    <svg width="20" height="20" viewBox="0 0 20 20" fill="currentColor">
                        <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd"/>
                    </svg>
                    <span>Uploaded & Analyzed</span>
                `;
            } else {
                statusElement.className = 'preview-status failed';
                statusElement.innerHTML = `
                    <svg width="20" height="20" viewBox="0 0 20 20" fill="currentColor">
                        <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd"/>
                    </svg>
                    <span>${result.message || 'Failed'}</span>
                `;
            }
        }
    });
}

function showResultsSummary(result) {
    const loadingStatus = document.getElementById('loadingStatus');
    if (loadingStatus) {
        loadingStatus.remove();
    }
    
    const summaryDiv = document.createElement('div');
    summaryDiv.style.cssText = `
        background: ${result.successful === result.total ? '#d1fae5' : '#fef3c7'};
        border: 2px solid ${result.successful === result.total ? '#6ee7b7' : '#fbbf24'};
        color: ${result.successful === result.total ? '#065f46' : '#78350f'};
        padding: 20px;
        border-radius: 16px;
        margin: 20px 0;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
    `;
    summaryDiv.innerHTML = `
        <h3 style="margin: 0 0 10px 0; font-size: 20px;">Upload Complete!</h3>
        <p style="margin: 5px 0;"><strong>${result.successful}</strong> of <strong>${result.total}</strong> images uploaded successfully</p>
        ${result.failed > 0 ? `<p style="margin: 5px 0; color: #dc2626;">⚠️ ${result.failed} image${result.failed > 1 ? 's' : ''} failed to upload</p>` : ''}
        <p style="margin: 15px 0 5px 0; font-size: 14px;">All images have been analyzed with AI and indexed for search!</p>
    `;
    
    uploadStatus.innerHTML = '';
    uploadStatus.appendChild(summaryDiv);
    
    setTimeout(() => {
        summaryDiv.style.transition = 'opacity 0.5s';
        summaryDiv.style.opacity = '0';
        setTimeout(() => summaryDiv.remove(), 500);
    }, 8000);
}

function markAllPreviewsAsFailed() {
    const previews = document.querySelectorAll('.preview-item');
    previews.forEach(preview => {
        const statusElement = preview.querySelector('.preview-status');
        if (statusElement) {
            statusElement.className = 'preview-status failed';
            statusElement.innerHTML = `
                <svg width="20" height="20" viewBox="0 0 20 20" fill="currentColor">
                    <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd"/>
                </svg>
                <span>Failed</span>
            `;
        }
    });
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
    errorDiv.style.cssText = `
        background: #fee2e2;
        border: 1px solid #fca5a5;
        color: #991b1b;
        padding: 16px;
        border-radius: 12px;
        margin: 10px 0;
    `;
    errorDiv.textContent = message;
    
    uploadStatus.appendChild(errorDiv);
    
    setTimeout(() => {
        errorDiv.remove();
    }, 5000);
}

function showWarning(message) {
    const warningDiv = document.createElement('div');
    warningDiv.style.cssText = `
        background: #fef3c7;
        border: 1px solid #fbbf24;
        color: #78350f;
        padding: 16px;
        border-radius: 12px;
        margin: 10px 0;
    `;
    warningDiv.textContent = message;
    
    uploadStatus.appendChild(warningDiv);
    
    setTimeout(() => {
        warningDiv.remove();
    }, 3000);
}
