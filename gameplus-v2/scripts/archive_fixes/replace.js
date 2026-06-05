const fs = require('fs');
const path = require('path');

const emojiMap = {
    '🏢': '<i class="fa-solid fa-building"></i>',
    '🏆': '<i class="fa-solid fa-trophy"></i>',
    '⚔️': '<i class="fa-solid fa-crosshairs"></i>',
    '🎮': '<i class="fa-solid fa-gamepad"></i>',
    '📊': '<i class="fa-solid fa-chart-simple"></i>',
    '🎲': '<i class="fa-solid fa-dice"></i>',
    '⚙️': '<i class="fa-solid fa-gear"></i>',
    '🎯': '<i class="fa-solid fa-bullseye"></i>',
    '⚡': '<i class="fa-solid fa-bolt"></i>',
    '🛡️': '<i class="fa-solid fa-shield-halved"></i>',
    '⚽': '<i class="fa-solid fa-futbol"></i>',
    '🔫': '<i class="fa-solid fa-gun"></i>',
    '🏃': '<i class="fa-solid fa-person-running"></i>',
    '🏰': '<i class="fa-brands fa-fort-awesome"></i>',
    '📱': '<i class="fa-solid fa-mobile-screen"></i>',
    '👑': '<i class="fa-solid fa-crown"></i>',
    '🏎️': '<i class="fa-solid fa-car"></i>',
    '⭐': '<i class="fa-solid fa-star"></i>',
    '🔥': '<i class="fa-solid fa-fire" style="color: #ffaa00;"></i>',
    '🔒': '<i class="fa-solid fa-lock"></i>',
    '✅': '<i class="fa-solid fa-check"></i>',
    '✓': '<i class="fa-solid fa-check"></i>',
    '💬': '<i class="fa-solid fa-comment"></i>',
    '📅': '<i class="fa-solid fa-calendar"></i>',
    '🔗': '<i class="fa-solid fa-link"></i>',
    '💰': '<i class="fa-solid fa-coins"></i>',
    '👥': '<i class="fa-solid fa-users"></i>',
    '👋': '<i class="fa-solid fa-hand-wave"></i>',
    '🥇': '<i class="fa-solid fa-medal" style="color: gold;"></i>',
    '🥈': '<i class="fa-solid fa-medal" style="color: silver;"></i>',
    '🥉': '<i class="fa-solid fa-medal" style="color: #cd7f32;"></i>',
    '🏁': '<i class="fa-solid fa-flag-checkered"></i>',
    '🚀': '<i class="fa-solid fa-rocket"></i>',
    '✏️': '<i class="fa-solid fa-pencil"></i>'
};

const variablesToWrap = [
    /\{\{\s*game\.icon\s*\}\}/g,
    /\{\{\s*t\.game_icon\s*\}\}/g,
    /\{\{\s*tournament\.game_icon\s*\}\}/g,
    /\{\{\s*m\.game_icon\s*\}\}/g,
    /\{\{\s*match\.game_icon\s*\}\}/g,
    /\{\{\s*act\.icon\s*\}\}/g
];

function walkDir(dir, callback) {
    fs.readdirSync(dir).forEach(f => {
        let dirPath = path.join(dir, f);
        let isDirectory = fs.statSync(dirPath).isDirectory();
        isDirectory ? walkDir(dirPath, callback) : callback(dirPath);
    });
}

let count = 0;
walkDir('app/templates', function(filePath) {
    if (filePath.endsWith('.html')) {
        let content = fs.readFileSync(filePath, 'utf8');
        let original = content;

        for (let [emoji, repl] of Object.entries(emojiMap)) {
            content = content.split(emoji).join(repl);
        }

        variablesToWrap.forEach(pattern => {
            content = content.replace(pattern, match => `<i class="${match}"></i>`);
        });

        // fix double wraps
        content = content.replace(/<i class="<i class="(.*?)"><\/i>"><\/i>/g, '<i class="$1"></i>');

        if (content !== original) {
            fs.writeFileSync(filePath, content, 'utf8');
            count++;
        }
    }
});

fs.writeFileSync('node_report.txt', `Updated ${count} files.`, 'utf8');
