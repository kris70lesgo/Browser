/**
 * Utility functions for styling and component management
 * Shadcn/UI-like utilities for vanilla JavaScript
 */

/**
 * Merge CSS classes (like clsx)
 */
function cn(...classes) {
    return classes.filter(Boolean).join(' ');
}

/**
 * Create a component with styling
 */
function createComponent(element, className = '', attributes = {}) {
    const el = document.createElement(element);
    if (className) el.className = className;
    Object.assign(el, attributes);
    return el;
}

/**
 * Apply shadcn/ui-like styling
 */
const componentStyles = {
    // Button styles
    button: 'inline-flex items-center justify-center px-4 py-2 rounded-md font-medium text-sm transition-colors focus:outline-none focus:ring-2 focus:ring-offset-2',
    buttonPrimary: 'bg-[#4a9eff] text-white hover:bg-[#3a8eef] focus:ring-[#4a9eff]',
    buttonGhost: 'hover:bg-[rgba(74,158,255,0.1)] text-[#e0e0e0]',
    buttonIcon: 'h-10 w-10 p-0 hover:bg-[rgba(74,158,255,0.1)]',
    
    // Input styles
    input: 'w-full px-3 py-2 bg-[#1a1a2e] text-[#e0e0e0] border border-[rgba(74,158,255,0.2)] rounded-md focus:outline-none focus:ring-2 focus:ring-[#4a9eff] placeholder-[rgba(255,255,255,0.4)]',
    
    // Menu/Dropdown styles
    menu: 'absolute right-0 mt-2 w-56 bg-[#1a1a2e] border border-[rgba(74,158,255,0.2)] rounded-lg shadow-xl z-50',
    menuItem: 'px-4 py-2 text-sm text-[#e0e0e0] hover:bg-[rgba(74,158,255,0.1)] cursor-pointer transition-colors flex items-center gap-2',
    menuDivider: 'my-1 h-px bg-[rgba(74,158,255,0.1)]',
    
    // Dialog/Modal styles
    dialog: 'fixed inset-0 z-50 bg-black/50 flex items-center justify-center',
    dialogContent: 'bg-[#0f0f0f] border border-[rgba(74,158,255,0.2)] rounded-lg shadow-xl max-w-2xl w-full max-h-[90vh] overflow-auto',
    dialogHeader: 'border-b border-[rgba(74,158,255,0.2)] p-6 flex justify-between items-center',
    dialogTitle: 'text-xl font-bold text-white',
    dialogClose: 'text-[#e0e0e0] hover:text-white cursor-pointer',
    dialogBody: 'p-6 text-[#e0e0e0]',
    
    // Tabs styles
    tabsList: 'flex gap-1 border-b border-[rgba(74,158,255,0.2)] mb-4',
    tabsTrigger: 'px-4 py-2 text-sm text-[#e0e0e0] border-b-2 border-transparent hover:text-[#4a9eff] cursor-pointer transition-colors',
    tabsTriggerActive: 'border-[#4a9eff] text-[#4a9eff]',
    tabsContent: 'animate-fadeIn',
    
    // Scroll area
    scrollArea: 'overflow-y-auto max-h-[500px]',
    scrollbar: 'scrollbar-thin scrollbar-thumb-[rgba(74,158,255,0.3)] scrollbar-track-transparent',
    
    // Badge/Tag styles
    badge: 'inline-flex items-center gap-1 px-2 py-1 rounded-md bg-[rgba(74,158,255,0.1)] text-[#4a9eff] text-xs font-medium',
};

/**
 * Animation classes
 */
const animations = `
<style>
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(-10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    @keyframes slideIn {
        from { opacity: 0; transform: translateX(10px); }
        to { opacity: 1; transform: translateX(0); }
    }
    
    @keyframes spin {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
    }
    
    .animate-fadeIn { animation: fadeIn 0.3s ease; }
    .animate-slideIn { animation: slideIn 0.3s ease; }
    .animate-spin { animation: spin 1s linear infinite; }
    
    /* Scrollbar styling */
    .scrollbar-thin::-webkit-scrollbar { width: 6px; }
    .scrollbar-thin::-webkit-scrollbar-track { background: transparent; }
    .scrollbar-thin::-webkit-scrollbar-thumb { background: rgba(74, 158, 255, 0.3); border-radius: 3px; }
    .scrollbar-thin::-webkit-scrollbar-thumb:hover { background: rgba(74, 158, 255, 0.5); }
</style>
`;

export { cn, createComponent, componentStyles, animations };
