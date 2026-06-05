$files = Get-ChildItem -Path 'app/templates' -Recurse -Filter *.html

$count = 0
foreach ($file in $files) {
    $path = $file.FullName
    $content = [IO.File]::ReadAllText($path, [System.Text.Encoding]::UTF8)
    $original = $content

    $content = $content.Replace('🏆', '<i class="fa-solid fa-trophy"></i>')
    $content = $content.Replace('✅', '<i class="fa-solid fa-check"></i>')
    $content = $content.Replace('⚡', '<i class="fa-solid fa-bolt"></i>')
    $content = $content.Replace('🏁', '<i class="fa-solid fa-flag-checkered"></i>')
    $content = $content.Replace('🎯', '<i class="fa-solid fa-bullseye"></i>')
    $content = $content.Replace('✏️', '<i class="fa-solid fa-pencil"></i>')
    $content = $content.Replace('🚀', '<i class="fa-solid fa-rocket"></i>')
    $content = $content.Replace('🥇', '<i class="fa-solid fa-medal" style="color: gold;"></i>')
    $content = $content.Replace('🥈', '<i class="fa-solid fa-medal" style="color: silver;"></i>')
    $content = $content.Replace('🥉', '<i class="fa-solid fa-medal" style="color: #cd7f32;"></i>')
    $content = $content.Replace('💰', '<i class="fa-solid fa-coins"></i>')
    $content = $content.Replace('👥', '<i class="fa-solid fa-users"></i>')
    $content = $content.Replace('🏢', '<i class="fa-solid fa-building"></i>')
    $content = $content.Replace('⚔️', '<i class="fa-solid fa-crosshairs"></i>')
    $content = $content.Replace('🎲', '<i class="fa-solid fa-dice"></i>')
    $content = $content.Replace('🎮', '<i class="fa-solid fa-gamepad"></i>')
    $content = $content.Replace('📊', '<i class="fa-solid fa-chart-simple"></i>')
    $content = $content.Replace('⚙️', '<i class="fa-solid fa-gear"></i>')
    $content = $content.Replace('🛡️', '<i class="fa-solid fa-shield-halved"></i>')
    $content = $content.Replace('⚽', '<i class="fa-solid fa-futbol"></i>')
    $content = $content.Replace('🔫', '<i class="fa-solid fa-gun"></i>')
    $content = $content.Replace('🏃', '<i class="fa-solid fa-person-running"></i>')
    $content = $content.Replace('🏰', '<i class="fa-brands fa-fort-awesome"></i>')
    $content = $content.Replace('📱', '<i class="fa-solid fa-mobile-screen"></i>')
    $content = $content.Replace('👑', '<i class="fa-solid fa-crown"></i>')
    $content = $content.Replace('🏎️', '<i class="fa-solid fa-car"></i>')
    $content = $content.Replace('⭐', '<i class="fa-solid fa-star"></i>')
    $content = $content.Replace('🔥', '<i class="fa-solid fa-fire" style="color: #ffaa00;"></i>')
    $content = $content.Replace('🔒', '<i class="fa-solid fa-lock"></i>')
    $content = $content.Replace('✓', '<i class="fa-solid fa-check"></i>')
    $content = $content.Replace('💬', '<i class="fa-solid fa-comment"></i>')
    $content = $content.Replace('📅', '<i class="fa-solid fa-calendar"></i>')
    $content = $content.Replace('🔗', '<i class="fa-solid fa-link"></i>')
    $content = $content.Replace('👋', '<i class="fa-solid fa-hand-wave"></i>')
    $content = $content.Replace('📢', '<i class="fa-solid fa-bullhorn"></i>')
    $content = $content.Replace('🔍', '<i class="fa-solid fa-magnifying-glass"></i>')
    $content = $content.Replace('📍', '<i class="fa-solid fa-location-dot"></i>')

    $content = [regex]::Replace($content, '\{\{\s*game\.icon\s*\}\}', '<i class="{{ game.icon }}"></i>')
    $content = [regex]::Replace($content, '\{\{\s*t\.game_icon\s*\}\}', '<i class="{{ t.game_icon }}"></i>')
    $content = [regex]::Replace($content, '\{\{\s*tournament\.game_icon\s*\}\}', '<i class="{{ tournament.game_icon }}"></i>')
    $content = [regex]::Replace($content, '\{\{\s*m\.game_icon\s*\}\}', '<i class="{{ m.game_icon }}"></i>')
    $content = [regex]::Replace($content, '\{\{\s*match\.game_icon\s*\}\}', '<i class="{{ match.game_icon }}"></i>')
    $content = [regex]::Replace($content, '\{\{\s*act\.icon\s*\}\}', '<i class="{{ act.icon }}"></i>')

    $content = [regex]::Replace($content, '<i class="<i class="([^"]+)"></i>"></i>', '<i class="$1"></i>')

    if ($content -ne $original) {
        [IO.File]::WriteAllText($path, $content, [System.Text.Encoding]::UTF8)
        $count++
    }
}
Write-Host "Updated $count files"
