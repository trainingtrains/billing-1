// Paper Size Management
const PAPER_SIZE_KEY = 'aroghiya-paper-size';
const DEFAULT_PAPER_SIZE = 'thermal80';

// Paper size options
const PAPER_SIZES = {
  'thermal80': { label: 'Thermal 80mm (Receipt)', class: 'paper-thermal80' },
  'a4': { label: 'A4 (210 x 297 mm)', class: 'paper-a4' },
  'letter': { label: 'Letter (8.5 x 11")', class: 'paper-letter' },
  'legal': { label: 'Legal (8.5 x 14")', class: 'paper-legal' }
};

// Initialize paper size on page load
function initPaperSize() {
  const savedPaperSize = localStorage.getItem(PAPER_SIZE_KEY) || DEFAULT_PAPER_SIZE;
  const paperSizeSelect = document.getElementById('paper-size');
  
  if (paperSizeSelect) {
    paperSizeSelect.value = savedPaperSize;
    applyPaperSize(savedPaperSize);
    
    // Listen for size changes
    paperSizeSelect.addEventListener('change', (e) => {
      applyPaperSize(e.target.value);
    });
  }
}

// Apply paper size to document
function applyPaperSize(sizeKey) {
  // Remove all paper size classes
  Object.values(PAPER_SIZES).forEach(size => {
    document.body.classList.remove(size.class);
  });
  
  // Add the selected paper size class
  if (PAPER_SIZES[sizeKey]) {
    document.body.classList.add(PAPER_SIZES[sizeKey].class);
    localStorage.setItem(PAPER_SIZE_KEY, sizeKey);
  }
}

// Handle print button click
function handlePrint() {
  const paperSizeSelect = document.getElementById('paper-size');
  if (paperSizeSelect) {
    const selectedSize = paperSizeSelect.value;
    applyPaperSize(selectedSize);
  }
  
  // Trigger print dialog after a short delay to ensure styles are applied
  setTimeout(() => {
    window.print();
  }, 100);
}

// Initialize when DOM is ready
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initPaperSize);
} else {
  initPaperSize();
}
