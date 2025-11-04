document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('uploadForm');
    const loading = document.getElementById('loading');
    const results = document.getElementById('results');
    const error = document.getElementById('error');
    const generateBtn = document.getElementById('generateBtn');
    const copyBtn = document.getElementById('copyBtn');

    form.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const formData = new FormData(form);
        const fileInput = document.getElementById('image');
        
        if (!fileInput.files[0]) {
            alert('Please select an image');
            return;
        }

        // Show loading, hide results and error
        loading.classList.remove('hidden');
        results.classList.add('hidden');
        error.classList.add('hidden');
        generateBtn.disabled = true;

        try {
            const response = await fetch('/generate', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (response.ok) {
                // Display results
                document.getElementById('description').textContent = data.description;
                document.getElementById('caption').textContent = data.caption;
                document.getElementById('hashtags').textContent = data.hashtags;
                
                results.classList.remove('hidden');
            } else {
                error.querySelector('p').textContent = data.error || 'An error occurred';
                error.classList.remove('hidden');
            }
        } catch (err) {
            error.querySelector('p').textContent = 'Network error. Please try again.';
            error.classList.remove('hidden');
        } finally {
            loading.classList.add('hidden');
            generateBtn.disabled = false;
        }
    });

    copyBtn.addEventListener('click', function() {
        const caption = document.getElementById('caption').textContent;
        const hashtags = document.getElementById('hashtags').textContent;
        const textToCopy = `${caption}\n\n${hashtags}`;
        
        navigator.clipboard.writeText(textToCopy).then(() => {
            const originalText = copyBtn.textContent;
            copyBtn.textContent = 'Copied!';
            copyBtn.style.background = '#68d391';
            
            setTimeout(() => {
                copyBtn.textContent = originalText;
                copyBtn.style.background = '';
            }, 2000);
        });
    });
});