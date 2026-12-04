"""AURA Studio — Apple-Crafted Pro macOS Visual OS for Real AI Multi-Agent 3D Production.

Design language:
  - Strict Apple Human Interface Guidelines (Porcelain Light #F5F5F7 default + Apple Pro Dark #1C1C1E toggle)
  - Zero emoji icons — 100% bespoke monoline SF-Symbols-inspired SVG iconography
  - Generous whitespace, hairline borders, subtle frosted translucency, tabular numerals
  - 100% real SQLite, real hardware telemetry, real disk asset scanner, real Gemini 3 Multi-Agent pipeline
"""

STUDIO_HTML = r"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>AURA Studio · 3D 世界模型多 Agent 生产系统</title>
<style>
  :root {
    --bg: #F5F5F7;
    --sidebar: rgba(245, 245, 247, 0.86);
    --surface: #FFFFFF;
    --surface-subtle: #F9F9FB;
    --surface-hover: #F2F2F7;
    --border: rgba(0, 0, 0, 0.08);
    --border-strong: rgba(0, 0, 0, 0.14);
    --text: #1D1D1F;
    --text-2: #515154;
    --text-3: #86868B;
    --accent: #0071E3;
    --accent-hover: #0077ED;
    --accent-soft: rgba(0, 113, 227, 0.10);
    --green: #248A3D;
    --green-soft: rgba(52, 199, 89, 0.13);
    --amber: #B25000;
    --amber-soft: rgba(255, 159, 10, 0.15);
    --red: #D70015;
    --red-soft: rgba(255, 59, 48, 0.12);
    --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.04);
    --shadow-md: 0 2px 6px rgba(0, 0, 0, 0.04), 0 12px 32px rgba(0, 0, 0, 0.04);
    --code-bg: #F5F5F7;
    --code-text: #1D1D1F;
  }

  body.dark {
    --bg: #0E0E10;
    --sidebar: rgba(22, 22, 24, 0.88);
    --surface: #1C1C1E;
    --surface-subtle: #242426;
    --surface-hover: #2C2C2E;
    --border: rgba(255, 255, 255, 0.09);
    --border-strong: rgba(255, 255, 255, 0.16);
    --text: #F5F5F7;
    --text-2: #AEAEB2;
    --text-3: #8E8E93;
    --accent: #0A84FF;
    --accent-hover: #3399FF;
    --accent-soft: rgba(10, 132, 255, 0.16);
    --green: #30D158;
    --green-soft: rgba(48, 209, 88, 0.16);
    --amber: #FF9F0A;
    --amber-soft: rgba(255, 159, 10, 0.18);
    --red: #FF453A;
    --red-soft: rgba(255, 69, 58, 0.16);
    --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.25);
    --shadow-md: 0 4px 20px rgba(0, 0, 0, 0.35);
    --code-bg: #141416;
    --code-text: #E5E5EA;
  }

  * { box-sizing: border-box; -webkit-font-smoothing: antialiased; -moz-osx-font-smoothing: grayscale; }
  body {
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "SF Pro Display", "PingFang SC", "Helvetica Neue", sans-serif;
    background: var(--bg);
    color: var(--text);
    display: flex;
    min-height: 100vh;
    font-size: 13.5px;
    line-height: 1.5;
  }

  svg.ic { width: 16px; height: 16px; stroke: currentColor; fill: none; stroke-width: 1.7; stroke-linecap: round; stroke-linejoin: round; flex-shrink: 0; }
  svg.ic-sm { width: 14px; height: 14px; }
  svg.ic-lg { width: 20px; height: 20px; }

  /* Frosted Apple Sidebar */
  aside {
    width: 244px;
    background: var(--sidebar);
    backdrop-filter: saturate(180%) blur(28px);
    -webkit-backdrop-filter: saturate(180%) blur(28px);
    border-right: 1px solid var(--border);
    display: flex;
    flex-direction: column;
    padding: 20px 14px 16px;
    position: sticky;
    top: 0;
    height: 100vh;
    flex-shrink: 0;
  }

  .brand {
    display: flex; align-items: center; gap: 11px;
    padding: 4px 10px 20px;
  }
  .brand-mark {
    width: 32px; height: 32px; border-radius: 9px;
    background: var(--text); color: var(--surface);
    display: grid; place-items: center;
    box-shadow: var(--shadow-sm);
  }
  .brand h1 { margin: 0; font-size: 15px; font-weight: 600; letter-spacing: -0.02em; }
  .brand span { display: block; font-size: 11px; color: var(--text-3); font-weight: 400; margin-top: 1px; }

  .nav-group-label {
    font-size: 11px; font-weight: 600; color: var(--text-3);
    padding: 10px 10px 6px; letter-spacing: 0.02em;
  }
  .nav-btn {
    width: 100%; border: none; background: transparent; color: var(--text-2);
    padding: 9px 11px; border-radius: 10px; font-size: 13.5px; font-weight: 500;
    cursor: pointer; display: flex; align-items: center; justify-content: space-between;
    transition: background .14s, color .14s; margin-bottom: 2px;
  }
  .nav-btn .left { display: flex; align-items: center; gap: 10px; }
  .nav-btn:hover { background: var(--surface-hover); color: var(--text); }
  .nav-btn.active { background: var(--surface); color: var(--text); font-weight: 600; box-shadow: var(--shadow-sm), inset 0 0 0 1px var(--border); }
  .nav-btn.active svg.ic { color: var(--accent); }
  .nav-pill {
    font-size: 11px; font-weight: 600; padding: 1px 7px; border-radius: 999px;
    background: var(--surface-hover); color: var(--text-2); font-variant-numeric: tabular-nums;
  }
  .nav-btn.active .nav-pill { background: var(--accent-soft); color: var(--accent); }

  /* Sidebar Footer: Real Hardware & AI Status */
  .side-footer { margin-top: auto; display: flex; flex-direction: column; gap: 8px; }
  .sys-box {
    background: var(--surface); border: 1px solid var(--border); border-radius: 12px;
    padding: 11px 12px; font-size: 11.5px; color: var(--text-2);
  }
  .sys-row { display: flex; justify-content: space-between; align-items: center; margin-top: 5px; font-variant-numeric: tabular-nums; }
  .sys-row:first-child { margin-top: 0; }
  .dot { width: 7px; height: 7px; border-radius: 50%; display: inline-block; background: var(--green); margin-right: 6px; }
  .dot.off { background: var(--red); }
  .dot.busy { background: var(--accent); animation: pulse 1.3s infinite; }
  @keyframes pulse { 0%,100%{opacity:1} 50%{opacity:.3} }

  .side-actions { display: flex; gap: 6px; }
  .icon-btn {
    flex: 1; display: flex; align-items: center; justify-content: center; gap: 6px;
    padding: 8px; border-radius: 10px; border: 1px solid var(--border);
    background: var(--surface); color: var(--text-2); font-size: 12px; font-weight: 500; cursor: pointer;
    transition: background .14s, color .14s;
  }
  .icon-btn:hover { background: var(--surface-hover); color: var(--text); }

  /* Main Workspace */
  main { flex: 1; padding: 28px 34px 44px; overflow-y: auto; max-width: 1480px; }
  .view { display: none; }
  .view.active { display: block; }

  .page-header {
    display: flex; justify-content: space-between; align-items: flex-end;
    margin-bottom: 22px; gap: 16px;
  }
  .page-header h2 { margin: 0; font-size: 24px; font-weight: 600; letter-spacing: -0.025em; }
  .page-header p { margin: 4px 0 0; font-size: 13px; color: var(--text-3); }

  /* Surface Card */
  .card {
    background: var(--surface); border: 1px solid var(--border); border-radius: 16px;
    padding: 20px 22px; box-shadow: var(--shadow-md);
  }
  .card-title {
    font-size: 14px; font-weight: 600; letter-spacing: -0.01em; margin: 0 0 14px;
    display: flex; align-items: center; justify-content: space-between; color: var(--text);
  }
  .card-title .left { display: flex; align-items: center; gap: 8px; }

  /* KPI Strip */
  .kpi-strip { display: grid; grid-template-columns: repeat(5, 1fr); gap: 14px; margin-bottom: 18px; }
  .kpi {
    background: var(--surface); border: 1px solid var(--border); border-radius: 14px;
    padding: 15px 18px; box-shadow: var(--shadow-sm);
  }
  .kpi .lbl { font-size: 12px; color: var(--text-3); font-weight: 500; }
  .kpi .val { font-size: 26px; font-weight: 600; letter-spacing: -0.03em; margin-top: 4px; font-variant-numeric: tabular-nums; }
  .kpi .hint { font-size: 11.5px; color: var(--text-3); margin-top: 3px; }

  /* Live Compute & Device Telemetry Strip (macOS Activity Monitor style) */
  .device-card {
    background: var(--surface); border: 1px solid var(--border); border-radius: 16px;
    padding: 15px 18px; margin-bottom: 18px; box-shadow: var(--shadow-sm);
  }
  .device-head {
    display: flex; justify-content: space-between; align-items: center; gap: 12px;
    margin-bottom: 12px; flex-wrap: wrap;
  }
  .device-head-left { display: flex; align-items: center; gap: 9px; font-size: 13px; font-weight: 600; }
  .device-env-badge {
    font-size: 11px; font-weight: 600; padding: 2px 9px; border-radius: 999px;
    background: var(--accent-soft); color: var(--accent);
  }
  .device-worker-badge {
    font-size: 11px; font-weight: 600; padding: 2px 9px; border-radius: 999px;
    background: var(--surface-subtle); color: var(--text-2); display: inline-flex; align-items: center; gap: 5px;
  }
  .device-worker-badge.busy { background: var(--green-soft); color: var(--green); }
  .device-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; }
  .dev-tile {
    background: var(--surface-subtle); border: 1px solid var(--border); border-radius: 12px;
    padding: 11px 13px;
  }
  .dev-top { display: flex; justify-content: space-between; align-items: baseline; gap: 6px; margin-bottom: 4px; }
  .dev-lbl { font-size: 11px; font-weight: 600; color: var(--text-3); text-transform: uppercase; letter-spacing: 0.03em; }
  .dev-pct { font-size: 12px; font-weight: 700; font-variant-numeric: tabular-nums; color: var(--text); }
  .dev-main { font-size: 13.5px; font-weight: 600; color: var(--text); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .dev-bar { height: 5px; border-radius: 999px; background: var(--border); overflow: hidden; margin: 7px 0 6px; }
  .dev-bar > i { display: block; height: 100%; border-radius: 999px; background: var(--accent); transition: width .35s ease; }
  .dev-bar > i.ok { background: var(--green); }
  .dev-bar > i.warn { background: var(--amber); }
  .dev-bar > i.hot { background: var(--red); }
  .dev-sub { font-size: 11px; color: var(--text-3); font-variant-numeric: tabular-nums; display: flex; justify-content: space-between; gap: 6px; }
  @media (max-width: 1180px) { .device-grid { grid-template-columns: repeat(2, 1fr); } }

  /* Multi-Node Fleet Control Plane */
  .cluster-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 12px; }
  .node-card {
    background: var(--surface-subtle); border: 1.5px solid var(--border); border-radius: 13px;
    padding: 12px 14px; cursor: pointer; transition: all .16s; position: relative;
  }
  .node-card:hover { border-color: var(--border-strong); background: var(--surface); }
  .node-card.selected {
    border-color: var(--accent); background: var(--surface);
    box-shadow: 0 0 0 3px var(--accent-soft);
  }
  .node-card.offline { opacity: 0.65; }
  .node-top { display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 6px; }
  .node-name { font-size: 13px; font-weight: 600; color: var(--text); display: flex; align-items: center; gap: 6px; }
  .node-meta { font-size: 11.5px; color: var(--text-2); font-variant-numeric: tabular-nums; line-height: 1.5; }
  .node-actions { display: flex; gap: 6px; margin-top: 9px; flex-wrap: wrap; }

  /* Apple-Pro CC0 Asset Expansion Store */
  .pack-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin-bottom: 14px; }
  .pack-card {
    background: var(--surface-subtle); border: 1px solid var(--border); border-radius: 12px;
    padding: 12px 14px; display: flex; flex-direction: column; justify-content: space-between; gap: 8px;
  }
  .pack-title { font-size: 13px; font-weight: 600; color: var(--text); }
  .pack-desc { font-size: 11.5px; color: var(--text-3); }
  .store-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(185px, 1fr)); gap: 12px; margin-top: 12px; }
  .store-card {
    background: var(--surface-subtle); border: 1px solid var(--border); border-radius: 12px;
    overflow: hidden; display: flex; flex-direction: column; transition: border-color .15s;
  }
  .store-card:hover { border-color: var(--accent); }
  .store-thumb {
    width: 100%; height: 112px; object-fit: cover; background: #141416; display: block;
  }
  .store-body { padding: 10px 11px; display: flex; flex-direction: column; gap: 5px; flex: 1; }
  .store-name { font-size: 12.5px; font-weight: 600; color: var(--text); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .store-sub { font-size: 11px; color: var(--text-3); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .table-wrap { width: 100%; overflow-x: auto; }
  .prog-banner {
    margin-top: 10px; padding: 10px 13px; border-radius: 11px;
    background: var(--accent-soft); border: 1px solid rgba(0,113,227,0.22);
  }
  .prog-row { display: flex; justify-content: space-between; font-size: 12px; font-weight: 600; color: var(--accent); margin-bottom: 6px; font-variant-numeric: tabular-nums; }
  @media (max-width: 1100px) { .pack-grid { grid-template-columns: repeat(2, 1fr); } }

  /* Director Composer (Apple Intelligence style clean bar) */
  .composer { margin-bottom: 20px; }
  .composer-box {
    display: flex; gap: 10px; align-items: center;
    background: var(--surface-subtle); border: 1px solid var(--border-strong);
    border-radius: 13px; padding: 6px 6px 6px 14px;
    transition: border-color .15s, box-shadow .15s;
  }
  .composer-box:focus-within { border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent-soft); background: var(--surface); }
  .composer-box input {
    flex: 1; border: none; background: transparent; color: var(--text);
    font-size: 14px; outline: none; padding: 7px 0;
  }
  .composer-meta {
    display: flex; justify-content: space-between; align-items: center;
    margin-top: 12px; gap: 12px; flex-wrap: wrap;
  }
  .chip-row { display: flex; gap: 6px; flex-wrap: wrap; }
  .chip {
    border: 1px solid var(--border); background: var(--surface-subtle); color: var(--text-2);
    border-radius: 999px; padding: 5px 12px; font-size: 12px; font-weight: 500; cursor: pointer;
    transition: all .14s;
  }
  .chip:hover { border-color: var(--accent); color: var(--accent); background: var(--accent-soft); }

  .inline-params { display: flex; align-items: center; gap: 8px; font-size: 12px; color: var(--text-3); }
  .inline-params select, .inline-params input {
    background: var(--surface-subtle); border: 1px solid var(--border); color: var(--text);
    border-radius: 8px; padding: 5px 9px; font-size: 12px; outline: none; font-family: inherit;
  }

  /* Buttons */
  .btn {
    display: inline-flex; align-items: center; justify-content: center; gap: 6px;
    border-radius: 10px; padding: 8px 15px; font-size: 13px; font-weight: 500;
    cursor: pointer; border: 1px solid var(--border); background: var(--surface); color: var(--text);
    transition: all .14s; white-space: nowrap; font-family: inherit;
  }
  .btn:hover { background: var(--surface-hover); }
  .btn:active { transform: scale(0.985); }
  .btn:disabled { opacity: 0.45; cursor: not-allowed; }
  .btn-primary { background: var(--accent); border-color: transparent; color: #FFFFFF; font-weight: 600; }
  .btn-primary:hover { background: var(--accent-hover); }
  .btn-success { background: var(--green); border-color: transparent; color: #FFFFFF; font-weight: 600; }
  .btn-danger { background: var(--red-soft); border-color: transparent; color: var(--red); font-weight: 600; }
  .btn-danger:hover { background: var(--red); color: #fff; }
  .btn-sm { padding: 5px 10px; font-size: 12px; border-radius: 8px; }

  /* 6-Agent Stepper Strip (Xcode Cloud / macOS Pro style) */
  .agent-strip {
    display: grid; grid-template-columns: repeat(6, 1fr); gap: 10px;
    margin-bottom: 20px;
  }
  .agent-card {
    background: var(--surface); border: 1px solid var(--border); border-radius: 14px;
    padding: 13px 14px; transition: all .2s; position: relative; box-shadow: var(--shadow-sm);
  }
  .agent-card.WORKING { border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent-soft); }
  .agent-card.HEALING { border-color: var(--amber); box-shadow: 0 0 0 3px var(--amber-soft); }
  .agent-card.PASS { border-color: rgba(52, 199, 89, 0.35); }
  .agent-card.ERROR { border-color: var(--red); }
  .ag-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }
  .ag-icon {
    width: 28px; height: 28px; border-radius: 8px; background: var(--surface-subtle);
    color: var(--text-2); display: grid; place-items: center;
  }
  .WORKING .ag-icon { background: var(--accent-soft); color: var(--accent); }
  .PASS .ag-icon { background: var(--green-soft); color: var(--green); }
  .HEALING .ag-icon { background: var(--amber-soft); color: var(--amber); }
  .ERROR .ag-icon { background: var(--red-soft); color: var(--red); }

  .status-pill {
    font-size: 10.5px; font-weight: 600; padding: 2px 8px; border-radius: 999px;
    background: var(--surface-subtle); color: var(--text-3);
  }
  .WORKING .status-pill { background: var(--accent-soft); color: var(--accent); }
  .PASS .status-pill { background: var(--green-soft); color: var(--green); }
  .HEALING .status-pill { background: var(--amber-soft); color: var(--amber); }
  .ERROR .status-pill { background: var(--red-soft); color: var(--red); }
  .ag-title { font-size: 13px; font-weight: 600; color: var(--text); }
  .ag-sub { font-size: 11px; color: var(--text-3); margin-top: 2px; }
  .ag-detail { font-size: 11.5px; color: var(--text-2); margin-top: 8px; line-height: 1.4; min-height: 32px; }

  /* Two-Column Workspace */
  .split-main { display: grid; grid-template-columns: 1.08fr 0.92fr; gap: 20px; align-items: start; }
  .feed { height: 560px; overflow-y: auto; display: flex; flex-direction: column; gap: 10px; padding-right: 4px; }
  .event-row {
    padding: 12px 14px; border-radius: 12px; background: var(--surface-subtle);
    border: 1px solid var(--border);
  }
  .event-row.heal { background: var(--amber-soft); border-color: rgba(255,159,10,.3); }
  .event-row.error { background: var(--red-soft); border-color: rgba(255,59,48,.3); }
  .event-head { display: flex; justify-content: space-between; font-size: 11.5px; color: var(--text-3); margin-bottom: 4px; }
  .event-head b { color: var(--text); font-weight: 600; }
  .event-title { font-size: 13px; font-weight: 600; color: var(--text); margin-bottom: 4px; }
  .event-body {
    font-size: 12px; color: var(--text-2); line-height: 1.55; white-space: pre-wrap; word-break: break-word;
    font-family: ui-monospace, "SF Mono", Menlo, monospace;
  }

  /* Cinema Video Stage */
  .stage-wrap {
    background: #0B0B0D; border-radius: 12px; overflow: hidden;
    border: 1px solid var(--border);
  }
  video { width: 100%; max-height: 490px; display: block; background: #000; }
  .segmented {
    display: flex; gap: 3px; background: var(--surface-subtle); padding: 3px;
    border-radius: 10px; border: 1px solid var(--border); margin-top: 12px; flex-wrap: wrap;
  }
  .seg-btn {
    flex: 1; min-width: 72px; border: none; background: transparent; color: var(--text-2);
    padding: 6px 8px; border-radius: 7px; font-size: 11.5px; font-weight: 500; cursor: pointer;
    transition: all .14s;
  }
  .seg-btn:hover { color: var(--text); }
  .seg-btn.active { background: var(--surface); color: var(--text); font-weight: 600; box-shadow: var(--shadow-sm); }

  .critic-card {
    margin-top: 12px; padding: 13px 15px; border-radius: 12px;
    background: var(--surface-subtle); border: 1px solid var(--border);
  }
  .critic-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; }
  .score-num { font-size: 20px; font-weight: 700; font-variant-numeric: tabular-nums; }
  .score-num.hi { color: var(--green); }
  .score-num.lo { color: var(--amber); }

  /* Review Studio */
  .review-grid { display: grid; grid-template-columns: 440px 1fr; gap: 20px; align-items: start; }
  .gates-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin: 12px 0; }
  .gate-pill {
    padding: 9px 11px; border-radius: 10px; border: 1px solid var(--border);
    background: var(--surface-subtle); font-size: 12px;
  }
  .gate-pill.ok { border-color: rgba(52,199,89,.35); background: var(--green-soft); }
  .gate-pill.fail { border-color: rgba(255,59,48,.35); background: var(--red-soft); }
  .gate-pill span { display: block; font-size: 11px; color: var(--text-3); margin-bottom: 2px; }

  .revise-bar {
    display: flex; gap: 8px; margin: 12px 0;
    padding: 10px; border-radius: 12px; background: var(--surface-subtle); border: 1px solid var(--border);
  }
  .revise-bar input {
    flex: 1; border: 1px solid var(--border); background: var(--surface); color: var(--text);
    border-radius: 8px; padding: 7px 10px; font-size: 12.5px; outline: none;
  }

  .list-box { border: 1px solid var(--border); border-radius: 12px; overflow: hidden; max-height: 330px; overflow-y: auto; }
  .list-row {
    padding: 10px 13px; border-bottom: 1px solid var(--border); cursor: pointer;
    display: flex; justify-content: space-between; align-items: center; font-size: 12.5px;
    transition: background .12s;
  }
  .list-row:last-child { border-bottom: none; }
  .list-row:hover { background: var(--surface-hover); }
  .list-row.active { background: var(--accent-soft); }

  /* Tables & Forms */
  table { width: 100%; border-collapse: collapse; font-size: 13px; }
  th, td { text-align: left; padding: 11px 10px; border-bottom: 1px solid var(--border); }
  th { font-size: 11.5px; font-weight: 600; color: var(--text-3); }
  .form-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
  label.fld { display: block; font-size: 12px; font-weight: 500; color: var(--text-2); margin-bottom: 5px; }
  input.inp, select.inp {
    width: 100%; padding: 8px 11px; border-radius: 9px; border: 1px solid var(--border-strong);
    background: var(--surface-subtle); color: var(--text); font-size: 13px; outline: none; font-family: inherit;
  }
  input.inp:focus, select.inp:focus { border-color: var(--accent); background: var(--surface); box-shadow: 0 0 0 3px var(--accent-soft); }

  /* Modal Sheet */
  .sheet-bg {
    position: fixed; inset: 0; background: rgba(0, 0, 0, 0.38);
    backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px);
    display: none; place-items: center; z-index: 100;
  }
  .sheet-bg.open { display: grid; }
  .sheet {
    width: min(740px, 92vw); max-height: 82vh; overflow-y: auto;
    background: var(--surface); border: 1px solid var(--border);
    border-radius: 18px; padding: 22px 24px; box-shadow: 0 24px 64px rgba(0, 0, 0, 0.24);
  }
  pre.code {
    background: var(--code-bg); color: var(--code-text); border: 1px solid var(--border);
    border-radius: 12px; padding: 14px 16px; overflow-x: auto; font-size: 12px;
    line-height: 1.55; font-family: ui-monospace, "SF Mono", Menlo, monospace;
  }

  #toast {
    position: fixed; left: 50%; bottom: 26px; transform: translateX(-50%);
    background: #1D1D1F; color: #F5F5F7; padding: 10px 18px; border-radius: 999px;
    font-size: 13px; font-weight: 500; box-shadow: 0 10px 28px rgba(0, 0, 0, 0.22);
    display: none; z-index: 200;
  }
  body.dark #toast { background: #F5F5F7; color: #1D1D1F; }

  @media (max-width: 1240px) {
    .agent-strip { grid-template-columns: repeat(3, 1fr); }
    .kpi-strip { grid-template-columns: repeat(3, 1fr); }
    .split-main, .review-grid, .form-2 { grid-template-columns: 1fr; }
  }
