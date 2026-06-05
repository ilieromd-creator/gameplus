css = '''
/* New Banner Styles */
@keyframes fireFlicker {
  0% { box-shadow: inset 0 -30px 40px rgba(255, 51, 0, 0.4); }
  50% { box-shadow: inset 0 -40px 60px rgba(255, 51, 0, 0.6); }
  100% { box-shadow: inset 0 -30px 40px rgba(255, 51, 0, 0.4); }
}
.banner-fire {
  position: relative;
  overflow: hidden;
  animation: fireFlicker 2s infinite alternate;
}
.banner-fire::after {
  content: "";
  position: absolute;
  bottom: 0; left: 0; right: 0; height: 100px;
  background: linear-gradient(to top, rgba(255,51,0,0.8), transparent);
  pointer-events: none;
}

@keyframes starScroll {
  from { background-position: 0 0; }
  to { background-position: -200px 200px; }
}
.banner-stars {
  position: relative;
  overflow: hidden;
}
.banner-stars::after {
  content: "";
  position: absolute;
  inset: 0;
  background-image: radial-gradient(circle, #fff 1px, transparent 1px), radial-gradient(circle, rgba(153,51,255,0.8) 2px, transparent 2px);
  background-size: 50px 50px, 100px 100px;
  background-position: 0 0, 25px 25px;
  animation: starScroll 10s linear infinite;
  pointer-events: none;
}

/* Banner Frames */
.bframe-neon {
  border: 4px solid #00e5ff !important;
  box-shadow: inset 0 0 20px #00e5ff, 0 0 20px #00e5ff !important;
}
.bframe-gold {
  border: 4px solid #ffcc00 !important;
  box-shadow: inset 0 0 30px rgba(255,204,0,0.6), 0 0 30px rgba(255,204,0,0.6) !important;
}
.bframe-glitch {
  border: 4px solid #ff0055 !important;
  box-shadow: -4px 0 10px #00e5ff, 4px 0 10px #ff0055, inset 0 0 20px #ff0055 !important;
}
'''
with open('app/static/css/style.css', 'a', encoding='utf-8') as f:
    f.write(css)
