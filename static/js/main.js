/**
 * ChartGen - Main JavaScript
 * Additional utilities and enhancements
 */

document.addEventListener('DOMContentLoaded', function() {
    // Add keyboard shortcuts
    document.addEventListener('keydown', function(e) {
        // Ctrl+Enter to generate chart
        if (e.ctrlKey && e.key === 'Enter') {
            const generateBtn = document.querySelector('.btn-generate');
            if (generateBtn && !generateBtn.disabled) {
                generateBtn.click();
            }
        }
    });
});