</style>
</head>
<body>

<aside>
  <div class="brand">
    <div class="brand-mark" id="brandLogo"></div>
    <div>
      <h1>AURA Studio</h1>
      <span>世界模型 4D 生产系统</span>
    </div>
  </div>

  <div class="nav-group-label">工作空间</div>
  <button class="nav-btn active" onclick="switchView('prod', this)">
    <span class="left"><span data-ic="sparkles"></span>智能生产</span>
    <span class="nav-pill" id="pillActive">待命</span>
  </button>
  <button class="nav-btn" onclick="switchView('review', this)">
    <span class="left"><span data-ic="film"></span>审片工作台</span>
    <span class="nav-pill" id="pillReview">0</span>
  </button>
  <button class="nav-btn" onclick="switchView('assets', this)">
    <span class="left"><span data-ic="cube"></span>3D 资产库</span>
    <span class="nav-pill" id="pillAssets">0</span>
  </button>
  <button class="nav-btn" onclick="switchView('batches', this)">
    <span class="left"><span data-ic="layers"></span>批次与交付</span>
    <span class="nav-pill" id="pillApproved">0</span>
  </button>

  <div class="side-footer">
    <div class="sys-box">
      <div class="sys-row">
        <span><span class="dot" id="aiDot"></span><b id="aiModelShort">Gemini 3</b></span>
        <span id="aiStatusTxt" style="color:var(--green);font-weight:600;">在线</span>
      </div>
      <div class="sys-row"><span style="color:var(--text-3);">计算节点</span><span id="hwChip">-</span></div>
      <div class="sys-row"><span style="color:var(--text-3);">显存 / 内存</span><span id="hwMem">-</span></div>
      <div class="sys-row"><span style="color:var(--text-3);">GPU / 进程</span><span id="hwGpuState">-</span></div>
      <div class="sys-row"><span style="color:var(--text-3);">存储可用</span><span id="hwDisk">-</span></div>
    </div>
    <div class="side-actions">
      <button class="icon-btn" onclick="openSettings()"><span data-ic="sliders"></span>模型设置</button>
      <button class="icon-btn" onclick="toggleTheme()" id="themeBtn"><span data-ic="moon"></span>深色</button>
    </div>
  </div>
