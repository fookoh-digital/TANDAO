// Handle tab switching behavior
document.addEventListener('DOMContentLoaded', function() {
    // Activate the appropriate tab based on URL hash
    const hash = window.location.hash;
    if (hash) {
        const tabTrigger = new bootstrap.Tab(document.querySelector(hash + '-tab'));
        tabTrigger.show();
    }
    
    // Handle form submission for file upload
    const fileForm = document.querySelector('#file form');
    if (fileForm) {
        fileForm.addEventListener('submit', function(e) {
            const fileInput = document.querySelector('#data_file');
            if (fileInput.files.length === 0) {
                e.preventDefault();
                alert('Please select a file to upload');
            }
        });
    }
    
    // Handle form submission for handle input
    const handleForm = document.querySelector('#handle form');
    if (handleForm) {
        handleForm.addEventListener('submit', function(e) {
            const handleInput = document.querySelector('#social_handle');
            if (!handleInput.value.trim()) {
                e.preventDefault();
                alert('Please enter a social media handle');
            }
        });
    }
});