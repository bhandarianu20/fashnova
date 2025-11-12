const searchInput = document.getElementById('searchInput');
const searchButton = document.getElementById('searchButton');
const loadingContainer = document.getElementById('loadingContainer');
const resultsContainer = document.getElementById('resultsContainer');
const emptyState = document.getElementById('emptyState');

searchButton.addEventListener('click', handleSearch);
searchInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        handleSearch();
    }
});

async function handleSearch() {
    const query = searchInput.value.trim();
    
    if (!query) {
        return;
    }

    showLoading();

    try {
        const result = await API.queryFashion(query);
        displayResults(result);
    } catch (error) {
        console.error('Search error:', error);
        displayError(error.message);
    } finally {
        hideLoading();
    }
}

function showLoading() {
    loadingContainer.style.display = 'block';
    resultsContainer.style.display = 'none';
    emptyState.style.display = 'none';
}

function hideLoading() {
    loadingContainer.style.display = 'none';
}

function displayResults(result) {
    emptyState.style.display = 'none';
    resultsContainer.style.display = 'block';
    resultsContainer.innerHTML = '';

    const responseCard = document.createElement('div');
    responseCard.className = 'response-card';

    const answer = formatAnswer(result.answer);
    
    responseCard.innerHTML = `
        <div class="category-badge">
            <span>✨</span>
            <span>${result.query_type === 'vision' ? 'Visual Analysis' : 'Fashion Insights'}</span>
        </div>
        <div class="response-text">${answer}</div>
    `;

    resultsContainer.appendChild(responseCard);

    if (result.images && result.images.length > 0) {
        const imagesCard = document.createElement('div');
        imagesCard.className = 'response-card';
        imagesCard.innerHTML = '<h3>Related Items</h3>';
        
        const gallery = document.createElement('div');
        gallery.className = 'image-gallery';
        
        result.images.forEach(image => {
            const wrapper = document.createElement('div');
            wrapper.className = 'gallery-image-wrapper';
            wrapper.title = image.description;
            
            const img = document.createElement('img');
            img.className = 'gallery-image';
            img.src = image.url;
            img.alt = image.description;
            img.loading = 'lazy';
            
            wrapper.appendChild(img);
            gallery.appendChild(wrapper);
        });
        
        imagesCard.appendChild(gallery);
        resultsContainer.appendChild(imagesCard);
    }

    if (result.tokens_used) {
        const tokensInfo = document.createElement('p');
        tokensInfo.style.cssText = 'text-align: center; color: var(--text-secondary); font-size: 14px; margin-top: 20px;';
        tokensInfo.textContent = `Analysis completed using ${result.tokens_used} tokens`;
        resultsContainer.appendChild(tokensInfo);
    }
}

function formatAnswer(answer) {
    let formatted = answer.replace(/\n\n/g, '</p><p>');
    formatted = `<p>${formatted}</p>`;
    
    const bulletRegex = /^[•\-\*]\s+(.+)$/gm;
    formatted = formatted.replace(bulletRegex, '<li>$1</li>');
    
    if (formatted.includes('<li>')) {
        formatted = formatted.replace(/(<li>.*?<\/li>)/gs, '<ul class="styling-tips">$1</ul>');
    }
    
    const occasionRegex = /(Perfect (?:for|Occasions):?)(.*?)(?=<\/p>|$)/gi;
    formatted = formatted.replace(occasionRegex, (match, title, content) => {
        const occasions = content.match(/\b[A-Z][a-zA-Z\s]+(?:events?|gatherings?|occasions?|brunches?|outings?|work|casual|formal)\b/g);
        
        if (occasions) {
            const tags = occasions.map(occ => 
                `<span class="occasion-tag">${occ.trim()}</span>`
            ).join('');
            
            return `
                <div class="occasions-section">
                    <div class="occasions-title">
                        <span>📋</span>
                        <span>Perfect Occasions</span>
                    </div>
                    <div class="occasion-tags">${tags}</div>
                </div>
            `;
        }
        return match;
    });
    
    return formatted;
}

function displayError(message) {
    emptyState.style.display = 'none';
    resultsContainer.style.display = 'block';
    resultsContainer.innerHTML = `
        <div class="error-message">
            <strong>Oops!</strong> ${message}
        </div>
    `;
}