</aside>

<main>
  <!-- ==================== 1. AI PRODUCTION STUDIO ==================== -->
  <section id="view-prod" class="view active">
    <div class="page-header">
      <div>
        <h2>智能生产中控台</h2>
        <p>由 6 个真实 Gemini 3 多模态 Agent 协同完成规划、合规审计、3D 造景编程、多通道渲染、视觉自愈与双语标注。</p>
      </div>
      <button class="btn" onclick="pollAll()"><span data-ic="refresh"></span>同步状态</button>
    </div>

    <!-- Multi-Node Fleet Control Plane (Local + Colab / Cloud GPUs) -->
    <div class="device-card" id="clusterCard"></div>

    <!-- Real-Time Device & GPU Compute Telemetry (Selected Node, Auto-polled every 2s) -->
    <div class="device-card" id="deviceCard"></div>

    <div class="kpi-strip" id="kpiStrip"></div>

    <!-- Natural Language Director Composer -->
    <div class="card composer">
      <div class="card-title">
        <span class="left"><span data-ic="sparkles"></span>自然语言导演指令</span>
        <span style="font-size:12px;color:var(--text-3);font-weight:400;">直接描述场景、物理动作与运镜，Agent 将自主编写 Blender Python 3D 场景代码并执行</span>
      </div>
      <div class="composer-box">
        <input id="missionBrief" type="text"
          value="电影级写实室内世界模型样本：在温暖橡木地板与自然窗光（interior_wood）下，摆放真实扫描 CC0 现代布艺沙发、实木圆茶几、设计师扶手椅与热带绿植，茶几表面严丝合缝贴放复古莱卡胶片摄影机与黄铜提灯（1:1真实物理比例），相机在前半球安全距离执行 55 度电影滑轨缓入缓出环绕推镜"
          placeholder="描述你想生产的写实 3D 世界模型场景（自动调用资产库真实扫描 PBR 模型与真实物理贴地约束）..." />
        <button class="btn btn-primary" id="btnLaunch" onclick="launchMission()"><span data-ic="play"></span>开始智能生产</button>
        <button class="btn btn-danger" id="btnStop" onclick="stopMission()" style="display:none;"><span data-ic="stop"></span>中止</button>
      </div>
      <div class="composer-meta">
        <div class="chip-row">
          <button class="chip" onclick="usePreset('电影级写实室内世界模型样本：在温暖橡木地板与自然窗光（interior_wood）下，摆放真实扫描 CC0 现代布艺沙发、实木圆茶几、设计师扶手椅与热带绿植，茶几表面严丝合缝贴放复古莱卡胶片摄影机与黄铜提灯（1:1真实物理比例），相机在前半球安全距离执行 55 度电影滑轨缓入缓出环绕推镜')">暖光橡木客厅与胶片机</button>
          <button class="chip" onclick="usePreset('工业级写实车间世界模型样本：在沧桑水泥地坪与工坊墙面（industrial_concrete）下，摆放真实扫描 CC0 钢铁货架、工业金属圆桶、电控配电箱、复古咖啡手推车与纸箱，台面贴放机械收银机与黄铜提灯，电影柔光慢速侧移推进运镜')">工业工坊货架与手推车</button>
          <button class="chip" onclick="usePreset('写实街景暮光世界模型样本：在室外沥青街道与工业日落天空 HDRI（outdoor_asphalt）下，停放真实扫描 CC0 遮罩复古汽车，旁立铸铁街灯、工业金属桶与纸箱道具，相机低角度 50 度平滑电影环绕跟拍')">日落街头遮罩复古车</button>
          <button class="chip" onclick="usePreset('复古导演工作室写实特写：在专业影棚 HDRI 与橡木地板（interior_wood）下，中央放置巴洛克古典木质控制台，台面使用 place_on_top 精准贴放复古胶片摄影机与黄铜提灯，两侧配皮质扶手椅与绿植，45 度舒缓电影弧线推镜')">复古巴洛克导演工作室</button>
        </div>
        <div class="inline-params">
          <span>执行节点</span><select id="mTargetNode"><option value="local">本地主机</option></select>
          <span>场景母库</span><select id="mMasterScene"><option value="AUTO" selected>自动匹配母场景 (.blend)</option><option value="NONE">自由拼装（不用母场景）</option></select>
          <span>批次</span><input id="mBatch" value="WM_AI_STUDIO" style="width:116px;" />
          <span>数量</span><select id="mCount"><option value="1" selected>1 条</option><option value="2">2 条</option><option value="3">3 条</option><option value="5">5 条</option></select>
          <span>画幅</span><select id="mRes"><option value="640x360" selected>640×360 快速验证</option><option value="1280x720">1280×720 HD</option><option value="1920x1080">1920×1080 FHD</option></select>
          <span>时长</span><select id="mDur"><option value="1.5" selected>1.5s</option><option value="2.5">2.5s</option><option value="4.0">4.0s</option><option value="5.0">5.0s</option></select>
          <span>引擎</span><select id="mEngine"><option value="BLENDER_EEVEE" selected>EEVEE 极速</option><option value="CYCLES">Cycles 光追</option></select>
          <span>HDRI</span><select id="mHdri"><option value="AUTO" selected>自动匹配资产库</option></select>
        </div>
      </div>
    </div>

    <!-- 6-Agent Live Stepper -->
    <div class="agent-strip" id="agentStrip"></div>

    <!-- Live Agent Execution Feed + Cinema Output Preview -->
    <div class="split-main">
      <div class="card">
        <div class="card-title">
          <span class="left"><span data-ic="code"></span>Agent 实时执行与自愈日志</span>
          <span id="runTag" style="font-size:12px;color:var(--text-3);font-weight:400;">持久化存储于本地 SQLite</span>
        </div>
        <div class="feed" id="agentFeed"></div>
      </div>

      <div class="card">
        <div class="card-title">
          <span class="left"><span data-ic="film"></span>最新产出 · 6 通道检视</span>
          <div style="display:flex;gap:6px;">
            <button class="btn btn-sm" onclick="openJobFile(latestJob,'ai_scene_code.py')"><span data-ic="code"></span>源码</button>
            <button class="btn btn-sm" onclick="openJobFile(latestJob,'description.json')"><span data-ic="tag"></span>标注</button>
          </div>
        </div>
        <div class="stage-wrap">
          <video id="prodVideo" controls autoplay loop muted playsinline></video>
        </div>
        <div class="segmented" id="prodChannels"></div>
        <div class="critic-card" id="prodCritic"></div>
      </div>
    </div>
  </section>

  <!-- ==================== 2. REVIEW STUDIO ==================== -->
  <section id="view-review" class="view">
    <div class="page-header">
      <div>
        <h2>审片与定向修订工作台</h2>
        <p>查看全部已产出真实样本的多通道视频与 6 关量化指标；快捷键 A 通过、R 驳回，或直接输入意见让 AI 重改。</p>
      </div>
      <div style="display:flex;gap:8px;align-items:center;">
        <span id="revCounter" class="device-env-badge">0 / 0</span>
        <button class="btn btn-sm" onclick="stepRev(-1)">上一条 [←]</button>
        <button class="btn btn-sm" onclick="stepRev(1)">下一条 [→]</button>
        <select id="revFilter" class="inp" style="width:190px;" onchange="loadReview()">
          <option value="NEEDS_REVIEW" selected>待审队列（与角标一致）</option>
          <option value="ALL">全部样本（待审优先）</option>
          <option value="AUTO_QA_PASS">仅待人工终审</option>
          <option value="APPROVED">已通过交付</option>
          <option value="AUTO_QA_FAIL">机检未通过</option>
          <option value="PENDING">待执行 (PENDING)</option>
          <option value="REJECTED_HUMAN">人工已驳回</option>
        </select>
        <button class="btn" onclick="loadReview()"><span data-ic="refresh"></span>刷新</button>
      </div>
    </div>

    <div class="review-grid">
      <div class="card">
        <div class="stage-wrap">
          <video id="revVideo" controls autoplay loop muted playsinline></video>
        </div>
        <div class="segmented" id="revChannels"></div>
      </div>

      <div class="card">
        <div id="revHeader" style="font-size:14px;font-weight:600;margin-bottom:4px;"></div>
        <div id="revSub" style="font-size:12.5px;color:var(--text-3);margin-bottom:10px;"></div>
        <div class="gates-grid" id="revGates"></div>
        <div class="critic-card" id="revCritic" style="margin-top:0;margin-bottom:12px;"></div>

        <!-- Human-in-the-loop AI Revision Bar -->
        <div class="revise-bar">
          <input id="reviseNote" placeholder="输入具体修改意见（例如：第1帧被横梁挡住了，把起飞相机后退3米并拉亮主光），提交给 Agent 3 自动重写重渲..." />
          <button class="btn btn-primary btn-sm" onclick="submitRevision()"><span data-ic="sparkles"></span>让 AI 定向重改</button>
        </div>

        <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:14px;">
          <button class="btn btn-success btn-sm" onclick="decide('APPROVED')"><span data-ic="check"></span>通过 [A]</button>
          <select id="rejReason" class="inp" style="width:160px;padding:5px 8px;font-size:12px;">
            <option value="穿模/悬空">穿模 / 悬空</option>
            <option value="运镜穿墙/遮挡">运镜穿墙 / 遮挡</option>
            <option value="物理运动不自然">物理运动不自然</option>
            <option value="光影质感未达标">光影质感未达标</option>
          </select>
          <button class="btn btn-danger btn-sm" onclick="decide('REJECTED_HUMAN')"><span data-ic="x"></span>驳回 [R]</button>
          <button class="btn btn-primary btn-sm" id="btnAutoHeal" onclick="runOrHealJob()"><span data-ic="sparkles"></span>AI 自动运行 / 修复</button>
          <button class="btn btn-sm" onclick="openJobFile(revCur,'ai_scene_code.py')"><span data-ic="code"></span>查看 3D 源码</button>
          <button class="btn btn-sm" onclick="openJobFile(revCur,'description.json')"><span data-ic="tag"></span>查看双语标注</button>
          <button class="btn btn-sm btn-danger" onclick="deleteCurrentReviewJob()"><span data-ic="trash"></span>删除此样本</button>
        </div>

        <div class="list-box" id="revList"></div>
      </div>
    </div>
  </section>

  <!-- ==================== 3. ASSET LIBRARY ==================== -->
  <section id="view-assets" class="view">
    <div class="page-header">
      <div>
        <h2>3D 资产与版权合规库</h2>
        <p>直连 Poly Haven 1,200+ 官方 CC0 扫描级模型与 HDRI，支持一键按场景扩容、同步云端 Colab GPU 及本地自定义模型入库。</p>
      </div>
      <div style="display:flex;gap:8px;align-items:center;">
        <label style="display:inline-flex;align-items:center;gap:6px;font-size:12px;color:var(--text-2);cursor:pointer;">
          <input type="checkbox" id="phSyncRemotes" checked /> 同步安装到在线 Colab GPU
        </label>
        <select id="phRes" class="inp" style="width:110px;padding:6px 9px;font-size:12px;">
          <option value="1k" selected>1K 极速</option>
          <option value="2k">2K 高清</option>
        </select>
      </div>
    </div>

    <!-- PolyHaven 1,200+ Official CC0 Expansion Store -->
    <div class="card" style="margin-bottom:18px;">
      <div class="card-title">
        <span class="left"><span data-ic="sparkles"></span>Poly Haven 官方 CC0 资产扩展商店（100% 商用安全）</span>
        <span id="phCatalogMeta" style="font-size:12px;color:var(--text-3);font-weight:400;">加载中...</span>
      </div>

      <!-- 4 One-Click Multi-Domain Scene Expansion Packs -->
      <div class="pack-grid">
        <div class="pack-card">
          <div><div class="pack-title">工业车间与机械道具包</div><div class="pack-desc">6 PBR 模型 + 2 工业/室内 HDRI</div></div>
          <button class="btn btn-primary btn-sm" onclick="installScenePack('industrial', this)"><span data-ic="download"></span>一键扩充入库</button>
        </div>
        <div class="pack-card">
          <div><div class="pack-title">现代室内与家居软装包</div><div class="pack-desc">6 家具/灯具模型 + 2 室内 HDRI</div></div>
          <button class="btn btn-primary btn-sm" onclick="installScenePack('interior', this)"><span data-ic="download"></span>一键扩充入库</button>
        </div>
        <div class="pack-card">
          <div><div class="pack-title">城市街景与户外设施包</div><div class="pack-desc">6 街道/户外道具 + 2 城市 HDRI</div></div>
          <button class="btn btn-primary btn-sm" onclick="installScenePack('outdoor_urban', this)"><span data-ic="download"></span>一键扩充入库</button>
        </div>
        <div class="pack-card">
          <div><div class="pack-title">自然生态与岩石植物包</div><div class="pack-desc">6 植物/岩石模型 + 2 自然 HDRI</div></div>
          <button class="btn btn-primary btn-sm" onclick="installScenePack('nature', this)"><span data-ic="download"></span>一键扩充入库</button>
        </div>
      </div>

      <!-- Live Search Bar -->
      <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:10px;">
        <div class="segmented" style="margin:0;width:auto;">
          <button class="seg-btn active" id="phTabModels" onclick="switchPhType('models')">3D PBR 模型</button>
          <button class="seg-btn" id="phTabHdris" onclick="switchPhType('hdris')">真实天空球 HDRI</button>
        </div>
        <input id="phQuery" class="inp" style="flex:1;min-width:200px;" placeholder="输入英文关键词搜索（如 chair / table / industrial / lamp / plant / street / studio）" onkeydown="if(event.key==='Enter') loadPolyhavenStore()" />
        <button class="btn" onclick="loadPolyhavenStore()">搜索目录</button>
        <button class="btn btn-primary btn-sm" id="btnBatchPH" onclick="installVisiblePHBatch()"><span data-ic="download"></span>批量入库本页前 6 项</button>
      </div>
      <div class="chip-row" id="phCatChips" style="margin-bottom:8px;"></div>
      <div class="store-grid" id="phStoreGrid"></div>
    </div>

    <!-- Local Disk Scan & Direct Custom Model Upload -->
    <div class="card" style="margin-bottom:18px;">
      <div class="card-title">
        <span class="left"><span data-ic="folder"></span>本地目录扫盘 &amp; 自定义 3D 模型直传</span>
        <span style="font-size:12px;color:var(--text-3);font-weight:400;">支持 .glb / .gltf / .fbx / .obj / .blend / .hdr / .exr</span>
      </div>
      <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-bottom:10px;">
        <input id="scanDir" class="inp" style="flex:1;min-width:240px;" value="./assets" placeholder="输入本地 3D 模型与 HDRI 目录绝对路径" />
        <select id="scanLic" class="inp" style="width:190px;">
          <option value="CC0">CC0 开源公共领域</option>
          <option value="CUSTOM_OWNED">CUSTOM_OWNED 自研原创</option>
          <option value="COMMERCIAL_TRAIN_LICENSED">商用模型训练授权</option>
        </select>
        <button class="btn" onclick="scanLocalAssets()"><span data-ic="folder"></span>扫描本地目录入库</button>
      </div>
      <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap;padding-top:10px;border-top:1px solid var(--border);">
        <input type="file" id="customAssetFile" accept=".glb,.gltf,.fbx,.obj,.blend,.hdr,.exr" style="font-size:12px;color:var(--text-2);" />
        <select id="uploadLic" class="inp" style="width:190px;">
          <option value="CUSTOM_OWNED">CUSTOM_OWNED 自研 / AI 生成</option>
          <option value="CC0">CC0 开源公共领域</option>
          <option value="COMMERCIAL_TRAIN_LICENSED">商用模型训练授权</option>
        </select>
        <button class="btn btn-primary btn-sm" id="btnUploadAsset" onclick="uploadCustomAsset()"><span data-ic="download"></span>直接上传并入库</button>
      </div>
    </div>

    <div class="card">
      <div class="card-title">
        <span class="left"><span data-ic="shield"></span>已入库合规资产台账</span>
        <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
          <input id="assetSearchInp" class="inp" style="width:200px;padding:5px 10px;font-size:12px;" placeholder="筛选已入库资产 ID / 名称..." oninput="renderAssetsTable()" />
          <select id="assetCatFilter" class="inp" style="width:140px;padding:5px 8px;font-size:12px;" onchange="renderAssetsTable()">
            <option value="ALL">全部分类</option>
            <option value="3d_scene">母场景 (.blend)</option>
            <option value="3d_model">3D 模型</option>
            <option value="hdri_sky">HDRI 天空球</option>
          </select>
          <span id="assetTotalBadge" class="device-env-badge">0 项</span>
        </div>
      </div>
      <div class="table-wrap"><table>
        <thead><tr><th>资产 ID</th><th>名称</th><th>分类</th><th>文件路径 / 健康状态</th><th>授权 / 操作</th></tr></thead>
        <tbody id="assetTbody"></tbody>
      </table></div>
    </div>
  </section>

  <!-- ==================== 4. BATCHES & DELIVERY ==================== -->
  <section id="view-batches" class="view">
    <div class="page-header">
      <div>
        <h2>真实批次队列与客户交付</h2>
        <p>管理所有真实生产批次，清理废弃测试批次，并一键导出仅含人工终审通过（APPROVED）样本的客户交付压缩包。</p>
      </div>
    </div>

    <div class="card" style="margin-bottom:18px;">
      <div class="card-title">
        <span class="left"><span data-ic="layers"></span>生产批次总览（100% 真实数据库记录）</span>
        <button class="btn btn-sm btn-danger" onclick="purgeWasteJobs()"><span data-ic="trash"></span>一键清理全部驳回/失败废片</button>
      </div>
      <div class="table-wrap"><table>
        <thead><tr><th>批次名称</th><th>总样本</th><th>待执行</th><th>待审</th><th>已通过</th><th>未通过/驳回</th><th>操作</th></tr></thead>
        <tbody id="batchTbody"></tbody>
      </table></div>
    </div>

    <div class="card">
      <div class="card-title">
        <span class="left"><span data-ic="download"></span>已生成客户交付包（含 manifest.csv + QA 报告 + SHA-256 + 授权清单）</span>
        <button class="btn btn-primary btn-sm" onclick="exportBatch('')"><span data-ic="download"></span>导出全部已通过样本</button>
      </div>
      <div class="table-wrap"><table>
        <thead><tr><th>交付包文件名</th><th>体积</th><th>生成时间</th><th>下载</th></tr></thead>
        <tbody id="exportTbody"></tbody>
      </table></div>
    </div>
  </section>
