// Font Size Management
const FONT_SIZE_KEY = 'aroghiya-font-size-preference';
const FONT_SIZE_LEVELS = {
  small: 'font-size-small',
  normal: 'font-size-normal',
  large: 'font-size-large',
  xlarge: 'font-size-xlarge'
};

// Initialize font size on page load
function initFontSize() {
  const savedFontSize = localStorage.getItem(FONT_SIZE_KEY) || 'normal';
  applyFontSize(savedFontSize);
  setupEventListeners();
}

// Apply font size to document
function applyFontSize(level) {
  // Remove all font size classes
  Object.values(FONT_SIZE_LEVELS).forEach(className => {
    document.body.classList.remove(className);
  });
  
  // Add the selected font size class
  if (FONT_SIZE_LEVELS[level]) {
    document.body.classList.add(FONT_SIZE_LEVELS[level]);
  }
  
  // Save preference
  localStorage.setItem(FONT_SIZE_KEY, level);
}

// Setup event listeners for font size buttons
function setupEventListeners() {
  const decreaseBtn = document.getElementById('font-size-decrease');
  const resetBtn = document.getElementById('font-size-reset');
  const increaseBtn = document.getElementById('font-size-increase');
  
  if (decreaseBtn) {
    decreaseBtn.addEventListener('click', () => {
      const current = localStorage.getItem(FONT_SIZE_KEY) || 'normal';
      const sizeOrder = ['small', 'normal', 'large', 'xlarge'];
      const currentIndex = sizeOrder.indexOf(current);
      if (currentIndex > 0) {
        applyFontSize(sizeOrder[currentIndex - 1]);
      }
    });
  }
  
  if (resetBtn) {
    resetBtn.addEventListener('click', () => {
      applyFontSize('normal');
    });
  }
  
  if (increaseBtn) {
    increaseBtn.addEventListener('click', () => {
      const current = localStorage.getItem(FONT_SIZE_KEY) || 'normal';
      const sizeOrder = ['small', 'normal', 'large', 'xlarge'];
      const currentIndex = sizeOrder.indexOf(current);
      if (currentIndex < sizeOrder.length - 1) {
        applyFontSize(sizeOrder[currentIndex + 1]);
      }
    });
  }
}

// Initialize when DOM is ready
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initFontSize);
} else {
  initFontSize();
}
