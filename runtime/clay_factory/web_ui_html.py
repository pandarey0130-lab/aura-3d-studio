"""AURA Studio 2.0 — Cinema Obsidian Pro UI (Linear × Runway × Final Cut Pro Aesthetic).

Zero external CDN dependencies, zero emoji UI chrome, 20 custom SF-Symbols monoline SVG icons,
default Cinema Obsidian Dark theme (with Studio Light toggle), Cinema-first above-the-fold stage,
sticky 48px Global Cluster & Hardware Command Bar, and 100% live real-data wiring.
"""

STUDIO_HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>AURA Studio · 3D 世界模型多 Agent 生产系统</title>
<style>
  /* ==================== CINEMA OBSIDIAN PRO (DEFAULT DARK) ==================== */
  :root {
    --bg: #09090B;
    --bg-glow: radial-gradient(900px 420px at 52% -10%, rgba(99, 102, 241, 0.13), transparent 70%);
    --surface: #111114;
    --surface-2: #16161A;
    --surface-3: #1E1E24;
    --surface-glass: rgba(15, 15, 19, 0.78);
    --border: rgba(255, 255, 255, 0.08);
    --border-strong: rgba(255, 255, 255, 0.16);
    --text: #F4F4F5;
    --text-2: #A1A1AA;
    --text-3: #71717A;
    --accent: #6366F1;
    --accent-2: #818CF8;
    --accent-soft: rgba(99, 102, 241, 0.15);
    --accent-glow: 0 0 0 1px rgba(99, 102, 241, 0.45), 0 8px 24px -6px rgba(99, 102, 241, 0.35);
    --green: #10B981;
    --green-soft: rgba(16, 185, 129, 0.14);
    --amber: #F59E0B;
    --amber-soft: rgba(245, 158, 11, 0.14);
    --red: #EF4444;
    --red-soft: rgba(239, 68, 68, 0.14);
    --shadow: 0 12px 32px -12px rgba(0, 0, 0, 0.65);
    --radius: 12px;
  }

  /* ==================== STUDIO LIGHT THEME ==================== */
  body.light {
    --bg: #F6F7F9;
    --bg-glow: radial-gradient(900px 420px at 52% -10%, rgba(99, 102, 241, 0.08), transparent 70%);
    --surface: #FFFFFF;
    --surface-2: #F9FAFB;
    --surface-3: #F1F2F6;
    --surface-glass: rgba(255, 255, 255, 0.84);
    --border: rgba(15, 23, 42, 0.08);
    --border-strong: rgba(15, 23, 42, 0.16);
    --text: #0F172A;
    --text-2: #475569;
    --text-3: #64748B;
    --accent: #4F46E5;
    --accent-2: #4338CA;
    --accent-soft: rgba(79, 70, 229, 0.10);
    --accent-glow: 0 0 0 1px rgba(79, 70, 229, 0.35), 0 8px 20px -6px rgba(79, 70, 229, 0.25);
    --green: #059669;
    --green-soft: rgba(5, 150, 105, 0.11);
    --amber: #D97706;
    --amber-soft: rgba(217, 119, 6, 0.12);
    --red: #DC2626;
    --red-soft: rgba(220, 38, 38, 0.11);
    --shadow: 0 8px 24px -10px rgba(15, 23, 42, 0.10);
  }

  * { box-sizing: border-box; }
  html, body {
    margin: 0; padding: 0; height: 100%;
    background: var(--bg); background-image: var(--bg-glow); background-attachment: fixed;
    color: var(--text);
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "Inter", "PingFang SC", "Hiragino Sans GB", sans-serif;
    font-size: 13px; line-height: 1.5;
    -webkit-font-smoothing: antialiased;
    letter-spacing: -0.008em;
  }

  /* Custom sleek scrollbars */
  ::-webkit-scrollbar { width: 6px; height: 6px; }
  ::-webkit-scrollbar-track { background: transparent; }
  ::-webkit-scrollbar-thumb { background: rgba(161, 161, 170, 0.22); border-radius: 99px; }
  ::-webkit-scrollbar-thumb:hover { background: rgba(161, 161, 170, 0.42); }

  /* Icons */
  .ic { width: 15px; height: 15px; stroke: currentColor; stroke-width: 1.75; fill: none; stroke-linecap: round; stroke-linejoin: round; flex-shrink: 0; }
  .ic-sm { width: 13.5px; height: 13.5px; }
  .ic-lg { width: 18px; height: 18px; }

  /* ==================== APP SHELL ==================== */
  .shell { display: grid; grid-template-columns: 216px 1fr; height: 100vh; overflow: hidden; }

  /* Left Translucent Sidebar */
  aside {
    background: var(--surface);
    border-right: 1px solid var(--border);
    display: flex; flex-direction: column;
    padding: 16px 12px 14px;
    user-select: none;
  }
  .brand {
    display: flex; align-items: center; gap: 10px;
    padding: 4px 8px 18px;
  }
  .brand-mark {
    width: 30px; height: 30px; border-radius: 9px;
    background: linear-gradient(135deg, #6366F1 0%, #3B82F6 100%);
    color: #fff; display: grid; place-items: center;
    box-shadow: 0 4px 14px rgba(99, 102, 241, 0.35);
  }
  .brand-text h1 { margin: 0; font-size: 14px; font-weight: 700; letter-spacing: -0.02em; display: flex; align-items: center; gap: 6px; }
  .brand-ver { font-size: 10px; font-weight: 600; padding: 1px 6px; border-radius: 99px; background: var(--accent-soft); color: var(--accent-2); }
  .brand-text p { margin: 1px 0 0; font-size: 11px; color: var(--text-3); }

  .nav-group-lbl {
    font-size: 10.5px; font-weight: 600; color: var(--text-3);
    text-transform: uppercase; letter-spacing: 0.06em;
    padding: 4px 10px 6px;
  }
  .nav-list { display: flex; flex-direction: column; gap: 2px; }
  .nav-btn {
    width: 100%; border: none; background: transparent; color: var(--text-2);
    display: flex; align-items: center; justify-content: space-between;
    padding: 8px 10px; border-radius: 9px;
    font-size: 13px; font-weight: 500; cursor: pointer;
    transition: all 0.14s ease; font-family: inherit;
  }
  .nav-btn .l { display: flex; align-items: center; gap: 9px; }
  .nav-btn:hover { background: var(--surface-3); color: var(--text); }
  .nav-btn.active { background: var(--surface-3); color: var(--text); font-weight: 600; box-shadow: inset 0 0 0 1px var(--border-strong); }
  .nav-btn.active .ic { color: var(--accent-2); }
  .nav-pill {
    font-size: 11px; font-weight: 600; padding: 1px 7px; border-radius: 99px;
    background: var(--surface-2); color: var(--text-3);
    font-variant-numeric: tabular-nums;
  }
  .nav-btn.active .nav-pill { background: var(--accent-soft); color: var(--accent-2); }

  .side-spacer { flex: 1; }

  .side-status {
    padding: 11px 12px; border-radius: 11px;
    background: var(--surface-2); border: 1px solid var(--border);
    margin-bottom: 10px; display: flex; flex-direction: column; gap: 6px;
  }
  .ss-row { display: flex; justify-content: space-between; align-items: center; font-size: 11.5px; font-variant-numeric: tabular-nums; }
  .ss-row .k { color: var(--text-3); }
  .ss-row .v { color: var(--text); font-weight: 500; max-width: 112px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .side-actions { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }
  .side-act {
    border: 1px solid var(--border); background: var(--surface-2); color: var(--text-2);
    border-radius: 8px; padding: 6px 8px; font-size: 11.5px; font-weight: 500;
    cursor: pointer; display: inline-flex; align-items: center; justify-content: center; gap: 5px;
    transition: all 0.14s; font-family: inherit;
  }
  .side-act:hover { background: var(--surface-3); color: var(--text); border-color: var(--border-strong); }

  /* Status dot */
  .dot { width: 7px; height: 7px; border-radius: 50%; background: var(--green); display: inline-block; flex-shrink: 0; }
  .dot.off { background: var(--red); }
  .dot.busy { background: var(--accent-2); box-shadow: 0 0 0 3px var(--accent-soft); animation: pulse 1.6s infinite; }
  @keyframes pulse { 0%,100% { opacity: 1; } 50% { opacity: 0.45; } }

  /* ==================== MAIN COLUMN ==================== */
  .workspace { display: flex; flex-direction: column; height: 100vh; overflow: hidden; }

  /* Top Global 48px Command & Cluster Bar */
  .topbar {
    min-height: 48px; padding: 6px 22px;
    background: var(--surface-glass); backdrop-filter: blur(18px); -webkit-backdrop-filter: blur(18px);
    border-bottom: 1px solid var(--border);
    display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
    z-index: 20;
  }
  .topbar-left { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
  .node-pill {
    border: 1px solid var(--border); background: var(--surface-2); color: var(--text-2);
    border-radius: 99px; padding: 4px 11px; font-size: 12px; font-weight: 500;
    display: inline-flex; align-items: center; gap: 7px; cursor: pointer;
    transition: all 0.15s; font-family: inherit;
  }
  .node-pill:hover { border-color: var(--border-strong); color: var(--text); }
  .node-pill.selected { background: var(--accent-soft); border-color: rgba(99, 102, 241, 0.55); color: var(--text); font-weight: 600; }
  .node-pill.offline { opacity: 0.55; }
  .node-pill .tag { font-size: 10.5px; color: var(--text-3); font-variant-numeric: tabular-nums; }

  .topbar-right { display: flex; align-items: center; gap: 8px; }
  .tele-trigger {
    border: 1px solid var(--border); background: var(--surface-2); color: var(--text-2);
    border-radius: 99px; padding: 4px 12px; font-size: 11.5px; font-variant-numeric: tabular-nums;
    display: inline-flex; align-items: center; gap: 10px; cursor: pointer; transition: all 0.15s; font-family: inherit;
  }
  .tele-trigger:hover { border-color: var(--border-strong); color: var(--text); }
  .tele-trigger b { color: var(--text); font-weight: 600; }

  /* Collapsible Hardware & Cluster Inspector Drawer */
  .hw-drawer {
    display: none; padding: 14px 22px;
    background: var(--surface); border-bottom: 1px solid var(--border);
  }
  .hw-drawer.open { display: block; }
  .hw-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; }
  .hw-tile {
    background: var(--surface-2); border: 1px solid var(--border); border-radius: 10px;
    padding: 10px 12px;
  }
  .hw-tile-top { display: flex; justify-content: space-between; font-size: 11px; color: var(--text-3); margin-bottom: 3px; }
  .hw-tile-main { font-size: 12.5px; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .bar { height: 4px; border-radius: 99px; background: var(--border); overflow: hidden; margin: 7px 0 5px; }
  .bar > i { display: block; height: 100%; border-radius: 99px; background: var(--accent); transition: width 0.35s ease; }
  .bar > i.ok { background: var(--green); }
  .bar > i.warn { background: var(--amber); }
  .bar > i.hot { background: var(--red); }
  .hw-tile-sub { display: flex; justify-content: space-between; font-size: 11px; color: var(--text-3); font-variant-numeric: tabular-nums; gap: 6px; }
  .drawer-nodes { display: flex; align-items: center; justify-content: space-between; margin-top: 10px; padding-top: 10px; border-top: 1px solid var(--border); gap: 10px; flex-wrap: wrap; font-size: 11.5px; color: var(--text-2); }

  /* Live Render Progress Ribbon (auto-shown while Blender is rendering) */
  .prog-ribbon {
    display: none; padding: 8px 22px;
    background: linear-gradient(90deg, rgba(99, 102, 241, 0.14), rgba(59, 130, 246, 0.10));
    border-bottom: 1px solid rgba(99, 102, 241, 0.28);
  }
  .prog-ribbon.active { display: block; }
  .prog-ribbon-top { display: flex; justify-content: space-between; font-size: 12px; font-weight: 600; color: var(--accent-2); margin-bottom: 5px; font-variant-numeric: tabular-nums; }

  /* Scrollable Main Canvas */
  main { flex: 1; overflow-y: auto; padding: 18px 24px 32px; }
  .view { display: none; max-width: 1460px; margin: 0 auto; }
  .view.active { display: block; }

  /* ==================== BUTTONS & INPUTS ==================== */
  .btn {
    display: inline-flex; align-items: center; justify-content: center; gap: 6px;
    border-radius: 8px; padding: 7px 13px; font-size: 12.5px; font-weight: 500;
    cursor: pointer; border: 1px solid var(--border); background: var(--surface-2); color: var(--text);
    transition: all 0.14s; white-space: nowrap; font-family: inherit;
  }
  .btn:hover:not(:disabled) { background: var(--surface-3); border-color: var(--border-strong); }
  .btn:active:not(:disabled) { transform: scale(0.98); }
  .btn:disabled { opacity: 0.4; cursor: not-allowed; }
  .btn-primary {
    background: linear-gradient(180deg, #6366F1 0%, #4F46E5 100%);
    border-color: rgba(129, 140, 248, 0.45); color: #fff; font-weight: 600;
    box-shadow: 0 2px 10px rgba(79, 70, 229, 0.35);
  }
  .btn-primary:hover:not(:disabled) { filter: brightness(1.08); }
  .btn-success { background: var(--green); border-color: transparent; color: #fff; font-weight: 600; }
  .btn-success:hover:not(:disabled) { filter: brightness(1.08); }
  .btn-danger { background: var(--red-soft); border-color: rgba(239, 68, 68, 0.28); color: var(--red); font-weight: 600; }
  .btn-danger:hover:not(:disabled) { background: var(--red); color: #fff; }
  .btn-ghost { background: transparent; border-color: transparent; color: var(--text-2); }
  .btn-ghost:hover:not(:disabled) { background: var(--surface-3); color: var(--text); }
  .btn-sm { padding: 5px 10px; font-size: 11.5px; border-radius: 7px; }

  .inp, select.inp {
    background: var(--surface-2); border: 1px solid var(--border); color: var(--text);
    border-radius: 8px; padding: 7px 10px; font-size: 12.5px; outline: none; font-family: inherit;
    transition: border-color 0.15s;
  }
  .inp:focus { border-color: var(--accent); }

  /* ==================== STUDIO CARDS & SURFACES ==================== */
  .panel {
    background: var(--surface); border: 1px solid var(--border);
    border-radius: var(--radius); padding: 16px 18px;
    box-shadow: var(--shadow);
  }
  .panel-head {
    display: flex; align-items: center; justify-content: space-between; gap: 10px;
    margin-bottom: 12px; flex-wrap: wrap;
  }
  .panel-title { font-size: 13px; font-weight: 600; display: flex; align-items: center; gap: 7px; color: var(--text); }

  /* Compact Single-Row Metrics Ribbon */
  .metrics-bar {
    display: grid; grid-template-columns: repeat(5, 1fr);
    background: var(--surface); border: 1px solid var(--border); border-radius: 11px;
    margin-bottom: 14px; overflow: hidden;
  }
  .metric-cell {
    padding: 10px 16px; border-right: 1px solid var(--border);
    display: flex; align-items: baseline; justify-content: space-between; gap: 8px;
  }
  .metric-cell:last-child { border-right: none; }
  .metric-cell .lbl { font-size: 11.5px; color: var(--text-3); }
  .metric-cell .val { font-size: 18px; font-weight: 700; letter-spacing: -0.02em; font-variant-numeric: tabular-nums; }

  /* ==================== HERO DIRECTOR COMPOSER (RUNWAY STYLE) ==================== */
  .composer-shell {
    background: var(--surface); border: 1px solid var(--border-strong);
    border-radius: 14px; padding: 12px 14px; margin-bottom: 14px;
    box-shadow: var(--shadow); transition: border-color 0.18s, box-shadow 0.18s;
  }
  .composer-shell:focus-within { border-color: rgba(99, 102, 241, 0.65); box-shadow: var(--accent-glow); }
  .composer-top { display: flex; align-items: center; gap: 10px; }
  .composer-top input {
    flex: 1; border: none; background: transparent; color: var(--text);
    font-size: 14px; outline: none; padding: 6px 4px; font-family: inherit;
  }
  .composer-top input::placeholder { color: var(--text-3); }
  .composer-bar {
    display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap;
    margin-top: 10px; padding-top: 10px; border-top: 1px solid var(--border);
  }
  .chip-row { display: flex; gap: 5px; flex-wrap: wrap; align-items: center; }
  .chip {
    border: 1px solid var(--border); background: var(--surface-2); color: var(--text-2);
    border-radius: 99px; padding: 4px 10px; font-size: 11.5px; font-weight: 500;
    cursor: pointer; transition: all 0.14s; font-family: inherit;
  }
  .chip:hover, .chip.active { border-color: rgba(99, 102, 241, 0.55); color: var(--accent-2); background: var(--accent-soft); }
  .param-row { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
  .param-pill {
    display: inline-flex; align-items: center; gap: 5px; white-space: nowrap; height: 30px;
    background: var(--surface-2); border: 1px solid var(--border); border-radius: 8px;
    padding: 0 9px; font-size: 11.5px; color: var(--text-3);
  }
  .param-pill select, .param-pill input {
    border: none; background: transparent; color: var(--text); font-size: 11.5px; font-weight: 500;
    outline: none; font-family: inherit; max-width: 150px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
  }
  .adv-params {
    display: none; margin-top: 9px; padding-top: 9px; border-top: 1px dashed var(--border);
    gap: 8px; flex-wrap: wrap; align-items: center;
  }
  .adv-params.open { display: flex; }

  /* ==================== SLEEK 6-AGENT PIPELINE RAIL ==================== */
  .agent-rail {
    display: grid; grid-template-columns: repeat(6, 1fr); gap: 8px;
    margin-bottom: 14px;
  }
  .ag-step {
    background: var(--surface); border: 1px solid var(--border); border-radius: 10px;
    padding: 9px 11px; transition: all 0.18s;
  }
  .ag-step.WORKING { border-color: var(--accent); background: linear-gradient(180deg, rgba(99,102,241,0.12), var(--surface)); }
  .ag-step.HEALING { border-color: var(--amber); background: linear-gradient(180deg, rgba(245,158,11,0.12), var(--surface)); }
  .ag-step.PASS { border-color: rgba(16, 185, 129, 0.35); }
  .ag-step.ERROR { border-color: var(--red); }
  .ag-top { display: flex; align-items: center; justify-content: space-between; gap: 6px; margin-bottom: 4px; }
  .ag-name { font-size: 12px; font-weight: 600; display: flex; align-items: center; gap: 5px; color: var(--text); min-width: 0; overflow: hidden; }
  .ag-name span { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .ag-name .ic { color: var(--text-3); flex-shrink: 0; }
  .WORKING .ag-name .ic { color: var(--accent-2); }
  .PASS .ag-name .ic { color: var(--green); }
  .HEALING .ag-name .ic { color: var(--amber); }
  .ag-badge { font-size: 10px; font-weight: 600; padding: 2px 7px; border-radius: 99px; background: var(--surface-3); color: var(--text-3); white-space: nowrap; flex-shrink: 0; }
  .WORKING .ag-badge { background: var(--accent-soft); color: var(--accent-2); }
  .PASS .ag-badge { background: var(--green-soft); color: var(--green); }
  .HEALING .ag-badge { background: var(--amber-soft); color: var(--amber); }
  .ERROR .ag-badge { background: var(--red-soft); color: var(--red); }
  .ag-desc { font-size: 11px; color: var(--text-3); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

  /* ==================== PRIMARY 2-COLUMN CINEMA WORKSPACE ==================== */
  .studio-split { display: grid; grid-template-columns: 1.12fr 0.88fr; gap: 14px; align-items: start; }

  /* Pure Cinema Stage */
  .cinema-box {
    background: #000; border-radius: 10px; overflow: hidden;
    border: 1px solid var(--border); position: relative;
  }
  .cinema-box video { width: 100%; max-height: 460px; display: block; background: #000; }

  .seg-bar {
    display: flex; gap: 3px; background: var(--surface-2); padding: 3px;
    border-radius: 9px; border: 1px solid var(--border); margin-top: 10px; flex-wrap: wrap;
  }
  .seg-btn {
    flex: 1; min-width: 68px; border: none; background: transparent; color: var(--text-2);
    padding: 5px 8px; border-radius: 6px; font-size: 11.5px; font-weight: 500; cursor: pointer;
    transition: all 0.14s; font-family: inherit;
  }
  .seg-btn:hover { color: var(--text); }
  .seg-btn.active { background: var(--surface-3); color: var(--text); font-weight: 600; box-shadow: inset 0 0 0 1px var(--border-strong); }

  .critic-strip {
    margin-top: 10px; padding: 11px 13px; border-radius: 10px;
    background: var(--surface-2); border: 1px solid var(--border);
  }
  .critic-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 5px; }
  .score-big { font-size: 18px; font-weight: 700; font-variant-numeric: tabular-nums; }
  .score-big.hi { color: var(--green); }
  .score-big.lo { color: var(--amber); }

  /* Live Activity Stream */
  .feed-box { height: 530px; overflow-y: auto; display: flex; flex-direction: column; gap: 8px; padding-right: 4px; }
  .ev-item {
    padding: 10px 12px; border-radius: 9px; background: var(--surface-2);
    border: 1px solid var(--border); border-left: 2.5px solid var(--border-strong);
  }
  .ev-item.pass, .ev-item.vision { border-left-color: var(--green); }
  .ev-item.code, .ev-item.action { border-left-color: var(--accent); }
  .ev-item.heal { border-left-color: var(--amber); background: var(--amber-soft); }
  .ev-item.error { border-left-color: var(--red); background: var(--red-soft); }
  .ev-meta { display: flex; justify-content: space-between; font-size: 11px; color: var(--text-3); margin-bottom: 3px; }
  .ev-meta b { color: var(--text-2); font-weight: 600; }
  .ev-title { font-size: 12.5px; font-weight: 600; color: var(--text); margin-bottom: 3px; }
  .ev-body {
    font-size: 11.5px; color: var(--text-2); line-height: 1.5; white-space: pre-wrap; word-break: break-word;
    font-family: ui-monospace, "SF Mono", Menlo, monospace;
  }

  /* ==================== VIEW 2: SCREENING ROOM (DAVINCI x FRAME.IO PRO) ==================== */
  .view-bar { display: flex; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 14px; flex-wrap: wrap; }
  .view-bar h2 { margin: 0; font-size: 17px; font-weight: 700; letter-spacing: -0.02em; }
  .view-bar p { margin: 2px 0 0; font-size: 12px; color: var(--text-3); }

  .sr-shell {
    display: grid; grid-template-columns: 228px minmax(0, 1fr) 288px; gap: 12px;
    align-items: stretch; min-height: calc(100vh - 88px);
  }
  .sr-shell.queue-collapsed { grid-template-columns: 0px minmax(0, 1fr) 288px; gap: 0 12px; }
  .sr-shell.queue-collapsed .sr-queue { opacity: 0; pointer-events: none; overflow: hidden; border: none; padding: 0; }

  /* Left Shot Queue Rail */
  .sr-queue {
    background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius);
    display: flex; flex-direction: column; overflow: hidden; max-height: calc(100vh - 88px);
    transition: opacity 0.16s;
  }
  .sr-q-head { padding: 11px 11px 9px; border-bottom: 1px solid var(--border); display: flex; flex-direction: column; gap: 8px; }
  .sr-q-title-row { display: flex; align-items: center; justify-content: space-between; gap: 6px; }
  .sr-q-title { font-size: 12.5px; font-weight: 700; display: flex; align-items: center; gap: 6px; }
  .sr-ftabs { display: grid; grid-template-columns: repeat(4, 1fr); gap: 3px; background: var(--surface-2); padding: 3px; border-radius: 8px; border: 1px solid var(--border); }
  .sr-ftab {
    border: none; background: transparent; color: var(--text-3); font-size: 11px; font-weight: 500;
    padding: 4px 2px; border-radius: 6px; cursor: pointer; font-family: inherit; transition: all 0.12s; white-space: nowrap;
  }
  .sr-ftab:hover { color: var(--text); }
  .sr-ftab.active { background: var(--surface-3); color: var(--text); font-weight: 600; box-shadow: inset 0 0 0 1px var(--border-strong); }
  .sr-q-search {
    width: 100%; background: var(--surface-2); border: 1px solid var(--border); color: var(--text);
    border-radius: 7px; padding: 5px 8px; font-size: 11.5px; outline: none; font-family: inherit;
  }
  .sr-q-search:focus { border-color: var(--accent); }
  .sr-q-batch-tag {
    display: none; align-items: center; justify-content: space-between; gap: 6px;
    background: var(--accent-soft); color: var(--accent-2); border-radius: 6px; padding: 4px 7px; font-size: 11px; font-weight: 500;
  }
  .sr-q-batch-tag.show { display: flex; }
  .sr-q-list { flex: 1; overflow-y: auto; padding: 6px; display: flex; flex-direction: column; gap: 4px; }
  .sr-q-card {
    padding: 8px 9px; border-radius: 8px; border: 1px solid transparent; background: transparent;
    cursor: pointer; transition: all 0.12s; display: flex; flex-direction: column; gap: 4px;
  }
  .sr-q-card:hover { background: var(--surface-2); border-color: var(--border); }
  .sr-q-card.active {
    background: var(--accent-soft); border-color: rgba(99, 102, 241, 0.45);
    box-shadow: inset 2.5px 0 0 var(--accent);
  }
  .sr-q-top { display: flex; align-items: center; justify-content: space-between; gap: 6px; }
  .sr-q-id { font-family: ui-monospace, "SF Mono", Menlo, monospace; font-size: 11px; font-weight: 600; color: var(--text); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .sr-q-score { font-size: 11px; font-weight: 700; font-variant-numeric: tabular-nums; flex-shrink: 0; }
  .sr-q-name { font-size: 11.5px; color: var(--text-2); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .sr-q-foot { display: flex; align-items: center; justify-content: space-between; gap: 6px; font-size: 10px; color: var(--text-3); }

  /* Center Cinema Stage */
  .sr-stage {
    background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius);
    display: flex; flex-direction: column; overflow: hidden; min-width: 0; max-height: calc(100vh - 88px);
  }
  .sr-stage-top {
    padding: 9px 13px; border-bottom: 1px solid var(--border);
    display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap;
  }
  .sr-shot-meta { display: flex; align-items: center; gap: 8px; min-width: 0; flex: 1; }
  .sr-shot-title { font-size: 13px; font-weight: 700; color: var(--text); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .sr-mode-seg {
    display: inline-flex; gap: 2px; background: var(--surface-2); padding: 2.5px;
    border-radius: 8px; border: 1px solid var(--border); flex-shrink: 0;
  }
  .sr-mode-btn {
    border: none; background: transparent; color: var(--text-2); font-size: 11px; font-weight: 500;
    padding: 4px 9px; border-radius: 6px; cursor: pointer; font-family: inherit; white-space: nowrap; transition: all 0.12s;
  }
  .sr-mode-btn:hover { color: var(--text); }
  .sr-mode-btn.active { background: var(--accent); color: #fff; font-weight: 600; }

  /* Pure Cinema Canvas + Interactive Wipe Comparator */
  .sr-canvas-wrap {
    flex: 1; min-height: 240px; background: #050507; position: relative;
    display: flex; align-items: center; justify-content: center; overflow: hidden; padding: 10px;
  }
  .sr-viewport {
    position: relative; width: 100%; max-height: 100%; aspect-ratio: 16 / 9;
    background: #000; border-radius: 9px; overflow: hidden;
    border: 1px solid rgba(255, 255, 255, 0.08); box-shadow: 0 12px 36px rgba(0, 0, 0, 0.65);
    user-select: none;
  }
  .sr-viewport.mode-hud { aspect-ratio: auto; height: 100%; max-width: 100%; display: flex; align-items: center; justify-content: center; }
  .sr-viewport.mode-dual {
    aspect-ratio: auto; display: grid; grid-template-columns: 1fr 1fr; gap: 8px;
    background: transparent; border: none; box-shadow: none; padding: 0;
  }
  .sr-vid-pane {
    position: relative; width: 100%; height: 100%; background: #000; border-radius: 8px; overflow: hidden;
  }
  .sr-viewport.mode-dual .sr-vid-pane { aspect-ratio: 16 / 9; border: 1px solid rgba(255, 255, 255, 0.1); }
  .sr-viewport video { width: 100%; height: 100%; object-fit: contain; display: block; background: #000; }
  .sr-viewport.mode-wipe .sr-vid-base { position: absolute; inset: 0; width: 100%; height: 100%; }
  .sr-viewport.mode-wipe .sr-vid-cmp {
    position: absolute; inset: 0; width: 100%; height: 100%;
    clip-path: inset(0 calc(100% - var(--wipe, 50%)) 0 0);
    pointer-events: none;
  }
  .sr-viewport.mode-single .sr-vid-cmp,
  .sr-viewport.mode-single .sr-wipe-handle,
  .sr-viewport.mode-single .sr-lbl-left,
  .sr-viewport.mode-single .sr-lbl-right,
  .sr-viewport.mode-hud .sr-vid-cmp,
  .sr-viewport.mode-hud .sr-wipe-handle,
  .sr-viewport.mode-hud .sr-lbl-left,
  .sr-viewport.mode-hud .sr-lbl-right,
  .sr-viewport.mode-dual .sr-wipe-handle { display: none !important; }
  .sr-viewport.mode-dual .sr-vid-base,
  .sr-viewport.mode-dual .sr-vid-cmp { position: relative; clip-path: none !important; pointer-events: auto; }

  .sr-corner-lbl {
    position: absolute; top: 9px; z-index: 6; font-size: 10.5px; font-weight: 600;
    padding: 3px 8px; border-radius: 6px; background: rgba(9, 9, 11, 0.72);
    border: 1px solid rgba(255, 255, 255, 0.14); color: #F4F4F5; backdrop-filter: blur(8px);
    pointer-events: none; letter-spacing: 0.01em;
  }
  .sr-lbl-left { left: 10px; }
  .sr-lbl-right { right: 10px; }

  .sr-wipe-handle {
    position: absolute; top: 0; bottom: 0; left: var(--wipe, 50%); width: 28px; margin-left: -14px;
    z-index: 8; cursor: ew-resize; display: flex; align-items: center; justify-content: center;
  }
  .sr-wipe-handle::before {
    content: ""; position: absolute; top: 0; bottom: 0; left: 50%; width: 2px; margin-left: -1px;
    background: rgba(255, 255, 255, 0.9); box-shadow: 0 0 12px rgba(99, 102, 241, 0.9);
  }
  .sr-wipe-knob {
    width: 28px; height: 28px; border-radius: 50%; background: rgba(15, 15, 20, 0.88);
    border: 1.5px solid rgba(255, 255, 255, 0.85); color: #fff; font-size: 10px; font-weight: 700;
    display: flex; align-items: center; justify-content: center; box-shadow: 0 4px 14px rgba(0, 0, 0, 0.6);
    letter-spacing: -1px;
  }

  .sr-empty-stage {
    position: absolute; inset: 0; display: none; flex-direction: column; align-items: center; justify-content: center;
    gap: 8px; color: var(--text-3); font-size: 12.5px; text-align: center; padding: 20px; z-index: 9; background: #050507;
  }
  .sr-empty-stage.show { display: flex; }

  /* Pro Frame-Step Transport Bar */
  .sr-transport {
    padding: 8px 13px; border-top: 1px solid var(--border); background: var(--surface-2);
    display: flex; align-items: center; gap: 8px;
  }
  .sr-tbtn {
    height: 26px; min-width: 26px; padding: 0 7px; border-radius: 6px;
    border: 1px solid var(--border); background: var(--surface); color: var(--text);
    font-size: 11px; font-weight: 600; cursor: pointer; display: inline-flex; align-items: center; justify-content: center;
    gap: 4px; font-family: inherit; transition: all 0.12s; white-space: nowrap;
  }
  .sr-tbtn:hover { background: var(--surface-3); border-color: var(--border-strong); }
  .sr-scrub { flex: 1; accent-color: var(--accent); cursor: pointer; height: 4px; }
  .sr-tc {
    font-family: ui-monospace, "SF Mono", Menlo, monospace; font-size: 11px; color: var(--text-2);
    font-variant-numeric: tabular-nums; white-space: nowrap; min-width: 118px; text-align: right;
  }

  /* Channel Strip + Decision Dock */
  .sr-ch-bar {
    padding: 7px 13px; border-top: 1px solid var(--border);
    display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap;
  }
  .sr-ch-group { display: flex; align-items: center; gap: 4px; flex-wrap: wrap; }
  .sr-ch-lbl { font-size: 11px; color: var(--text-3); margin-right: 4px; white-space: nowrap; }
  .sr-ch-pill {
    border: 1px solid var(--border); background: var(--surface-2); color: var(--text-2);
    border-radius: 6px; padding: 3.5px 9px; font-size: 11px; font-weight: 500;
    cursor: pointer; font-family: inherit; transition: all 0.12s; white-space: nowrap;
  }
  .sr-ch-pill:hover { color: var(--text); border-color: var(--border-strong); }
  .sr-ch-pill.active { background: var(--accent-soft); border-color: rgba(99, 102, 241, 0.55); color: var(--accent-2); font-weight: 600; }

  .sr-dock {
    padding: 8px 12px; border-top: 1px solid var(--border); background: var(--surface);
    display: flex; flex-direction: column; gap: 7px;
  }
  .sr-dock-row { display: flex; align-items: center; justify-content: space-between; gap: 6px; flex-wrap: wrap; }
  .sr-dock-grp { display: flex; align-items: center; gap: 5px; flex-wrap: wrap; }

  /* Right DaVinci QA Inspector */
  .sr-inspector {
    background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius);
    display: flex; flex-direction: column; overflow-y: auto; max-height: calc(100vh - 88px);
  }
  .sr-sec { padding: 12px 13px; border-bottom: 1px solid var(--border); }
  .sr-sec:last-child { border-bottom: none; }
  .sr-sec-title {
    font-size: 10.5px; font-weight: 700; color: var(--text-3); text-transform: uppercase;
    letter-spacing: 0.06em; margin-bottom: 8px; display: flex; align-items: center; justify-content: space-between;
  }
  .sr-hero-score { display: flex; align-items: baseline; justify-content: space-between; gap: 8px; margin-bottom: 8px; }
  .sr-score-num { font-size: 28px; font-weight: 800; letter-spacing: -0.03em; font-variant-numeric: tabular-nums; line-height: 1; }
  .sr-score-num small { font-size: 12px; font-weight: 500; color: var(--text-3); margin-left: 2px; }
  .sr-spec-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }
  .sr-spec {
    background: var(--surface-2); border: 1px solid var(--border); border-radius: 7px;
    padding: 6px 8px; display: flex; flex-direction: column; gap: 2px; min-width: 0;
  }
  .sr-spec span { font-size: 10px; color: var(--text-3); }
  .sr-spec b { font-size: 11.5px; color: var(--text); font-weight: 600; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-variant-numeric: tabular-nums; }

  .gates-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }
  .gate-chip {
    padding: 7px 9px; border-radius: 8px; background: var(--surface-2); border: 1px solid var(--border);
    font-size: 10.5px; color: var(--text-3); display: flex; flex-direction: column; gap: 3px;
  }
  .gate-chip-top { display: flex; align-items: center; justify-content: space-between; gap: 4px; }
  .gate-dot { width: 6px; height: 6px; border-radius: 50%; background: var(--text-3); }
  .gate-chip b { font-size: 12px; color: var(--text); font-variant-numeric: tabular-nums; }
  .gate-chip.ok { border-color: rgba(16, 185, 129, 0.28); background: var(--green-soft); }
  .gate-chip.ok .gate-dot { background: var(--green); }
  .gate-chip.ok b { color: var(--green); }
  .gate-chip.fail { border-color: rgba(239, 68, 68, 0.32); background: var(--red-soft); }
  .gate-chip.fail .gate-dot { background: var(--red); }
  .gate-chip.fail b { color: var(--red); }

  .sr-critic-txt { font-size: 12px; color: var(--text-2); line-height: 1.58; }
  .sr-fix-box {
    margin-top: 8px; padding: 7px 9px; border-radius: 7px;
    background: var(--amber-soft); border: 1px solid rgba(245, 158, 11, 0.25);
    font-size: 11.5px; color: var(--amber); line-height: 1.5;
  }
  .sr-revise-area {
    width: 100%; min-height: 64px; resize: vertical; background: var(--surface-2);
    border: 1px solid var(--border); border-radius: 8px; padding: 8px 9px;
    color: var(--text); font-size: 12px; line-height: 1.45; outline: none; font-family: inherit;
    margin-bottom: 8px;
  }
  .sr-revise-area:focus { border-color: var(--accent); }

  .pill { font-size: 10.5px; font-weight: 600; padding: 2px 7px; border-radius: 99px; background: var(--surface-3); color: var(--text-2); white-space: nowrap; }

  /* ==================== VIEW 3: ASSET MARKETPLACE ==================== */
  .pack-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin-bottom: 14px; }
  .pack-card {
    background: var(--surface-2); border: 1px solid var(--border); border-radius: 10px;
    padding: 12px 13px; display: flex; flex-direction: column; justify-content: space-between; gap: 10px;
    transition: border-color 0.15s;
  }
  .pack-card:hover { border-color: var(--border-strong); }
  .pack-t { font-size: 12.5px; font-weight: 600; }
  .pack-d { font-size: 11px; color: var(--text-3); margin-top: 2px; }

  .store-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(175px, 1fr)); gap: 10px; margin-top: 12px; }
  .store-card {
    background: var(--surface-2); border: 1px solid var(--border); border-radius: 10px;
    overflow: hidden; display: flex; flex-direction: column; transition: border-color 0.15s, transform 0.15s;
  }
  .store-card:hover { border-color: rgba(99, 102, 241, 0.5); transform: translateY(-1px); }
  .store-thumb { width: 100%; height: 108px; object-fit: cover; background: #000; display: block; }
  .store-body { padding: 9px 10px; display: flex; flex-direction: column; gap: 4px; flex: 1; }
  .store-name { font-size: 12px; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .store-sub { font-size: 10.5px; color: var(--text-3); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

  /* Tables */
  .table-wrap { width: 100%; max-width: 100%; overflow-x: auto; }
  table { width: 100%; border-collapse: collapse; font-size: 12px; }
  table.fixed-tbl { table-layout: fixed; }
  .path-cell { display: flex; align-items: center; gap: 6px; min-width: 0; overflow: hidden; }
  .path-txt { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; direction: rtl; text-align: left; flex: 1; min-width: 0; }
  th {
    text-align: left; font-size: 11px; font-weight: 600; color: var(--text-3);
    padding: 8px 10px; border-bottom: 1px solid var(--border); white-space: nowrap;
  }
  td { padding: 9px 10px; border-bottom: 1px solid var(--border); color: var(--text-2); vertical-align: middle; }
  td b { color: var(--text); }
  tr:last-child td { border-bottom: none; }
  tbody tr:hover { background: var(--surface-2); }

  /* Sheet Modal */
  .sheet-bg {
    position: fixed; inset: 0; background: rgba(0, 0, 0, 0.65); backdrop-filter: blur(8px);
    display: none; align-items: center; justify-content: center; z-index: 100; padding: 20px;
  }
  .sheet-bg.open { display: flex; }
  .sheet {
    width: min(760px, 95vw); max-height: 85vh; overflow-y: auto;
    background: var(--surface); border: 1px solid var(--border-strong);
    border-radius: 14px; padding: 18px 20px; box-shadow: 0 24px 64px rgba(0, 0, 0, 0.6);
  }
  .fld { display: block; font-size: 12px; font-weight: 600; color: var(--text-2); margin-bottom: 6px; }
  pre.code {
    background: var(--bg); border: 1px solid var(--border); border-radius: 9px;
    padding: 13px; overflow-x: auto; font-size: 11.5px; line-height: 1.55;
    color: var(--text); font-family: ui-monospace, "SF Mono", Menlo, monospace; margin: 0;
  }

  /* Toast */
  #toast {
    position: fixed; bottom: 20px; right: 22px; z-index: 200;
    background: var(--surface-3); color: var(--text); border: 1px solid var(--border-strong);
    padding: 10px 15px; border-radius: 10px; font-size: 12.5px; font-weight: 500;
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.45); display: none; max-width: 460px;
  }

  /* ==================== AURA 3.0 GUIDED 3-MODE COMPOSER ==================== */
  .step-num {
    width: 19px; height: 19px; border-radius: 6px; font-size: 11px; font-weight: 700;
    display: inline-flex; align-items: center; justify-content: center;
    background: var(--surface-3); color: var(--text-2); border: 1px solid var(--border); flex-shrink: 0;
  }
  .nav-btn.active .step-num { background: var(--accent); color: #fff; border-color: var(--accent); }
  .mode-cards { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-bottom: 12px; }
  .mode-card {
    text-align: left; padding: 11px 13px; border-radius: var(--r-md); cursor: pointer;
    border: 1px solid var(--border); background: var(--surface-2); transition: .15s;
    display: flex; flex-direction: column; gap: 3px;
  }
  .mode-card:hover { border-color: var(--border-strong); background: var(--surface-3); }
  .mode-card.active {
    border-color: var(--accent); background: linear-gradient(135deg, rgba(99,102,241,0.16), rgba(99,102,241,0.04));
    box-shadow: 0 0 0 1px rgba(99,102,241,0.28);
  }
  .mode-card-top { display: flex; align-items: center; justify-content: space-between; gap: 6px; }
  .mode-card-title { font-size: 13px; font-weight: 700; color: var(--text); }
  .mode-card-tag {
    font-size: 10px; font-weight: 600; padding: 1.5px 6px; border-radius: 99px;
    background: var(--surface-3); color: var(--text-3);
  }
  .mode-card.active .mode-card-tag { background: var(--accent-soft); color: var(--accent-2); }
  .mode-card-desc { font-size: 11.5px; color: var(--text-3); line-height: 1.4; }
  .mode-pane { display: none; }
  .mode-pane.active { display: block; }
  .node-sync-badge {
    display: inline-flex; align-items: center; gap: 6px; font-size: 11.5px; font-weight: 600;
    padding: 5px 10px; border-radius: 8px; background: var(--surface-2); border: 1px solid var(--border);
    color: var(--text-2); white-space: nowrap;
  }
  .node-sync-badge b { color: var(--text); }
  .flow-banner {
    display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap;
    padding: 9px 14px; border-radius: var(--r-md); background: var(--surface-2);
    border: 1px solid var(--border); margin-bottom: 12px; font-size: 12px; color: var(--text-2);
  }
  .flow-steps { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  .flow-step {
    display: inline-flex; align-items: center; gap: 5px; padding: 3px 9px; border-radius: 99px;
    background: var(--surface-3); color: var(--text-3); font-size: 11.5px; font-weight: 600;
  }
  .flow-step.cur { background: var(--accent-soft); color: var(--accent-2); }
  .flow-step.done { background: var(--green-soft); color: var(--green); }

  @media (max-width: 1180px) {
    .studio-split, .sr-shell, .sr-shell.queue-collapsed { grid-template-columns: 1fr; max-height: none; }
    .sr-queue, .sr-stage, .sr-inspector { max-height: none; }
    .agent-rail { grid-template-columns: repeat(3, 1fr); }
    .hw-grid, .pack-grid, .mode-cards { grid-template-columns: repeat(2, 1fr); }
    .metrics-bar { grid-template-columns: repeat(3, 1fr); }
  }
</style>
</head>
<body>
<div class="shell">
  <!-- ==================== LEFT SIDEBAR ==================== -->
  <aside>
    <div class="brand">
      <div class="brand-mark" id="brandLogo"></div>
      <div class="brand-text">
        <h1>AURA Studio <span class="brand-ver">v1.3</span></h1>
        <p>World-Model 4D OS</p>
      </div>
    </div>

    <div class="nav-group-lbl">标准生产流（3步）</div>
    <div class="nav-list">
      <button class="nav-btn active" onclick="switchView('prod', this)">
        <span class="l"><span class="step-num">1</span>下达任务</span>
        <span class="nav-pill" id="pillActive">待命</span>
      </button>
      <button class="nav-btn" onclick="switchView('review', this)">
        <span class="l"><span class="step-num">2</span>极速审片</span>
        <span class="nav-pill" id="pillReview">0</span>
      </button>
      <button class="nav-btn" onclick="switchView('batches', this)">
        <span class="l"><span class="step-num">3</span>批次交付</span>
        <span class="nav-pill" id="pillApproved">0</span>
      </button>
    </div>

    <div class="nav-group-lbl" style="margin-top:12px;">资产管理</div>
    <div class="nav-list">
      <button class="nav-btn" onclick="switchView('assets', this)">
        <span class="l"><span data-ic="cube"></span>3D 角色与资产库</span>
        <span class="nav-pill" id="pillAssets">0</span>
      </button>
    </div>

    <div class="side-spacer"></div>

    <div class="side-status">
      <div class="ss-row">
        <span style="display:flex;align-items:center;gap:6px;"><span class="dot" id="aiDot"></span><b id="aiModelShort" style="color:var(--text);">Gemini 3</b></span>
        <span id="aiStatusTxt" style="color:var(--green);font-weight:600;">在线</span>
      </div>
      <div class="ss-row"><span class="k">算力节点</span><span class="v" id="hwChip">-</span></div>
      <div class="ss-row"><span class="k">显存/内存</span><span class="v" id="hwMem">-</span></div>
      <div class="ss-row"><span class="k">实时负载</span><span class="v" id="hwGpuState">-</span></div>
      <div class="ss-row"><span class="k">可用磁盘</span><span class="v" id="hwDisk">-</span></div>
    </div>
    <div class="side-actions">
      <button class="side-act" onclick="openSettings()"><span data-ic="sliders"></span>模型设置</button>
      <button class="side-act" onclick="toggleTheme()" id="themeBtn"><span data-ic="sun"></span>浅色</button>
    </div>
  </aside>

  <!-- ==================== RIGHT WORKSPACE ==================== -->
  <div class="workspace">
    <!-- Global 48px Command & Cluster Bar -->
    <header class="topbar">
      <div class="topbar-left" id="clusterBar"></div>
      <div class="topbar-right">
        <button class="tele-trigger" id="teleSummaryBtn" onclick="toggleHwDrawer()" title="点击展开详细硬件与节点控制面板">
          <span id="teleSummaryTxt">载入硬件状态...</span>
        </button>
        <button class="btn btn-sm" onclick="openAddNodeModal()"><span data-ic="sparkles"></span>接入云端 GPU</button>
        <button class="btn btn-sm btn-ghost" onclick="pollAll()" title="立即刷新"><span data-ic="refresh"></span></button>
      </div>
    </header>

    <!-- Collapsible Hardware & Remote Node Inspector -->
    <div class="hw-drawer" id="hwDrawer">
      <div class="hw-grid" id="hwDrawerGrid"></div>
      <div class="drawer-nodes" id="hwDrawerMeta"></div>
    </div>

    <!-- Auto-shown Live Frame-by-Frame Render Progress Ribbon -->
    <div class="prog-ribbon" id="progRibbon"></div>

    <!-- Main Scrollable Canvas -->
    <main>
      <!-- ==================== 1. PRODUCTION STUDIO (GUIDED 3-STEP DISPATCH) ==================== -->
      <section id="view-prod" class="view active">
        <!-- Single-row Compact Metrics Strip -->
        <div class="metrics-bar" id="kpiStrip"></div>

        <!-- Guided 3-Mode Command Composer -->
        <div class="composer-shell">
          <div class="mode-cards" id="prodModeCards">
            <button class="mode-card active" data-pm="mocap" onclick="setProdMode('mocap')">
              <div class="mode-card-top"><span class="mode-card-title">① 动捕人物白模</span><span class="mode-card-tag">推荐 · 65骨骼</span></div>
              <div class="mode-card-desc">真实 65 骨骼人物动捕 + CC0 扫描实景，同步输出写实成片 / 纯白 AO 白模 / 语义分色白模</div>
            </button>
            <button class="mode-card" data-pm="v2w" onclick="setProdMode('v2w')">
              <div class="mode-card-top"><span class="mode-card-title">② 实拍视频反推</span><span class="mode-card-tag">MP4 / MOV</span></div>
              <div class="mode-card-desc">上传客户样片或实拍视频，自动提取人物骨架与相机视角，反推对齐白模</div>
            </button>
            <button class="mode-card" data-pm="scene" onclick="setProdMode('scene')">
              <div class="mode-card-top"><span class="mode-card-title">③ 场景 / 静物白模</span><span class="mode-card-tag">母场景直出</span></div>
              <div class="mode-card-desc">基于已校验 CC0 室内外母场景与电影运镜，批量生成高一致性白模与深度/法线</div>
            </button>
          </div>

          <!-- Mode 1 & Mode 3: Natural Language + Presets + Unified Node Dispatch -->
          <div class="mode-pane active" id="panePrompt">
            <div class="composer-top">
              <span data-ic="sparkles" style="color:var(--accent-2);"></span>
              <input id="missionBrief" type="text"
                value="65骨骼真动捕街景白模：使用 Soldier.glb 执行真实 Walk 步行穿过欧洲街景，Michelle.glb 在咖啡馆人行道挥手互动，加载真实扫描停车、咖啡车、路灯与行道树，35mm 电影斜角平滑跟拍，同步输出写实成片、纯白 AO 白模与语义分色白模"
                placeholder="用一句话描述想要的白模镜头（角色动作 + 场景 + 运镜），或直接点下方快捷模板..." />
              <button class="btn btn-primary" id="btnLaunch" onclick="launchMission()"><span data-ic="play"></span>开始生产</button>
              <button class="btn btn-danger" id="btnStop" onclick="stopMission()" style="display:none;"><span data-ic="stop"></span>中止</button>
            </div>
            <div class="composer-bar">
              <div class="chip-row" id="presetChipsMocap">
                <button class="chip" style="border-color:rgba(99,102,241,0.45);color:var(--accent-2);" onclick="usePreset('65骨骼真动捕街景白模：使用 Soldier.glb 执行真实 Walk 步行穿过欧洲街景，Michelle.glb 在咖啡馆人行道挥手互动，加载真实扫描停车、咖啡车、路灯与行道树，35mm 电影斜角平滑跟拍', 'NONE')">街景双人动捕（旗舰）</button>
                <button class="chip" onclick="usePreset('65骨骼真动捕奔跑镜头：Soldier.glb 沿城市道路快速 Run 奔跑穿过画面，搭配真实扫描街灯、行道树与停放车辆，35mm 低机位侧向跟拍，零滑步零穿模', 'NONE')">城市街区奔跑跟拍</button>
                <button class="chip" onclick="usePreset('影棚人物姿态白模：Xbot.glb 与 Michelle.glb 在柔光影棚内自然站立点头交流（agree/idle 动作），35mm 中景缓推，输出纯白 AO 白模与 4D 骨骼轨迹', 'NONE')">影棚双人交流姿态</button>
              </div>
              <div class="chip-row" id="presetChipsScene" style="display:none;">
                <button class="chip" onclick="usePreset('复古贵族书房电影级白模样本：加载复古贵族书房母场景，保持暖调影棚自然光，相机在前半球安全距离围绕桌面国际象棋、罗马雕像与黄铜提灯执行 45 度电影滑轨推镜', 'MASTER_SCENE_GRAND_STUDY')">贵族书房母场景</button>
                <button class="chip" onclick="usePreset('阳光橡木现代客厅电影级白模样本：加载阳光橡木客厅母场景，突出柔和窗光下的布艺沙发、茶几茶具与复古莱卡摄影机，前半球 50 度舒缓电影滑轨推镜', 'MASTER_SCENE_SUNLIT_LOFT')">橡木客厅母场景</button>
                <button class="chip" onclick="usePreset('欧洲街角露天咖啡庭院电影级白模样本：加载露天咖啡庭院母场景，搭配黄金时刻通透天空 HDRI，展现玻璃橱窗立面、露天桌椅与树影纵深，45 度舒缓侧移', 'MASTER_SCENE_CAFE_COURTYARD')">街角咖啡厅母场景</button>
              </div>
              <div class="param-row">
                <span class="node-sync-badge" title="点击顶部集群节点即可切换执行算力">算力 <b id="syncNodeTxt">本地主机</b></span>
                <select id="mTargetNode" style="display:none;"><option value="local">本地主机</option></select>
                <label class="param-pill">画幅<select id="mRes"><option value="640x360">360p 预览</option><option value="1280x720" selected>720p 标准</option><option value="1920x1080">1080p 高清</option></select></label>
                <label class="param-pill">时长<select id="mDur"><option value="2.0" selected>2.0s</option><option value="3.0">3.0s</option><option value="4.0">4.0s</option><option value="5.0">5.0s</option></select></label>
                <label class="param-pill">数量<select id="mCount"><option value="1" selected>1 条</option><option value="2">2 条</option><option value="3">3 条</option><option value="5">5 条</option></select></label>
                <button class="btn btn-sm btn-ghost" onclick="document.getElementById('advParams').classList.toggle('open')">高级参数</button>
              </div>
            </div>
            <div class="adv-params" id="advParams">
              <label class="param-pill">母场景<select id="mMasterScene"><option value="NONE" selected>自由拼装（动捕推荐）</option><option value="AUTO">自动匹配 (.blend)</option></select></label>
              <label class="param-pill">引擎<select id="mEngine"><option value="BLENDER_EEVEE" selected>EEVEE 极速</option><option value="CYCLES">Cycles 光追</option></select></label>
              <label class="param-pill">批次名<input id="mBatch" value="WM_AI_STUDIO" style="width:120px;" /></label>
              <label class="param-pill">天空 HDRI<select id="mHdri"><option value="AUTO" selected>自动匹配资产库</option></select></label>
            </div>
          </div>

          <!-- Mode 2: Direct Real Video-to-Whitebox Replication -->
          <div class="mode-pane" id="paneV2W">
            <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;padding:6px 2px;">
              <input type="file" id="v2wFile" accept=".mp4,.mov,.mkv,.webm" style="font-size:12px;color:var(--text);flex:1;min-width:220px;padding:7px 10px;border:1px dashed var(--border-strong);border-radius:8px;background:var(--surface-2);" />
              <label class="param-pill">帧率<select id="v2wFps"><option value="24" selected>24fps</option><option value="30">30fps</option></select></label>
              <label class="param-pill">截取时长<select id="v2wDur"><option value="3.0">3s</option><option value="5.0" selected>5s</option><option value="8.0">8s</option></select></label>
              <label style="display:inline-flex;align-items:center;gap:5px;font-size:12px;color:var(--text-2);cursor:pointer;white-space:nowrap;"><input type="checkbox" id="v2wCropTop" /> 上下分屏样片（仅取上半实拍）</label>
              <button class="btn btn-primary" id="btnV2W" onclick="launchVideoReplication()"><span data-ic="sparkles"></span>上传并开始反推</button>
            </div>
          </div>
        </div>

        <!-- Sleek 6-Agent Horizontal Stepper -->
        <div class="agent-rail" id="agentStrip"></div>

        <!-- Primary 2-Column Cinema Workspace (Latest Result Preview Left + Live Log Right) -->
        <div class="studio-split">
          <div class="panel">
            <div class="panel-head">
              <span class="panel-title"><span data-ic="film"></span>最新产出速览</span>
              <div style="display:flex;gap:6px;">
                <button class="btn btn-success btn-sm" onclick="goReviewLatest()"><span data-ic="film"></span>进入极速审片 →</button>
                <button class="btn btn-sm" onclick="openJobFile(latestJob,'ai_scene_code.py')"><span data-ic="code"></span>源码</button>
              </div>
            </div>
            <div class="cinema-box">
              <video id="prodVideo" controls autoplay loop muted playsinline preload="metadata"></video>
            </div>
            <div class="seg-bar" id="prodChannels"></div>
            <div class="critic-strip" id="prodCritic"></div>
          </div>

          <div class="panel">
            <div class="panel-head">
              <span class="panel-title"><span data-ic="code"></span>实时任务执行流</span>
              <span id="runTag" style="font-size:11.5px;color:var(--text-3);">就绪</span>
            </div>
            <div class="feed-box" id="agentFeed"></div>
          </div>
        </div>
      </section>

      <!-- ==================== 2. SCREENING ROOM (3-PANE CINEMA WORKSTATION) ==================== -->
      <section id="view-review" class="view">
        <div class="sr-shell" id="srShell">
          <!-- Left Rail: Shot Queue -->
          <div class="sr-queue">
            <div class="sr-q-head">
              <div class="sr-q-title-row">
                <span class="sr-q-title"><span data-ic="film"></span>审片队列</span>
                <div style="display:flex;align-items:center;gap:5px;">
                  <span id="revCounter" class="pill" style="background:var(--accent-soft);color:var(--accent-2);">0 / 0</span>
                  <button class="sr-tbtn" onclick="loadReview(false, true)" title="刷新队列"><span data-ic="refresh"></span></button>
                </div>
              </div>
              <div class="sr-ftabs" id="revFilterTabs">
                <button class="sr-ftab" data-f="NEEDS_REVIEW" onclick="setRevFilter('NEEDS_REVIEW')">待审</button>
                <button class="sr-ftab active" data-f="ALL" onclick="setRevFilter('ALL')">全部</button>
                <button class="sr-ftab" data-f="APPROVED" onclick="setRevFilter('APPROVED')">已通过</button>
                <button class="sr-ftab" data-f="AUTO_QA_FAIL" onclick="setRevFilter('AUTO_QA_FAIL')">未过</button>
              </div>
              <select id="revFilter" style="display:none;" onchange="loadReview(false, true)">
                <option value="NEEDS_REVIEW">待审队列</option>
                <option value="ALL" selected>全部样本</option>
                <option value="AUTO_QA_PASS">仅待人工终审</option>
                <option value="APPROVED">已通过交付</option>
                <option value="AUTO_QA_FAIL">机检未通过</option>
                <option value="PENDING">待执行</option>
                <option value="REJECTED_HUMAN">人工已驳回</option>
              </select>
              <input id="revSearch" class="sr-q-search" placeholder="筛选样本 ID / 标题..." oninput="renderRevQueue()" />
              <div class="sr-q-batch-tag" id="revBatchTag">
                <span id="revBatchTagTxt" style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;"></span>
                <button style="border:none;background:transparent;color:inherit;cursor:pointer;font-weight:700;" onclick="clearRevBatch()">×</button>
              </div>
            </div>
            <div class="sr-q-list" id="revList"></div>
          </div>

          <!-- Center Stage: Cinema Viewport + Wipe/Dual Comparator + Transport + Decision Dock -->
          <div class="sr-stage">
            <div class="sr-stage-top">
              <div class="sr-shot-meta">
                <button class="sr-tbtn" id="btnToggleQueue" onclick="toggleSrQueue()" title="收起/展开左侧样本队列">影院模式</button>
                <span class="sr-shot-title" id="revHeader">加载样本中...</span>
              </div>
              <div class="sr-mode-seg" id="revModeSeg">
                <button class="sr-mode-btn active" data-m="wipe" onclick="setRevViewMode('wipe')">卷帘对比</button>
                <button class="sr-mode-btn" data-m="single" onclick="setRevViewMode('single')">单画幅</button>
                <button class="sr-mode-btn" data-m="dual" onclick="setRevViewMode('dual')">双屏同步</button>
              </div>
            </div>

            <div class="sr-canvas-wrap">
              <div class="sr-viewport mode-wipe" id="revViewport" style="--wipe:50%;">
                <div class="sr-vid-pane sr-vid-base">
                  <span class="sr-corner-lbl sr-lbl-right" id="revLblBase">Target 成片</span>
                  <video id="revVideo" autoplay loop muted playsinline preload="auto"></video>
                </div>
                <div class="sr-vid-pane sr-vid-cmp">
                  <span class="sr-corner-lbl sr-lbl-left" id="revLblCmp">白模 LOD2</span>
                  <video id="revVideoCmp" autoplay loop muted playsinline preload="auto"></video>
                </div>
                <div class="sr-wipe-handle" id="revWipeHandle" title="左右拖动对比 2px 几何重合度">
                  <div class="sr-wipe-knob">◀▶</div>
                </div>
              </div>
              <div class="sr-empty-stage" id="revEmptyStage">
                <div style="font-size:14px;font-weight:600;color:var(--text);">当前筛选下暂无可播放视频</div>
                <div>可切换左侧「全部」查看历史成片，或点击下方「自动修复」重新生成。</div>
              </div>
            </div>

            <div class="sr-transport">
              <button class="sr-tbtn" id="revPlayBtn" onclick="toggleRevPlay()" title="播放/暂停 [Space]">暂停</button>
              <button class="sr-tbtn" onclick="stepRevFrame(-1)" title="后退 1 帧 [ [ ]">-1f</button>
              <button class="sr-tbtn" onclick="stepRevFrame(1)" title="前进 1 帧 [ ] ]">+1f</button>
              <input type="range" id="revScrub" class="sr-scrub" min="0" max="1000" value="0" oninput="scrubRev(this.value)" />
              <span class="sr-tc" id="revTimecode">F 000 / 048 · 0.00s</span>
              <button class="sr-tbtn" id="revSpeedBtn" onclick="cycleRevSpeed()" title="切换倍速">1.0×</button>
            </div>

            <div class="sr-ch-bar">
              <div class="sr-ch-group" id="revChannels"></div>
            </div>

            <div class="sr-dock">
              <div class="sr-dock-row">
                <div class="sr-dock-grp">
                  <button class="btn btn-sm" onclick="stepRev(-1)" title="上一条 [←]">← 上条</button>
                  <button class="btn btn-sm" onclick="stepRev(1)" title="下一条 [→]">下条 →</button>
                </div>
                <div class="sr-dock-grp">
                  <button class="btn btn-success btn-sm" onclick="decide('APPROVED')"><span data-ic="check"></span>通过交付 [A]</button>
                  <select id="rejReason" class="inp" style="width:106px;padding:4.5px 6px;font-size:11px;">
                    <option value="穿模/悬空">穿模 / 悬空</option>
                    <option value="运镜穿墙/遮挡">运镜遮挡</option>
                    <option value="物理运动不自然">运动不自然</option>
                    <option value="光影质感未达标">光影未达标</option>
                  </select>
                  <button class="btn btn-danger btn-sm" onclick="decide('REJECTED_HUMAN')"><span data-ic="x"></span>驳回 [R]</button>
                </div>
              </div>
              <div class="sr-dock-row">
                <div class="sr-dock-grp">
                  <button class="btn btn-sm btn-ghost" id="btnAutoHeal" onclick="runOrHealJob()"><span data-ic="sparkles"></span>自动修复</button>
                  <button class="btn btn-sm btn-ghost" onclick="openJobFile(revCur,'WHITEBOX_ACCEPTANCE_CHECKLIST.md')"><span data-ic="shield"></span>验收清单</button>
                  <button class="btn btn-sm btn-ghost" onclick="openJobFile(revCur,'ai_scene_code.py')"><span data-ic="code"></span>源码</button>
                  <button class="btn btn-sm btn-ghost" onclick="openJobFile(revCur,'description.json')"><span data-ic="tag"></span>标注</button>
                  <button class="btn btn-sm btn-ghost" style="color:var(--red);" onclick="deleteCurrentReviewJob()" title="永久删除该样本"><span data-ic="trash"></span>删除</button>
                </div>
                <span style="font-size:10.5px;color:var(--text-3);white-space:nowrap;">Space 播停 · [ ] 逐帧 · ← → 切条</span>
              </div>
            </div>
          </div>

          <!-- Right Inspector: Score, Specs, 6-Gate QA Matrix, VLM Critic & AI Targeted Revision -->
          <div class="sr-inspector">
            <div class="sr-sec">
              <div class="sr-sec-title"><span>质检裁决</span><span id="revStatusBadge" class="pill">-</span></div>
              <div class="sr-hero-score">
                <div class="sr-score-num" id="revScoreHero">--<small>/ 100</small></div>
                <div style="font-size:11px;color:var(--text-3);text-align:right;" id="revSubMeta">Gemini 3 VLM</div>
              </div>
              <div class="sr-spec-grid" id="revSpecGrid"></div>
            </div>

            <div class="sr-sec">
              <div class="sr-sec-title"><span>6 关量化指标 (G1–G6)</span><span id="revGateSummary" style="color:var(--green);"></span></div>
              <div class="gates-grid" id="revGates"></div>
            </div>

            <div class="sr-sec">
              <div class="sr-sec-title"><span>Gemini 3 视觉审片意见</span></div>
              <div id="revCritic"></div>
            </div>

            <div class="sr-sec">
              <div class="sr-sec-title"><span>AI 定向重改（Agent 3）</span></div>
              <textarea id="reviseNote" class="sr-revise-area" placeholder="输入具体修改意见（如：相机后退 0.6 米、调整桌面台灯光色偏暖、消除背景穿模），一键交由 Agent 3 重写重渲..."></textarea>
              <button class="btn btn-primary btn-sm" style="width:100%;" onclick="submitRevision()"><span data-ic="sparkles"></span>派发 Agent 3 定向重渲</button>
            </div>
          </div>
        </div>
      </section>

      <!-- ==================== 3. ASSET LIBRARY ==================== -->
      <section id="view-assets" class="view">
        <div class="view-bar">
          <div>
            <h2>3D 资产与母场景库</h2>
            <p>直连 Poly Haven 1,522+ 官方 CC0 扫描级模型与 HDRI，支持一键按领域扩充、云端同步及自定义模型直传。</p>
          </div>
          <div style="display:flex;gap:10px;align-items:center;">
            <label style="display:inline-flex;align-items:center;gap:6px;font-size:12px;color:var(--text-2);cursor:pointer;">
              <input type="checkbox" id="phSyncRemotes" checked /> 同步到在线 Colab GPU
            </label>
            <select id="phRes" class="inp" style="width:104px;padding:5px 8px;font-size:12px;">
              <option value="1k" selected>1K 极速</option>
              <option value="2k">2K 高清</option>
            </select>
          </div>
        </div>

        <div class="panel" style="margin-bottom:14px;">
          <div class="panel-head">
            <span class="panel-title"><span data-ic="sparkles"></span>Poly Haven 官方 CC0 扩展商店</span>
            <span id="phCatalogMeta" style="font-size:11.5px;color:var(--text-3);">加载中...</span>
          </div>

          <div class="pack-grid">
            <div class="pack-card">
              <div><div class="pack-t">工业车间与机械道具包</div><div class="pack-d">6 PBR 模型 + 2 工业 HDRI</div></div>
              <button class="btn btn-primary btn-sm" onclick="installScenePack('industrial', this)"><span data-ic="download"></span>一键扩充</button>
            </div>
            <div class="pack-card">
              <div><div class="pack-t">现代室内与家居软装包</div><div class="pack-d">6 家具灯具 + 2 室内 HDRI</div></div>
              <button class="btn btn-primary btn-sm" onclick="installScenePack('interior', this)"><span data-ic="download"></span>一键扩充</button>
            </div>
            <div class="pack-card">
              <div><div class="pack-t">城市街景与户外设施包</div><div class="pack-d">6 街道设施 + 2 城市 HDRI</div></div>
              <button class="btn btn-primary btn-sm" onclick="installScenePack('outdoor_urban', this)"><span data-ic="download"></span>一键扩充</button>
            </div>
            <div class="pack-card">
              <div><div class="pack-t">自然生态与岩石植物包</div><div class="pack-d">6 植物岩石 + 2 自然 HDRI</div></div>
              <button class="btn btn-primary btn-sm" onclick="installScenePack('nature', this)"><span data-ic="download"></span>一键扩充</button>
            </div>
          </div>

          <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:10px;">
            <div class="seg-bar" style="margin:0;width:auto;flex-wrap:nowrap;">
              <button class="seg-btn active" style="white-space:nowrap;flex:none;" id="phTabModels" onclick="switchPhType('models')">3D PBR 模型</button>
              <button class="seg-btn" style="white-space:nowrap;flex:none;" id="phTabHdris" onclick="switchPhType('hdris')">真实天空球 HDRI</button>
            </div>
            <input id="phQuery" class="inp" style="flex:1;min-width:190px;" placeholder="搜索英文关键词（chair / table / industrial / lamp / plant / street）" onkeydown="if(event.key==='Enter') loadPolyhavenStore()" />
            <button class="btn btn-sm" onclick="loadPolyhavenStore()">搜索</button>
            <button class="btn btn-primary btn-sm" id="btnBatchPH" onclick="installVisiblePHBatch()"><span data-ic="download"></span>批量入库前 6 项</button>
          </div>
          <div class="chip-row" id="phCatChips" style="margin-bottom:8px;"></div>
          <div class="store-grid" id="phStoreGrid"></div>
        </div>

        <div class="panel" style="margin-bottom:14px;">
          <div class="panel-head">
            <span class="panel-title"><span data-ic="folder"></span>本地扫盘与自定义模型直传</span>
            <span style="font-size:11.5px;color:var(--text-3);">支持 .glb / .gltf / .fbx / .obj / .blend / .hdr / .exr</span>
          </div>
          <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:10px;">
            <input id="scanDir" class="inp" style="flex:1;min-width:240px;" value="./assets" placeholder="本地 3D 资产目录绝对路径" />
            <select id="scanLic" class="inp" style="width:175px;">
              <option value="CC0">CC0 公共领域</option>
              <option value="CUSTOM_OWNED">CUSTOM_OWNED 原创</option>
              <option value="COMMERCIAL_TRAIN_LICENSED">商用训练授权</option>
            </select>
            <button class="btn btn-sm" onclick="scanLocalAssets()"><span data-ic="folder"></span>扫描入库</button>
          </div>
          <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;padding-top:10px;border-top:1px solid var(--border);">
            <input type="file" id="customAssetFile" accept=".glb,.gltf,.fbx,.obj,.blend,.hdr,.exr" style="font-size:12px;color:var(--text-2);" />
            <select id="uploadLic" class="inp" style="width:198px;">
              <option value="CUSTOM_OWNED">CUSTOM_OWNED 原创</option>
              <option value="CC0">CC0 公共领域</option>
              <option value="COMMERCIAL_TRAIN_LICENSED">商用训练授权</option>
            </select>
            <button class="btn btn-primary btn-sm" id="btnUploadAsset" onclick="uploadCustomAsset()"><span data-ic="download"></span>上传并入库</button>
          </div>
        </div>

        <div class="panel">
          <div class="panel-head">
            <span class="panel-title"><span data-ic="shield"></span>已入库合规资产台账</span>
            <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
              <input id="assetSearchInp" class="inp" style="width:190px;padding:5px 9px;font-size:12px;" placeholder="筛选资产 ID / 名称..." oninput="renderAssetsTable()" />
              <select id="assetCatFilter" class="inp" style="width:136px;padding:5px 8px;font-size:12px;" onchange="renderAssetsTable()">
                <option value="ALL">全部分类</option>
                <option value="3d_scene">母场景 (.blend)</option>
                <option value="3d_model">3D 模型</option>
                <option value="hdri_sky">HDRI 天空球</option>
              </select>
              <span id="assetTotalBadge" class="pill" style="background:var(--accent-soft);color:var(--accent-2);">0 项</span>
            </div>
          </div>
          <div class="table-wrap"><table class="fixed-tbl">
            <colgroup>
              <col style="width:22%;" />
              <col style="width:18%;" />
              <col style="width:10%;" />
              <col style="width:34%;" />
              <col style="width:16%;" />
            </colgroup>
            <thead><tr><th>资产 ID</th><th>名称</th><th>分类</th><th>路径 / 健康度</th><th>授权 / 操作</th></tr></thead>
            <tbody id="assetTbody"></tbody>
          </table></div>
        </div>
      </section>

      <!-- ==================== 4. DELIVERY CENTER ==================== -->
      <section id="view-batches" class="view">
        <div class="view-bar">
          <div>
            <h2>批次队列与商业交付中心</h2>
            <p>管理所有真实生产批次，一键清理废片，并打包带 SHA-256 校验与 SLA 报告的客户交付 ZIP。</p>
          </div>
          <div style="display:flex;gap:8px;">
            <button class="btn btn-sm btn-danger" onclick="purgeWasteJobs()"><span data-ic="trash"></span>清理驳回/失败废片</button>
            <button class="btn btn-primary btn-sm" onclick="exportBatch('')"><span data-ic="download"></span>导出全部已通过样本</button>
          </div>
        </div>

        <div class="panel" style="margin-bottom:14px;">
          <div class="panel-head"><span class="panel-title"><span data-ic="layers"></span>真实生产批次总览</span></div>
          <div class="table-wrap"><table>
            <thead><tr><th>批次名称</th><th>总样本</th><th>待执行</th><th>待审</th><th>已通过</th><th>未过/驳回</th><th>操作</th></tr></thead>
            <tbody id="batchTbody"></tbody>
          </table></div>
        </div>

        <div class="panel">
          <div class="panel-head"><span class="panel-title"><span data-ic="download"></span>客户交付包（含 manifest.csv + QA 报告 + SHA-256 + SLA 验收单）</span></div>
          <div class="table-wrap"><table>
            <thead><tr><th>交付包文件名</th><th>体积</th><th>生成时间</th><th>下载</th></tr></thead>
            <tbody id="exportTbody"></tbody>
          </table></div>
        </div>
      </section>
    </main>
  </div>
</div>

<!-- Sheet Modal -->
<div class="sheet-bg" id="sheetBg" onclick="if(event.target===this) closeSheet()">
  <div class="sheet">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
      <h3 id="sheetTitle" style="margin:0;font-size:15px;font-weight:700;">详情</h3>
      <button class="btn btn-sm" onclick="closeSheet()"><span data-ic="x"></span>关闭</button>
    </div>
    <div id="sheetBody"></div>
  </div>
</div>

<div id="toast"></div>

<script>
const ICONS = {
  prism: '<svg class="ic ic-lg" viewBox="0 0 24 24"><path d="M12 3L3 8v8l9 5 9-5V8l-9-5z"/><path d="M3 8l9 5 9-5"/><path d="M12 13v8"/></svg>',
  sparkles: '<svg class="ic" viewBox="0 0 24 24"><path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8L12 3z"/><path d="M19 3v4M17 5h4"/></svg>',
  film: '<svg class="ic" viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="M7 5v14M17 5v14M3 10h4M17 10h4M3 14h4M17 14h4"/></svg>',
  cube: '<svg class="ic" viewBox="0 0 24 24"><path d="M12 3l8 4.5v9L12 21l-8-4.5v-9L12 3z"/><path d="M12 12l8-4.5M12 12v9M12 12L4 7.5"/></svg>',
  layers: '<svg class="ic" viewBox="0 0 24 24"><path d="M12 3l9 4.5-9 4.5-9-4.5L12 3z"/><path d="M3 12l9 4.5 9-4.5"/><path d="M3 16.5L12 21l9-4.5"/></svg>',
  shield: '<svg class="ic" viewBox="0 0 24 24"><path d="M12 3l7 3v5c0 4.5-3 8.3-7 10-4-1.7-7-5.5-7-10V6l7-3z"/><path d="M9 12l2 2 4-4"/></svg>',
  code: '<svg class="ic" viewBox="0 0 24 24"><path d="M8 9l-4 3 4 3"/><path d="M16 9l4 3-4 3"/><path d="M13.5 6l-3 12"/></svg>',
  camera: '<svg class="ic" viewBox="0 0 24 24"><rect x="3" y="7" width="14" height="10" rx="2"/><path d="M17 10l4-2v8l-4-2"/></svg>',
  eye: '<svg class="ic" viewBox="0 0 24 24"><path d="M2 12s3.8-6 10-6 10 6 10 6-3.8 6-10 6-10-6-10-6z"/><circle cx="12" cy="12" r="2.8"/></svg>',
  tag: '<svg class="ic" viewBox="0 0 24 24"><path d="M4 7V4h3l11 11-3 3L4 7z"/><circle cx="8" cy="8" r="1"/></svg>',
  play: '<svg class="ic ic-sm" viewBox="0 0 24 24"><polygon points="6,4 20,12 6,20" fill="currentColor" stroke="none"/></svg>',
  stop: '<svg class="ic ic-sm" viewBox="0 0 24 24"><rect x="6" y="6" width="12" height="12" rx="2" fill="currentColor" stroke="none"/></svg>',
  check: '<svg class="ic ic-sm" viewBox="0 0 24 24"><path d="M5 13l4 4L19 7"/></svg>',
  x: '<svg class="ic ic-sm" viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></svg>',
  refresh: '<svg class="ic ic-sm" viewBox="0 0 24 24"><path d="M20 12a8 8 0 1 1-2.3-5.6"/><path d="M20 4v5h-5"/></svg>',
  sliders: '<svg class="ic ic-sm" viewBox="0 0 24 24"><path d="M4 7h16M4 17h16"/><circle cx="9" cy="7" r="2" fill="var(--surface)"/><circle cx="15" cy="17" r="2" fill="var(--surface)"/></svg>',
  folder: '<svg class="ic ic-sm" viewBox="0 0 24 24"><path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7z"/></svg>',
  download: '<svg class="ic ic-sm" viewBox="0 0 24 24"><path d="M12 4v11"/><path d="M8 11l4 4 4-4"/><path d="M4 19h16"/></svg>',
  trash: '<svg class="ic ic-sm" viewBox="0 0 24 24"><path d="M4 7h16M9 7V4h6v3M7 7l1 13h8l1-13"/></svg>',
  moon: '<svg class="ic ic-sm" viewBox="0 0 24 24"><path d="M19 14.5A7.5 7.5 0 0 1 9.5 5a7.5 7.5 0 1 0 9.5 9.5z"/></svg>',
  sun: '<svg class="ic ic-sm" viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>',
};

const AGENT_ICONS = {
  director_agent: 'sparkles',
  compliance_agent: 'shield',
  scene_coder_agent: 'code',
  render_4d_agent: 'camera',
  vlm_critic_agent: 'eye',
  annotator_agent: 'tag',
};

const AGENT_SHORT_NAMES = {
  director_agent: '总导演规划',
  compliance_agent: '资产与版权',
  scene_coder_agent: 'Blender 造景',
  render_4d_agent: '4D 多通道渲染',
  vlm_critic_agent: 'VLM 视觉审片',
  annotator_agent: '双语数据标注',
};

const CH_NAMES = {
  'compare_pair_vertical.mp4': '上下对比(语义)',
  'semantic_proxy.mp4': '语义分色白模',
  'target.mp4': 'Target / 原片',
  'clay_lod2.mp4': '纯白白模',
  'compare_clay_vertical.mp4': '上下对比(纯白)',
  'compare_hud_vertical.mp4': '4联 HUD',
  'clay_lod0_box.mp4': '粗白模',
  'aux_depth.mp4': '深度',
  'aux_normal.mp4': '法线',
};

function mountIcons() {
  document.getElementById('brandLogo').innerHTML = ICONS.prism;
  document.querySelectorAll('[data-ic]').forEach(el => {
    el.innerHTML = ICONS[el.getAttribute('data-ic')] || '';
  });
}

let hubState = null;
let clusterState = null;
let selectedNodeId = 'local';
let latestJob = null;
let prodCh = 'target.mp4';
let revJobs = [];
let revVisibleJobs = [];
let revCur = null;
let revIdx = 0;
let revBatchFilter = '';
let revCh = 'target.mp4';
let revCmpCh = 'semantic_proxy.mp4';
let revViewMode = 'wipe'; // 'wipe' | 'single' | 'dual'
let revSpeed = 1.0;
let lastEvKey = '';

function esc(s) { return String(s || '').replace(/[&<>]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;'}[c])); }
function toast(msg) {
  const t = document.getElementById('toast');
  t.textContent = msg; t.style.display = 'block';
  clearTimeout(t._tm); t._tm = setTimeout(() => t.style.display = 'none', 3600);
}

function toggleTheme() {
  const isLight = document.body.classList.toggle('light');
  localStorage.setItem('aura_theme_v2', isLight ? 'light' : 'dark');
  document.getElementById('themeBtn').innerHTML = isLight ? (ICONS.moon + '深色') : (ICONS.sun + '浅色');
}

function toggleHwDrawer() {
  document.getElementById('hwDrawer').classList.toggle('open');
}

let activeViewId = 'prod';
let _revRafId = 0;

function setProdMode(mode) {
  document.querySelectorAll('#prodModeCards .mode-card').forEach(c => c.classList.toggle('active', c.dataset.pm === mode));
  const panePrompt = document.getElementById('panePrompt');
  const paneV2W = document.getElementById('paneV2W');
  const cMocap = document.getElementById('presetChipsMocap');
  const cScene = document.getElementById('presetChipsScene');
  if (mode === 'v2w') {
    panePrompt?.classList.remove('active');
    paneV2W?.classList.add('active');
  } else {
    paneV2W?.classList.remove('active');
    panePrompt?.classList.add('active');
    if (cMocap) cMocap.style.display = mode === 'mocap' ? 'flex' : 'none';
    if (cScene) cScene.style.display = mode === 'scene' ? 'flex' : 'none';
    const ms = document.getElementById('mMasterScene');
    if (ms) ms.value = mode === 'mocap' ? 'NONE' : 'AUTO';
  }
}

function goReviewLatest() {
  const navBtn = document.querySelectorAll('.nav-btn')[1];
  switchView('review', navBtn, false);
}

function switchView(id, btn, keepBatchFilter = false) {
  activeViewId = id;
  document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));
  document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
  document.getElementById('view-' + id).classList.add('active');
  if (btn) btn.classList.add('active');
  const pv = document.getElementById('prodVideo');
  const rv = document.getElementById('revVideo');
  const rvc = document.getElementById('revVideoCmp');
  if (pv) { if (id === 'prod' && pv.src) pv.play().catch(()=>{}); else pv.pause(); }
  if (id !== 'review') {
    if (_revRafId) { cancelAnimationFrame(_revRafId); _revRafId = 0; }
    if (rv) rv.pause();
    if (rvc) rvc.pause();
  }
  if (id === 'review') { if (!keepBatchFilter) revBatchFilter = ''; loadReview(true, false); }
  if (id === 'assets') loadAssets();
  if (id === 'batches') loadBatchesAndExports();
}

function usePreset(text, masterId) {
  document.getElementById('missionBrief').value = text;
  if (masterId) {
    const ms = document.getElementById('mMasterScene');
    if (ms && Array.from(ms.options).some(o => o.value === masterId)) ms.value = masterId;
  }
  document.getElementById('missionBrief').focus();
}

function selectNode(nid) {
  selectedNodeId = nid;
  lastEvKey = '';
  const sel = document.getElementById('mTargetNode');
  if (sel && Array.from(sel.options).some(o => o.value === nid)) {
    sel.value = nid;
    const node = (clusterState?.nodes || []).find(n => n.node_id === nid);
    const eng = document.getElementById('mEngine');
    if (eng && node?.telemetry?.default_engine) eng.value = node.telemetry.default_engine;
    const stxt = document.getElementById('syncNodeTxt');
    if (stxt && node) stxt.textContent = node.is_local ? '本地主机' : node.name.replace(/^Colab\s*·\s*/,'Colab ');
  }
  pollAll(true);
}

function openAddNodeModal() {
  document.getElementById('sheetTitle').textContent = '接入 Colab / 云端 GPU 算力节点';
  document.getElementById('sheetBody').innerHTML = `
    <div style="font-size:12.5px;color:var(--text-2);line-height:1.65;margin-bottom:14px;">
      在 Google Colab 运行 <b>Cell 5（总控联机）</b>，复制输出的 1 行配对码贴入下方即可。<br>
      接入后自动同步 Gemini API Key、每 2 秒监控云端 GPU / 显存 / 温度 / 逐帧进度，并支持一键拉取云端成片到本地 SSD。
    </div>
    <label class="fld">Colab 一键配对码（推荐）或远程节点 URL</label>
    <input id="nodePairInp" class="inp" style="width:100%;margin-bottom:12px;" placeholder="粘贴 AURA_NODE::https://xxxx.trycloudflare.com::aura_wk_xxxx" />
    <label class="fld">自定义节点名称（可选，留空自动识别 GPU 型号）</label>
    <input id="nodeNameInp" class="inp" style="width:100%;margin-bottom:16px;" placeholder="例如：Colab Pro+ L4 / A100" />
    <div style="display:flex;justify-content:flex-end;gap:8px;">
      <button class="btn" onclick="closeSheet()">取消</button>
      <button class="btn btn-primary" id="btnBindNode" onclick="submitAddNode()">测速并接入集群</button>
    </div>
  `;
  document.getElementById('sheetBg').classList.add('open');
  setTimeout(() => document.getElementById('nodePairInp')?.focus(), 50);
}

async function submitAddNode() {
  const pairing_code = document.getElementById('nodePairInp').value.trim();
  const name = document.getElementById('nodeNameInp').value.trim();
  if (!pairing_code) return toast('请粘贴 Colab 配对码或节点 URL');
  const btn = document.getElementById('btnBindNode');
  btn.disabled = true; btn.textContent = '测速并同步密钥...';
  try {
    const res = await (await fetch('/api/cluster/add', {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({pairing_code, name}),
    })).json();
    if (!res.ok) {
      toast(res.error || '接入失败');
      btn.disabled = false; btn.textContent = '测速并接入集群';
      return;
    }
    closeSheet();
    selectedNodeId = res.node_id;
    toast(`已接入 ${res.name}（${res.latency_ms}ms${res.key_synced ? ' · Key 已同步' : ''}）`);
    pollAll();
  } catch (e) {
    toast('请求失败：' + e.message);
    btn.disabled = false; btn.textContent = '测速并接入集群';
  }
}

async function removeNode(nid, evt) {
  if (evt) evt.stopPropagation();
  if (!confirm('确认从集群中移除该远程算力节点？')) return;
  await fetch('/api/cluster/remove', {
    method: 'POST', headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({node_id: nid}),
  });
  if (selectedNodeId === nid) selectedNodeId = 'local';
  toast('已移除远程节点');
  pollAll();
}

async function pullRemoteJob(nid, batch, jobId, evt) {
  if (evt) evt.stopPropagation();
  toast(`正在拉取 ${jobId}（6 通道 + 4D 轨迹 + .blend）到本地 SSD...`);
  const res = await (await fetch('/api/cluster/pull_job', {
    method: 'POST', headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({node_id: nid, batch_name: batch, job_id: jobId}),
  })).json();
  if (res.ok) {
    toast(`拉取完成：${res.job_id}（${res.size_mb} MB）已存入本地并入库审片室`);
    latestJob = null;
    pollAll();
  } else {
    toast(res.error || '拉取失败');
  }
}

function renderClusterBar(cl) {
  clusterState = cl;
  const nodes = cl.nodes || [];
  if (!nodes.some(n => n.node_id === selectedNodeId)) selectedNodeId = 'local';

  // Sync Target Node dropdown cleanly
  const sel = document.getElementById('mTargetNode');
  if (sel) {
    const prev = sel.value;
    const opts = [];
    if (nodes.length > 1) opts.push(['auto', '自动调度 (云端优先)']);
    nodes.forEach(n => {
      const st = !n.online ? '离线' : ((n.agents?.running) ? '忙' : '空闲');
      const shortName = n.name.replace(/^本地主机\s*·\s*/, '');
      opts.push([n.node_id, `${shortName} (${st})`]);
    });
    const sig = opts.map(o => o.join('=')).join('|');
    if (sel.dataset.sig !== sig) {
      sel.dataset.sig = sig;
      sel.innerHTML = opts.map(([v, l]) => `<option value="${esc(v)}">${esc(l)}</option>`).join('');
      if (opts.some(([v]) => v === prev)) sel.value = prev;
    }
  }

  document.getElementById('clusterBar').innerHTML = nodes.map(n => {
    const t = n.telemetry || {};
    const ag = n.agents || {};
    const isSel = n.node_id === selectedNodeId;
    const dotCls = !n.online ? 'off' : ((ag.running || t.blender_active) ? 'busy' : '');
    const meta = !n.online ? '离线' : (t.blender_active ? `渲染中 ${t.blender_workers[0].elapsed}` : (ag.running ? '执行中' : (n.is_local ? '本机' : `${n.latency_ms}ms`)));
    return `<button class="node-pill ${isSel ? 'selected' : ''} ${!n.online ? 'offline' : ''}" onclick="selectNode('${esc(n.node_id)}')">
      <span class="dot ${dotCls}"></span>
      <span>${esc(n.name.replace(/^本地主机\s*·\s*/, ''))}</span>
      <span class="tag">${esc(meta)}</span>
    </button>`;
  }).join('');
}

let _clusterInFlight = false;
async function pollCluster() {
  if (_clusterInFlight) return;
  _clusterInFlight = true;
  try {
    const cl = await fetch('/api/cluster/status').then(r => r.json());
    if (cl) {
      renderClusterBar(cl);
      if (hubState && window._lastOv && window._lastHw) {
        renderWorkspaceState(hubState, window._lastOv, window._lastHw, cl);
      }
    }
  } catch (e) {} finally {
    _clusterInFlight = false;
  }
}

let _lastPollTs = 0;
async function pollAll(force = false) {
  const now = Date.now();
  // While user is reviewing video in Screening Room, throttle background polling to 8s so video stays 60fps butter-smooth!
  if (!force && activeViewId === 'review' && (now - _lastPollTs) < 8000) return;
  _lastPollTs = now;
  const [hub, ov, hw] = await Promise.all([
    fetch('/api/agents/state').then(r => r.json()),
    fetch('/api/overview').then(r => r.json()),
    fetch('/api/telemetry').then(r => r.json()),
  ]);
  hubState = hub;
  window._lastOv = ov;
  window._lastHw = hw;
  if (!clusterState) {
    renderClusterBar({nodes: [{node_id:'local', name: hw.chip || 'Apple M4', is_local:true, online:true, telemetry: hw, agents: hub}]});
  }
  renderWorkspaceState(hub, ov, hw, clusterState);
  if (force || activeViewId !== 'review') pollCluster();
}

function renderWorkspaceState(hub, ov, hw, cl) {

  const activeNode = (cl?.nodes || []).find(n => n.node_id === selectedNodeId && n.online && n.telemetry) || null;
  const viewHw = activeNode ? activeNode.telemetry : hw;
  const viewHub = (activeNode && !activeNode.is_local && activeNode.agents) ? activeNode.agents : hub;
  const isRemoteView = !!(activeNode && !activeNode.is_local);
  const gpu = viewHw.gpu || null;

  // Sidebar live telemetry & AI status
  const ai = hub.ai_status;
  const anyRunning = hub.running || (cl?.nodes || []).some(n => !n.is_local && n.online && n.agents?.running);
  document.getElementById('aiDot').className = 'dot ' + (!ai.connected ? 'off' : (anyRunning ? 'busy' : ''));
  document.getElementById('aiModelShort').textContent = ai.model.replace('-preview', '');
  document.getElementById('aiStatusTxt').textContent = !ai.connected ? '未配置' : (anyRunning ? '运行中' : '在线');
  document.getElementById('aiStatusTxt').style.color = !ai.connected ? 'var(--red)' : (anyRunning ? 'var(--accent-2)' : 'var(--green)');
  document.getElementById('hwChip').textContent = gpu ? gpu.name : viewHw.chip;
  document.getElementById('hwMem').textContent = gpu && gpu.vram_total_mb
    ? `${gpu.vram_used_gb}/${gpu.vram_total_gb}G · ${viewHw.ram_used_gb}/${viewHw.ram_total_gb}G`
    : `${viewHw.ram_used_gb}/${viewHw.ram_total_gb} GB`;
  document.getElementById('hwGpuState').textContent = viewHw.blender_active
    ? `渲染 ${viewHw.blender_workers[0].elapsed}`
    : (gpu && gpu.util_pct !== null ? `GPU ${gpu.util_pct}% · ${gpu.temp_c}°C` : `负载 ${viewHw.load_1m}`);
  document.getElementById('hwDisk').textContent = `${viewHw.disk_free_gb} GB`;

  // Topbar Compact Telemetry Pill
  const w0 = (viewHw.blender_workers && viewHw.blender_workers.length) ? viewHw.blender_workers[0] : null;
  const gpuStat = gpu && gpu.util_pct !== null ? `GPU <b>${gpu.util_pct}%</b> · ${gpu.temp_c}°C` : `内存 <b>${viewHw.ram_pct ?? 0}%</b>`;
  const procStat = w0 ? `<span style="color:var(--green);">Blender ${w0.elapsed}</span>` : `${esc((viewHw.blender_version || 'Blender').replace('Blender ', 'B'))} · ${esc(viewHw.default_engine === 'CYCLES' ? 'Cycles' : 'EEVEE')}`;
  document.getElementById('teleSummaryTxt').innerHTML = `${gpuStat} <span style="opacity:.35;">|</span> ${procStat} <span style="opacity:.35;">|</span> 磁盘 <b>${viewHw.disk_free_gb}G</b>`;

  // Collapsible Hardware Drawer Details
  const barCls = p => (p >= 85 ? 'hot' : (p >= 65 ? 'warn' : 'ok'));
  const gpuPct = gpu ? (gpu.util_pct !== null ? gpu.util_pct : gpu.vram_pct) : 0;
  const gpuSubL = gpu && gpu.vram_total_mb ? `${gpu.vram_used_mb}/${gpu.vram_total_mb} MiB` : `统一内存 ${viewHw.ram_used_gb}/${viewHw.ram_total_gb}G`;
  const gpuSubR = gpu && gpu.temp_c !== null ? `${gpu.temp_c}°C · ${gpu.power_w}W` : (gpu ? gpu.backend : 'CPU');
  document.getElementById('hwDrawerGrid').innerHTML = `
    <div class="hw-tile">
      <div class="hw-tile-top"><span>GPU 算力与显存</span><span>${gpu && gpu.util_pct !== null ? gpu.util_pct + '%' : (gpu ? gpu.vram_pct + '%' : '-')}</span></div>
      <div class="hw-tile-main">${esc(gpu ? gpu.name : viewHw.chip)}</div>
      <div class="bar"><i class="${barCls(gpu?.vram_pct || gpuPct)}" style="width:${Math.max(2, gpu?.vram_pct || gpuPct)}%"></i></div>
      <div class="hw-tile-sub"><span>${esc(gpuSubL)}</span><span>${esc(gpuSubR)}</span></div>
    </div>
    <div class="hw-tile">
      <div class="hw-tile-top"><span>CPU 与系统内存</span><span>${viewHw.ram_pct ?? 0}%</span></div>
      <div class="hw-tile-main">${esc((viewHw.cpu_model || viewHw.chip) + ' · ' + (viewHw.cpu_cores || '-') + '核')}</div>
      <div class="bar"><i class="${barCls(viewHw.ram_pct || 0)}" style="width:${Math.max(2, viewHw.ram_pct || 0)}%"></i></div>
      <div class="hw-tile-sub"><span>${viewHw.ram_used_gb}/${viewHw.ram_total_gb} GB</span><span>负载 ${viewHw.load_1m}</span></div>
    </div>
    <div class="hw-tile">
      <div class="hw-tile-top"><span>渲染引擎与进程</span><span>${viewHw.blender_active ? 'ACTIVE' : 'READY'}</span></div>
      <div class="hw-tile-main">${esc(viewHw.blender_version || 'Blender')} · ${esc(viewHw.default_engine || 'EEVEE')}</div>
      <div class="bar"><i class="${viewHw.blender_active ? 'ok' : ''}" style="width:${viewHw.blender_active ? 72 : 4}%"></i></div>
      <div class="hw-tile-sub"><span>${w0 ? 'PID ' + w0.pid + ' · CPU ' + w0.cpu_pct + '%' : '渲染进程待命'}</span><span>${w0 ? w0.elapsed : viewHw.server_time}</span></div>
    </div>
    <div class="hw-tile">
      <div class="hw-tile-top"><span>工作区存储</span><span>${viewHw.disk_pct ?? 0}%</span></div>
      <div class="hw-tile-main">可用 ${viewHw.disk_free_gb} / ${viewHw.disk_total_gb} GB</div>
      <div class="bar"><i class="${barCls(viewHw.disk_pct || 0)}" style="width:${Math.max(2, viewHw.disk_pct || 0)}%"></i></div>
      <div class="hw-tile-sub"><span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">${esc(viewHw.output_dir || '-')}</span></div>
    </div>
  `;
  const remoteActions = (cl?.nodes || []).filter(n => !n.is_local).map(n => {
    const lj = n.agents?.latest_job;
    return `<span style="display:inline-flex;align-items:center;gap:6px;">
      <b>${esc(n.name)}</b> (${n.online ? '在线' : '离线'})
      ${lj && n.online ? `<button class="btn btn-sm" onclick="pullRemoteJob('${esc(n.node_id)}','${esc(lj.batch_name)}','${esc(lj.job_id)}',event)">${ICONS.download}拉取 ${esc(lj.job_id)}</button>` : ''}
      ${n.agents?.running ? `<button class="btn btn-danger btn-sm" onclick="stopNode('${esc(n.node_id)}')">中止云端</button>` : ''}
      <button class="btn btn-sm" onclick="removeNode('${esc(n.node_id)}',event)">移除</button>
    </span>`;
  }).join(' ');
  document.getElementById('hwDrawerMeta').innerHTML = `
    <span>节点 ${esc(viewHw.hostname || '-')} · ${esc(viewHw.env_label || viewHw.os_name)} · 心跳 ${esc(viewHw.server_time || '-')}</span>
    <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">${remoteActions || '<span>当前仅本机节点在线，点右上角可随时接入 Colab / 云端 GPU</span>'}</div>
  `;

  // Live Frame-by-Frame Render Progress Ribbon
  const ribbon = document.getElementById('progRibbon');
  if (viewHub.render_progress) {
    const rp = viewHub.render_progress;
    const eta = rp.eta_sec != null ? `剩余约 ${Math.max(1, Math.round(rp.eta_sec))}s` : '估算耗时中';
    ribbon.className = 'prog-ribbon active';
    ribbon.innerHTML = `
      <div class="prog-ribbon-top">
        <span>实时逐帧渲染 · Pass ${rp.pass_index}/${rp.total_passes} ${esc(rp.pass_name)}（第 ${rp.frame}/${rp.total_frames} 帧）</span>
        <span>${rp.overall_pct}% · 已耗 ${rp.elapsed_sec}s · ${eta}</span>
      </div>
      <div class="bar" style="margin:0;height:5px;"><i style="width:${Math.max(2, rp.overall_pct)}%;"></i></div>
    `;
  } else {
    ribbon.className = 'prog-ribbon';
    ribbon.innerHTML = '';
  }

  // Auto-init server ASSETS_DIR and default engine once
  if (!window._scanDirInit && ov.assets_dir) {
    window._scanDirInit = true;
    const sd = document.getElementById('scanDir');
    if (sd && (sd.value === './assets' || !sd.value)) sd.value = ov.assets_dir;
  }
  if (!window._auraEngineSynced && viewHw.default_engine) {
    window._auraEngineSynced = true;
    const engSel = document.getElementById('mEngine');
    if (engSel && viewHw.default_engine === 'CYCLES') engSel.value = 'CYCLES';
  }

  // Nav pills
  const c = ov.stats.counts || {};
  document.getElementById('pillActive').textContent = anyRunning ? '运行中' : '待命';
  document.getElementById('pillReview').textContent = (c.AUTO_QA_PASS || 0) + (c.AUTO_QA_FAIL || 0);
  document.getElementById('pillAssets').textContent = ov.asset_count;
  document.getElementById('pillApproved').textContent = c.APPROVED || 0;

  // Compact Metrics Bar
  document.getElementById('kpiStrip').innerHTML = [
    ['本地入库', ov.stats.total],
    ['已通过交付', c.APPROVED || 0],
    ['待人工处理', (c.AUTO_QA_PASS || 0) + (c.AUTO_QA_FAIL || 0)],
    ['QA 良率', ov.stats.auto_qa_yield_pct + '%'],
    ['单条均耗', ov.stats.avg_render_sec + 's'],
  ].map(([l, v]) => `<div class="metric-cell"><span class="lbl">${l}</span><span class="val">${v}</span></div>`).join('');

  // Launch / Stop Buttons (synced cleanly with top Cluster Bar!)
  const targetVal = document.getElementById('mTargetNode')?.value || selectedNodeId || 'local';
  const targetNodeObj = (cl?.nodes || []).find(n => n.node_id === targetVal);
  const targetBusy = targetNodeObj ? !!(targetNodeObj.agents?.running) : false;
  const shortNodeName = targetVal === 'auto' ? '自动调度' : (targetNodeObj && !targetNodeObj.is_local ? targetNodeObj.name.replace(/^Colab\s*·\s*/,'Colab ') : '本地主机');
  const syncNodeEl = document.getElementById('syncNodeTxt');
  if (syncNodeEl) syncNodeEl.textContent = shortNodeName + (targetBusy ? ' (渲染中)' : ' · 就绪');
  const targetLbl = targetVal === 'auto' ? '自动调度生产' : `在${shortNodeName}开始生产`;
  document.getElementById('btnLaunch').disabled = targetBusy;
  document.getElementById('btnLaunch').innerHTML = ICONS.play + (targetBusy ? '执行中...' : targetLbl);
  document.getElementById('btnStop').style.display = viewHub.running ? 'inline-flex' : 'none';
  document.getElementById('runTag').textContent = isRemoteView ? `实时同步自 ${activeNode.name}` : '本地实时流';
  // When user is actively watching video in Screening Room, skip unnecessary hidden prod-page DOM updates
  if (activeViewId === 'review') return;

  // Sleek 6-Agent Horizontal Pipeline Rail
  const stText = { IDLE:'待命', WORKING:'运行', HEALING:'自愈', PASS:'完成', ERROR:'异常' };
  const agMeta = viewHub.agents_meta?.length ? viewHub.agents_meta : hub.agents_meta;
  document.getElementById('agentStrip').innerHTML = agMeta.map(ag => {
    const st = (viewHub.agent_states || {})[ag.id] || {status:'IDLE', detail: ag.role};
    const label = AGENT_SHORT_NAMES[ag.id] || ag.name.replace(' Agent','');
    return `<div class="ag-step ${st.status}">
      <div class="ag-top">
        <div class="ag-name" title="${esc(ag.name)}">${ICONS[AGENT_ICONS[ag.id]] || ''}<span>${esc(label)}</span></div>
        <span class="ag-badge">${stText[st.status] || st.status}</span>
      </div>
      <div class="ag-desc" title="${esc(st.detail)}">${esc(st.detail)}</div>
    </div>`;
  }).join('');

  // Live Activity Stream
  const evs = viewHub.events || [];
  const evKey = `${selectedNodeId}_${evs.length}_${evs.length ? evs[evs.length-1].id : 'empty'}`;
  if (evKey !== lastEvKey) {
    lastEvKey = evKey;
    const nameMap = Object.fromEntries(agMeta.map(a => [a.id, a.name]));
    const box = document.getElementById('agentFeed');
    box.innerHTML = evs.length ? evs.map(ev =>
      `<div class="ev-item ${ev.kind}">
        <div class="ev-meta"><b>${esc(nameMap[ev.agent_id] || ev.agent_id)}</b><span>${ev.ts}${ev.job_id ? ' · ' + ev.job_id : ''}</span></div>
        <div class="ev-title">${esc(ev.title)}</div>
        <div class="ev-body">${esc(ev.content)}</div>
      </div>`
    ).join('') : '<div style="padding:28px;text-align:center;color:var(--text-3);">输入导演指令点击「开始生成」，即可实时查看 6-Agent 规划、代码与审片日志。</div>';
    box.scrollTop = box.scrollHeight;
  }

  // Cinema Stage Preview
  if (!hub.latest_job) {
    if (latestJob) {
      latestJob = null;
      const v = document.getElementById('prodVideo');
      if (v) { v.pause(); v.removeAttribute('src'); v.load(); }
      document.getElementById('prodChannels').innerHTML = '';
      document.getElementById('prodCritic').innerHTML = '<div style="font-size:12px;color:var(--text-3);">暂无本地已渲染样本。</div>';
    }
  } else if (!latestJob || latestJob.job_id !== hub.latest_job.job_id || latestJob.updated_at !== hub.latest_job.updated_at) {
    latestJob = hub.latest_job;
    renderProdStage(latestJob);
  }
}

function renderProdStage(job) {
  const avail = job.available_videos || [];
  if (!avail.length) return;
  if (!avail.includes(prodCh)) prodCh = avail[0];
  document.getElementById('prodChannels').innerHTML = avail.map(fn =>
    `<button class="seg-btn ${fn===prodCh?'active':''}" onclick="prodCh='${fn}';renderProdStage(latestJob)">${CH_NAMES[fn]||fn}</button>`
  ).join('');
  const v = document.getElementById('prodVideo');
  const pVer = encodeURIComponent(String(job.updated_at || job.render_sec || '1'));
  const pUrl = `/video/${encodeURIComponent(job.batch_name)}/${encodeURIComponent(job.job_id)}/${encodeURIComponent(prodCh)}?v=${pVer}`;
  if (v.dataset.curUrl !== pUrl) {
    v.dataset.curUrl = pUrl;
    v.src = pUrl;
  }
  if (activeViewId === 'prod') v.play().catch(()=>{});

  const vlm = job.qa_report?.vlm_critic;
  const g = job.qa_report?.gates || {};
  const rec = ((g.G3_boundary_alignment?.recall_2px || 0) * 100).toFixed(1);
  if (vlm) {
    document.getElementById('prodCritic').innerHTML = `
      <div class="critic-head">
        <b>Gemini 3 视觉审片 · ${esc(job.job_id)}</b>
        <span class="score-big ${vlm.visual_score>=72?'hi':'lo'}">${vlm.visual_score} / 100</span>
      </div>
      <div style="font-size:12px;color:var(--text-2);line-height:1.55;">${esc(vlm.visual_summary_cn)}</div>
      <div style="font-size:11px;color:var(--text-3);margin-top:6px;">ΔFrames = ${g.G2_time_sync?.delta_frames ?? 0} ｜ 边缘重合 ${rec}% ｜ 穿模：${vlm.clipping_or_floating?'检出':'无'} ｜ 遮挡：${vlm.camera_blocked?'检出':'无'}</div>
    `;
  } else {
    document.getElementById('prodCritic').innerHTML = `
      <div class="critic-head"><b>${esc(job.job_id)}</b><span style="font-size:12px;color:var(--green);font-weight:600;">${job.status}</span></div>
      <div style="font-size:11.5px;color:var(--text-3);">ΔFrames = ${g.G2_time_sync?.delta_frames ?? 0} ｜ 边缘重合 ${rec}% ｜ 6 通道与 4D 相机轨迹齐全</div>
    `;
  }
}

async function launchMission() {
  const brief = document.getElementById('missionBrief').value.trim();
  if (!brief) return toast('请先输入自然语言生产指令');
  const target_node = document.getElementById('mTargetNode')?.value || 'local';
  const res = await (await fetch('/api/agents/launch', {
    method: 'POST', headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({
      brief,
      target_node,
      batch_name: document.getElementById('mBatch').value.trim() || 'WM_AI_STUDIO',
      count: parseInt(document.getElementById('mCount').value, 10),
      resolution: document.getElementById('mRes').value,
      duration_sec: parseFloat(document.getElementById('mDur').value),
      engine: document.getElementById('mEngine').value,
      preferred_hdri_id: document.getElementById('mHdri').value,
      master_scene_id: document.getElementById('mMasterScene')?.value || 'AUTO',
    }),
  })).json();
  if (res.ok && res.node_id) { selectedNodeId = res.node_id; lastEvKey = ''; }
  toast(res.ok ? `已下发至 ${res.dispatched_node || '本地主机'}，6-Agent 启动执行` : res.error);
  pollAll();
}

async function launchVideoReplication() {
  const inp = document.getElementById('v2wFile');
  if (!inp || !inp.files || !inp.files.length) return toast('请先选择一个参考视频（.mp4 / .mov）');
  const file = inp.files[0];
  const btn = document.getElementById('btnV2W');
  if (btn) { btn.disabled = true; btn.textContent = '上传并反推中...'; }
  try {
    const buf = await file.arrayBuffer();
    let bin = '';
    const bytes = new Uint8Array(buf);
    for (let i = 0; i < bytes.length; i += 0x8000) bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
    const res = await (await fetch('/api/video2clay/run', {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({
        filename: file.name,
        data_b64: btoa(bin),
        fps: parseInt(document.getElementById('v2wFps')?.value || '24', 10),
        max_duration_sec: parseFloat(document.getElementById('v2wDur')?.value || '5.0'),
        crop_top_half: !!document.getElementById('v2wCropTop')?.checked,
        batch_name: 'WB_VIDEO_REPLIC',
      }),
    })).json();
    toast(res.ok ? `已启动实拍反推白模：${file.name}（多人姿态追踪 + 场景反演 + EEVEE 渲染）` : (res.error || '启动失败'));
    if (res.ok) { inp.value = ''; pollAll(); }
  } catch (e) {
    toast('提交失败：' + e.message);
  } finally {
    if (btn) { btn.disabled = false; btn.innerHTML = ICONS.sparkles + '开始实拍反推'; }
  }
}

async function stopNode(nid) {
  const r = await (await fetch('/api/cluster/stop', {
    method: 'POST', headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({node_id: nid}),
  })).json();
  toast(r.message || r.error || '已发送中止指令');
  pollAll();
}

async function stopMission() { return stopNode(selectedNodeId); }

/* ==================== VIEW 2: SCREENING ROOM (3-PANE CINEMA WORKSTATION) ==================== */
const REV_ST_LABEL = {
  AUTO_QA_PASS: ['待终审', 'background:var(--accent-soft);color:var(--accent-2);'],
  AUTO_QA_FAIL: ['机检未过', 'background:var(--amber-soft);color:var(--amber);'],
  APPROVED: ['已通过', 'background:var(--green-soft);color:var(--green);'],
  REJECTED_HUMAN: ['已驳回', 'background:var(--red-soft);color:var(--red);'],
  PENDING: ['待执行', 'background:var(--surface-3);color:var(--text-3);'],
  RUNNING: ['生成中', 'background:var(--accent-soft);color:var(--accent-2);'],
};

function setRevFilter(f) {
  const sel = document.getElementById('revFilter');
  if (sel) sel.value = f;
  document.querySelectorAll('#revFilterTabs .sr-ftab').forEach(b => b.classList.toggle('active', b.dataset.f === f));
  loadReview(false, true);
}

function clearRevBatch() {
  revBatchFilter = '';
  loadReview(false, true);
}

function toggleSrQueue() {
  const sh = document.getElementById('srShell');
  const collapsed = sh.classList.toggle('queue-collapsed');
  const btn = document.getElementById('btnToggleQueue');
  if (btn) btn.textContent = collapsed ? '展开队列' : '影院模式';
}

function setRevViewMode(m) {
  revViewMode = m;
  document.querySelectorAll('#revModeSeg .sr-mode-btn').forEach(b => b.classList.toggle('active', b.dataset.m === m));
  if (revCur) renderRevStageMedia();
}

async function loadReview(preferUnreviewed = false, explicitFilter = false) {
  const sel = document.getElementById('revFilter');
  let st = sel ? sel.value : 'ALL';
  // On initial entry (non-explicit), prefer NEEDS_REVIEW if available, otherwise fall back cleanly to ALL
  if (!explicitFilter && !revBatchFilter && preferUnreviewed) {
    st = 'NEEDS_REVIEW';
  }
  const bq = revBatchFilter ? `&batch=${encodeURIComponent(revBatchFilter)}` : '';
  let rows = await (await fetch(`/api/jobs?status=${encodeURIComponent(st)}${bq}`)).json();
  if (!explicitFilter && !rows.length && st === 'NEEDS_REVIEW') {
    st = 'ALL';
    rows = await (await fetch(`/api/jobs?status=ALL${bq}`)).json();
  }
  if (sel) sel.value = st;
  document.querySelectorAll('#revFilterTabs .sr-ftab').forEach(b => b.classList.toggle('active', b.dataset.f === st));

  const btag = document.getElementById('revBatchTag');
  if (btag) {
    btag.classList.toggle('show', !!revBatchFilter);
    const bt = document.getElementById('revBatchTagTxt');
    if (bt) bt.textContent = revBatchFilter ? `批次：${revBatchFilter}` : '';
  }

  revJobs = rows || [];
  renderRevQueue(preferUnreviewed);
}

function renderRevQueue(preferUnreviewed = false) {
  const q = (document.getElementById('revSearch')?.value || '').trim().toLowerCase();
  revVisibleJobs = revJobs.filter(j => {
    if (!q) return true;
    const hay = `${j.job_id} ${j.batch_name} ${j.recipe?.title_cn || ''} ${j.recipe?.subject_cn || ''} ${j.archetype || ''}`.toLowerCase();
    return hay.includes(q);
  });

  const list = document.getElementById('revList');
  const ctr = document.getElementById('revCounter');
  if (!revVisibleJobs.length) {
    if (ctr) ctr.textContent = '0 / 0';
    list.innerHTML = '<div style="padding:22px 12px;text-align:center;color:var(--text-3);font-size:11.5px;">暂无匹配样本，点上方「全部」查看历史成片。</div>';
    document.getElementById('revHeader').textContent = '当前筛选队列为空';
    document.getElementById('revStatusBadge').textContent = '-';
    document.getElementById('revScoreHero').innerHTML = '--<small>/ 100</small>';
    document.getElementById('revSpecGrid').innerHTML = '';
    document.getElementById('revGates').innerHTML = '';
    document.getElementById('revGateSummary').textContent = '';
    document.getElementById('revCritic').innerHTML = '<div class="sr-critic-txt" style="color:var(--text-3);">暂无样本。</div>';
    document.getElementById('revChannels').innerHTML = '';
    document.getElementById('revEmptyStage')?.classList.add('show');
    ['revVideo', 'revVideoCmp'].forEach(id => {
      const v = document.getElementById(id);
      if (v) { v.pause(); v.removeAttribute('src'); v.load(); }
    });
    revCur = null;
    return;
  }

  list.innerHTML = revVisibleJobs.map((j, i) => {
    const vs = j.qa_report?.vlm_critic?.visual_score;
    const [lbl, sty] = REV_ST_LABEL[j.status] || [j.status, ''];
    const r = j.recipe || {};
    return `<div class="sr-q-card ${revCur && revCur.job_id === j.job_id ? 'active' : ''}" onclick="selectRev(${i})">
      <div class="sr-q-top">
        <span class="sr-q-id" title="${esc(j.job_id)}">${esc(j.job_id)}</span>
        ${vs !== undefined ? `<span class="sr-q-score" style="color:${vs >= 72 ? 'var(--green)' : 'var(--amber)'};">${vs}分</span>` : ''}
      </div>
      <div class="sr-q-name" title="${esc(r.title_cn || j.archetype)}">${esc(r.title_cn || r.subject_cn || j.archetype)}</div>
      <div class="sr-q-foot">
        <span>${r.height || 720}p · ${r.frames || 48}f</span>
        <span class="pill" style="font-size:9.5px;padding:1px 6px;${sty}">${lbl}</span>
      </div>
    </div>`;
  }).join('');

  let nextIdx = 0;
  if (preferUnreviewed) {
    const unrev = revVisibleJobs.findIndex(j => j.status === 'AUTO_QA_PASS' || j.status === 'AUTO_QA_FAIL');
    nextIdx = unrev >= 0 ? unrev : 0;
  } else if (revCur) {
    const keep = revVisibleJobs.findIndex(j => j.job_id === revCur.job_id);
    if (keep >= 0) nextIdx = keep;
  }
  selectRev(nextIdx);
}

function stepRev(delta) {
  if (!revVisibleJobs.length) return;
  selectRev((revIdx + delta + revVisibleJobs.length) % revVisibleJobs.length);
}

function selectRev(i) {
  if (!revVisibleJobs[i]) return;
  revIdx = i;
  revCur = revVisibleJobs[i];
  const ctr = document.getElementById('revCounter');
  if (ctr) ctr.textContent = `${i + 1} / ${revVisibleJobs.length}`;
  document.querySelectorAll('#revList .sr-q-card').forEach((el, idx) => el.classList.toggle('active', idx === i));
  const rowEl = document.querySelectorAll('#revList .sr-q-card')[i];
  if (rowEl) rowEl.scrollIntoView({block: 'nearest'});

  const r = revCur.recipe || {}, g = revCur.qa_report?.gates || {};
  document.getElementById('revHeader').textContent = `${revCur.job_id} · ${r.title_cn || r.subject_cn || revCur.archetype}`;

  const [stLbl, stSty] = REV_ST_LABEL[revCur.status] || [revCur.status, ''];
  const sb = document.getElementById('revStatusBadge');
  sb.textContent = stLbl;
  sb.style.cssText = stSty;

  const vlm = revCur.qa_report?.vlm_critic;
  const hero = document.getElementById('revScoreHero');
  if (vlm && vlm.visual_score !== undefined) {
    hero.style.color = vlm.visual_score >= 72 ? 'var(--green)' : 'var(--amber)';
    hero.innerHTML = `${vlm.visual_score}<small>/ 100</small>`;
    document.getElementById('revSubMeta').textContent = `穿模:${vlm.clipping_or_floating ? '检出' : '无'} · 遮挡:${vlm.camera_blocked ? '检出' : '无'}`;
  } else {
    hero.style.color = 'var(--text-2)';
    hero.innerHTML = `--<small>/ 100</small>`;
    document.getElementById('revSubMeta').textContent = '基础量化质检';
  }

  document.getElementById('revSpecGrid').innerHTML = [
    ['分辨率', `${r.width || 1280}×${r.height || 720}`],
    ['帧率 / 帧数', `${r.fps || 24}fps · ${r.frames || 48}帧`],
    ['运镜模式', r.camera_mode || '-'],
    ['渲染耗时', `${revCur.render_sec || 0}s`],
  ].map(([k, v]) => `<div class="sr-spec"><span>${k}</span><b title="${esc(v)}">${esc(v)}</b></div>`).join('');

  const gates = [
    ['G1 恒定帧率', g.G1_cfr_and_res?.pass, 'CFR 锁定'],
    ['G2 时间同步', g.G2_time_sync?.pass, `ΔF = ${g.G2_time_sync?.delta_frames ?? '-'}`],
    ['G3 2px边缘', g.G3_boundary_alignment?.pass, `${((g.G3_boundary_alignment?.recall_2px || 0) * 100).toFixed(1)}%`],
    ['G4 运动能量', g.G4_motion_non_static?.pass, `${g.G4_motion_non_static?.motion_energy ?? '-'}`],
    ['G5 视觉去重', g.G5_visual_dedup?.pass, `${((g.G5_visual_dedup?.max_similarity || 0) * 100).toFixed(0)}%`],
    ['G6 4D 轨迹', g.G6_blend_and_gt_complete?.pass, `${g.G6_blend_and_gt_complete?.max_cam_deg_per_sec ?? '-'}°/s`],
  ];
  const passCnt = gates.filter(x => x[1] === true).length;
  document.getElementById('revGateSummary').textContent = `${passCnt} / 6 通过`;
  document.getElementById('revGateSummary').style.color = passCnt === 6 ? 'var(--green)' : 'var(--amber)';
  document.getElementById('revGates').innerHTML = gates.map(([n, ok, d]) =>
    `<div class="gate-chip ${ok === true ? 'ok' : (ok === false ? 'fail' : '')}">
      <div class="gate-chip-top"><span>${n}</span><span class="gate-dot"></span></div>
      <b>${d}</b>
    </div>`
  ).join('');

  document.getElementById('revCritic').innerHTML = vlm
    ? `<div class="sr-critic-txt">${esc(vlm.visual_summary_cn)}</div>
       ${vlm.actionable_code_fix && vlm.actionable_code_fix !== '无' ? `<div class="sr-fix-box"><b>建议修复：</b>${esc(vlm.actionable_code_fix)}</div>` : ''}`
    : `<div class="sr-critic-txt" style="color:var(--text-3);">该样本为基础量化质检样本，无 VLM 点评记录。</div>`;

  renderRevStageMedia();
}

function renderRevStageMedia() {
  const empty = document.getElementById('revEmptyStage');
  const vp = document.getElementById('revViewport');
  const avail = revCur?.available_videos || [];
  if (!avail.length) {
    empty?.classList.add('show');
    document.getElementById('revChannels').innerHTML = '<span class="sr-ch-lbl">暂无渲染视频，可点下方「自动修复」重新生成</span>';
    ['revVideo', 'revVideoCmp'].forEach(id => {
      const v = document.getElementById(id);
      if (v) { v.pause(); v.removeAttribute('src'); v.load(); }
    });
    return;
  }
  empty?.classList.remove('show');

  // If wipe/dual selected but we don't have >=2 matching 16:9 channels, degrade cleanly to single
  const cmpCandidates = ['clay_lod2.mp4', 'semantic_proxy.mp4', 'aux_depth.mp4', 'aux_normal.mp4', 'clay_lod0_box.mp4'].filter(f => avail.includes(f));
  const canCompare = avail.includes('target.mp4') && cmpCandidates.length > 0;
  const effMode = (revViewMode !== 'single' && canCompare) ? revViewMode : 'single';
  if (!cmpCandidates.includes(revCmpCh) && cmpCandidates.length) revCmpCh = cmpCandidates[0];
  if (!avail.includes(revCh)) revCh = avail.includes('compare_clay_vertical.mp4') ? 'compare_clay_vertical.mp4' : (avail.includes('compare_pair_vertical.mp4') ? 'compare_pair_vertical.mp4' : (avail.includes('target.mp4') ? 'target.mp4' : avail[0]));

  const isHud = effMode === 'single' && (revCh === 'compare_hud_vertical.mp4' || revCh === 'compare_pair_vertical.mp4' || revCh === 'compare_clay_vertical.mp4');
  vp.className = `sr-viewport mode-${isHud ? 'hud' : effMode}`;

  // Render channel pills contextually
  const chBox = document.getElementById('revChannels');
  if (effMode === 'single') {
    chBox.innerHTML = '<span class="sr-ch-lbl">当前通道</span>' + avail.map(fn =>
      `<button class="sr-ch-pill ${fn === revCh ? 'active' : ''}" onclick="revCh='${fn}';renderRevStageMedia()">${CH_NAMES[fn] || fn}</button>`
    ).join('');
  } else {
    chBox.innerHTML = '<span class="sr-ch-lbl">对比图层</span>' + cmpCandidates.map(fn =>
      `<button class="sr-ch-pill ${fn === revCmpCh ? 'active' : ''}" onclick="revCmpCh='${fn}';renderRevStageMedia()">${CH_NAMES[fn] || fn}</button>`
    ).join('');
  }

  const baseFile = effMode === 'single' ? revCh : 'target.mp4';
  document.getElementById('revLblBase').textContent = CH_NAMES[baseFile] || baseFile;
  document.getElementById('revLblCmp').textContent = CH_NAMES[revCmpCh] || revCmpCh;

  const v1 = document.getElementById('revVideo');
  const v2 = document.getElementById('revVideoCmp');
  // Stable cache-friendly version key (NEVER Date.now(), so instant RAM-cached switch!)
  const ver = encodeURIComponent(String(revCur.updated_at || revCur.render_sec || '1'));
  const baseUrl = `/video/${encodeURIComponent(revCur.batch_name)}/${encodeURIComponent(revCur.job_id)}/${encodeURIComponent(baseFile)}?v=${ver}`;
  const cmpUrl = effMode !== 'single'
    ? `/video/${encodeURIComponent(revCur.batch_name)}/${encodeURIComponent(revCur.job_id)}/${encodeURIComponent(revCmpCh)}?v=${ver}`
    : '';

  const myLoadToken = ++_revLoadToken;
  v1.pause(); v2.pause();
  if (v1.dataset.curUrl !== baseUrl) {
    v1.dataset.curUrl = baseUrl;
    v1.src = baseUrl;
    v1.load();
  } else {
    v1.currentTime = 0;
  }
  v1.playbackRate = revSpeed;

  const waitReady = (v) => new Promise(res => {
    if (v.readyState >= 2) return res();
    let done = false;
    const fin = () => { if (!done) { done = true; res(); } };
    v.addEventListener('canplay', fin, {once: true});
    v.addEventListener('loadeddata', fin, {once: true});
    setTimeout(fin, 700);
  });

  if (effMode !== 'single') {
    if (v2.dataset.curUrl !== cmpUrl) {
      v2.dataset.curUrl = cmpUrl;
      v2.src = cmpUrl;
      v2.load();
    } else {
      v2.currentTime = 0;
    }
    v2.playbackRate = revSpeed;
    Promise.all([waitReady(v1), waitReady(v2)]).then(() => {
      if (myLoadToken !== _revLoadToken || activeViewId !== 'review') return;
      v1.currentTime = 0; v2.currentTime = 0;
      v1.play().catch(()=>{});
      v2.play().catch(()=>{});
      startRevRafLoop();
    });
  } else {
    v2.dataset.curUrl = '';
    v2.removeAttribute('src');
    v2.load();
    waitReady(v1).then(() => {
      if (myLoadToken !== _revLoadToken || activeViewId !== 'review') return;
      v1.currentTime = 0;
      v1.play().catch(()=>{});
      startRevRafLoop();
    });
  }
  document.getElementById('revPlayBtn').textContent = '暂停';
}

let _revLoadToken = 0;

function startRevRafLoop() {
  if (_revRafId) cancelAnimationFrame(_revRafId);
  const tick = () => {
    if (activeViewId !== 'review') { _revRafId = 0; return; }
    updateRevTimecode();
    const v1 = document.getElementById('revVideo');
    if (v1 && !v1.paused) {
      _revRafId = requestAnimationFrame(tick);
    } else {
      _revRafId = 0;
    }
  };
  _revRafId = requestAnimationFrame(tick);
}

function toggleRevPlay() {
  const v1 = document.getElementById('revVideo');
  const v2 = document.getElementById('revVideoCmp');
  if (!v1 || !v1.src) return;
  if (v1.paused) {
    v1.playbackRate = revSpeed;
    v1.play().catch(()=>{});
    if (v2 && v2.src && revViewMode !== 'single') {
      v2.currentTime = v1.currentTime;
      v2.playbackRate = revSpeed;
      v2.play().catch(()=>{});
    }
    document.getElementById('revPlayBtn').textContent = '暂停';
    startRevRafLoop();
  } else {
    v1.pause();
    if (v2) v2.pause();
    if (_revRafId) { cancelAnimationFrame(_revRafId); _revRafId = 0; }
    document.getElementById('revPlayBtn').textContent = '播放';
  }
}

function stepRevFrame(delta) {
  const v1 = document.getElementById('revVideo');
  const v2 = document.getElementById('revVideoCmp');
  if (!v1 || !v1.src) return;
  const fps = revCur?.recipe?.fps || 24;
  v1.pause(); if (v2) v2.pause();
  if (_revRafId) { cancelAnimationFrame(_revRafId); _revRafId = 0; }
  document.getElementById('revPlayBtn').textContent = '播放';
  const dur = v1.duration || 2.0;
  const nextT = Math.max(0, Math.min(dur - 0.001, v1.currentTime + delta / fps));
  v1.currentTime = nextT;
  if (v2 && v2.src && revViewMode !== 'single') v2.currentTime = nextT;
  updateRevTimecode(true);
}

function scrubRev(val) {
  const v1 = document.getElementById('revVideo');
  const v2 = document.getElementById('revVideoCmp');
  if (!v1 || !v1.duration) return;
  const t = (parseFloat(val) / 1000) * v1.duration;
  v1.currentTime = t;
  if (v2 && v2.src && revViewMode !== 'single') v2.currentTime = t;
  updateRevTimecode(true);
}

function cycleRevSpeed() {
  const speeds = [0.5, 1.0, 1.5];
  revSpeed = speeds[(speeds.indexOf(revSpeed) + 1) % speeds.length];
  const v1 = document.getElementById('revVideo');
  const v2 = document.getElementById('revVideoCmp');
  if (v1) v1.playbackRate = revSpeed;
  if (v2) v2.playbackRate = revSpeed;
  document.getElementById('revSpeedBtn').textContent = revSpeed.toFixed(1) + '×';
}

function updateRevTimecode(manual = false) {
  const v1 = document.getElementById('revVideo');
  const v2 = document.getElementById('revVideoCmp');
  if (!v1 || !v1.duration) return;
  const fps = revCur?.recipe?.fps || 24;
  const totalF = revCur?.recipe?.frames || Math.round(v1.duration * fps);
  const curF = Math.min(totalF, Math.floor(v1.currentTime * fps) + 1);
  const scrub = document.getElementById('revScrub');
  if (scrub && !manual) scrub.value = Math.round((v1.currentTime / v1.duration) * 1000);
  const tc = document.getElementById('revTimecode');
  if (tc) tc.textContent = `F ${String(curF).padStart(3,'0')} / ${String(totalF).padStart(3,'0')} · ${v1.currentTime.toFixed(2)}s`;
  // Smooth zero-stutter drift lock: micro-adjust playbackRate instead of flushing decoder via hard seek!
  if (!manual && !v1.paused && v2 && v2.src && revViewMode !== 'single' && v2.readyState >= 2) {
    const drift = v2.currentTime - v1.currentTime;
    if (Math.abs(drift) > 0.35) {
      v2.currentTime = v1.currentTime;
      v2.playbackRate = revSpeed;
    } else if (Math.abs(drift) > 0.03) {
      v2.playbackRate = Math.max(0.5, Math.min(2.0, revSpeed * (drift > 0 ? 0.96 : 1.04)));
    } else if (Math.abs(v2.playbackRate - revSpeed) > 0.005) {
      v2.playbackRate = revSpeed;
    }
  }
}

function initWipeController() {
  const vp = document.getElementById('revViewport');
  const handle = document.getElementById('revWipeHandle');
  if (!vp || !handle) return;
  let dragging = false;
  const move = (clientX) => {
    const rect = vp.getBoundingClientRect();
    const pct = Math.max(4, Math.min(96, ((clientX - rect.left) / rect.width) * 100));
    vp.style.setProperty('--wipe', pct.toFixed(2) + '%');
  };
  handle.addEventListener('pointerdown', e => { dragging = true; handle.setPointerCapture(e.pointerId); move(e.clientX); });
  handle.addEventListener('pointermove', e => { if (dragging) move(e.clientX); });
  handle.addEventListener('pointerup', () => { dragging = false; });
  handle.addEventListener('pointercancel', () => { dragging = false; });
  vp.addEventListener('pointerdown', e => {
    if (!vp.classList.contains('mode-wipe') || e.target === handle || handle.contains(e.target)) return;
    move(e.clientX);
  });
  const v1 = document.getElementById('revVideo');
  if (v1) v1.addEventListener('play', startRevRafLoop);
}

async function runOrHealJob() {
  if (!revCur) return toast('请先选择一条样本');
  const res = await (await fetch('/api/jobs/run', {
    method: 'POST', headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({job_id: revCur.job_id}),
  })).json();
  if (res.ok) {
    toast(`已派发 6-Agent 修复 ${revCur.job_id}`);
    switchView('prod', document.querySelectorAll('.nav-btn')[0]);
    pollAll();
  } else {
    toast(res.error);
  }
}

async function decide(decision) {
  if (!revCur) return;
  const curId = revCur.job_id;
  const reason = decision === 'REJECTED_HUMAN' ? document.getElementById('rejReason').value : '';
  await fetch('/api/review', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({job_id:curId, decision, reject_reason:reason})});
  toast(decision === 'APPROVED' ? `已通过 ${curId}，自动切下一条` : `已驳回 ${curId}，自动切下一条`);
  revCur = null;
  await loadReview(true, true);
  pollAll();
}

async function submitRevision() {
  if (!revCur) return toast('请先选择一条样本');
  const note = document.getElementById('reviseNote').value.trim();
  if (!note) return toast('请输入具体修订意见');
  const res = await (await fetch('/api/jobs/revise', {
    method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({job_id: revCur.job_id, feedback: note}),
  })).json();
  if (res.ok) {
    toast('已派发给 Agent 3 定向改写并重渲');
    document.getElementById('reviseNote').value = '';
    switchView('prod', document.querySelectorAll('.nav-btn')[0]);
    pollAll();
  } else {
    toast(res.error);
  }
}

async function deleteCurrentReviewJob() {
  if (!revCur) return toast('请先选择一条样本');
  const curId = revCur.job_id;
  if (!confirm(`确认永久删除样本「${curId}」及其本地输出文件？`)) return;
  const res = await (await fetch('/api/jobs/delete', {
    method: 'POST', headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({job_id: curId, remove_files: true}),
  })).json();
  if (res.ok) {
    toast(`已删除样本 ${curId}`);
    revCur = null;
    if (latestJob && latestJob.job_id === curId) latestJob = null;
    await loadReview(true, true);
    pollAll();
  } else {
    toast(res.error || '删除失败');
  }
}

function openBatchInReview(batchName) {
  revBatchFilter = batchName || '';
  document.getElementById('revFilter').value = 'ALL';
  document.querySelectorAll('#revFilterTabs .sr-ftab').forEach(b => b.classList.toggle('active', b.dataset.f === 'ALL'));
  switchView('review', document.querySelectorAll('.nav-btn')[1], true);
  if (revBatchFilter) toast(`已筛选批次：${revBatchFilter}`);
}

/* ==================== VIEW 3: ASSET LIBRARY ==================== */
let phType = 'models';
let phCat = '';
let phItems = [];
let allAssetsCache = [];

async function syncHdriDropdown() {
  try {
    const rows = await (await fetch('/api/assets')).json();
    const hdris = rows.filter(a => a.category === 'hdri_sky');
    const sel = document.getElementById('mHdri');
    if (sel) {
      const prev = sel.value || 'AUTO';
      sel.innerHTML = '<option value="AUTO">自动匹配资产库</option>' + hdris.map(h =>
        `<option value="${esc(h.asset_id)}" ${h.asset_id===prev?'selected':''}>${esc(h.name)}</option>`
      ).join('');
    }
    const scenes = rows.filter(a => a.category === '3d_scene');
    const msel = document.getElementById('mMasterScene');
    if (msel) {
      const mprev = msel.value || 'AUTO';
      msel.innerHTML = '<option value="AUTO">自动匹配 (.blend)</option>' + scenes.map(s =>
        `<option value="${esc(s.asset_id)}" ${s.asset_id===mprev?'selected':''}>${esc(s.name.replace(' (Master .blend)', ''))}</option>`
      ).join('') + '<option value="NONE">自由拼装</option>';
      if (Array.from(msel.options).some(o => o.value === mprev)) msel.value = mprev;
    }
  } catch (e) {}
}

function renderAssetsTable() {
  const q = (document.getElementById('assetSearchInp')?.value || '').trim().toLowerCase();
  const cat = document.getElementById('assetCatFilter')?.value || 'ALL';
  const filtered = allAssetsCache.filter(a => {
    if (cat !== 'ALL' && a.category !== cat) return false;
    if (q) {
      const hay = `${a.asset_id} ${a.name} ${a.file_path} ${a.license_tag}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });
  const b = document.getElementById('assetTotalBadge');
  if (b) b.textContent = filtered.length === allAssetsCache.length ? `${allAssetsCache.length} 项` : `匹配 ${filtered.length} / ${allAssetsCache.length} 项`;
  document.getElementById('assetTbody').innerHTML = filtered.map(a =>
    `<tr>
      <td style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;" title="${esc(a.asset_id)}"><b>${esc(a.asset_id)}</b></td>
      <td style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;" title="${esc(a.name)}">${esc(a.name)}</td>
      <td><span class="pill" style="white-space:nowrap;">${esc(a.category)}</span></td>
      <td>
        <div class="path-cell">
          <span class="pill" style="flex-shrink:0;${a.file_exists ? 'background:var(--green-soft);color:var(--green);' : 'background:var(--red-soft);color:var(--red);'}">${a.file_exists ? '就绪' : '缺失'}</span>
          <span class="path-txt" style="font-family:ui-monospace,monospace;font-size:11px;color:var(--text-3);" title="${esc(a.file_path)}">${esc(a.file_path)}</span>
        </div>
      </td>
      <td style="white-space:nowrap;">
        <span class="pill" style="background:var(--green-soft);color:var(--green);margin-right:6px;">${esc(a.license_tag)}</span>
        <button class="btn btn-sm" onclick="deleteAssetRow('${esc(a.asset_id)}')">移除</button>
      </td>
    </tr>`
  ).join('') || '<tr><td colspan="5" style="text-align:center;color:var(--text-3);">无匹配资产</td></tr>';
}

async function deleteAssetRow(assetId) {
  if (!confirm(`确认从台账移除「${assetId}」？（不删磁盘原文件）`)) return;
  await fetch('/api/assets/delete', {
    method: 'POST', headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({asset_id: assetId}),
  });
  toast(`已移除 ${assetId}`);
  loadAssets(); pollAll();
}

async function loadAssets() {
  allAssetsCache = await (await fetch('/api/assets')).json();
  renderAssetsTable();
  syncHdriDropdown();
  if (!phItems.length) loadPolyhavenStore();
}

function switchPhType(t) {
  phType = t; phCat = '';
  document.getElementById('phTabModels').classList.toggle('active', t === 'models');
  document.getElementById('phTabHdris').classList.toggle('active', t === 'hdris');
  loadPolyhavenStore();
}

function selectPhCat(c) { phCat = (phCat === c) ? '' : c; loadPolyhavenStore(); }

async function loadPolyhavenStore() {
  const grid = document.getElementById('phStoreGrid');
  const meta = document.getElementById('phCatalogMeta');
  if (grid) grid.innerHTML = '<div style="grid-column:1/-1;padding:16px;color:var(--text-3);">正在连接 Poly Haven 官方 CC0 目录...</div>';
  const q = document.getElementById('phQuery')?.value.trim() || '';
  try {
    const res = await (await fetch(`/api/assets/polyhaven/search?type=${encodeURIComponent(phType)}&q=${encodeURIComponent(q)}&cat=${encodeURIComponent(phCat)}&limit=24`)).json();
    if (!res.ok) {
      if (grid) grid.innerHTML = `<div style="grid-column:1/-1;padding:16px;color:var(--red);">${esc(res.error || '加载失败')}</div>`;
      return;
    }
    phItems = res.items || [];
    if (meta) meta.textContent = `官方在线库 ${res.catalog_total} 项 · 匹配 ${res.matched_total} 项`;
    document.getElementById('phCatChips').innerHTML = `<button class="chip ${phCat===''?'active':''}" onclick="selectPhCat('')">全部</button>` +
      (res.categories || []).slice(0, 12).map(c =>
        `<button class="chip ${phCat===c.name?'active':''}" onclick="selectPhCat('${esc(c.name)}')">${esc(c.name)} (${c.count})</button>`
      ).join('');
    grid.innerHTML = phItems.length ? phItems.map((it, idx) => `
      <div class="store-card">
        <img class="store-thumb" src="${esc(it.thumb)}" loading="lazy" alt="${esc(it.name)}" />
        <div class="store-body">
          <div class="store-name" title="${esc(it.name)}">${esc(it.name)}</div>
          <div class="store-sub">${esc((it.categories || []).join(' · '))}</div>
          <div style="margin-top:auto;padding-top:4px;display:flex;justify-content:space-between;align-items:center;">
            <span style="font-size:10px;color:var(--text-3);">CC0</span>
            ${it.installed
              ? `<span class="pill" style="background:var(--green-soft);color:var(--green);">已入库</span>`
              : `<button class="btn btn-primary btn-sm" onclick="installSinglePH(${idx}, this)">${ICONS.download}入库</button>`}
          </div>
        </div>
      </div>
    `).join('') : '<div style="grid-column:1/-1;padding:16px;color:var(--text-3);">未找到匹配资产。</div>';
  } catch (e) {
    if (grid) grid.innerHTML = `<div style="grid-column:1/-1;padding:16px;color:var(--red);">加载失败：${esc(e.message)}</div>`;
  }
}

async function installSinglePH(idx, btn) {
  const it = phItems[idx];
  if (!it) return;
  const orig = btn ? btn.innerHTML : '';
  if (btn) { btn.disabled = true; btn.textContent = '下载中...'; }
  const res_q = document.getElementById('phRes')?.value || '1k';
  const sync_remotes = !!document.getElementById('phSyncRemotes')?.checked;
  try {
    const res = await (await fetch('/api/assets/polyhaven/install', {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({items: [it], resolution: res_q, sync_remotes}),
    })).json();
    const rSync = (res.remote_sync || []).filter(x => x.ok).length;
    toast(res.ok ? `已入库 ${it.name}（总计 ${res.total_assets} 项${rSync ? ` · 已同步 ${rSync} 云端 GPU` : ''}）` : (res.error || '入库失败'));
    if (res.ok) {
      it.installed = true;
      if (btn) btn.outerHTML = '<span class="pill" style="background:var(--green-soft);color:var(--green);">已入库</span>';
      loadAssets(); pollAll();
    } else if (btn) { btn.disabled = false; btn.innerHTML = orig; }
  } catch (e) {
    toast('下载失败：' + e.message);
    if (btn) { btn.disabled = false; btn.innerHTML = orig; }
  }
}

async function installVisiblePHBatch() {
  const pending = phItems.filter(it => !it.installed).slice(0, 6);
  if (!pending.length) return toast('本页资产已全部入库');
  const btn = document.getElementById('btnBatchPH');
  if (btn) { btn.disabled = true; btn.textContent = `批量下载 ${pending.length} 项...`; }
  const res_q = document.getElementById('phRes')?.value || '1k';
  const sync_remotes = !!document.getElementById('phSyncRemotes')?.checked;
  try {
    const res = await (await fetch('/api/assets/polyhaven/install', {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({items: pending, resolution: res_q, sync_remotes}),
    })).json();
    toast(res.ok ? `批量入库完成：新增 ${res.downloaded_count} 项，总计 ${res.total_assets} 项` : (res.error || '批量入库失败'));
    loadAssets(); loadPolyhavenStore(); pollAll();
  } finally {
    if (btn) { btn.disabled = false; btn.innerHTML = ICONS.download + '批量入库前 6 项'; }
  }
}

async function installScenePack(packId, btn) {
  const orig = btn ? btn.innerHTML : '';
  if (btn) { btn.disabled = true; btn.textContent = '下载中...'; }
  const res_q = document.getElementById('phRes')?.value || '1k';
  const sync_remotes = !!document.getElementById('phSyncRemotes')?.checked;
  toast('正在并行拉取官方 CC0 资产包...');
  try {
    const res = await (await fetch('/api/assets/polyhaven/install', {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({pack: packId, resolution: res_q, sync_remotes}),
    })).json();
    toast(res.ok ? `${res.pack_title || '资产包'} 扩容完成：新增 ${res.downloaded_count} 项，总计 ${res.total_assets} 项` : (res.error || res.message || '扩充失败'));
    loadAssets(); loadPolyhavenStore(); pollAll();
  } finally {
    if (btn) { btn.disabled = false; btn.innerHTML = orig; }
  }
}

async function uploadCustomAsset() {
  const inp = document.getElementById('customAssetFile');
  if (!inp || !inp.files || !inp.files.length) return toast('请先选择 3D 模型或 HDRI 文件');
  const file = inp.files[0];
  const lic = document.getElementById('uploadLic').value;
  const btn = document.getElementById('btnUploadAsset');
  if (btn) { btn.disabled = true; btn.textContent = '上传中...'; }
  try {
    const buf = await file.arrayBuffer();
    let bin = '';
    const bytes = new Uint8Array(buf);
    for (let i = 0; i < bytes.length; i += 0x8000) bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
    const res = await (await fetch('/api/assets/upload', {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({filename: file.name, data_b64: btoa(bin), license_tag: lic}),
    })).json();
    toast(res.ok ? `上传入库成功：${file.name}（${res.size_mb} MB）` : (res.error || '上传失败'));
    if (res.ok) { inp.value = ''; loadAssets(); pollAll(); }
  } finally {
    if (btn) { btn.disabled = false; btn.innerHTML = ICONS.download + '上传并入库'; }
  }
}

async function scanLocalAssets() {
  const dir = document.getElementById('scanDir').value.trim();
  const lic = document.getElementById('scanLic').value;
  const res = await (await fetch('/api/assets/scan', {
    method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({directory: dir, license_tag: lic}),
  })).json();
  toast(res.ok ? `扫描完成：新增入库 ${res.added} 项真实资产` : res.error);
  if (res.ok) { loadAssets(); pollAll(); }
}

/* ==================== VIEW 4: DELIVERY CENTER ==================== */
async function loadBatchesAndExports() {
  const [ov, exps] = await Promise.all([
    fetch('/api/overview').then(r => r.json()),
    fetch('/api/exports').then(r => r.json()),
  ]);
  document.getElementById('batchTbody').innerHTML = (ov.batches || []).map(b =>
    `<tr>
      <td><b>${esc(b.batch_name)}</b></td>
      <td>${b.total}</td>
      <td>${b.pending}</td>
      <td>${b.auto_pass}</td>
      <td style="color:var(--green);font-weight:700;">${b.approved}</td>
      <td style="color:var(--amber);">${b.failed}</td>
      <td style="display:flex;gap:6px;flex-wrap:wrap;">
        <button class="btn btn-sm" onclick="openBatchInReview('${esc(b.batch_name)}')">${ICONS.eye}审片</button>
        ${(b.pending > 0 || b.failed > 0) ? `<button class="btn btn-primary btn-sm" onclick="processBatch('${esc(b.batch_name)}')">${ICONS.play}自愈</button>` : ''}
        <button class="btn btn-sm" ${b.approved > 0 ? '' : 'disabled title="需先在审片室通过至少 1 条"'} onclick="exportBatch('${esc(b.batch_name)}')">${ICONS.download}导出 (${b.approved})</button>
        <button class="btn btn-sm btn-danger" onclick="deleteBatch('${esc(b.batch_name)}')">${ICONS.trash}清理</button>
      </td>
    </tr>`
  ).join('') || '<tr><td colspan="7" style="color:var(--text-3);text-align:center;">暂无生产批次</td></tr>';

  document.getElementById('exportTbody').innerHTML = exps.map(e =>
    `<tr>
      <td><b>${esc(e.name)}</b></td>
      <td>${e.size_mb} MB</td>
      <td style="color:var(--text-3);">${e.mtime}</td>
      <td><a class="btn btn-sm btn-primary" style="text-decoration:none;" href="/download/${encodeURIComponent(e.name)}">${ICONS.download}下载 ZIP</a></td>
    </tr>`
  ).join('') || '<tr><td colspan="4" style="color:var(--text-3);text-align:center;">暂无交付包</td></tr>';
}

async function processBatch(name) {
  const res = await (await fetch('/api/batches/process', {
    method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({batch_name: name, include_failed: true}),
  })).json();
  if (res.ok) {
    toast(`已启动批次 ${name} 自动执行与自愈`);
    switchView('prod', document.querySelectorAll('.nav-btn')[0]);
    pollAll();
  } else { toast(res.error); }
}

async function exportBatch(name) {
  toast('正在打包交付 ZIP 并生成 SHA-256 校验与 SLA 报告...');
  const res = await (await fetch('/api/export', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({batch_name: name || null})})).json();
  toast(res.ok ? (res.message || `导出成功：共 ${res.count} 条`) : (res.message || res.error));
  loadBatchesAndExports();
}

async function deleteBatch(name) {
  if (!confirm(`确认清理批次「${name}」及其输出文件？`)) return;
  const res = await (await fetch('/api/batches/delete', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({batch_name: name, remove_files: true})})).json();
  toast(res.ok ? `已清理批次 ${name}（共 ${res.deleted} 条）` : res.error);
  loadBatchesAndExports(); pollAll();
}

async function purgeWasteJobs() {
  if (!confirm('确认一键永久清理所有「人工驳回 / 机检未通过 / 失败」废片？（已通过与待终审不受影响）')) return;
  const res = await (await fetch('/api/jobs/purge_waste', {method:'POST', headers:{'Content-Type':'application/json'}, body:'{}'})).json();
  toast(res.ok ? `已清理 ${res.deleted} 条废片` : (res.error || '清理失败'));
  loadBatchesAndExports(); pollAll();
}

/* ==================== SHEET MODALS ==================== */
async function openJobFile(job, fn) {
  if (!job) return toast('请先选择一条样本');
  const res = await (await fetch(`/api/job_file?batch=${encodeURIComponent(job.batch_name)}&job_id=${encodeURIComponent(job.job_id)}&file=${encodeURIComponent(fn)}`)).json();
  document.getElementById('sheetTitle').textContent = `${job.job_id} · ${fn}`;
  document.getElementById('sheetBody').innerHTML = res.ok
    ? `<pre class="code">${esc(res.content)}</pre>`
    : `<div style="color:var(--text-3);padding:12px 0;">该样本未包含 ${esc(fn)}。</div>`;
  document.getElementById('sheetBg').classList.add('open');
}

function openSettings() {
  const ai = hubState?.ai_status || {model:'gemini-3-flash-preview', available_models:['gemini-3-flash-preview','gemini-3.1-flash-lite-preview','gemini-3.1-pro-preview']};
  document.getElementById('sheetTitle').textContent = 'AI Agent 模型配置';
  document.getElementById('sheetBody').innerHTML = `
    <div style="display:grid;gap:14px;">
      <div>
        <label class="fld">多模态规划 / 编码 / 视觉审片模型</label>
        <select id="cfgModel" class="inp" style="width:100%;">${ai.available_models.map(m => `<option value="${m}" ${m===ai.model?'selected':''}>${m}</option>`).join('')}</select>
      </div>
      <div>
        <label class="fld">自定义 GEMINI_API_KEY（留空默认使用本机环境变量）</label>
        <input type="password" id="cfgKey" class="inp" style="width:100%;" placeholder="当前已载入 ${ai.key_count || 0} 组本机密钥" />
      </div>
      <div style="display:flex;justify-content:flex-end;gap:8px;">
        <button class="btn" onclick="closeSheet()">取消</button>
        <button class="btn btn-primary" onclick="saveSettings()">保存配置</button>
      </div>
    </div>
  `;
  document.getElementById('sheetBg').classList.add('open');
}

async function saveSettings() {
  const model = document.getElementById('cfgModel').value;
  const key = document.getElementById('cfgKey').value.trim();
  const res = await (await fetch('/api/ai/config', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({model, api_key_override: key})})).json();
  if (!res.ok) return toast(res.error || '配置保存失败');
  closeSheet();
  toast(`已保存配置：${model}`);
  pollAll();
}

function closeSheet() { document.getElementById('sheetBg').classList.remove('open'); }

document.addEventListener('keydown', e => {
  if (!document.getElementById('view-review').classList.contains('active')) return;
  if (['INPUT','SELECT','TEXTAREA'].includes(e.target.tagName)) return;
  if (e.key === 'a' || e.key === 'A') decide('APPROVED');
  if (e.key === 'r' || e.key === 'R') decide('REJECTED_HUMAN');
  if (e.key === 'ArrowLeft') stepRev(-1);
  if (e.key === 'ArrowRight') stepRev(1);
  if (e.key === ' ') { e.preventDefault(); toggleRevPlay(); }
  if (e.key === '[') stepRevFrame(-1);
  if (e.key === ']') stepRevFrame(1);
  if (e.key === '1') setRevViewMode('single');
  if (e.key === '2') setRevViewMode('wipe');
  if (e.key === '3') setRevViewMode('dual');
});

mountIcons();
initWipeController();
if (localStorage.getItem('aura_theme_v2') === 'light') toggleTheme();
syncHdriDropdown();
pollAll(true);
setInterval(() => pollAll(false), 2500);
</script>
</body>
</html>
"""