</main>

<!-- Sheet Modal -->
<div class="sheet-bg" id="sheetBg" onclick="if(event.target===this) closeSheet()">
  <div class="sheet">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
      <h3 id="sheetTitle" style="margin:0;font-size:16px;font-weight:600;">详情</h3>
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

const CH_NAMES = {
  'compare_hud_vertical.mp4': '4联 HUD',
  'clay_lod2.mp4': '白模 LOD2',
  'target.mp4': 'Target 成片',
  'clay_lod0_box.mp4': '粗白模 LOD0',
  'aux_depth.mp4': '深度 Depth',
  'aux_normal.mp4': '法线 Normal',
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
let prodCh = 'compare_hud_vertical.mp4';
let revJobs = [];
let revCur = null;
let revCh = 'compare_hud_vertical.mp4';
let lastEvKey = '';

function esc(s) { return String(s || '').replace(/[&<>]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;'}[c])); }
function toast(msg) {
  const t = document.getElementById('toast');
  t.textContent = msg; t.style.display = 'block';
  clearTimeout(t._tm); t._tm = setTimeout(() => t.style.display = 'none', 3600);
}

function toggleTheme() {
  const isDark = document.body.classList.toggle('dark');
  localStorage.setItem('aura_theme', isDark ? 'dark' : 'light');
  document.getElementById('themeBtn').innerHTML = (isDark ? ICONS.sun + '浅色' : ICONS.moon + '深色');
}

function switchView(id, btn, keepBatchFilter = false) {
  document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));
  document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
  document.getElementById('view-' + id).classList.add('active');
  if (btn) btn.classList.add('active');
  const pv = document.getElementById('prodVideo');
  const rv = document.getElementById('revVideo');
  if (pv) { if (id === 'prod' && pv.src) pv.play().catch(()=>{}); else pv.pause(); }
  if (rv) { if (id === 'review' && rv.src) rv.play().catch(()=>{}); else rv.pause(); }
  if (id === 'review') { if (!keepBatchFilter) revBatchFilter = ''; loadReview(); }
  if (id === 'assets') loadAssets();
  if (id === 'batches') loadBatchesAndExports();
}

function usePreset(text) {
  document.getElementById('missionBrief').value = text;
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
  }
  pollAll();
}

