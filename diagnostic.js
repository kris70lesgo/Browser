#!/usr/bin/env node
/**
 * Hamburger Menu Diagnostic Script
 * Run this to verify the menu is working
 */

const fs = require('fs');
const path = require('path');

console.log('🔍 Hamburger Menu Diagnostic Check\n');

const checks = [
    {
        name: 'hamburger-menu.js file exists',
        path: './electron/components/hamburger-menu.js',
        check: (p) => fs.existsSync(p)
    },
    {
        name: 'hamburger-menu.css file exists',
        path: './electron/components/hamburger-menu.css',
        check: (p) => fs.existsSync(p)
    },
    {
        name: 'index.html has menu button',
        path: './electron/renderer/index.html',
        check: (p) => {
            const content = fs.readFileSync(p, 'utf8');
            return content.includes('id="menu-btn"');
        }
    },
    {
        name: 'index.html has hamburger-menu.css link',
        path: './electron/renderer/index.html',
        check: (p) => {
            const content = fs.readFileSync(p, 'utf8');
            return content.includes('hamburger-menu.css');
        }
    },
    {
        name: 'hamburger-menu.js has HamburgerMenu class',
        path: './electron/components/hamburger-menu.js',
        check: (p) => {
            const content = fs.readFileSync(p, 'utf8');
            return content.includes('class HamburgerMenu');
        }
    },
    {
        name: 'hamburger-menu.js exports globally',
        path: './electron/components/hamburger-menu.js',
        check: (p) => {
            const content = fs.readFileSync(p, 'utf8');
            return content.includes('window.HamburgerMenu');
        }
    },
    {
        name: 'hamburger-menu.css has z-index 10000',
        path: './electron/components/hamburger-menu.css',
        check: (p) => {
            const content = fs.readFileSync(p, 'utf8');
            return content.includes('z-index: 10000') || content.includes('z-index:10000');
        }
    },
    {
        name: 'hamburger-menu.css has .hidden class',
        path: './electron/components/hamburger-menu.css',
        check: (p) => {
            const content = fs.readFileSync(p, 'utf8');
            return content.includes('.hamburger-menu.hidden') && content.includes('display: none');
        }
    }
];

let passed = 0;
let failed = 0;

checks.forEach(({ name, path: filePath, check }) => {
    try {
        const result = check(filePath);
        if (result) {
            console.log(`✅ ${name}`);
            passed++;
        } else {
            console.log(`❌ ${name}`);
            failed++;
        }
    } catch (error) {
        console.log(`❌ ${name} - ${error.message}`);
        failed++;
    }
});

console.log(`\n📊 Results: ${passed} passed, ${failed} failed\n`);

if (failed === 0) {
    console.log('✅ All checks passed! The menu setup looks correct.\n');
    console.log('📋 Next steps:');
    console.log('1. Start the browser: python start_unified_browser.py');
    console.log('2. Open DevTools: F12');
    console.log('3. Go to Console tab');
    console.log('4. Click the ☰ menu button');
    console.log('5. Check console for [MENU], [CLICK], [TOGGLE], [OPEN] messages');
    console.log('6. Run: window._hamburgerMenu?.test_openMenu()');
} else {
    console.log('❌ Some checks failed. Please fix the issues above.\n');
}
