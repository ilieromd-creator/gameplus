import re

file_path = r'C:\Users\tinek\.gemini\antigravity\scratch\gameplus-v2\app\templates\tournaments\detail.html'

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Change #ff0055 (pink) to #00ff66 (neon green) for accents
content = content.replace('#ff0055', '#00ff66')

# But we might want some things to stay dark or have a slightly different hover.
# Change text color on neon green backgrounds from white to black for contrast
# Like <div style="... background: #00ff66; ... color: #fff;"> -> color: #000;
content = re.sub(r'background:\s*#00ff66;\s*color:\s*#fff(?:fff)?', r'background: #00ff66; color: #000', content)

# Improve tab active color
content = content.replace('var(--cyan)', '#00ff66')
content = content.replace('rgba(255,0,85,0.1)', 'rgba(0,255,102,0.1)')

# Add some global styles for tabs and cards
extra_css = """
{% block extra_css %}
<style>
.premium-card {
    background: rgba(20, 20, 31, 0.6);
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-radius: 16px;
    padding: 24px;
    backdrop-filter: blur(10px);
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
    transition: transform 0.3s ease, border-color 0.3s ease;
}
.premium-card:hover {
    border-color: rgba(0, 255, 102, 0.3);
}
.btn-neon {
    background: linear-gradient(135deg, #00ff66, #00cc55);
    border: none;
    padding: 12px 24px;
    border-radius: 12px;
    color: black !important;
    font-weight: 800;
    font-size: 1rem;
    text-transform: uppercase;
    letter-spacing: 1px;
    box-shadow: 0 4px 15px rgba(0, 255, 102, 0.4);
    transition: all 0.3s ease;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    cursor: pointer;
    text-decoration: none;
}
.btn-neon:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 25px rgba(0, 255, 102, 0.6);
}
</style>
{% endblock %}
"""

# Insert extra_css after block title
content = content.replace('{% block title %}{{ tournament.name }}{% endblock %}', '{% block title %}{{ tournament.name }}{% endblock %}' + extra_css)

# Upgrade cards to premium-card
content = content.replace('class="card"', 'class="premium-card"')

# Change buttons
content = content.replace('class="btn btn-primary btn-shine"', 'class="btn-neon"')
content = content.replace('class="btn btn-success"', 'class="btn-neon"')
content = content.replace('class="btn btn-success btn-full"', 'class="btn-neon" style="width:100%"')

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("Patch applied!")