function openAddNodeModal() {
  document.getElementById('sheetTitle').textContent = '接入 Colab / 云端 GPU 算力节点';
  document.getElementById('sheetBody').innerHTML = `
    <div style="font-size:12.5px;color:var(--text-2);line-height:1.65;margin-bottom:14px;">
      在 Google Colab 运行 <b>Cell 5（一键连接本地总控）</b>，复制输出的 1 行配对码贴入下方即可。<br>
      接入后，本地总控会自动同步 Gemini API Key、每 2 秒监控云端 GPU / 显存 / 温度 / 6-Agent 进度，并支持一键拉取云端成片到本地硬盘。
    </div>
    <label style="display:block;font-size:12px;font-weight:600;margin-bottom:6px;">Colab 一键配对码（推荐）或远程节点 URL</label>
    <input id="nodePairInp" class="inp" style="width:100%;margin-bottom:10px;" placeholder="粘贴 AURA_NODE::https://xxxx.trycloudflare.com::aura_wk_xxxx" />
    <label style="display:block;font-size:12px;font-weight:600;margin-bottom:6px;">自定义节点名称（可选，留空自动识别 GPU 型号）</label>
    <input id="nodeNameInp" class="inp" style="width:100%;margin-bottom:16px;" placeholder="例如：Colab Pro+ Tesla T4 / A100" />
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
  btn.disabled = true; btn.textContent = '正在测速与同步 Key...';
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
    toast(`已接入 ${res.name}（延迟 ${res.latency_ms}ms${res.key_synced ? ' · AI Key 已自动同步' : ''}）`);
    pollAll();
  } catch (e) {
    toast('请求失败：' + e.message);
    btn.disabled = false; btn.textContent = '测速并接入集群';
  }
}

async function removeNode(nid, evt) {
  if (evt) evt.stopPropagation();
  if (!confirm('确认从总控集群中移除该远程算力节点？')) return;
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
  toast(`正在从云端拉取 ${jobId}（6 通道视频 + 4D 轨迹 + .blend）到本地 SSD...`);
  const res = await (await fetch('/api/cluster/pull_job', {
    method: 'POST', headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({node_id: nid, batch_name: batch, job_id: jobId}),
  })).json();
  if (res.ok) {
    toast(`拉取成功！${res.job_id}（${res.files_extracted} 文件 / ${res.size_mb} MB）已存入本地硬盘并入库审片台`);
    latestJob = null;
    pollAll();
  } else {
    toast(res.error || '拉取失败');
  }
}

function renderCluster(cl) {
  clusterState = cl;
  const nodes = cl.nodes || [];
  if (!nodes.some(n => n.node_id === selectedNodeId)) selectedNodeId = 'local';

  // Sync Target Node dropdown without losing user's choice
  const sel = document.getElementById('mTargetNode');
  if (sel) {
    const prev = sel.value;
    const opts = [];
    if (nodes.length > 1) opts.push(['auto', '自动调度（优先空闲云端 GPU）']);
    nodes.forEach(n => {
      const st = !n.online ? '离线' : ((n.agents?.running) ? '渲染中' : '空闲');
      opts.push([n.node_id, `${n.name} (${st})`]);
    });
    const sig = opts.map(o => o.join('=')).join('|');
    if (sel.dataset.sig !== sig) {
      sel.dataset.sig = sig;
      sel.innerHTML = opts.map(([v, l]) => `<option value="${esc(v)}">${esc(l)}</option>`).join('');
      if (opts.some(([v]) => v === prev)) sel.value = prev;
      else if (nodes.length > 1) sel.value = nodes[1].node_id;
    }
  }

  document.getElementById('clusterCard').innerHTML = `
    <div class="device-head">
      <div class="device-head-left">
        <span data-ic="layers">${ICONS.layers}</span>
        <span>多机算力集群总控</span>
        <span class="device-env-badge">${cl.online_nodes} / ${cl.total_nodes} 节点在线</span>
        ${cl.remote_gpu_online > 0 ? `<span class="device-worker-badge busy"><span class="dot busy" style="margin:0;"></span>${cl.remote_gpu_online} 台云端 GPU 联动中</span>` : `<span class="device-worker-badge">点击右侧可接入 Colab / 云端 GPU</span>`}
      </div>
      <div style="display:flex;gap:8px;align-items:center;">
        <span style="font-size:11.5px;color:var(--text-3);">点击任意节点卡片即可切换监控其硬件与 6-Agent 实时进度</span>
        <button class="btn btn-primary btn-sm" onclick="openAddNodeModal()"><span data-ic="sparkles">${ICONS.sparkles}</span>接入 Colab / 云端 GPU</button>
      </div>
    </div>
    <div class="cluster-grid">
      ${nodes.map(n => {
        const t = n.telemetry || {};
        const g = t.gpu || null;
        const ag = n.agents || {};
        const isSel = n.node_id === selectedNodeId;
        const activeAgent = (ag.agents_meta || []).find(a => (ag.agent_states?.[a.id]?.status === 'WORKING' || ag.agent_states?.[a.id]?.status === 'HEALING'));
        const statusStr = !n.online ? '离线' : (t.blender_active ? `Blender 渲染中 (${t.blender_workers[0].elapsed})` : (ag.running ? `执行中 · ${activeAgent ? activeAgent.name.replace(' Agent','') : '6-Agent'}` : '待命空闲'));
        const hwLine = !n.online
          ? `连接异常：${n.error || '超时'}`
          : (g && g.vram_total_mb
              ? `GPU ${g.util_pct ?? 0}% · 显存 ${g.vram_used_mb}/${g.vram_total_mb}MiB · ${g.temp_c}°C · 内存 ${t.ram_used_gb}/${t.ram_total_gb}G`
              : `${t.cpu_model || t.chip} · 内存 ${t.ram_used_gb}/${t.ram_total_gb}GB · 可用 ${t.disk_free_gb}GB`);
        const lj = ag.latest_job;
        return `<div class="node-card ${isSel ? 'selected' : ''} ${!n.online ? 'offline' : ''}" onclick="selectNode('${esc(n.node_id)}')">
          <div class="node-top">
            <div class="node-name">
              <span class="dot ${!n.online ? 'off' : (ag.running || t.blender_active ? 'busy' : '')}" style="margin:0;"></span>
              <span>${esc(n.name)}</span>
            </div>
            <span class="status-pill" style="${!n.online ? 'color:var(--red);background:var(--red-soft);' : (ag.running || t.blender_active ? 'color:var(--accent);background:var(--accent-soft);' : 'color:var(--green);background:var(--green-soft);')}">${esc(statusStr)}</span>
          </div>
          <div class="node-meta">${esc(hwLine)}</div>
          <div class="node-meta" style="color:var(--text-3);">
            ${n.is_local ? '主控本机 · 0ms' : `延迟 ${n.latency_ms ?? '-'}ms · 已产出 ${n.stats?.total ?? 0} 条`}
            ${lj ? ` · 最新 ${esc(lj.job_id)}` : ''}
          </div>
          ${!n.is_local ? `<div class="node-actions">
            ${lj ? `<button class="btn btn-sm" onclick="pullRemoteJob('${esc(n.node_id)}','${esc(lj.batch_name)}','${esc(lj.job_id)}',event)">${ICONS.download}拉取 ${esc(lj.job_id)} 到本地</button>` : ''}
            ${ag.running ? `<button class="btn btn-danger btn-sm" onclick="event.stopPropagation();stopNode('${esc(n.node_id)}')">中止云端</button>` : ''}
            <button class="btn btn-sm" onclick="removeNode('${esc(n.node_id)}',event)">移除</button>
          </div>` : ''}
        </div>`;
      }).join('')}
    </div>
  `;
}

async function pollAll() {
  const [hub, ov, hw, cl] = await Promise.all([
    fetch('/api/agents/state').then(r => r.json()),
    fetch('/api/overview').then(r => r.json()),
    fetch('/api/telemetry').then(r => r.json()),
    fetch('/api/cluster/status').then(r => r.json()).catch(() => null),
  ]);
  hubState = hub;
  if (cl) renderCluster(cl);

  // Determine which node is currently being monitored on the dashboard
  const activeNode = (cl?.nodes || []).find(n => n.node_id === selectedNodeId && n.online && n.telemetry) || null;
  const viewHw = activeNode ? activeNode.telemetry : hw;
  const viewHub = (activeNode && !activeNode.is_local && activeNode.agents) ? activeNode.agents : hub;
  const isRemoteView = !!(activeNode && !activeNode.is_local);

  // Sidebar live telemetry & AI status (always reflects Local Master AI + selected node hardware)
  const ai = hub.ai_status;
  const gpu = viewHw.gpu || null;
  const anyRunning = hub.running || (cl?.nodes || []).some(n => !n.is_local && n.online && n.agents?.running);
  document.getElementById('aiDot').className = 'dot ' + (!ai.connected ? 'off' : (anyRunning ? 'busy' : ''));
  document.getElementById('aiModelShort').textContent = ai.model.replace('-preview', '');
  document.getElementById('aiStatusTxt').textContent = !ai.connected ? '未配置' : (anyRunning ? '集群执行中' : '在线');
  document.getElementById('aiStatusTxt').style.color = !ai.connected ? 'var(--red)' : (anyRunning ? 'var(--accent)' : 'var(--green)');
  document.getElementById('hwChip').textContent = gpu ? gpu.name : viewHw.chip;
  document.getElementById('hwMem').textContent = gpu && gpu.vram_total_mb
    ? `${gpu.vram_used_gb}/${gpu.vram_total_gb}G · ${viewHw.ram_used_gb}/${viewHw.ram_total_gb}G`
    : `${viewHw.ram_used_gb}/${viewHw.ram_total_gb} GB`;
  document.getElementById('hwGpuState').textContent = viewHw.blender_active
    ? `渲染中 (${viewHw.blender_workers[0].elapsed})`
    : (gpu && gpu.util_pct !== null ? `GPU ${gpu.util_pct}% · ${gpu.temp_c}°C` : `负载 ${viewHw.load_1m}`);
  document.getElementById('hwDisk').textContent = `${viewHw.disk_free_gb} / ${viewHw.disk_total_gb} GB`;

  // Auto-select Cycles GPU engine once when running on Colab / Linux NVIDIA GPU
  if (!window._auraEngineSynced && viewHw.default_engine) {
    window._auraEngineSynced = true;
    const engSel = document.getElementById('mEngine');
    if (engSel && viewHw.default_engine === 'CYCLES') engSel.value = 'CYCLES';
  }

  // Live Device & GPU Compute Telemetry Card (Selected Node)
  const barCls = p => (p >= 85 ? 'hot' : (p >= 65 ? 'warn' : 'ok'));
  const gpuPct = gpu ? (gpu.util_pct !== null ? gpu.util_pct : gpu.vram_pct) : 0;
  const gpuTitle = gpu ? gpu.name : '未检测到独立 GPU';
  const gpuSubL = gpu && gpu.vram_total_mb
    ? `显存 ${gpu.vram_used_mb} / ${gpu.vram_total_mb} MiB (${gpu.vram_pct}%)`
    : (gpu ? `统一内存 ${gpu.vram_used_gb} / ${gpu.vram_total_gb} GB` : 'CPU 模式');
  const gpuSubR = gpu && gpu.temp_c !== null
    ? `${gpu.temp_c}°C · ${gpu.power_w}/${gpu.power_limit_w}W`
    : (gpu ? gpu.backend : '-');

  const w0 = (viewHw.blender_workers && viewHw.blender_workers.length) ? viewHw.blender_workers[0] : null;
  const workerBadgeCls = viewHw.blender_active ? 'device-worker-badge busy' : 'device-worker-badge';
  const workerBadgeTxt = w0
    ? `Blender 正在渲染 · PID ${w0.pid} · CPU ${w0.cpu_pct}% · ${w0.elapsed}`
    : (viewHub.running ? 'Agent 编排 / VLM 质检运行中' : 'Blender 渲染进程待命');
  const workerPct = w0 ? Math.min(100, Math.round(w0.cpu_pct / Math.max(1, viewHw.cpu_cores) * 100)) : (viewHub.running ? 35 : 0);

  document.getElementById('deviceCard').innerHTML = `
    <div class="device-head">
      <div class="device-head-left">
        <span data-ic="cube">${ICONS.cube}</span>
        <span>${isRemoteView ? `远程实时监控 · ${esc(activeNode.name)}` : '当前节点实时工作状态'}</span>
        <span class="device-env-badge">${esc(viewHw.env_label || viewHw.os_name)}</span>
        <span class="${workerBadgeCls}"><span class="dot ${viewHw.blender_active || viewHub.running ? 'busy' : ''}" style="margin:0;"></span>${esc(workerBadgeTxt)}</span>
      </div>
      <div style="font-size:11.5px;color:var(--text-3);font-variant-numeric:tabular-nums;">
        节点 ${esc(viewHw.hostname || '-')} · ${esc(viewHw.blender_version || 'Blender')} · 实时心跳 ${esc(viewHw.server_time || '-')}（2s 同步）
      </div>
    </div>
    <div class="device-grid">
      <div class="dev-tile">
        <div class="dev-top"><span class="dev-lbl">GPU 算力与显存</span><span class="dev-pct">${gpu && gpu.util_pct !== null ? gpu.util_pct + '%' : (gpu ? gpu.vram_pct + '%' : 'CPU')}</span></div>
        <div class="dev-main" title="${esc(gpuTitle)}">${esc(gpuTitle)}</div>
        <div class="dev-bar"><i class="${barCls(gpu && gpu.vram_pct ? gpu.vram_pct : gpuPct)}" style="width:${Math.max(2, gpu && gpu.vram_pct ? gpu.vram_pct : gpuPct)}%"></i></div>
        <div class="dev-sub"><span>${esc(gpuSubL)}</span><span>${esc(gpuSubR)}</span></div>
      </div>
      <div class="dev-tile">
        <div class="dev-top"><span class="dev-lbl">CPU 与系统内存</span><span class="dev-pct">${viewHw.ram_pct ?? 0}%</span></div>
        <div class="dev-main" title="${esc(viewHw.cpu_model || viewHw.chip)}">${esc((viewHw.cpu_model || viewHw.chip) + ' · ' + (viewHw.cpu_cores || '-') + ' 核')}</div>
        <div class="dev-bar"><i class="${barCls(viewHw.ram_pct || 0)}" style="width:${Math.max(2, viewHw.ram_pct || 0)}%"></i></div>
        <div class="dev-sub"><span>内存 ${viewHw.ram_used_gb} / ${viewHw.ram_total_gb} GB</span><span>负载 ${viewHw.load_1m} / ${viewHw.load_5m || '-'}</span></div>
      </div>
      <div class="dev-tile">
        <div class="dev-top"><span class="dev-lbl">渲染引擎与进程</span><span class="dev-pct">${viewHw.blender_active ? 'ACTIVE' : 'READY'}</span></div>
        <div class="dev-main">${esc(viewHw.blender_version || 'Blender')} · ${esc(viewHw.default_engine || 'CYCLES')}</div>
        <div class="dev-bar"><i class="${viewHw.blender_active ? 'ok' : ''}" style="width:${viewHw.blender_active ? Math.max(20, workerPct) : (viewHub.running ? 35 : 4)}%"></i></div>
        <div class="dev-sub"><span>${esc(gpu ? gpu.backend : 'CPU Backend')}</span><span>${w0 ? 'MEM ' + w0.mem_pct + '% · ' + w0.elapsed : '队列待命'}</span></div>
      </div>
      <div class="dev-tile">
        <div class="dev-top"><span class="dev-lbl">工作区存储空间</span><span class="dev-pct">${viewHw.disk_pct ?? 0}%</span></div>
        <div class="dev-main">可用 ${viewHw.disk_free_gb} GB / 共 ${viewHw.disk_total_gb} GB</div>
        <div class="dev-bar"><i class="${barCls(viewHw.disk_pct || 0)}" style="width:${Math.max(2, viewHw.disk_pct || 0)}%"></i></div>
        <div class="dev-sub"><span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;" title="${esc(viewHw.output_dir || '')}">${esc(viewHw.output_dir || '-')}</span></div>
      </div>
    </div>
    ${viewHub.render_progress ? (() => {
      const rp = viewHub.render_progress;
      const etaTxt = rp.eta_sec != null ? `剩余约 ${Math.max(1, Math.round(rp.eta_sec))}s` : '估算耗时中...';
      return `<div class="prog-banner">
        <div class="prog-row">
          <span>实时逐帧渲染：Pass ${rp.pass_index}/${rp.total_passes} · ${esc(rp.pass_name)}（第 ${rp.frame}/${rp.total_frames} 帧）</span>
          <span>总进度 ${rp.overall_pct}% · 已耗 ${rp.elapsed_sec}s · ${etaTxt}</span>
        </div>
        <div class="dev-bar" style="margin:0;height:6px;background:rgba(0,113,227,0.16);"><i style="width:${Math.max(2, rp.overall_pct)}%;background:var(--accent);"></i></div>
      </div>`;
    })() : ''}
  `;

  // Nav pills
  const c = ov.stats.counts || {};
  document.getElementById('pillActive').textContent = anyRunning ? '运行中' : '待命';
  document.getElementById('pillReview').textContent = (c.AUTO_QA_PASS || 0) + (c.AUTO_QA_FAIL || 0);
  document.getElementById('pillAssets').textContent = ov.asset_count;
  document.getElementById('pillApproved').textContent = c.APPROVED || 0;

  // KPI strip (100% REAL local DB stats)
  document.getElementById('kpiStrip').innerHTML = [
    ['本地入库样本', ov.stats.total, '含本机与云端拉回样本'],
    ['已终审通过', c.APPROVED || 0, '可一键打包交付客户'],
    ['待人工处理', (c.AUTO_QA_PASS || 0) + (c.AUTO_QA_FAIL || 0), `待终审 ${c.AUTO_QA_PASS||0} · 未过 ${c.AUTO_QA_FAIL||0}`],
    ['自动 QA 良率', ov.stats.auto_qa_yield_pct + '%', '6 关量化 + VLM 视觉'],
    ['实测单条均耗', ov.stats.avg_render_sec + 's', '含 6 通道渲染与质检'],
  ].map(([l, v, h]) => `<div class="kpi"><div class="lbl">${l}</div><div class="val">${v}</div><div class="hint">${h}</div></div>`).join('');

  // Auto-populate real server ASSETS_DIR into disk scanner once
  if (!window._scanDirInit && ov.assets_dir) {
    window._scanDirInit = true;
    const sd = document.getElementById('scanDir');
    if (sd && (sd.value === './assets' || !sd.value)) sd.value = ov.assets_dir;
  }

  // Launch/Stop buttons (explicit target node label; allow parallel dispatch across idle nodes!)
  const targetVal = document.getElementById('mTargetNode')?.value || 'local';
  const targetNodeObj = (cl?.nodes || []).find(n => n.node_id === targetVal);
  const targetBusy = targetNodeObj ? !!(targetNodeObj.agents?.running) : false;
  const targetLbl = targetVal === 'auto' ? '自动调度生产' : (targetNodeObj && !targetNodeObj.is_local ? `派发至 ${targetNodeObj.name.replace(/^Colab\s*·\s*/,'Colab ')}` : '本地开始生产');
  document.getElementById('btnLaunch').disabled = targetBusy;
  document.getElementById('btnLaunch').innerHTML = ICONS.play + (targetBusy ? '目标节点执行中...' : targetLbl);
  document.getElementById('btnStop').style.display = viewHub.running ? 'inline-flex' : 'none';
  document.getElementById('runTag').textContent = isRemoteView ? `实时同步自 ${activeNode.name}` : '持久化存储于本地 SQLite';

  // 6-Agent Stepper Cards (reflects currently selected node!)
  const stText = { IDLE:'待命', WORKING:'执行中', HEALING:'自愈重写', PASS:'已完成', ERROR:'异常' };
  const agMeta = viewHub.agents_meta?.length ? viewHub.agents_meta : hub.agents_meta;
  document.getElementById('agentStrip').innerHTML = agMeta.map(ag => {
    const st = (viewHub.agent_states || {})[ag.id] || {status:'IDLE', detail: ag.role};
    return `<div class="agent-card ${st.status}">
      <div class="ag-head">
        <div class="ag-icon">${ICONS[AGENT_ICONS[ag.id]] || ''}</div>
        <span class="status-pill">${stText[st.status] || st.status}</span>
      </div>
      <div class="ag-title">${ag.name.replace(' Agent','')}</div>
      <div class="ag-sub">${ag.model}</div>
      <div class="ag-detail">${esc(st.detail)}</div>
    </div>`;
  }).join('');

  // Persistent Agent Feed (reflects currently selected node!)
  const evs = viewHub.events || [];
  const evKey = `${selectedNodeId}_${evs.length}_${evs.length ? evs[evs.length-1].id : 'empty'}`;
  if (evKey !== lastEvKey) {
    lastEvKey = evKey;
    const nameMap = Object.fromEntries(agMeta.map(a => [a.id, a.name]));
    const box = document.getElementById('agentFeed');
    box.innerHTML = evs.length ? evs.map(ev =>
      `<div class="event-row ${ev.kind}">
        <div class="event-head"><b>${esc(nameMap[ev.agent_id] || ev.agent_id)}</b><span>${ev.ts}${ev.job_id ? ' · '+ev.job_id : ''}</span></div>
        <div class="event-title">${esc(ev.title)}</div>
        <div class="event-body">${esc(ev.content)}</div>
      </div>`
    ).join('') : '<div style="padding:24px;text-align:center;color:var(--text-3);">暂无执行记录。在上方选择本地或 Colab GPU 节点即可启动 6 个 AI Agent 协同生产。</div>';
    box.scrollTop = box.scrollHeight;
  }

  // Latest Job Cinema Preview (local SSD, clears cleanly if deleted)
  if (!hub.latest_job) {
    if (latestJob) {
      latestJob = null;
      const v = document.getElementById('prodVideo');
      if (v) { v.pause(); v.removeAttribute('src'); v.load(); }
      document.getElementById('prodChannels').innerHTML = '';
      document.getElementById('prodCritic').innerHTML = '<div style="font-size:12px;color:var(--text-3);">暂无本地已渲染样本，下发任务或从云端节点拉取即可检视。</div>';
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
  v.src = `/video/${encodeURIComponent(job.batch_name)}/${encodeURIComponent(job.job_id)}/${encodeURIComponent(prodCh)}?t=${Date.now()}`;
  v.play().catch(()=>{});

  const vlm = job.qa_report?.vlm_critic;
  const g = job.qa_report?.gates || {};
  const rec = ((g.G3_boundary_alignment?.recall_2px || 0) * 100).toFixed(1);
  if (vlm) {
    document.getElementById('prodCritic').innerHTML = `
      <div class="critic-top">
        <b>Gemini 3 视觉审片 · ${esc(job.job_id)}</b>
        <span class="score-num ${vlm.visual_score>=70?'hi':'lo'}">${vlm.visual_score} / 100</span>
      </div>
      <div style="font-size:12.5px;color:var(--text-2);line-height:1.55;">${esc(vlm.visual_summary_cn)}</div>
      <div style="font-size:11.5px;color:var(--text-3);margin-top:6px;">ΔFrames = ${g.G2_time_sync?.delta_frames ?? 0} ｜ 边缘覆盖率 ${rec}% ｜ 穿模：${vlm.clipping_or_floating?'检出':'无'} ｜ 遮挡：${vlm.camera_blocked?'检出':'无'}</div>
    `;
  } else {
    document.getElementById('prodCritic').innerHTML = `
      <div class="critic-top"><b>${esc(job.job_id)}</b><span style="font-size:12px;color:var(--green);font-weight:600;">${job.status}</span></div>
      <div style="font-size:12px;color:var(--text-3);">ΔFrames = ${g.G2_time_sync?.delta_frames ?? 0} ｜ 边缘覆盖率 ${rec}% ｜ 6 通道与 4D 相机轨迹齐全</div>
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
  if (res.ok && res.node_id) {
    selectedNodeId = res.node_id;
    lastEvKey = '';
  }
  toast(res.ok ? `已下发至 ${res.dispatched_node || '本地主机'}，6 个 Agent 开始协同工作` : res.error);
  pollAll();
}

