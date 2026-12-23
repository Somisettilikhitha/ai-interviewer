import html
import textwrap

import streamlit as st


LANDING_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
  --primary: #2563EB;
  --secondary: #3B82F6;
  --navy: #0F172A;
  --text: #1E293B;
  --muted: #64748B;
  --border: #E2E8F0;
  --subtle: #F8FAFC;
  --blue-bg: #EFF6FF;
  --white: #FFFFFF;
}

html { scroll-behavior: smooth; }
body, .stApp {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  color: var(--text);
  background: var(--white);
}
header[data-testid="stHeader"] { display: none; }
.block-container {
  max-width: 1200px;
  padding: 0 24px 0;
}
.ai-landing {
  margin: 0 -24px;
  overflow: hidden;
  background: var(--white);
}
.ai-landing section {
  scroll-margin-top: 76px;
}
.landing-nav {
  position: sticky;
  top: 0;
  z-index: 100;
  height: 72px;
  background: rgba(255,255,255,0.98);
  border-bottom: 1px solid var(--border);
  backdrop-filter: blur(8px);
}
.nav-inner {
  max-width: 1200px;
  height: 72px;
  margin: 0 auto;
  padding: 0 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
}
.brand {
  display: flex;
  align-items: center;
  gap: 10px;
  color: var(--navy);
  font-size: 17px;
  font-weight: 800;
  text-decoration: none;
  white-space: nowrap;
}
a.brand, a.brand:hover, a.brand:focus { text-decoration: none !important; }
.brand-mark {
  width: 36px;
  height: 36px;
  display: grid;
  place-items: center;
  border-radius: 10px;
  background: var(--primary);
  color: white;
}
.nav-links {
  display: flex;
  align-items: center;
  gap: 18px;
}
.nav-actions { display:flex; align-items:center; gap:10px; white-space:nowrap; }
.nav-links a,
.footer-links a {
  color: #475569;
  font-size: 14px;
  font-weight: 600;
  text-decoration: none;
  transition: color 160ms ease;
}
.nav-links a:hover,
.footer-links a:hover { color: var(--primary); }
.button {
  min-height: 44px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  border-radius: 9px;
  padding: 0 18px;
  font-size: 14px;
  font-weight: 700;
  text-decoration: none !important;
  transition: border-color 160ms ease, background 160ms ease, transform 160ms ease;
}
.button:hover { transform: translateY(-1px); }
.button-primary { background: var(--primary); color: var(--white) !important; border: 1px solid var(--primary); }
.button-primary:hover { background: #1D4ED8; border-color: #1D4ED8; }
.button-secondary { background: var(--white); color: var(--text) !important; border: 1px solid var(--border); }
.button-secondary:hover { border-color: #94A3B8; background: var(--subtle); }
.button-demo { background:white; color:#1D4ED8 !important; border:1px solid #BFDBFE; }
.button-demo:hover { background:#EFF6FF; border-color:#93C5FD; }
.nav-cta { min-height: 40px; padding: 0 16px; }

.hero {
  min-height: 620px;
  background: linear-gradient(135deg, #FFFFFF 0%, #F8FBFF 100%);
  border-bottom: 1px solid var(--border);
}
.hero-inner {
  max-width: 1200px;
  min-height: 620px;
  margin: 0 auto;
  padding: 68px 24px;
  display: grid;
  grid-template-columns: 48% 52%;
  align-items: center;
  gap: 34px;
}
.eyebrow {
  width: fit-content;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 20px;
  padding: 7px 10px;
  border: 1px solid #BFDBFE;
  border-radius: 999px;
  background: var(--blue-bg);
  color: #1D4ED8;
  font-size: 12px;
  font-weight: 800;
  letter-spacing: 0.08em;
}
.hero h1 {
  max-width: 620px;
  margin: 0 0 20px;
  color: var(--navy);
  font-size: clamp(44px, 5vw, 68px);
  line-height: 1.02;
  letter-spacing: -0.045em;
}
.hero h1 span { color: var(--primary); }
.hero-copy {
  max-width: 590px;
  margin: 0 0 28px;
  color: var(--muted);
  font-size: 18px;
  line-height: 1.75;
}
.hero-actions {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 24px;
}
.trust-row {
  display: flex;
  flex-wrap: wrap;
  gap: 18px;
  color: var(--muted);
  font-size: 13px;
  font-weight: 600;
}
.trust-row span { display: inline-flex; align-items: center; gap: 7px; }
.check-dot {
  width: 16px;
  height: 16px;
  display: inline-grid;
  place-items: center;
  border-radius: 50%;
  background: #DBEAFE;
  color: var(--primary);
  font-size: 10px;
}

.product-stage {
  position: relative;
  min-height: 470px;
  display: grid;
  place-items: center;
}
.product-window {
  width: 94%;
  min-height: 420px;
  border: 1px solid #C9D7E9;
  border-radius: 18px;
  background: var(--white);
  box-shadow: 0 20px 50px rgba(15,23,42,0.10);
  overflow: hidden;
}
.window-bar {
  height: 44px;
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 0 16px;
  border-bottom: 1px solid var(--border);
  background: var(--subtle);
}
.window-dot { width: 8px; height: 8px; border-radius: 50%; background: #CBD5E1; }
.window-title { margin-left: 8px; color: var(--muted); font-size: 11px; font-weight: 700; }
.mock-layout { display: grid; grid-template-columns: 1fr; min-height: 376px; }
.mock-main { padding: 22px 22px 18px; }
.mock-head { display:flex; align-items:center; justify-content:space-between; margin-bottom:16px; }
.mock-head strong { color:var(--navy); font-size:14px; }
.mock-meta, .mock-progress-label { margin-bottom:10px; color:var(--muted); font-size:11px; }
.mock-time { border:1px solid var(--border); border-radius:7px; padding:7px 9px; color:#475569; font-size:11px; font-weight:700; }
.progress-track { height:5px; overflow:hidden; border-radius:999px; background:#E2E8F0; margin-bottom:18px; }
.progress-track span { width:50%; height:100%; display:block; background:var(--primary); border-radius:999px; }
.interview-card { display:grid; grid-template-columns:58px 1fr; gap:12px; border:1px solid var(--border); border-radius:12px; padding:14px; }
.avatar { width:58px; height:58px; display:grid; place-items:center; border-radius:12px; background:#E8F1FF; color:var(--primary); }
.question-label { color:var(--muted); font-size:9px; font-weight:800; letter-spacing:.06em; text-transform:uppercase; }
.question-text { margin:5px 0 0; color:var(--navy); font-size:12px; line-height:1.55; font-weight:700; }
.response-box { height:82px; margin-top:12px; border:1px solid var(--border); border-radius:10px; padding:12px; color:#94A3B8; font-size:11px; }
.mock-submit { width:92px; height:32px; display:grid; place-items:center; margin:10px 0 0 auto; border-radius:7px; background:var(--primary); color:white; font-size:10px; font-weight:700; }
.floating-score {
  position:absolute;
  right:-2px;
  bottom:10px;
  width:168px;
  border:1px solid var(--border);
  border-radius:12px;
  background:white;
  box-shadow:0 14px 35px rgba(15,23,42,.12);
  padding:14px;
}
.score-top { display:flex; align-items:flex-end; justify-content:space-between; }
.score-top span { color:var(--muted); font-size:10px; font-weight:700; }
.score-top strong { color:var(--navy); font-size:24px; }
.score-bars { display:grid; gap:6px; margin-top:10px; }
.score-bars div { height:5px; border-radius:999px; background:#E2E8F0; overflow:hidden; }
.score-bars div span { display:block; height:100%; background:var(--secondary); }

.value-strip { border-bottom:1px solid var(--border); background:var(--subtle); }
.value-grid {
  max-width:1200px;
  margin:0 auto;
  padding:20px 24px;
  display:grid;
  grid-template-columns:repeat(4,1fr);
}
.value-item { min-height:44px; display:flex; align-items:center; gap:10px; padding:0 24px; border-right:1px solid var(--border); color:var(--text); font-size:13px; font-weight:700; }
.value-item:first-child { padding-left:0; }
.value-item:last-child { border-right:none; }
.value-icon { width:34px; height:34px; flex:0 0 auto; display:grid; place-items:center; border-radius:9px; background:#EAF2FF; color:var(--primary); }

.section { max-width:1200px; margin:0 auto; padding:92px 24px; }
.section-alt { background:var(--subtle); }
.section-alt-inner { max-width:1200px; margin:0 auto; padding:92px 24px; }
.faq-list { display:grid; gap:12px; }
.faq-item { overflow:hidden; border:1px solid var(--border); border-radius:10px; background:white; }
.faq-item summary { display:flex; align-items:center; justify-content:space-between; gap:16px; padding:16px 18px; color:var(--text); font-size:14px; font-weight:600; cursor:pointer; list-style:none; }
.faq-item summary::-webkit-details-marker { display:none; }
.faq-item summary::after { content:""; width:8px; height:8px; flex:0 0 auto; margin:0 4px 4px 0; border-right:2px solid #475569; border-bottom:2px solid #475569; transform:rotate(45deg); transition:transform 150ms ease; }
.faq-item[open] summary { border-bottom:1px solid var(--border); }
.faq-item[open] summary::after { margin-bottom:0; transform:rotate(225deg); }
.faq-item p { margin:0; padding:16px 18px; color:var(--muted); font-size:14px; line-height:1.6; }
.section-heading { max-width:680px; margin:0 auto 44px; text-align:center; }
.section-heading h2 { margin:0 0 14px; color:var(--navy); font-size:40px; line-height:1.15; letter-spacing:-.035em; }
.section-heading p { margin:0; color:var(--muted); font-size:16px; line-height:1.7; }
.feature-grid { display:grid; grid-template-columns:repeat(3,1fr); gap:18px; }
.feature-card { min-height:210px; border:1px solid var(--border); border-radius:14px; background:white; padding:26px; transition:background 180ms ease,border-color 180ms ease,transform 180ms ease; }
.feature-card:hover { background:#F7FBFF; border-color:#BFDBFE; transform:translateY(-3px); }
.feature-icon { width:42px; height:42px; display:grid; place-items:center; border-radius:10px; background:#EFF6FF; color:var(--primary); margin-bottom:18px; }
.feature-card h3 { margin:0 0 9px; color:var(--navy); font-size:17px; }
.feature-card p { margin:0; color:var(--muted); font-size:14px; line-height:1.7; }

.steps { position:relative; display:grid; grid-template-columns:repeat(4,1fr); gap:24px; }
.steps:before { content:""; position:absolute; top:27px; left:12.5%; right:12.5%; height:1px; background:#C9D7E9; }
.step { position:relative; z-index:1; text-align:center; }
.step-number { width:54px; height:54px; display:grid; place-items:center; margin:0 auto 18px; border:8px solid var(--subtle); border-radius:50%; background:var(--primary); color:white; box-shadow:0 0 0 1px #BFDBFE; font-size:13px; font-weight:800; }
.step h3 { margin:0 0 8px; color:var(--navy); font-size:16px; }
.step p { max-width:240px; margin:0 auto; color:var(--muted); font-size:13px; line-height:1.65; }

.mode-grid { display:grid; grid-template-columns:repeat(2,1fr); gap:22px; }
.mode-card { border:1px solid var(--border); border-radius:16px; background:white; overflow:hidden; }
.mode-card-top { height:250px; display:grid; place-items:center; background:#F3F7FC; border-bottom:1px solid var(--border); padding:22px; }
.mode-card:nth-child(2) .mode-card-top { background:#EFF6FF; }
.mode-video-ui { width:86%; height:200px; border:1px solid #CBD5E1; border-radius:12px; background:white; box-shadow:0 12px 28px rgba(15,23,42,.08); padding:14px; }
.video-grid { height:145px; display:grid; grid-template-columns:1fr 1fr; gap:8px; }
.video-pane { display:grid; place-items:center; border-radius:8px; background:#E7EEF7; color:#64748B; }
.video-pane.ai { background:#DDEBFF; color:var(--primary); }
.video-controls { height:28px; display:flex; align-items:center; justify-content:center; gap:8px; }
.control-dot { width:20px; height:20px; border-radius:50%; background:#E2E8F0; }
.chat-ui { width:86%; height:200px; border:1px solid #CBD5E1; border-radius:12px; background:white; box-shadow:0 12px 28px rgba(15,23,42,.08); padding:16px; }
.chat-line { max-width:78%; margin-bottom:10px; border-radius:9px; padding:9px 11px; background:#EFF6FF; color:#475569; font-size:11px; line-height:1.5; }
.chat-line.answer { margin-left:auto; background:#1D4ED8; color:white; }
.mode-content { padding:26px; }
.mode-content h3 { margin:0 0 8px; color:var(--navy); font-size:21px; }
.mode-content > p { margin:0 0 16px; color:var(--muted); font-size:14px; line-height:1.65; }
.highlight-list { margin:0 0 22px; padding:0; list-style:none; display:grid; gap:8px; }
.highlight-list li { display:flex; align-items:center; gap:8px; color:#475569; font-size:13px; }

.score-preview { display:grid; grid-template-columns:240px 1fr 220px; gap:18px; border:1px solid var(--border); border-radius:16px; background:white; padding:18px; box-shadow:0 14px 40px rgba(15,23,42,.06); }
.score-main { border-right:1px solid var(--border); padding:18px 20px 18px 10px; }
.score-main-label { color:var(--muted); font-size:12px; font-weight:700; }
.overall-ring { width:150px; height:150px; display:grid; place-items:center; margin:18px auto; border-radius:50%; background:conic-gradient(var(--primary) 0 277deg,#E2E8F0 277deg 360deg); }
.overall-ring-inner { width:122px; height:122px; display:grid; place-items:center; border-radius:50%; background:white; text-align:center; }
.overall-ring-inner strong { color:var(--navy); font-size:32px; line-height:1; }
.overall-ring-inner span { display:block; color:var(--muted); font-size:10px; margin-top:5px; }
.metric-list { display:grid; gap:13px; padding:12px 4px; }
.metric-row { display:grid; grid-template-columns:120px 1fr 42px; align-items:center; gap:10px; }
.metric-row label { color:#475569; font-size:12px; font-weight:700; }
.metric-row span { color:var(--navy); font-size:12px; font-weight:800; text-align:right; }
.metric-track { height:7px; border-radius:999px; background:#E2E8F0; overflow:hidden; }
.metric-track i { height:100%; display:block; border-radius:999px; background:var(--secondary); }
.insights { border-left:1px solid var(--border); padding:12px 4px 12px 18px; }
.insight-block { margin-bottom:15px; }
.insight-block h4 { margin:0 0 7px; color:var(--navy); font-size:12px; }
.insight-block p { margin:0; color:var(--muted); font-size:11px; line-height:1.55; }
.tag { display:inline-block; margin:3px 3px 0 0; border-radius:999px; background:#EFF6FF; color:#1D4ED8; padding:5px 7px; font-size:9px; font-weight:700; }
.sample-question { grid-column:1 / -1; border-top:1px solid var(--border); padding:14px 10px 4px; color:var(--muted); font-size:12px; }
.sample-question strong { color:var(--navy); }
.score-disclaimer { margin:14px 0 0; text-align:center; color:var(--muted); font-size:11px; }

.benefit-layout { display:grid; grid-template-columns:1fr 1fr; align-items:center; gap:64px; }
.analysis-ui { min-height:390px; display:grid; place-items:center; border:1px solid var(--border); border-radius:16px; background:#F8FBFF; padding:28px; }
.analysis-card { width:90%; border:1px solid var(--border); border-radius:14px; background:white; box-shadow:0 16px 36px rgba(15,23,42,.07); padding:20px; }
.analysis-head { display:flex; justify-content:space-between; align-items:center; margin-bottom:16px; color:var(--navy); font-size:13px; font-weight:800; }
.analysis-bars { display:grid; grid-template-columns:repeat(5,1fr); align-items:end; gap:10px; height:190px; border-bottom:1px solid var(--border); }
.analysis-bar { border-radius:7px 7px 0 0; background:#DCEAFF; border:1px solid #BFDBFE; border-bottom:none; }
.analysis-bar.active { background:var(--primary); border-color:var(--primary); }
.benefit-list { display:grid; gap:22px; }
.benefit-item { display:grid; grid-template-columns:42px 1fr; gap:14px; }
.benefit-number { width:42px; height:42px; display:grid; place-items:center; border-radius:10px; background:#EFF6FF; color:var(--primary); font-size:13px; font-weight:800; }
.benefit-item h3 { margin:1px 0 5px; color:var(--navy); font-size:16px; }
.benefit-item p { margin:0; color:var(--muted); font-size:13px; line-height:1.65; }

.faq-wrap { max-width:820px; margin:0 auto; }


.final-cta { max-width:1200px; margin:0 auto 60px; padding:0 24px; }
.cta-box { min-height:260px; display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; border-radius:18px; background:var(--primary); color:white; padding:40px 24px; position:relative; overflow:hidden; }
.cta-box:before, .cta-box:after { content:""; position:absolute; width:220px; height:220px; border:1px solid rgba(255,255,255,.12); border-radius:50%; }
.cta-box:before { left:-110px; bottom:-130px; }
.cta-box:after { right:-90px; top:-150px; }
.cta-box h2 { max-width:720px; margin:0 0 10px; font-size:38px; line-height:1.15; letter-spacing:-.03em; }
.cta-box p { max-width:620px; margin:0 0 22px; color:#DBEAFE; line-height:1.65; }
.cta-box .button { background:white; color:#1D4ED8 !important; border:1px solid white; }

.landing-footer { border-top:1px solid var(--border); background:white; }
.footer-inner { max-width:1200px; margin:0 auto; padding:44px 24px 24px; }
.footer-main { display:flex; align-items:flex-start; justify-content:space-between; gap:32px; padding-bottom:34px; }
.footer-about { max-width:420px; }
.footer-about p { margin:14px 0 0; color:var(--muted); font-size:13px; line-height:1.65; }
.footer-links { display:flex; align-items:center; flex-wrap:wrap; gap:18px; padding-top:8px; }
.footer-bottom { display:flex; justify-content:space-between; gap:20px; border-top:1px solid var(--border); padding-top:20px; color:var(--muted); font-size:11px; }

@media (max-width: 980px) {
  .nav-links { display:none; }
  .hero-inner { grid-template-columns:1fr; padding-top:54px; }
  .hero { min-height:auto; }
  .hero-copy { max-width:680px; }
  .product-stage { max-width:680px; width:100%; margin:auto; }
  .value-grid { grid-template-columns:repeat(2,1fr); gap:0; }
  .value-item:nth-child(2) { border-right:none; }
  .value-item:nth-child(n+3) { border-top:1px solid var(--border); }
  .feature-grid { grid-template-columns:repeat(2,1fr); }
  .score-preview { grid-template-columns:220px 1fr; }
  .insights { grid-column:1/-1; border-left:none; border-top:1px solid var(--border); padding:18px 10px 6px; }
  .benefit-layout { gap:30px; }
}

@media (max-width: 680px) {
  .block-container { padding-left:12px; padding-right:12px; }
  .ai-landing { margin:0 -12px; }
  .nav-inner { height:64px; padding:0 16px; }
  .landing-nav { height:64px; }
  .brand { font-size:15px; }
  .brand-mark { width:32px; height:32px; }
  .nav-cta { min-height:38px; padding:0 12px; font-size:12px; }
  .nav-actions .button-demo { display:none; }
  .hero-inner { min-height:auto; padding:44px 16px 52px; }
  .hero h1 { font-size:43px; }
  .hero-copy { font-size:16px; line-height:1.65; }
  .hero-actions { align-items:stretch; flex-direction:column; }
  .hero-actions .button { width:100%; }
  .trust-row { display:grid; grid-template-columns:1fr; gap:10px; }
  .product-stage { min-height:390px; }
  .product-window { width:100%; min-height:350px; }
  .mock-layout { grid-template-columns:1fr; min-height:306px; }
  .mock-main { padding:16px 12px; }
  .floating-score { right:-4px; bottom:-6px; width:150px; }
  .value-grid { grid-template-columns:1fr; padding:10px 16px; }
  .value-item, .value-item:first-child { border-right:none; border-top:1px solid var(--border); padding:12px 0; }
  .value-item:first-child { border-top:none; }
  .section, .section-alt-inner { padding:68px 16px; }
  .section-heading { margin-bottom:30px; }
  .section-heading h2 { font-size:32px; }
  .feature-grid, .mode-grid { grid-template-columns:1fr; }
  .feature-card { min-height:auto; }
  .steps { grid-template-columns:1fr; gap:20px; }
  .steps:before { top:28px; bottom:28px; left:27px; right:auto; width:1px; height:auto; }
  .step { min-height:90px; display:grid; grid-template-columns:54px 1fr; gap:14px; text-align:left; align-items:start; }
  .step-number { margin:0; }
  .step h3 { padding-top:4px; }
  .step p { max-width:none; margin:0; }
  .mode-card-top { height:220px; }
  .score-preview { grid-template-columns:1fr; }
  .score-main { border-right:none; border-bottom:1px solid var(--border); }
  .metric-list { padding:14px 10px; }
  .metric-row { grid-template-columns:112px 1fr 38px; }
  .insights { grid-column:auto; }
  .benefit-layout { grid-template-columns:1fr; }
  .analysis-ui { min-height:320px; }
  .final-cta { margin-bottom:36px; padding:0 16px; }
  .cta-box { min-height:280px; }
  .cta-box h2 { font-size:32px; }
  .footer-main { flex-direction:column; }
  .footer-links { gap:14px 18px; }
  .footer-bottom { flex-direction:column; }
}
</style>
"""


def icon(name, size=20):
    icons = {
        "spark": '<path d="M12 3l1.7 4.3L18 9l-4.3 1.7L12 15l-1.7-4.3L6 9l4.3-1.7L12 3z"/><path d="M5 14l1 2.5L8.5 18 6 19.5 5 22l-1-2.5L1.5 18 4 16.5 5 14z"/>',
        "resume": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h6"/>',
        "video": '<rect x="3" y="6" width="13" height="12" rx="2"/><path d="m16 10 5-3v10l-5-3z"/>',
        "chat": '<path d="M21 15a4 4 0 0 1-4 4H8l-5 3V7a4 4 0 0 1 4-4h10a4 4 0 0 1 4 4z"/><path d="M8 9h8M8 13h5"/>',
        "chart": '<path d="M3 3v18h18"/><path d="M7 16v-4M12 16V8M17 16V5"/>',
        "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
        "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
        "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/>',
        "layers": '<path d="m12 2 9 5-9 5-9-5 9-5z"/><path d="m3 12 9 5 9-5M3 17l9 5 9-5"/>',
        "insight": '<path d="M9 18h6M10 22h4"/><path d="M8.5 15.5A7 7 0 1 1 15.5 15.5c-.9.7-1.5 1.5-1.5 2.5h-4c0-1-.6-1.8-1.5-2.5z"/>',
        "person": '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
        "bot": '<rect x="4" y="7" width="16" height="14" rx="3"/><path d="M12 3v4"/><circle cx="12" cy="2.5" r="1.5"/><circle cx="9" cy="13" r="1"/><circle cx="15" cy="13" r="1"/><path d="M9 17h6"/>',
    }
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-hidden="true">{icons[name]}</svg>'
    )


def clean_markup(markup):
    return "\n".join(
        line for line in textwrap.dedent(markup).splitlines() if line.strip()
    )


def render_landing_page():
    st.markdown(LANDING_CSS, unsafe_allow_html=True)

    faqs = [
        ("What is AI Interviewer?", "AI Interviewer provides guided text interview practice with role-based questions and an automated practice report, plus a separate video option hosted by Beyond Presence."),
        ("How long is each interview?", "Text mode includes six questions and has no enforced time limit, so you can practice at your own pace. Video mode opens a separate Beyond Presence session; session length depends on your provider plan, and free-plan sessions may be limited to 3 minutes."),
        ("Do I need to upload my resume?", "Yes. A PDF resume is required to complete the guided setup. When AI question generation is configured, relevant resume context can inform text questions. The separate Beyond Presence video agent does not receive your resume."),
        ("Can I choose between video and text interviews?", "Yes. Text mode uses this app's six-question practice flow. Video opens a separate Beyond Presence agent; this app does not pass it your target role, resume, or generated questions, so the agent needs to ask for your role. Its transcript is not included in the text report."),
        ("What will I receive after completing an interview?", "After a text interview, you will receive an automated practice report with overall and category scores, answer-level feedback, strengths, and improvement suggestions. Scores use answer-length and question-type heuristics; they do not verify technical correctness. The separate video session transcript is not included in this report."),
        ("Does the score determine whether I will get hired?", "No. The scorecard is designed for practice and self-improvement. It is not an actual recruitment decision or a guarantee of employment."),
        ("Who can use AI Interviewer?", "Students, fresh graduates, and job seekers who want to improve their interview preparation can use the application."),
    ]
    faq_items = "\n".join(
        f'<details class="faq-item"><summary>{html.escape(question)}</summary>'
        f'<p>{html.escape(answer)}</p></details>'
        for question, answer in faqs
    )

    landing_markup = """
        <div class="ai-landing">
          <header class="landing-nav">
            <div class="nav-inner">
              <a class="brand" href="#home" aria-label="AI Interviewer home">
                <span class="brand-mark">BOT_ICON</span>
                <span>AI Interviewer</span>
              </a>
              <nav class="nav-links" aria-label="Primary navigation">
                <a href="#home">Home</a>
                <a href="#features">Features</a>
                <a href="#how-it-works">How It Works</a>
                <a href="#interview-modes">Interview Modes</a>
                <a href="#benefits">Benefits</a>
                <a href="#faq">FAQ</a>
                <a href="?view=login">Sign in</a>
              </nav>
              <div class="nav-actions">
                <a class="button button-demo nav-cta" href="?view=demo">Try Demo</a>
                <a class="button button-primary nav-cta" href="?view=signup">Create account</a>
              </div>
            </div>
          </header>

          <main>
            <section class="hero" id="home">
              <div class="hero-inner">
                <div class="hero-content">
                  <div class="eyebrow">GUIDED INTERVIEW PRACTICE</div>
                  <h1>Your Next Interview.<br><span>Your Best Performance.</span></h1>
                  <p class="hero-copy">Prepare for real-world interviews with guided practice. Text mode includes six role- and experience-based questions; when AI question generation is configured, your resume can inform them. Review the automated report after text practice. Video mode opens a separate Beyond Presence session that is not given your selected role or resume.</p>
                  <div class="hero-actions">
                    <a class="button button-primary" href="?view=dashboard">Start Your Interview</a>
                    <a class="button button-secondary" href="#how-it-works">Explore How It Works</a>
                    <a class="button button-demo" href="?view=demo">Try Demo</a>
                  </div>
                  <div class="trust-row">
                    <span><i class="check-dot">✓</i>Role-Based Text Questions</span>
                    <span><i class="check-dot">✓</i>Six Text Questions</span>
                    <span><i class="check-dot">✓</i>Automated Practice Scorecard</span>
                  </div>
                </div>
                <div class="product-stage" aria-label="Illustrative text interview dashboard preview">
                  <div class="product-window">
                    <div class="window-bar"><i class="window-dot"></i><i class="window-dot"></i><i class="window-dot"></i><span class="window-title">Text interview preview</span></div>
                    <div class="mock-layout">
                      <div class="mock-main">
                        <div class="mock-head"><strong>Target role: Associate AI Engineer</strong><span class="mock-time">In progress</span></div>
                        <div class="mock-meta">Candidate: Demo candidate</div>
                        <div class="mock-progress-label">Answers submitted: 3 / 6</div>
                        <div class="progress-track"><span></span></div>
                        <div class="interview-card">
                          <div class="avatar">AI</div>
                          <div><div class="question-label">Question 4 of 6</div><p class="question-text">How would you explain the trade-offs of a retrieval-augmented generation system?</p></div>
                        </div>
                        <div class="response-box">Type your answer here...</div>
                        <div class="mock-submit">Submit answers</div>
                      </div>
                    </div>
                  </div>
                  <div class="floating-score">
                    <div class="score-top"><span>Example score</span><strong>77</strong></div>
                    <div class="score-bars"><div><span style="width:82%"></span></div><div><span style="width:75%"></span></div><div><span style="width:74%"></span></div></div>
                  </div>
                </div>
              </div>
            </section>

            <section class="value-strip" aria-label="Platform benefits">
              <div class="value-grid">
                <div class="value-item"><span class="value-icon">PERSON</span>Guided Interview Setup</div>
                <div class="value-item"><span class="value-icon">RESUME</span>Role-Based Text Questions</div>
                <div class="value-item"><span class="value-icon">LAYERS</span>Multiple Interview Modes</div>
                <div class="value-item"><span class="value-icon">CHART</span>Automated Practice Scorecard</div>
              </div>
            </section>

            <section class="section" id="features">
              <div class="section-heading"><h2>Tools to Prepare with Confidence</h2><p>Follow a guided setup, practice with role-based text questions, and review an automated scorecard. Video mode is a separate provider session.</p></div>
              <div class="feature-grid">
                <article class="feature-card"><div class="feature-icon">RESUME</div><h3>Resume-Informed Text Questions</h3><p>When AI question generation is configured, it uses your role, experience, and relevant resume context. Built-in role- and experience-based questions are used as fallback.</p></article>
                <article class="feature-card"><div class="feature-icon">SPARK</div><h3>Six Questions at Your Pace</h3><p>Text interviews include six questions. Answer them in the dashboard and submit them when you are ready; there is no app-enforced time limit.</p></article>
                <article class="feature-card"><div class="feature-icon">VIDEO</div><h3>Separate Video Session</h3><p>Video mode opens your configured Beyond Presence agent. This app does not pass it your selected role, resume, or generated questions; the agent needs to ask for your role. Its transcript is not included in the app report.</p></article>
                <article class="feature-card"><div class="feature-icon">CHAT</div><h3>Text Interview Mode</h3><p>Practice answering interview questions through a simple text-based interface at your own pace.</p></article>
                <article class="feature-card"><div class="feature-icon">INSIGHT</div><h3>Automated Practice Scoring</h3><p>Scores use simple answer-length and question-type heuristics. They do not verify factual or technical accuracy.</p></article>
                <article class="feature-card"><div class="feature-icon">CHART</div><h3>Text Practice Report</h3><p>Review overall and category estimates, answer-level feedback, strengths, and improvement suggestions. This is practice feedback, not a hiring decision.</p></article>
              </div>
            </section>

            <section class="section-alt" id="how-it-works">
              <div class="section-alt-inner">
                <div class="section-heading"><h2>From Your Name to Interview Practice in 4 Simple Steps</h2><p>Follow a guided setup and choose how you want to practice. Text mode includes a report after you submit your answers.</p></div>
                <div class="steps">
                  <article class="step"><div class="step-number">01</div><div><h3>Share Your Name</h3><p>Tell Chaitra AI your name to begin the guided setup.</p></div></article>
                  <article class="step"><div class="step-number">02</div><div><h3>Upload Your Resume</h3><p>Upload a PDF so the app can extract details and suggest a target role for you to confirm or edit.</p></div></article>
                  <article class="step"><div class="step-number">03</div><div><h3>Confirm Your Practice</h3><p>Confirm or edit the suggested role, share your experience, and choose text or video.</p></div></article>
                  <article class="step"><div class="step-number">04</div><div><h3>Start Practicing</h3><p>Answer six text questions at your own pace and review your report. Video opens a separate Beyond Presence session; the agent asks for your target role, and its transcript is not included in this app's report.</p></div></article>
                </div>
              </div>
            </section>

            <section class="section" id="interview-modes">
              <div class="section-heading"><h2>Practice Your Way. Choose Your Interview Style.</h2><p>Choose an interview experience that matches your comfort level and preparation goals.</p></div>
              <div class="mode-grid">
                <article class="mode-card">
                  <div class="mode-card-top"><div class="mode-video-ui"><div class="video-grid"><div class="video-pane ai">AI Interviewer</div><div class="video-pane">Candidate</div></div><div class="video-controls"><i class="control-dot"></i><i class="control-dot"></i><i class="control-dot"></i></div></div></div>
                  <div class="mode-content"><h3>Video Interview</h3><p>Open a separate session with your configured Beyond Presence agent. This app does not send it your target role, resume, or generated questions; the agent needs to ask for your role.</p><ul class="highlight-list"><li>✓ Provider-hosted video session</li><li>✓ Session length depends on your provider plan</li><li>✓ Free-plan sessions may be limited to 3 minutes</li><li>✓ Transcript is not included in the text report</li></ul><a class="button button-primary" href="?view=dashboard">Start Video Interview</a></div>
                </article>
                <article class="mode-card">
                  <div class="mode-card-top"><div class="chat-ui"><div class="chat-line">Question 1 of 6: Which experience prepared you for this role?</div><div class="chat-line answer">Type your answer here...</div><div class="chat-line">Answer each question in the dashboard, then submit your responses.</div></div></div>
                  <div class="mode-content"><h3>Text Interview</h3><p>Answer six questions at your own pace, then review an automated practice report.</p><ul class="highlight-list"><li>✓ Text-based questions and answer fields</li><li>✓ Questions based on role and experience</li><li>✓ Resume context when AI question generation is configured</li><li>✓ Scores based on answer length and question type</li></ul><a class="button button-primary" href="?view=dashboard">Start Text Interview</a></div>
                </article>
              </div>
            </section>

            <section class="section-alt">
              <div class="section-alt-inner">
                <div class="section-heading"><h2>Review Your Text Practice Results</h2><p>The scorecard uses answer-length and question-type heuristics; it does not verify factual or technical correctness.</p></div>
                <div class="score-preview" aria-label="Illustrative interview scorecard">
                  <div class="score-main"><div class="score-main-label">Illustrative Practice Score</div><div class="overall-ring"><div class="overall-ring-inner"><strong>77.2</strong><span>/ 100</span></div></div></div>
                  <div class="metric-list">
                    <div class="metric-row"><label>Technical / Role Knowledge</label><div class="metric-track"><i style="width:82%"></i></div><span>82</span></div>
                    <div class="metric-row"><label>Problem-Solving</label><div class="metric-track"><i style="width:75%"></i></div><span>75</span></div>
                    <div class="metric-row"><label>Resume / Project Understanding</label><div class="metric-track"><i style="width:74%"></i></div><span>74</span></div>
                    <div class="metric-row"><label>Communication</label><div class="metric-track"><i style="width:74%"></i></div><span>74</span></div>
                    <div class="metric-row"><label>Practical Application</label><div class="metric-track"><i style="width:78%"></i></div><span>78</span></div>
                  </div>
                  <div class="insights">
                    <div class="insight-block"><h4>Strengths</h4><span class="tag">Relevant explanations</span></div>
                    <div class="insight-block"><h4>Improvement areas</h4><p>Add concrete examples, trade-offs, and measurable project outcomes. Structure longer answers with approach, implementation, and result.</p></div>
                    <div class="insight-block"><h4>Question feedback</h4><p>Feedback is selected based on answer length.</p></div>
                  </div>
                  <div class="sample-question"><strong>Example question:</strong> Explain a foundational concept. <strong>Sample feedback:</strong> The response provides a relevant explanation and examples.</div>
                </div>
                <p class="score-disclaimer">Example only. Scores are heuristic estimates based mainly on answer length and question type; they do not measure technical correctness or predict hiring outcomes.</p>
              </div>
            </section>

            <section class="section" id="benefits">
              <div class="section-heading"><h2>Practice Smarter. Prepare Better.</h2></div>
              <div class="benefit-layout">
                <div class="analysis-ui"><div class="analysis-card"><div class="analysis-head"><span>Interview Performance</span><span>Practice</span></div><div class="analysis-bars"><i class="analysis-bar" style="height:55%"></i><i class="analysis-bar" style="height:68%"></i><i class="analysis-bar active" style="height:82%"></i><i class="analysis-bar" style="height:74%"></i><i class="analysis-bar" style="height:77%"></i></div></div></div>
                <div class="benefit-list">
                  <article class="benefit-item"><div class="benefit-number">01</div><div><h3>Prepare for Your Target Role</h3><p>Practice text questions based on the role and experience level you choose.</p></div></article>
                  <article class="benefit-item"><div class="benefit-number">02</div><div><h3>Use Your Resume in Text Practice</h3><p>When AI question generation is configured, relevant resume details can inform questions alongside your role and experience.</p></div></article>
                  <article class="benefit-item"><div class="benefit-number">03</div><div><h3>Strengthen Your Answers</h3><p>Use the feedback prompts to add examples, trade-offs, measurable outcomes, and clearer structure.</p></div></article>
                  <article class="benefit-item"><div class="benefit-number">04</div><div><h3>Build Interview Confidence</h3><p>Practice in a structured environment before attending real interviews.</p></div></article>
                </div>
              </div>
            </section>

            <section class="section-alt" id="faq">
              <div class="section-alt-inner">
                <div class="section-heading"><h2>Frequently Asked Questions</h2></div>
                <div class="faq-list">__FAQ_ITEMS__</div>
              </div>
            </section>
          </main>
        </div>
        """
    landing_markup = (
        landing_markup
        .replace("PERSON", icon("person", 18))
        .replace("RESUME", icon("resume", 20))
        .replace("LAYERS", icon("layers", 18))
        .replace("CHART", icon("chart", 20))
        .replace("SPARK", icon("spark", 20))
        .replace("VIDEO", icon("video", 20))
        .replace("CHAT", icon("chat", 20))
        .replace("INSIGHT", icon("insight", 20))
        .replace("BOT_ICON", icon("bot", 20))
        .replace("__FAQ_ITEMS__", faq_items)
    )
    st.markdown(clean_markup(landing_markup), unsafe_allow_html=True)

    st.markdown(
        clean_markup("""
        <div class="ai-landing">
          <section class="final-cta">
            <div class="cta-box">
              <h2>Your Dream Role Starts with Better Preparation.</h2>
              <p>Practice with role-based text questions or a separate video session, then review your text practice report and keep improving.</p>
              <a class="button" href="?view=dashboard">Go to Dashboard</a>
            </div>
          </section>
          <footer class="landing-footer">
            <div class="footer-inner">
              <div class="footer-main">
                <div class="footer-about">
                  <a class="brand" href="#home"><span class="brand-mark">BOT_ICON</span><span>AI Interviewer</span></a>
                  <p>A guided interview-practice platform with role-based text questions, automated feedback, and a separate video option.</p>
                </div>
                <nav class="footer-links" aria-label="Footer navigation">
                  <a href="#home">Home</a><a href="#features">Features</a><a href="#how-it-works">How It Works</a><a href="#faq">FAQ</a><a href="?view=login">Sign in</a><a href="?view=signup">Create account</a><a href="?view=demo">Try Demo</a>
                </nav>
              </div>
              <div class="footer-bottom"><span>&copy; 2026 AI Interviewer. Built to help you prepare with confidence.</span><span>AI Interviewer provides practice feedback for educational purposes and does not guarantee hiring outcomes.</span></div>
            </div>
          </footer>
        </div>
        """.replace("BOT_ICON", icon("bot", 20))),
        unsafe_allow_html=True,
    )
