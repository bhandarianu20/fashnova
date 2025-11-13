const API_BASE = '';

const API = {
    async uploadImage(file, designerId = 'demo-designer') {
        const formData = new FormData();
        formData.append('file', file);
        formData.append('designer_id', designerId);

        const response = await fetch(`${API_BASE}/api/images/upload`, {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Upload failed');
        }

        return await response.json();
    },

    async bulkUploadImages(files, designerId = 'demo-designer') {
        const formData = new FormData();
        
        files.forEach(file => {
            formData.append('files', file);
        });
        formData.append('designer_id', designerId);

        const response = await fetch(`${API_BASE}/api/images/bulk-upload`, {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Bulk upload failed');
        }

        return await response.json();
    },

    async queryFashion(query, designerId = 'demo-designer') {
        const response = await fetch(`${API_BASE}/api/fashion/query`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ query, designer_id: designerId })
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Query failed');
        }

        return await response.json();
    },

    async deleteImage(imageId) {
        const response = await fetch(`${API_BASE}/api/images/${imageId}`, {
            method: 'DELETE'
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Delete failed');
        }

        return await response.json();
    },

    async healthCheck() {
        const response = await fetch(`${API_BASE}/api/health`);
        return await response.json();
    }
};