async function stopNode(nid) {
  const r = await (await fetch('/api/cluster/stop', {
    method: 'POST', headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({node_id: nid}),
  })).json();
  toast(r.message || r.error || '已发送中止指令');
  pollAll();
}

async function stopMission() {
  return stopNode(selectedNodeId);
}

/* View 2: Review Studio */
let revIdx = 0;
let revBatchFilter = '';
async function loadReview(preferUnreviewed = false) {
  const st = document.getElementById('revFilter').value;
  const bq = revBatchFilter ? `&batch=${encodeURIComponent(revBatchFilter)}` : '';
  revJobs = await (await fetch(`/api/jobs?status=${encodeURIComponent(st)}${bq}`)).json();
  const list = document.getElementById('revList');
  const ctr = document.getElementById('revCounter');
  if (!revJobs.length) {
    if (ctr) ctr.textContent = '0 / 0';
    list.innerHTML = '<div style="padding:18px;text-align:center;color:var(--text-3);">当前筛选下暂无待审样本！可切换右上角筛选查看「已通过交付」或「全部样本」。</div>';
    document.getElementById('revHeader').textContent = '当前筛选队列已全部审完';
    document.getElementById('revSub').textContent = '可切到「批次与交付」一键导出已通过样本，或切回「全部样本」复查历史记录。';
    document.getElementById('revGates').innerHTML = '';
    document.getElementById('revCritic').innerHTML = '';
    document.getElementById('revChannels').innerHTML = '';
    const v = document.getElementById('revVideo');
    if (v) { v.removeAttribute('src'); v.load(); }
    revCur = null; return;
  }
  const stStyle = {
    AUTO_QA_PASS: 'background:var(--accent-soft);color:var(--accent);',
    AUTO_QA_FAIL: 'background:var(--amber-soft);color:var(--amber);',
    APPROVED: 'background:var(--green-soft);color:var(--green);',
    REJECTED_HUMAN: 'background:var(--red-soft);color:var(--red);',
  };
  list.innerHTML = revJobs.map((j, i) => {
    const vs = j.qa_report?.vlm_critic?.visual_score;
    return `<div class="list-row ${revCur&&revCur.job_id===j.job_id?'active':''}" onclick="selectRev(${i})">
      <div><b>${esc(j.job_id)}</b> <span style="color:var(--text-3);">· ${esc(j.recipe.title_cn || j.archetype)}</span></div>
      <div style="display:flex;gap:8px;align-items:center;">
        ${vs!==undefined ? `<span style="font-weight:600;color:${vs>=70?'var(--green)':'var(--amber)'};">${vs}分</span>` : ''}
        <span class="status-pill" style="${stStyle[j.status] || ''}">${j.status}</span>
      </div>
    </div>`;
  }).join('');

  let nextIdx = 0;
  if (preferUnreviewed) {
    const unrev = revJobs.findIndex(j => j.status === 'AUTO_QA_PASS' || j.status === 'AUTO_QA_FAIL');
    nextIdx = unrev >= 0 ? unrev : 0;
  } else if (revCur) {
    const keep = revJobs.findIndex(j => j.job_id === revCur.job_id);
    if (keep >= 0) nextIdx = keep;
  }
  selectRev(nextIdx);
}

function stepRev(delta) {
  if (!revJobs.length) return;
  const next = (revIdx + delta + revJobs.length) % revJobs.length;
  selectRev(next);
}

function selectRev(i) {
  if (!revJobs[i]) return;
  revIdx = i;
  revCur = revJobs[i];
  const ctr = document.getElementById('revCounter');
  if (ctr) ctr.textContent = `第 ${i + 1} / ${revJobs.length} 条`;
  document.querySelectorAll('#revList .list-row').forEach((el, idx) => el.classList.toggle('active', idx === i));
  const activeRow = document.querySelectorAll('#revList .list-row')[i];
  if (activeRow) activeRow.scrollIntoView({block: 'nearest'});
  const r = revCur.recipe, g = revCur.qa_report?.gates || {};
  document.getElementById('revHeader').textContent = `${revCur.job_id} · ${r.title_cn || r.subject_cn}`;
  document.getElementById('revSub').textContent = `${r.width}×${r.height} @ ${r.fps}fps (${r.frames} 帧) ｜ 运镜 ${r.camera_mode} ｜ 耗时 ${revCur.render_sec}s`;

  const gates = [
    ['G1 CFR 封装', g.G1_cfr_and_res?.pass, '恒定帧率'],
    ['G2 时间同步', g.G2_time_sync?.pass, `ΔF = ${g.G2_time_sync?.delta_frames ?? '-'}`],
    ['G3 边缘覆盖', g.G3_boundary_alignment?.pass, `${((g.G3_boundary_alignment?.recall_2px||0)*100).toFixed(1)}%`],
    ['G4 运动能量', g.G4_motion_non_static?.pass, `${g.G4_motion_non_static?.motion_energy ?? '-'}`],
    ['G5 视觉去重', g.G5_visual_dedup?.pass, `相似度 ${((g.G5_visual_dedup?.max_similarity||0)*100).toFixed(1)}%`],
    ['G6 工程与 4D 轨', g.G6_blend_and_gt_complete?.pass, '.blend + 4D JSON'],
  ];
  document.getElementById('revGates').innerHTML = gates.map(([n, ok, d]) =>
    `<div class="gate-pill ${ok===true?'ok':(ok===false?'fail':'')}"><span>${n}</span><b>${d}</b></div>`
  ).join('');

  const vlm = revCur.qa_report?.vlm_critic;
  document.getElementById('revCritic').innerHTML = vlm
    ? `<div class="critic-top"><b>Gemini 3 视觉审片意见</b><span class="score-num ${vlm.visual_score>=70?'hi':'lo'}">${vlm.visual_score} / 100</span></div>
       <div style="font-size:12.5px;color:var(--text-2);">${esc(vlm.visual_summary_cn)}</div>
       ${vlm.actionable_code_fix && vlm.actionable_code_fix !== '无' ? `<div style="font-size:12px;color:var(--amber);margin-top:5px;">建议修复：${esc(vlm.actionable_code_fix)}</div>` : ''}`
    : `<div style="font-size:12px;color:var(--text-3);">该样本为基础量化质检样本，无 VLM 点评记录。</div>`;

  const avail = revCur.available_videos || [];
  if (!avail.length) {
    document.getElementById('revChannels').innerHTML = '<div style="padding:6px 10px;font-size:12px;color:var(--text-3);">该样本尚未产出视频（PENDING），点击右侧「AI 自动运行 / 修复」即可启动 6-Agent 执行。</div>';
    const v = document.getElementById('revVideo');
    v.removeAttribute('src'); v.load();
    return;
  }
  if (!avail.includes(revCh)) revCh = avail[0] || 'compare_hud_vertical.mp4';
  document.getElementById('revChannels').innerHTML = avail.map(fn =>
    `<button class="seg-btn ${fn===revCh?'active':''}" onclick="revCh='${fn}';playRev()">${CH_NAMES[fn]||fn}</button>`
  ).join('');
  playRev();
}

async function runOrHealJob() {
  if (!revCur) return toast('请先选择一条样本');
  const res = await (await fetch('/api/jobs/run', {
    method: 'POST', headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({job_id: revCur.job_id}),
  })).json();
  if (res.ok) {
    toast(`已派发 6-Agent 自动运行/修复 ${revCur.job_id}`);
    switchView('prod', document.querySelectorAll('.nav-btn')[0]);
    pollAll();
  } else {
    toast(res.error);
  }
}

function playRev() {
  if (!revCur) return;
  const v = document.getElementById('revVideo');
  v.src = `/video/${encodeURIComponent(revCur.batch_name)}/${encodeURIComponent(revCur.job_id)}/${encodeURIComponent(revCh)}?t=${Date.now()}`;
  v.play().catch(()=>{});
}

async function decide(decision) {
  if (!revCur) return;
  const curId = revCur.job_id;
  const reason = decision === 'REJECTED_HUMAN' ? document.getElementById('rejReason').value : '';
  await fetch('/api/review', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({job_id:curId, decision, reject_reason:reason})});
  toast(decision === 'APPROVED' ? `已通过 ${curId}，自动切至下一条待审` : `已驳回 ${curId}，自动切至下一条待审`);
  revCur = null;
  await loadReview(true);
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
    toast('已派发给 3D 代码 Agent 定向改写并重渲');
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
    await loadReview(true);
    pollAll();
  } else {
    toast(res.error || '删除失败');
  }
}

function openBatchInReview(batchName) {
  revBatchFilter = batchName || '';
  document.getElementById('revFilter').value = 'ALL';
  switchView('review', document.querySelectorAll('.nav-btn')[1], true);
  if (revBatchFilter) toast(`已筛选批次：${revBatchFilter}（点击「审片工作台」左侧栏可重置）`);
}

/* View 3: Real Asset Library, PolyHaven 1,200+ CC0 Store & Custom Upload */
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
      msel.innerHTML = '<option value="AUTO">自动匹配母场景 (.blend)</option>' + scenes.map(s =>
        `<option value="${esc(s.asset_id)}" ${s.asset_id===mprev?'selected':''}>${esc(s.name)}</option>`
      ).join('') + '<option value="NONE">自由拼装（不用母场景）</option>';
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
      <td><b>${esc(a.asset_id)}</b></td>
      <td>${esc(a.name)}</td>
      <td>${esc(a.category)}</td>
      <td style="font-family:ui-monospace,monospace;font-size:11.5px;color:var(--text-2);">
        <span class="status-pill" style="${a.file_exists ? 'background:var(--green-soft);color:var(--green);' : 'background:var(--red-soft);color:var(--red);'}margin-right:6px;">${a.file_exists ? '就绪' : '缺失'}</span>${esc(a.file_path)}
      </td>
      <td style="white-space:nowrap;">
        <span class="status-pill" style="background:var(--green-soft);color:var(--green);margin-right:6px;">${esc(a.license_tag)}</span>
        <button class="btn btn-sm" onclick="deleteAssetRow('${esc(a.asset_id)}')">移除</button>
      </td>
    </tr>`
  ).join('') || '<tr><td colspan="5" style="text-align:center;color:var(--text-3);">无匹配资产</td></tr>';
}

async function deleteAssetRow(assetId) {
  if (!confirm(`确认从资产台账移除「${assetId}」？（仅移除记录，不删除磁盘原文件）`)) return;
  await fetch('/api/assets/delete', {
    method: 'POST', headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({asset_id: assetId}),
  });
  toast(`已移除资产记录 ${assetId}`);
  loadAssets(); pollAll();
}

async function loadAssets() {
  allAssetsCache = await (await fetch('/api/assets')).json();
  renderAssetsTable();
  syncHdriDropdown();
  if (!phItems.length) loadPolyhavenStore();
}

function switchPhType(t) {
  phType = t;
  phCat = '';
  document.getElementById('phTabModels').classList.toggle('active', t === 'models');
  document.getElementById('phTabHdris').classList.toggle('active', t === 'hdris');
  loadPolyhavenStore();
}

function selectPhCat(c) {
  phCat = (phCat === c) ? '' : c;
  loadPolyhavenStore();
}

async function loadPolyhavenStore() {
  const grid = document.getElementById('phStoreGrid');
  const meta = document.getElementById('phCatalogMeta');
  if (grid) grid.innerHTML = '<div style="padding:18px;color:var(--text-3);font-size:12.5px;">正在连接 Poly Haven 官方 CC0 目录...</div>';
  const q = document.getElementById('phQuery')?.value.trim() || '';
  try {
    const res = await (await fetch(`/api/assets/polyhaven/search?type=${encodeURIComponent(phType)}&q=${encodeURIComponent(q)}&cat=${encodeURIComponent(phCat)}&limit=24`)).json();
    if (!res.ok) {
      if (grid) grid.innerHTML = `<div style="padding:16px;color:var(--red);">${esc(res.error || '加载失败')}</div>`;
      return;
    }
    phItems = res.items || [];
    if (meta) meta.textContent = `官方在线库共 ${res.catalog_total} 项 · 当前匹配 ${res.matched_total} 项`;
    document.getElementById('phCatChips').innerHTML = `<button class="chip ${phCat===''?'active':''}" style="${phCat===''?'border-color:var(--accent);color:var(--accent);background:var(--accent-soft);':''}" onclick="selectPhCat('')">全部分类</button>` +
      (res.categories || []).slice(0, 12).map(c =>
        `<button class="chip" style="${phCat===c.name?'border-color:var(--accent);color:var(--accent);background:var(--accent-soft);':''}" onclick="selectPhCat('${esc(c.name)}')">${esc(c.name)} (${c.count})</button>`
      ).join('');
    grid.innerHTML = phItems.length ? phItems.map((it, idx) => `
      <div class="store-card">
        <img class="store-thumb" src="${esc(it.thumb)}" loading="lazy" alt="${esc(it.name)}" />
        <div class="store-body">
          <div class="store-name" title="${esc(it.name)}">${esc(it.name)}</div>
          <div class="store-sub">${esc((it.categories || []).join(' · '))}</div>
          <div style="margin-top:auto;padding-top:4px;display:flex;justify-content:space-between;align-items:center;gap:6px;">
            <span style="font-size:10.5px;color:var(--text-3);">CC0</span>
            ${it.installed
              ? `<span class="status-pill" style="background:var(--green-soft);color:var(--green);">已入库</span>`
              : `<button class="btn btn-primary btn-sm" onclick="installSinglePH(${idx}, this)">${ICONS.download}入库</button>`}
          </div>
        </div>
      </div>
    `).join('') : '<div style="padding:18px;color:var(--text-3);">未找到匹配资产，请尝试其他英文关键词。</div>';
  } catch (e) {
    if (grid) grid.innerHTML = `<div style="padding:16px;color:var(--red);">加载失败：${esc(e.message)}</div>`;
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
    toast(res.ok ? `已入库 ${it.name}（总资产 ${res.total_assets} 项${rSync ? ` · 已同步 ${rSync} 台云端 GPU` : ''}）` : (res.error || '入库失败'));
    if (res.ok) {
      it.installed = true;
      if (btn) btn.outerHTML = '<span class="status-pill" style="background:var(--green-soft);color:var(--green);">已入库</span>';
      loadAssets(); pollAll();
    } else if (btn) {
      btn.disabled = false; btn.innerHTML = orig;
    }
  } catch (e) {
    toast('下载失败：' + e.message);
    if (btn) { btn.disabled = false; btn.innerHTML = orig; }
  }
}

async function installVisiblePHBatch() {
  const pending = phItems.filter(it => !it.installed).slice(0, 6);
  if (!pending.length) return toast('本页资产已全部入库');
  const btn = document.getElementById('btnBatchPH');
  if (btn) { btn.disabled = true; btn.textContent = `批量下载 ${pending.length} 项中...`; }
  const res_q = document.getElementById('phRes')?.value || '1k';
  const sync_remotes = !!document.getElementById('phSyncRemotes')?.checked;
  try {
    const res = await (await fetch('/api/assets/polyhaven/install', {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({items: pending, resolution: res_q, sync_remotes}),
    })).json();
    const rSync = (res.remote_sync || []).filter(x => x.ok).length;
    toast(res.ok ? `批量入库成功：新增 ${res.downloaded_count} 项，总资产 ${res.total_assets} 项${rSync ? `（已同步 ${rSync} 台云端 GPU）` : ''}` : (res.error || '批量入库失败'));
    loadAssets(); loadPolyhavenStore(); pollAll();
  } finally {
    if (btn) { btn.disabled = false; btn.innerHTML = ICONS.download + '批量入库本页前 6 项'; }
  }
}

async function installScenePack(packId, btn) {
  const orig = btn ? btn.innerHTML : '';
  if (btn) { btn.disabled = true; btn.textContent = '拉取 CC0 资产包中...'; }
  const res_q = document.getElementById('phRes')?.value || '1k';
  const sync_remotes = !!document.getElementById('phSyncRemotes')?.checked;
  toast('正在并行拉取官方 CC0 模型与 HDRI 并入库...');
  try {
    const res = await (await fetch('/api/assets/polyhaven/install', {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({pack: packId, resolution: res_q, sync_remotes}),
    })).json();
    const rSync = (res.remote_sync || []).filter(x => x.ok).length;
    toast(res.ok ? `${res.pack_title || '资产包'} 扩容完成：新增 ${res.downloaded_count} 项，总计 ${res.total_assets} 项${rSync ? `（已同步 ${rSync} 台云端 GPU）` : ''}` : (res.error || res.message || '扩充失败'));
    loadAssets(); loadPolyhavenStore(); pollAll();
  } finally {
    if (btn) { btn.disabled = false; btn.innerHTML = orig; }
  }
}

async function uploadCustomAsset() {
  const inp = document.getElementById('customAssetFile');
  if (!inp || !inp.files || !inp.files.length) return toast('请先选择要上传的 3D 模型或 HDRI 文件');
  const file = inp.files[0];
  const lic = document.getElementById('uploadLic').value;
  const btn = document.getElementById('btnUploadAsset');
  if (btn) { btn.disabled = true; btn.textContent = '上传入库中...'; }
  try {
    const buf = await file.arrayBuffer();
    let bin = '';
    const bytes = new Uint8Array(buf);
    for (let i = 0; i < bytes.length; i += 0x8000) {
      bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
    }
    const data_b64 = btoa(bin);
    const res = await (await fetch('/api/assets/upload', {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({filename: file.name, data_b64, license_tag: lic}),
    })).json();
    toast(res.ok ? `上传入库成功：${file.name}（${res.size_mb} MB），当前总计 ${res.total} 项` : (res.error || '上传失败'));
    if (res.ok) { inp.value = ''; loadAssets(); pollAll(); }
  } finally {
    if (btn) { btn.disabled = false; btn.innerHTML = ICONS.download + '直接上传并入库'; }
  }
}

async function fetchCC0Pack() {
  return installScenePack('industrial', null);
}

async function scanLocalAssets() {
  const dir = document.getElementById('scanDir').value.trim();
  const lic = document.getElementById('scanLic').value;
  const res = await (await fetch('/api/assets/scan', {
    method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({directory: dir, license_tag: lic}),
  })).json();
  toast(res.ok ? `扫描完成：新增入库 ${res.added} 个真实 3D / HDRI 资产` : res.error);
  if (res.ok) { loadAssets(); pollAll(); }
}

/* View 4: Batches & Delivery */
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
      <td style="color:var(--green);font-weight:600;">${b.approved}</td>
      <td style="color:var(--amber);">${b.failed}</td>
      <td style="display:flex;gap:6px;flex-wrap:wrap;">
        <button class="btn btn-sm" onclick="openBatchInReview('${esc(b.batch_name)}')">${ICONS.eye}审片</button>
        ${(b.pending > 0 || b.failed > 0) ? `<button class="btn btn-primary btn-sm" onclick="processBatch('${esc(b.batch_name)}')">${ICONS.play}跑待执行/自愈</button>` : ''}
        <button class="btn btn-sm" ${b.approved > 0 ? '' : 'disabled title="需先在审片工作台通过至少 1 条样本"'} onclick="exportBatch('${esc(b.batch_name)}')">${ICONS.download}导出 (${b.approved})</button>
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
  ).join('') || '<tr><td colspan="4" style="color:var(--text-3);text-align:center;">暂无已生成的交付包</td></tr>';
}

async function processBatch(name) {
  const res = await (await fetch('/api/batches/process', {
    method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({batch_name: name, include_failed: true}),
  })).json();
  if (res.ok) {
    toast(`已启动批次 ${name} 自动执行与失败自愈`);
    switchView('prod', document.querySelectorAll('.nav-btn')[0]);
    pollAll();
  } else {
    toast(res.error);
  }
}

async function exportBatch(name) {
  toast('正在打包并校验交付 ZIP...');
  const res = await (await fetch('/api/export', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({batch_name: name || null})})).json();
  toast(res.ok ? `导出成功：共 ${res.count} 条已通过样本` : (res.message || res.error));
  loadBatchesAndExports();
}

async function deleteBatch(name) {
  if (!confirm(`确认从数据库清理批次「${name}」？（将同时清理该批次输出文件）`)) return;
  const res = await (await fetch('/api/batches/delete', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({batch_name: name, remove_files: true})})).json();
  toast(res.ok ? `已清理批次 ${name}（共 ${res.deleted} 条）` : res.error);
  loadBatchesAndExports(); pollAll();
}

async function purgeWasteJobs() {
  if (!confirm('确认一键永久清理所有「人工驳回 / 机检未通过 / 失败」废片及输出目录？（已通过与待终审样本不受影响）')) return;
  const res = await (await fetch('/api/jobs/purge_waste', {method:'POST', headers:{'Content-Type':'application/json'}, body:'{}'})).json();
  toast(res.ok ? `已清理 ${res.deleted} 条废片并释放磁盘空间` : (res.error || '清理失败'));
  loadBatchesAndExports(); pollAll();
}

/* Sheet Modals */
async function openJobFile(job, fn) {
  if (!job) return toast('请先选择一条样本');
  const res = await (await fetch(`/api/job_file?batch=${encodeURIComponent(job.batch_name)}&job_id=${encodeURIComponent(job.job_id)}&file=${encodeURIComponent(fn)}`)).json();
  document.getElementById('sheetTitle').textContent = `${job.job_id} · ${fn}`;
  document.getElementById('sheetBody').innerHTML = res.ok
    ? `<pre class="code">${esc(res.content)}</pre>`
    : `<div style="color:var(--text-3);padding:12px 0;">该样本未包含 ${esc(fn)}（6-Agent 新产样本自动附带完整 AI 源码与双语标注）。</div>`;
  document.getElementById('sheetBg').classList.add('open');
}

function openSettings() {
  const ai = hubState?.ai_status || {model:'gemini-3-flash-preview', available_models:['gemini-3-flash-preview','gemini-3.1-pro-preview']};
  document.getElementById('sheetTitle').textContent = 'AI Agent 模型配置';
  document.getElementById('sheetBody').innerHTML = `
    <div style="display:grid;gap:14px;">
      <div>
        <label class="fld">多模态推理与视觉审片模型</label>
        <select id="cfgModel" class="inp">${ai.available_models.map(m => `<option value="${m}" ${m===ai.model?'selected':''}>${m}</option>`).join('')}</select>
      </div>
      <div>
        <label class="fld">自定义 GEMINI_API_KEY（留空默认使用本机已验证环境变量）</label>
        <input type="password" id="cfgKey" class="inp" placeholder="当前已载入 ${ai.key_count || 0} 组本机密钥" />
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
  if (!res.ok) {
    toast(res.error || '配置保存失败');
    return;
  }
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
});

mountIcons();
if (localStorage.getItem('aura_theme') === 'dark') toggleTheme();
syncHdriDropdown();
pollAll();
setInterval(pollAll, 2000);
</script>
</body>
</html>
"""
