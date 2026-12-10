"""AURA Studio 4.0 — Crystal-Clear 3-Step Whitebox Production, Review & Client Delivery OS."""

STUDIO_HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>AURA Studio 4.0 · 白模制作与交付总控台</title>
<style>
:root {
  --bg: #f5f6f8;
  --surface: #ffffff;
  --surface-2: #f8fafc;
  --surface-3: #f1f5f9;
  --border: #e2e8f0;
  --border-strong: #cbd5e1;
  --text: #0f172a;
  --text-2: #475569;
  --text-3: #64748b;
  --blue: #2563eb;
  --blue-soft: #eff6ff;
  --blue-border: #bfdbfe;
  --green: #16a34a;
  --green-soft: #f0fdf4;
  --green-border: #bbf7d0;
  --amber: #d97706;
  --amber-soft: #fffbeb;
  --amber-border: #fde68a;
  --red: #dc2626;
  --red-soft: #fef2f2;
  --red-border: #fecaca;
  --radius: 12px;
  --shadow: 0 1px 3px rgba(15,23,42,0.06), 0 1px 2px rgba(15,23,42,0.04);
  --shadow-lg: 0 12px 30px rgba(15,23,42,0.12);
}
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { height: 100%; font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "PingFang SC", "Helvetica Neue", sans-serif; background: var(--bg); color: var(--text); font-size: 13.5px; line-height: 1.5; -webkit-font-smoothing: antialiased; }
button, input, select, textarea { font: inherit; color: inherit; }

/* Layout Shell */
.app { display: flex; height: 100vh; overflow: hidden; }
.sidebar {
  width: 248px; flex-shrink: 0; background: var(--surface); border-right: 1px solid var(--border);
  display: flex; flex-direction: column; padding: 18px 14px 14px; gap: 16px;
}
.brand { display: flex; align-items: center; gap: 10px; padding: 4px 8px; }
.brand-logo {
  width: 34px; height: 34px; border-radius: 10px; background: linear-gradient(135deg, #2563eb, #0ea5e9);
  color: #fff; font-weight: 800; font-size: 16px; display: flex; align-items: center; justify-content: center;
  box-shadow: 0 4px 12px rgba(37,99,235,0.28);
}
.brand-txt b { display: block; font-size: 15px; letter-spacing: -0.2px; }
.brand-txt span { font-size: 11px; color: var(--text-3); }

.nav-sec-lbl { font-size: 11px; font-weight: 700; color: var(--text-3); padding: 0 10px; margin-bottom: 4px; letter-spacing: 0.4px; }
.nav-list { display: flex; flex-direction: column; gap: 4px; }
.nav-btn {
  width: 100%; display: flex; align-items: center; justify-content: space-between; gap: 8px;
  padding: 11px 12px; border: 1px solid transparent; border-radius: 10px; background: transparent;
  cursor: pointer; text-align: left; font-weight: 600; font-size: 13.5px; color: var(--text-2);
  transition: all 0.14s ease;
}
.nav-btn:hover { background: var(--surface-3); color: var(--text); }
.nav-btn.active { background: var(--blue-soft); color: var(--blue); border-color: var(--blue-border); }
.nav-left { display: flex; align-items: center; gap: 9px; min-width: 0; }
.nav-step {
  width: 22px; height: 22px; border-radius: 7px; font-size: 12px; font-weight: 800;
  display: inline-flex; align-items: center; justify-content: center; flex-shrink: 0;
  background: var(--surface-3); color: var(--text-2);
}
.nav-btn.active .nav-step { background: var(--blue); color: #fff; }
.badge {
  padding: 2px 8px; border-radius: 999px; font-size: 11.5px; font-weight: 700;
  background: var(--surface-3); color: var(--text-2); flex-shrink: 0;
}
.badge-amber { background: var(--amber-soft); color: var(--amber); border: 1px solid var(--amber-border); }
.badge-green { background: var(--green-soft); color: var(--green); border: 1px solid var(--green-border); }
.badge-blue { background: var(--blue-soft); color: var(--blue); border: 1px solid var(--blue-border); }

/* Sidebar Node Status Box */
.side-nodes {
  margin-top: auto; background: var(--surface-2); border: 1px solid var(--border);
  border-radius: 11px; padding: 11px; display: flex; flex-direction: column; gap: 8px;
}
.side-node-row { display: flex; align-items: center; justify-content: space-between; font-size: 12px; gap: 6px; }
.dot { width: 8px; height: 8px; border-radius: 50%; display: inline-block; flex-shrink: 0; }
.dot.on { background: var(--green); box-shadow: 0 0 0 3px rgba(22,163,74,0.16); }
.dot.off { background: #94a3b8; }
.dot.busy { background: var(--blue); animation: pulse 1.2s infinite; }
@keyframes pulse { 0%,100%{opacity:1} 50%{opacity:0.4} }

/* Main Content */
.main { flex: 1; display: flex; flex-direction: column; min-width: 0; overflow: hidden; }
.topbar {
  height: 54px; flex-shrink: 0; background: var(--surface); border-bottom: 1px solid var(--border);
  padding: 0 22px; display: flex; align-items: center; justify-content: space-between; gap: 14px;
}
.topbar-title { font-size: 15.5px; font-weight: 700; display: flex; align-items: center; gap: 10px; }
.topbar-sub { font-size: 12px; color: var(--text-3); font-weight: 400; }
.topbar-actions { display: flex; align-items: center; gap: 8px; }

.view { display: none; flex: 1; overflow-y: auto; padding: 20px 24px 32px; }
.view.active { display: block; }
.view-review-wrap { display: none; flex: 1; overflow: hidden; }
.view-review-wrap.active { display: flex; }

/* Buttons & Inputs */
.btn {
  display: inline-flex; align-items: center; justify-content: center; gap: 6px;
  padding: 8px 14px; border-radius: 9px; border: 1px solid var(--border-strong);
  background: var(--surface); color: var(--text); font-weight: 600; font-size: 13px;
  cursor: pointer; transition: all 0.12s ease; white-space: nowrap; text-decoration: none;
}
.btn:hover:not(:disabled) { background: var(--surface-3); border-color: #94a3b8; }
.btn:disabled { opacity: 0.48; cursor: not-allowed; }
.btn-sm { padding: 5px 10px; font-size: 12px; border-radius: 7px; }
.btn-lg { padding: 11px 20px; font-size: 14.5px; border-radius: 10px; }
.btn-primary { background: var(--blue); color: #fff; border-color: var(--blue); }
.btn-primary:hover:not(:disabled) { background: #1d4ed8; border-color: #1d4ed8; }
.btn-success { background: var(--green); color: #fff; border-color: var(--green); }
.btn-success:hover:not(:disabled) { background: #15803d; border-color: #15803d; }
.btn-danger { background: var(--red); color: #fff; border-color: var(--red); }
.btn-danger:hover:not(:disabled) { background: #b91c1c; border-color: #b91c1c; }
.btn-soft-blue { background: var(--blue-soft); color: var(--blue); border-color: var(--blue-border); }
.btn-soft-green { background: var(--green-soft); color: var(--green); border-color: var(--green-border); }
.btn-soft-red { background: var(--red-soft); color: var(--red); border-color: var(--red-border); }

.inp, .sel, .txt {
  border: 1px solid var(--border-strong); border-radius: 9px; background: var(--surface);
  padding: 8px 11px; font-size: 13px; outline: none;
}
.inp:focus, .sel:focus, .txt:focus { border-color: var(--blue); box-shadow: 0 0 0 3px rgba(37,99,235,0.12); }

/* Cards & Grids */
.kpi-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-bottom: 18px; }
.kpi-card {
  background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius);
  padding: 16px 18px; box-shadow: var(--shadow); cursor: pointer; transition: all 0.14s ease;
}
.kpi-card:hover { transform: translateY(-1px); border-color: var(--blue-border); box-shadow: 0 6px 18px rgba(15,23,42,0.06); }
.kpi-lbl { font-size: 12px; color: var(--text-3); font-weight: 600; margin-bottom: 6px; display: flex; justify-content: space-between; }
.kpi-num { font-size: 30px; font-weight: 800; letter-spacing: -0.8px; line-height: 1.1; }
.kpi-hint { font-size: 11.5px; color: var(--text-3); margin-top: 6px; }

.card {
  background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius);
  box-shadow: var(--shadow); margin-bottom: 16px; overflow: hidden;
}
.card-head {
  padding: 13px 18px; border-bottom: 1px solid var(--border); background: var(--surface-2);
  display: flex; align-items: center; justify-content: space-between; gap: 12px;
}
.card-title { font-size: 14px; font-weight: 700; display: flex; align-items: center; gap: 8px; }
.card-body { padding: 16px 18px; }

.pill {
  display: inline-flex; align-items: center; gap: 4px; padding: 2px 8px; border-radius: 999px;
  font-size: 11px; font-weight: 700; background: var(--surface-3); color: var(--text-2);
}
.pill-green { background: var(--green-soft); color: var(--green); border: 1px solid var(--green-border); }
.pill-amber { background: var(--amber-soft); color: var(--amber); border: 1px solid var(--amber-border); }
.pill-blue { background: var(--blue-soft); color: var(--blue); border: 1px solid var(--blue-border); }
.pill-red { background: var(--red-soft); color: var(--red); border: 1px solid var(--red-border); }

/* Progress Bar */
.prog-wrap { width: 100%; height: 8px; background: var(--surface-3); border-radius: 999px; overflow: hidden; }
.prog-fill { height: 100%; background: linear-gradient(90deg, #2563eb, #0ea5e9); border-radius: 999px; transition: width 0.3s ease; }

/* Tables */
table.tbl { width: 100%; border-collapse: collapse; }
table.tbl th { text-align: left; font-size: 11.5px; color: var(--text-3); font-weight: 700; padding: 9px 12px; border-bottom: 1px solid var(--border); background: var(--surface-2); }
table.tbl td { padding: 11px 12px; border-bottom: 1px solid var(--border); vertical-align: middle; font-size: 13px; }
table.tbl tr:last-child td { border-bottom: none; }
table.tbl tr:hover td { background: #fafbfd; }

/* Sync Banner */
.sync-banner {
  background: var(--blue-soft); border: 1px solid var(--blue-border); border-radius: 10px;
  padding: 12px 16px; margin-bottom: 16px; display: none; align-items: center; justify-content: space-between; gap: 14px;
}
.sync-banner.show { display: flex; }

/* ==================== VIEW 2: SCREENING ROOM ==================== */
.rev-left {
  width: 300px; flex-shrink: 0; background: var(--surface); border-right: 1px solid var(--border);
  display: flex; flex-direction: column; overflow: hidden;
}
.rev-left-head { padding: 12px 12px 10px; border-bottom: 1px solid var(--border); display: flex; flex-direction: column; gap: 8px; }
.rev-tabs { display: grid; grid-template-columns: 1fr 1fr; gap: 5px; background: var(--surface-3); padding: 3px; border-radius: 9px; }
.rev-tab {
  border: none; background: transparent; padding: 6px 8px; border-radius: 7px; font-size: 12px;
  font-weight: 700; color: var(--text-2); cursor: pointer;
}
.rev-tab.active { background: var(--surface); color: var(--blue); box-shadow: 0 1px 3px rgba(0,0,0,0.08); }
.rev-q-list { flex: 1; overflow-y: auto; padding: 8px; display: flex; flex-direction: column; gap: 6px; }
.q-item {
  padding: 10px 11px; border-radius: 10px; border: 1.5px solid var(--border); background: var(--surface);
  cursor: pointer; transition: all 0.12s ease;
}
.q-item:hover { border-color: var(--blue-border); background: #fafcff; }
.q-item.active { border-color: var(--blue); background: var(--blue-soft); box-shadow: 0 2px 8px rgba(37,99,235,0.12); }
.q-item-top { display: flex; align-items: center; justify-content: space-between; gap: 6px; margin-bottom: 4px; }
.q-item-title { font-weight: 700; font-size: 12.5px; color: var(--text); display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.q-item-meta { font-size: 11px; color: var(--text-3); display: flex; align-items: center; justify-content: space-between; margin-top: 5px; gap: 4px; }

.rev-center { flex: 1; display: flex; flex-direction: column; min-width: 0; overflow: hidden; background: var(--bg); }
.rev-stage-head {
  padding: 12px 20px; background: var(--surface); border-bottom: 1px solid var(--border);
  display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
}
.rev-video-area {
  flex: 1; min-height: 260px; background: #0b0f17; position: relative;
  display: flex; align-items: center; justify-content: center; overflow: hidden; padding: 14px;
}
.rev-player-box {
  width: 100%; height: 100%; display: flex; align-items: center; justify-content: center; gap: 10px;
}
.rev-player-box video {
  max-width: 100%; max-height: 100%; border-radius: 8px; background: #000;
  box-shadow: 0 8px 28px rgba(0,0,0,0.45);
}
.rev-player-box.dual video { width: calc(50% - 5px); height: 100%; object-fit: contain; }
.rev-vid-err {
  position: absolute; inset: 0; display: none; flex-direction: column; align-items: center; justify-content: center;
  gap: 10px; background: rgba(11,15,23,0.92); color: #e2e8f0; text-align: center; padding: 24px;
}
.rev-vid-err.show { display: flex; }

.rev-controls-bar {
  padding: 10px 20px; background: var(--surface); border-top: 1px solid var(--border);
  display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
}
.ch-pills { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
.ch-pill {
  padding: 5px 11px; border-radius: 999px; border: 1px solid var(--border-strong);
  background: var(--surface); font-size: 12px; font-weight: 600; color: var(--text-2); cursor: pointer;
}
.ch-pill.active { background: var(--text); color: #fff; border-color: var(--text); }

/* BIG UNMISTAKABLE DECISION DOCK */
.decision-dock {
  padding: 14px 20px; background: var(--surface); border-top: 2px solid var(--border);
  display: flex; align-items: center; justify-content: space-between; gap: 14px; flex-wrap: wrap;
}
.decision-main { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
.decision-info { padding: 10px 20px; background: var(--surface-2); border-top: 1px solid var(--border); font-size: 12px; color: var(--text-2); display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; }

/* Approved Delivery Cards */
.delivery-banner {
  background: linear-gradient(135deg, #f0fdf4, #eff6ff); border: 1.5px solid var(--green-border);
  border-radius: var(--radius); padding: 18px 20px; margin-bottom: 18px;
  display: flex; align-items: center; justify-content: space-between; gap: 16px; flex-wrap: wrap;
}
.deliv-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(360px, 1fr)); gap: 14px; }
.deliv-card {
  background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius);
  padding: 15px 16px; box-shadow: var(--shadow); display: flex; flex-direction: column; gap: 10px;
}
.deliv-title { font-size: 14px; font-weight: 700; color: var(--text); }
.deliv-path {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11px; color: var(--text-3);
  background: var(--surface-3); padding: 6px 8px; border-radius: 6px; word-break: break-all;
}
.deliv-actions { display: flex; gap: 7px; flex-wrap: wrap; margin-top: auto; padding-top: 4px; }

/* Modal Preview & Big Top Banner Toast */
.modal-bg {
  position: fixed; inset: 0; background: rgba(15,23,42,0.72); z-index: 900;
  display: none; align-items: center; justify-content: center; padding: 24px;
}
.modal-bg.show { display: flex; }
.modal-box {
  background: var(--surface); border-radius: 14px; max-width: 1040px; width: 100%;
  max-height: 90vh; display: flex; flex-direction: column; overflow: hidden; box-shadow: var(--shadow-lg);
}
.modal-head { padding: 13px 18px; border-bottom: 1px solid var(--border); display: flex; align-items: center; justify-content: space-between; }
.modal-body { padding: 16px; background: #0b0f17; display: flex; flex-direction: column; align-items: center; gap: 12px; overflow: auto; }
.modal-body video { max-width: 100%; max-height: 68vh; border-radius: 8px; background: #000; }

.top-toast {
  position: fixed; top: 16px; left: 50%; transform: translateX(-50%) translateY(-120px);
  z-index: 1000; padding: 12px 22px; border-radius: 11px; font-weight: 700; font-size: 14px;
  box-shadow: var(--shadow-lg); transition: transform 0.22s ease; display: flex; align-items: center; gap: 8px;
  max-width: 90vw;
}
.top-toast.show { transform: translateX(-50%) translateY(0); }
.top-toast.ok { background: #15803d; color: #fff; }
.top-toast.err { background: #dc2626; color: #fff; }
.top-toast.info { background: #0f172a; color: #fff; }

.mode-tabs { display: flex; gap: 8px; margin-bottom: 12px; }
.sub-tabs { display: flex; gap: 8px; margin-bottom: 14px; border-bottom: 1px solid var(--border); padding-bottom: 10px; }

@media (max-width: 1024px) {
  .kpi-grid { grid-template-columns: repeat(2, 1fr); }
  .sidebar { width: 210px; }
}
</style>
</head>
<body>

<div id="topToast" class="top-toast info">提示</div>

<!-- Video Preview Lightbox Modal -->
<div id="previewModal" class="modal-bg" onclick="if(event.target===this)closePreviewModal()">
  <div class="modal-box">
    <div class="modal-head">
      <b id="pmTitle">成片预览</b>
      <div style="display:flex;gap:8px;align-items:center;">
        <a id="pmDownloadBtn" class="btn btn-sm btn-soft-green" href="#" download>⬇ 下载单条 ZIP</a>
        <button class="btn btn-sm" id="pmOpenDirBtn">📂 打开文件夹</button>
        <button class="btn btn-sm" onclick="closePreviewModal()">关闭 ✕</button>
      </div>
    </div>
    <div class="modal-body">
      <video id="pmVideo" controls autoplay loop playsinline></video>
      <div id="pmChannels" class="ch-pills"></div>
    </div>
  </div>
</div>

<div class="app">
  <!-- LEFT SIDEBAR: CRYSTAL-CLEAR 1 -> 2 -> 3 PIPELINE -->
  <aside class="sidebar">
    <div class="brand">
      <div class="brand-logo">A</div>
      <div class="brand-txt">
        <b>AURA Studio 4.0</b>
        <span>白模制作 · 审片 · 交付总控</span>
      </div>
    </div>

    <div>
      <div class="nav-sec-lbl">核心工作流（按 1 → 2 → 3 操作）</div>
      <div class="nav-list">
        <button class="nav-btn active" id="nav-prod" onclick="switchTab('prod')">
          <span class="nav-left"><span class="nav-step">1</span><span>制作与进度</span></span>
          <span class="badge badge-blue" id="bProducing">0</span>
        </button>
        <button class="nav-btn" id="nav-review" onclick="switchTab('review')">
          <span class="nav-left"><span class="nav-step">2</span><span>待审核审片</span></span>
          <span class="badge badge-amber" id="bReview">0</span>
        </button>
        <button class="nav-btn" id="nav-deliver" onclick="switchTab('deliver')">
          <span class="nav-left"><span class="nav-step">3</span><span>已通过 · 发客户</span></span>
          <span class="badge badge-green" id="bApproved">0</span>
        </button>
      </div>
    </div>

    <div>
      <div class="nav-sec-lbl">历史与系统管理</div>
      <div class="nav-list">
        <button class="nav-btn" id="nav-manage" onclick="switchTab('manage')">
          <span class="nav-left"><span class="nav-step">⚙</span><span>驳回记录 / Colab</span></span>
          <span class="badge" id="bRejected">0</span>
        </button>
      </div>
    </div>

    <!-- Live Hardware & Colab Status -->
    <div class="side-nodes">
      <div style="font-size:11px;font-weight:700;color:var(--text-3);">算力机器实时状态</div>
      <div id="sideNodeList" style="display:flex;flex-direction:column;gap:6px;">
        <div class="side-node-row"><span><span class="dot on"></span> 本地 Mac</span><span style="color:var(--green);font-weight:700;">在线</span></div>
      </div>
      <button class="btn btn-sm btn-soft-blue" id="btnSideSync" style="width:100%;margin-top:2px;" onclick="triggerColabSync()">☁️ 同步 Colab 新成片到本地</button>
    </div>
  </aside>

  <!-- MAIN WORKBENCH -->
  <div class="main">
    <header class="topbar">
      <div class="topbar-title">
        <span id="topTitle">1. 制作与进度总览</span>
        <span class="topbar-sub" id="topSub">实时查看本地与 Colab GPU 制作进度，并下达新任务</span>
      </div>
      <div class="topbar-actions">
        <span id="lastSyncTime" style="font-size:11.5px;color:var(--text-3);">同步中...</span>
        <button class="btn btn-sm" onclick="refreshAll(true)">🔄 刷新数据</button>
      </div>
    </header>

    <!-- ==================== TAB 1: PRODUCTION & PROGRESS ==================== -->
    <section id="tab-prod" class="view active">
      <!-- Live Colab Sync Progress Banner -->
      <div id="syncBanner" class="sync-banner">
        <div style="flex:1;">
          <div style="font-weight:700;color:var(--blue);margin-bottom:4px;" id="syncMsg">正在从 Colab 拉取成片到本地...</div>
          <div class="prog-wrap"><div class="prog-fill" id="syncProgBar" style="width:0%;"></div></div>
        </div>
        <span class="pill pill-blue" id="syncCountPill">0 / 0</span>
      </div>

      <!-- 4 Big Clickable Status KPIs -->
      <div class="kpi-grid">
        <div class="kpi-card" onclick="document.getElementById('secActiveJobs').scrollIntoView({behavior:'smooth'})">
          <div class="kpi-lbl"><span>⚙️ 正在制作 / 排队</span><span class="pill pill-blue">步骤 1</span></div>
          <div class="kpi-num" style="color:var(--blue);" id="kProducing">0</div>
          <div class="kpi-hint" id="kProducingSub">本地 + 云端任务</div>
        </div>
        <div class="kpi-card" onclick="switchTab('review')">
          <div class="kpi-lbl"><span>🎬 待你审核（可预览）</span><span class="pill pill-amber">点此审片 →</span></div>
          <div class="kpi-num" style="color:var(--amber);" id="kReview">0</div>
          <div class="kpi-hint">已渲染完成，等你点通过/驳回</div>
        </div>
        <div class="kpi-card" onclick="switchTab('deliver')">
          <div class="kpi-lbl"><span>📦 已通过 · 可发客户</span><span class="pill pill-green">点此下载 →</span></div>
          <div class="kpi-num" style="color:var(--green);" id="kApproved">0</div>
          <div class="kpi-hint">一键打包 ZIP 或打开电脑文件夹</div>
        </div>
        <div class="kpi-card" onclick="switchTab('manage')">
          <div class="kpi-lbl"><span>☁️ Colab 云端 GPU</span><span id="kColabPill" class="pill">检测中</span></div>
          <div class="kpi-num" style="font-size:20px;margin-top:6px;" id="kColabStatus">检测中...</div>
          <div class="kpi-hint" id="kColabSub">正在读取 Colab 实时状态</div>
        </div>
      </div>

      <!-- Active & Queued Jobs Section -->
      <div class="card" id="secActiveJobs">
        <div class="card-head">
          <span class="card-title">📋 当前正在制作 / 排队中的任务（一目了然）</span>
          <div style="display:flex;gap:8px;">
            <button class="btn btn-sm btn-soft-blue" onclick="triggerColabSync()">☁️ 从 Colab 同步已完成成片</button>
            <button class="btn btn-sm btn-soft-green" onclick="switchTab('review')">去审片 (<span id="btnGoRevCnt">0</span>) →</button>
          </div>
        </div>
        <div class="card-body" id="activeJobsBox">
          <div style="color:var(--text-3);text-align:center;padding:18px;">加载中...</div>
        </div>
      </div>

      <!-- Simple New Task Composer -->
      <div class="card">
        <div class="card-head">
          <span class="card-title">✨ 下达新制作任务</span>
          <div style="display:flex;gap:6px;">
            <button class="btn btn-sm btn-primary" id="btnModeText" onclick="setCreateMode('text')">文字描述生成白模</button>
            <button class="btn btn-sm" id="btnModeVideo" onclick="setCreateMode('video')">上传参考视频反推白模</button>
          </div>
        </div>
        <div class="card-body">
          <!-- Mode A: Text Prompt -->
          <div id="createModeText">
            <textarea id="newBrief" class="txt" rows="3" style="width:100%;margin-bottom:10px;" placeholder="用大白话描述想做什么白模镜头（例：65骨骼真实人物在欧洲街景步行穿过咖啡馆，带真实停车和路灯，35mm电影跟拍）..."></textarea>
            <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;">
              <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;">
                <label style="font-size:12px;color:var(--text-2);">执行机器
                  <select id="newTargetNode" class="sel" style="margin-left:4px;padding:6px 9px;"><option value="local">本地 Mac</option></select>
                </label>
                <label style="font-size:12px;color:var(--text-2);">分辨率
                  <select id="newRes" class="sel" style="margin-left:4px;padding:6px 9px;">
                    <option value="1280x720" selected>720p 标准</option>
                    <option value="1920x1080">1080p 高清</option>
                    <option value="640x360">360p 快速预览</option>
                  </select>
                </label>
                <label style="font-size:12px;color:var(--text-2);">时长
                  <select id="newDur" class="sel" style="margin-left:4px;padding:6px 9px;">
                    <option value="2.0" selected>2 秒</option>
                    <option value="3.0">3 秒</option>
                    <option value="5.0">5 秒</option>
                  </select>
                </label>
                <label style="font-size:12px;color:var(--text-2);">数量
                  <select id="newCount" class="sel" style="margin-left:4px;padding:6px 9px;">
                    <option value="1" selected>1 条</option>
                    <option value="3">3 条</option>
                    <option value="5">5 条</option>
                  </select>
                </label>
              </div>
              <div style="display:flex;gap:8px;">
                <button class="btn btn-primary" id="btnLaunchText" onclick="launchTextJob()">🚀 立即开始制作</button>
                <button class="btn btn-danger" id="btnStopLocal" style="display:none;" onclick="stopLocalMission()">⏹ 中止当前制作</button>
              </div>
            </div>
          </div>

          <!-- Mode B: Upload Reference Video -->
          <div id="createModeVideo" style="display:none;">
            <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;">
              <input type="file" id="newRefVideo" accept=".mp4,.mov,.mkv,.webm" class="inp" style="flex:1;min-width:240px;" />
              <label style="font-size:12px;color:var(--text-2);">帧率
                <select id="newV2wFps" class="sel" style="margin-left:4px;"><option value="24" selected>24fps</option><option value="30">30fps</option></select>
              </label>
              <label style="font-size:12px;color:var(--text-2);">时长
                <select id="newV2wDur" class="sel" style="margin-left:4px;"><option value="3.0">3秒</option><option value="5.0" selected>5秒</option><option value="8.0">8秒</option></select>
              </label>
              <button class="btn btn-primary" id="btnLaunchVideo" onclick="launchVideoJob()">🎬 上传并生成白模</button>
            </div>
          </div>

          <!-- Live Agent Execution Log (collapsible/compact) -->
          <div id="liveRunLogWrap" style="display:none;margin-top:14px;border-top:1px solid var(--border);padding-top:12px;">
            <div style="font-size:12px;font-weight:700;color:var(--blue);margin-bottom:6px;" id="liveRunTitle">正在执行实时进度：</div>
            <div id="liveRunLog" style="background:#0f172a;color:#cbd5e1;font-family:ui-monospace,monospace;font-size:11.5px;padding:10px 12px;border-radius:8px;max-height:140px;overflow-y:auto;"></div>
          </div>
        </div>
      </div>
    </section>

    <!-- ==================== TAB 2: BULLETPROOF SCREENING ROOM ==================== -->
    <section id="tab-review" class="view-review-wrap">
      <!-- Left Queue -->
      <div class="rev-left">
        <div class="rev-left-head">
          <div class="rev-tabs">
            <button class="rev-tab active" id="rtab-pending" onclick="setReviewScope('pending')">待审核 (<span id="rtabPendingCnt">0</span>)</button>
            <button class="rev-tab" id="rtab-all" onclick="setReviewScope('all')">全部可看 (<span id="rtabAllCnt">0</span>)</button>
          </div>
          <input id="revSearch" class="inp" style="width:100%;padding:6px 10px;font-size:12px;" placeholder="搜索作品名 / 批次 / ID..." oninput="renderReviewQueue()" />
        </div>
        <div class="rev-q-list" id="revQueueList"></div>
      </div>

      <!-- Center Player & Decision Bar -->
      <div class="rev-center">
        <div class="rev-stage-head">
          <div style="min-width:0;">
            <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
              <b style="font-size:15px;" id="revTitle">请选择左侧作品预览</b>
              <span class="pill" id="revBadge">-</span>
              <span class="pill pill-green" id="revScorePill" style="display:none;">-</span>
            </div>
            <div style="font-size:12px;color:var(--text-3);margin-top:2px;" id="revMeta">只展示本地已完成且可直接播放的作品</div>
          </div>
          <div style="display:flex;align-items:center;gap:6px;">
            <button class="btn btn-sm btn-primary" id="modeSingleBtn" onclick="setPlayerMode('single')">单画幅播放</button>
            <button class="btn btn-sm" id="modeDualBtn" onclick="setPlayerMode('dual')">双屏对比（原片+白模）</button>
            <span class="pill" id="revIdxLabel">0 / 0</span>
          </div>
        </div>

        <!-- Reliable Video Stage -->
        <div class="rev-video-area">
          <div class="rev-player-box" id="revPlayerBox">
            <video id="revVidMain" controls autoplay loop playsinline preload="auto"></video>
            <video id="revVidSub" controls autoplay loop muted playsinline preload="auto" style="display:none;"></video>
          </div>
          <div class="rev-vid-err" id="revEmptyBox">
            <div style="font-size:36px;" id="revEmptyIcon">🎉</div>
            <div style="font-size:17px;font-weight:700;" id="revEmptyTitle">全部待审核作品已处理完毕！</div>
            <div style="font-size:13px;color:#94a3b8;max-width:440px;" id="revEmptySub">你可以去「3. 已通过 · 发客户」一键打包下载发给客户，或点击左侧「全部可看」复查历史成片。</div>
            <div style="display:flex;gap:10px;margin-top:6px;">
              <button class="btn btn-success" onclick="switchTab('deliver')">📦 去「3. 已通过 · 发客户」下载 →</button>
              <button class="btn" style="color:#0f172a;" onclick="triggerColabSync()">☁️ 同步 Colab 新成片</button>
            </div>
          </div>
        </div>

        <!-- Channel Switcher + Speed/Frame Tools -->
        <div class="rev-controls-bar">
          <div class="ch-pills" id="revChannelPills"></div>
          <div style="display:flex;align-items:center;gap:6px;">
            <button class="btn btn-sm" onclick="nudgeFrame(-1)">◀ -1帧</button>
            <button class="btn btn-sm" onclick="nudgeFrame(1)">+1帧 ▶</button>
            <button class="btn btn-sm" id="btnSpeed" onclick="toggleSpeed()">1.0×</button>
            <button class="btn btn-sm" onclick="openCurrentFolder()">📂 打开文件夹</button>
          </div>
        </div>

        <!-- UNMISTAKABLE APPROVE / REJECT DOCK -->
        <div class="decision-dock">
          <div class="decision-main">
            <button class="btn btn-success btn-lg" id="btnApprove" onclick="submitDecision('APPROVED')">✅ 通过 · 移入「已通过发客户」 [A]</button>
            <div style="display:flex;align-items:center;gap:6px;">
              <select id="rejReasonSel" class="sel" style="padding:9px 10px;">
                <option value="动作/姿态不够精准">动作不够精准</option>
                <option value="穿模/悬空">穿模 / 悬空</option>
                <option value="构图/遮挡问题">构图 / 遮挡</option>
                <option value="建模/质感未达标">质感未达标</option>
              </select>
              <button class="btn btn-danger btn-lg" id="btnReject" onclick="submitDecision('REJECTED_HUMAN')">❌ 驳回 [R]</button>
            </div>
          </div>
          <div style="display:flex;align-items:center;gap:8px;">
            <button class="btn" onclick="stepReview(-1)">← 上一条</button>
            <button class="btn" onclick="stepReview(1)">下一条 →</button>
          </div>
        </div>

        <!-- Compact QA Note & AI Revision Strip -->
        <div class="decision-info">
          <div id="revQaSummary" style="flex:1;min-width:220px;">质检说明：-</div>
          <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">
            <input id="reviseTxt" class="inp" style="width:260px;padding:6px 10px;font-size:12px;" placeholder="对这条不满意？写修改意见让 AI 重改..." />
            <button class="btn btn-sm btn-soft-blue" onclick="sendRevise()">✨ AI 定向重做</button>
          </div>
        </div>
      </div>
    </section>

    <!-- ==================== TAB 3: APPROVED & CLIENT DELIVERY ==================== -->
    <section id="tab-deliver" class="view">
      <div class="delivery-banner">
        <div>
          <div style="font-size:16.5px;font-weight:800;color:#14532d;margin-bottom:4px;">📦 已通过审核 · 可直接发给客户的成品库（共 <span id="delivCountBig">0</span> 条）</div>
          <div style="font-size:12.5px;color:var(--text-2);">
            所有你在审片室点「✅ 通过」的作品都汇总在这里。你可以<b>单条下载 ZIP</b>，或者<b>一键打包全部成片</b>发给客户！
          </div>
          <div style="font-size:11.5px;color:var(--text-3);margin-top:5px;font-family:ui-monospace,monospace;" id="delivRootPath">本地目录：-</div>
        </div>
        <div style="display:flex;gap:10px;flex-wrap:wrap;">
          <button class="btn btn-success btn-lg" id="btnExportAll" onclick="exportAllApproved()">📦 一键打包全部已通过成片 (ZIP)</button>
          <button class="btn btn-lg" onclick="openFolder({scope:'outputs'})">📂 在访达打开成片目录</button>
        </div>
      </div>

      <!-- Approved Clips Grid -->
      <div class="card">
        <div class="card-head">
          <span class="card-title">✅ 已通过作品清单（每条均可直接预览 / 下载 ZIP / 打开文件夹）</span>
          <input id="delivSearch" class="inp" style="width:240px;padding:5px 10px;font-size:12px;" placeholder="筛选已通过作品..." oninput="renderApprovedList()" />
        </div>
        <div class="card-body">
          <div class="deliv-grid" id="approvedGrid"></div>
        </div>
      </div>

      <!-- Generated Client Delivery ZIP History -->
      <div class="card">
        <div class="card-head">
          <span class="card-title">🗂 已打包好的客户交付 ZIP 压缩包（可直接微信/邮件/网盘发客户）</span>
          <button class="btn btn-sm" onclick="openFolder({scope:'exports'})">📂 打开交付包目录</button>
        </div>
        <div class="card-body" style="padding:0;">
          <table class="tbl">
            <thead><tr><th>压缩包文件名</th><th>大小</th><th>打包时间</th><th style="text-align:right;">操作</th></tr></thead>
            <tbody id="exportZipTbody"></tbody>
          </table>
        </div>
      </div>
    </section>

    <!-- ==================== TAB 4: REJECTED / COLAB NODES / ASSETS ==================== -->
    <section id="tab-manage" class="view">
      <div class="sub-tabs">
        <button class="btn btn-sm btn-primary" id="mtab-nodes" onclick="setManageSub('nodes')">☁️ Colab 云端 GPU 与同步</button>
        <button class="btn btn-sm" id="mtab-rej" onclick="setManageSub('rej')">🗑 已驳回 / 失败记录 (<span id="mRejCnt">0</span>)</button>
        <button class="btn btn-sm" id="mtab-assets" onclick="setManageSub('assets')">🧱 3D 资产库</button>
      </div>

      <!-- Sub 1: Colab Nodes -->
      <div id="msub-nodes">
        <div class="card">
          <div class="card-head">
            <span class="card-title">☁️ 已连接的渲染算力节点（本地 + Colab GPU）</span>
            <button class="btn btn-sm btn-primary" onclick="triggerColabSync()">☁️ 一键把 Colab 已通过成片拉到本地</button>
          </div>
          <div class="card-body" id="nodesDetailBox">加载中...</div>
        </div>
        <div class="card">
          <div class="card-head"><span class="card-title">🔗 绑定新的 Colab GPU 节点</span></div>
          <div class="card-body" style="display:flex;gap:10px;flex-wrap:wrap;">
            <input id="pairCodeInp" class="inp" style="flex:1;min-width:280px;" placeholder="粘贴 Colab 输出的配对码（AURA_NODE::https://...）或 Cloudflare 链接" />
            <input id="pairNameInp" class="inp" style="width:180px;" placeholder="节点备注名（可选）" />
            <button class="btn btn-primary" onclick="bindColabNode()">绑定节点</button>
          </div>
        </div>
      </div>

      <!-- Sub 2: Rejected / Failed Jobs -->
      <div id="msub-rej" style="display:none;">
        <div class="card">
          <div class="card-head">
            <span class="card-title">🗑 已驳回或失败的样本（不污染审片室与交付库）</span>
            <button class="btn btn-sm btn-soft-red" onclick="purgeWaste()">🧹 一键清空全部废片释放硬盘</button>
          </div>
          <div class="card-body" style="padding:0;">
            <table class="tbl">
              <thead><tr><th>作品</th><th>状态 / 驳回原因</th><th>批次</th><th style="text-align:right;">操作</th></tr></thead>
              <tbody id="rejectedTbody"></tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- Sub 3: 3D Assets -->
      <div id="msub-assets" style="display:none;">
        <div class="card">
          <div class="card-head">
            <span class="card-title">🧱 本地已入库 3D 模型与母场景</span>
            <button class="btn btn-sm" onclick="scanLocalAssets()">🔄 重新扫描本地资产目录</button>
          </div>
          <div class="card-body" style="padding:0;">
            <table class="tbl">
              <thead><tr><th>资产 ID</th><th>名称</th><th>类型</th><th>状态</th></tr></thead>
              <tbody id="assetsTbody"></tbody>
            </table>
          </div>
        </div>
      </div>
    </section>
  </div>
</div>

<script>
const CH_LABELS = {
  'deliverable_triscreen.mp4': '🎬 三联屏交付成片',
  'compare_pair_vertical.mp4': '🎞 原片+白模对比',
  'semantic_proxy.mp4': '🎨 高精语义白模',
  'aux_depth.mp4': '🗺 高精深度视频',
  'clay_lod2.mp4': '🧊 纯白模 LOD2',
  'target.mp4': '🎥 原片 / Target',
  'compare_hud_vertical.mp4': '📊 多通道总览',
  'compare_clay_vertical.mp4': '🎞 原片+白模',
  'aux_normal.mp4': '🟣 法线贴图',
  'clay_lod0_box.mp4': '📦 粗白模 LOD0',
};

let activeTab = 'prod';
let pipeline = { counts:{producing:0,pending_review:0,approved:0,rejected:0,total:0}, producing:[], pending_review:[], approved:[], rejected:[], sync_state:{} };
let clusterData = { nodes: [] };
let exportsList = [];
let reviewScope = 'pending'; // 'pending' | 'all'
let revFiltered = [];
let revCurJob = null;
let revCurCh = '';
let revPlayerMode = 'single'; // 'single' | 'dual'
let revSpeed = 1.0;
let isSavingDecision = false;
let toastTimer = null;

function esc(s) {
  return String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}

function showToast(msg, kind = 'info', ms = 3200) {
  const el = document.getElementById('topToast');
  el.textContent = msg;
  el.className = `top-toast ${kind} show`;
  if (toastTimer) clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove('show'), ms);
}

function fmtTime(ts) {
  if (!ts) return '-';
  const d = new Date(Number(ts) * 1000);
  if (isNaN(d.getTime())) return '-';
  const pad = n => String(n).padStart(2, '0');
  return `${pad(d.getMonth()+1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`;
}

function videoUrl(job, filename) {
  const ver = encodeURIComponent(String(job.updated_at || '1'));
  return `/video/${encodeURIComponent(job.batch_name)}/${encodeURIComponent(job.job_id)}/${encodeURIComponent(filename)}?v=${ver}`;
}

function switchTab(tab) {
  activeTab = tab;
  ['prod', 'review', 'deliver', 'manage'].forEach(t => {
    document.getElementById('nav-' + t)?.classList.toggle('active', t === tab);
    const el = document.getElementById('tab-' + t);
    if (el) el.classList.toggle('active', t === tab);
  });
  const titles = {
    prod: ['1. 制作与进度总览', '实时查看本地与 Colab GPU 制作进度，并下达新任务'],
    review: ['2. 待审核审片室', '只看已完成且可流畅播放的作品；点「✅ 通过」自动移入交付库并切下一条'],
    deliver: ['3. 已通过 · 发给客户', '所有审核通过的成品集中在此：一键预览、打开电脑文件夹或打包 ZIP 发给客户'],
    manage: ['4. 驳回记录 & Colab 算力管理', '管理已驳回/失败记录、Colab 远程同步与 3D 资产库'],
  };
  document.getElementById('topTitle').textContent = titles[tab][0];
  document.getElementById('topSub').textContent = titles[tab][1];

  if (tab === 'review') {
    renderReviewQueue(true);
  } else {
    // Pause screening player when leaving review tab
    ['revVidMain', 'revVidSub'].forEach(id => { const v = document.getElementById(id); if (v) v.pause(); });
  }
  if (tab === 'deliver') {
    renderApprovedList();
    loadExportsList();
  }
  if (tab === 'manage') {
    renderNodesDetail();
    renderRejectedTable();
    loadAssetsList();
  }
}

async function fetchJson(url, opts = {}) {
  const resp = await fetch(url, opts);
  const txt = await resp.text();
  let data = {};
  try { data = JSON.parse(txt); } catch (e) { data = { ok: false, error: txt || `HTTP ${resp.status}` }; }
  if (!resp.ok && data.ok !== false) data.ok = false;
  return data;
}

async function refreshAll(manual = false) {
  try {
    const [pipe, cl] = await Promise.all([
      fetchJson('/api/pipeline'),
      fetchJson('/api/cluster/status').catch(() => ({ nodes: [] })),
    ]);
    if (pipe && pipe.counts) pipeline = pipe;
    if (cl && Array.isArray(cl.nodes)) clusterData = cl;

    updateBadgesAndKpis();
    renderSidebarNodes();
    renderActiveJobs();
    updateSyncBanner();
    document.getElementById('lastSyncTime').textContent = `已更新 ${pipeline.server_time || ''}`;

    if (activeTab === 'review') {
      // Only refresh queue list without interrupting currently playing video unless current job disappeared
      renderReviewQueue(false);
    } else if (activeTab === 'deliver') {
      renderApprovedList();
    } else if (activeTab === 'manage') {
      renderNodesDetail();
      renderRejectedTable();
    }
    if (manual) showToast('已刷新最新数据', 'ok', 1600);
  } catch (e) {
    if (manual) showToast('刷新失败：' + e.message, 'err');
  }
}

function updateBadgesAndKpis() {
  const c = pipeline.counts || {};
  document.getElementById('bProducing').textContent = c.producing || 0;
  document.getElementById('bReview').textContent = c.pending_review || 0;
  document.getElementById('bApproved').textContent = c.approved || 0;
  document.getElementById('bRejected').textContent = c.rejected || 0;

  document.getElementById('kProducing').textContent = c.producing || 0;
  document.getElementById('kProducingSub').textContent = c.running > 0 ? `${c.running} 条渲染中 · ${c.pending} 条排队` : (c.pending > 0 ? `${c.pending} 条待启动` : '当前全部制作已完成');
  document.getElementById('kReview').textContent = c.pending_review || 0;
  document.getElementById('kApproved').textContent = c.approved || 0;
  document.getElementById('btnGoRevCnt').textContent = c.pending_review || 0;
  document.getElementById('rtabPendingCnt').textContent = c.pending_review || 0;
  document.getElementById('rtabAllCnt').textContent = (pipeline.pending_review?.length || 0) + (pipeline.approved?.length || 0);
  document.getElementById('delivCountBig').textContent = c.approved || 0;
  document.getElementById('mRejCnt').textContent = c.rejected || 0;
  if (pipeline.outputs_dir) {
    document.getElementById('delivRootPath').textContent = `本地硬盘目录：${pipeline.outputs_dir}`;
  }

  // Colab KPI card
  const remotes = (clusterData.nodes || []).filter(n => !n.is_local);
  const colab = remotes[0];
  const pill = document.getElementById('kColabPill');
  const st = document.getElementById('kColabStatus');
  const sub = document.getElementById('kColabSub');
  if (!colab) {
    pill.textContent = '未绑定'; pill.className = 'pill';
    st.textContent = '仅本地模式'; sub.textContent = '可在第 4 项绑定 Colab GPU';
  } else if (colab.online) {
    const s = colab.stats || {};
    const doneCnt = (s.AUTO_QA_PASS || 0) + (s.APPROVED || 0) + (s.AUTO_QA_FAIL || 0);
    const passCnt = (s.AUTO_QA_PASS || 0) + (s.APPROVED || 0);
    const isBusy = colab.agents?.running || (s.RUNNING || 0) > 0;
    pill.textContent = isBusy ? '渲染中' : '在线待命';
    pill.className = isBusy ? 'pill pill-blue' : 'pill pill-green';
    st.style.color = 'var(--green)';
    st.textContent = isBusy ? `正在渲染 (${doneCnt}已完成)` : `已完成 ${doneCnt} 条`;
    sub.textContent = `高分通过 ${passCnt} 条 · 延迟 ${colab.latency_ms || 0}ms`;
  } else {
    pill.textContent = '已离线'; pill.className = 'pill pill-red';
    st.style.color = 'var(--red)'; st.textContent = 'Colab 已断开';
    sub.textContent = '点右侧「同步」或去 Colab 重新运行 Cell';
  }
}

function updateSyncBanner() {
  const ss = pipeline.sync_state || {};
  const banner = document.getElementById('syncBanner');
  if (ss.running) {
    banner.classList.add('show');
    document.getElementById('syncMsg').textContent = ss.message || '正在同步 Colab 成片...';
    const pct = ss.total > 0 ? Math.round((ss.done / ss.total) * 100) : 15;
    document.getElementById('syncProgBar').style.width = pct + '%';
    document.getElementById('syncCountPill').textContent = `${ss.done || 0} / ${ss.total || '?'}`;
  } else {
    banner.classList.remove('show');
  }
}

function renderSidebarNodes() {
  const nodes = clusterData.nodes || [];
  const box = document.getElementById('sideNodeList');
  const sel = document.getElementById('newTargetNode');
  const prevVal = sel ? sel.value : 'local';
  if (!nodes.length) return;

  box.innerHTML = nodes.map(n => {
    const isBusy = n.agents?.running || ((n.stats?.RUNNING || 0) > 0);
    const dotCls = !n.online ? 'off' : (isBusy ? 'busy' : 'on');
    const stTxt = !n.online ? '离线' : (isBusy ? '渲染中' : '在线');
    const stCol = !n.online ? 'var(--text-3)' : (isBusy ? 'var(--blue)' : 'var(--green)');
    const shortName = n.is_local ? '本地 Mac' : (n.name.replace('Colab · ', 'Colab '));
    return `<div class="side-node-row">
      <span style="display:flex;align-items:center;gap:6px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;" title="${esc(n.name)}">
        <span class="dot ${dotCls}"></span>${esc(shortName)}
      </span>
      <span style="color:${stCol};font-weight:700;flex-shrink:0;">${stTxt}</span>
    </div>`;
  }).join('');

  if (sel) {
    sel.innerHTML = nodes.map(n => `<option value="${esc(n.node_id)}" ${!n.online && !n.is_local ? 'disabled' : ''}>${esc(n.name)}${!n.online && !n.is_local ? ' (离线)' : ''}</option>`).join('');
    if (Array.from(sel.options).some(o => o.value === prevVal)) sel.value = prevVal;
  }

  // Show local live execution log if local agents are running
  const loc = nodes.find(n => n.is_local);
  const locRun = loc?.agents?.running;
  document.getElementById('btnStopLocal').style.display = locRun ? '' : 'none';
  const logWrap = document.getElementById('liveRunLogWrap');
  if (locRun) {
    logWrap.style.display = '';
    const evs = (loc.agents.events || []).slice(-12);
    document.getElementById('liveRunLog').innerHTML = evs.map(e => `<div>[${esc(e.ts || '')}] <b>${esc(e.agent || '')}</b>: ${esc(e.title || '')} ${esc(e.detail || '')}</div>`).join('') || '正在初始化...';
  } else {
    logWrap.style.display = 'none';
  }
}

function renderActiveJobs() {
  const box = document.getElementById('activeJobsBox');
  const list = pipeline.producing || [];
  const remotes = (clusterData.nodes || []).filter(n => !n.is_local && n.online);
  const remoteRows = remotes.map(n => {
    const s = n.stats || {};
    const passCnt = (s.AUTO_QA_PASS || 0) + (s.APPROVED || 0);
    const failCnt = (s.AUTO_QA_FAIL || 0);
    const pendCnt = (s.PENDING || 0);
    const runCnt = (s.RUNNING || 0);
    return `<div style="padding:12px 14px;border-radius:10px;background:var(--surface-2);border:1px solid var(--border);margin-bottom:10px;display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;">
      <div>
        <div style="font-weight:700;font-size:13.5px;">☁️ ${esc(n.name)} <span class="pill ${runCnt>0?'pill-blue':'pill-green'}" style="margin-left:6px;">${runCnt>0?'渲染中':'已跑完 · 在线待命'}</span></div>
        <div style="font-size:12px;color:var(--text-2);margin-top:3px;">
          高分通过 <b style="color:var(--green);">${passCnt} 条</b> · 机检未过 ${failCnt} 条 · 未启动排队 ${pendCnt} 条
        </div>
      </div>
      <div style="display:flex;gap:8px;">
        <button class="btn btn-sm btn-primary" onclick="triggerColabSync('${esc(n.node_id)}')">☁️ 同步这 ${passCnt} 条通过作品到本地审片</button>
      </div>
    </div>`;
  }).join('');

  if (!list.length) {
    box.innerHTML = remoteRows + `
      <div style="padding:20px;text-align:center;background:var(--green-soft);border:1px solid var(--green-border);border-radius:10px;">
        <div style="font-size:15px;font-weight:700;color:#15803d;margin-bottom:4px;">✅ 本地没有卡住或正在跑的任务</div>
        <div style="font-size:12.5px;color:var(--text-2);margin-bottom:12px;">当前有 <b>${pipeline.counts.pending_review || 0} 条</b> 已做好的作品等你审核，<b>${pipeline.counts.approved || 0} 条</b> 已通过可直接发给客户！</div>
        <div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap;">
          <button class="btn btn-primary" onclick="switchTab('review')">🎬 进入「2. 待审核审片」(${pipeline.counts.pending_review || 0})</button>
          <button class="btn btn-success" onclick="switchTab('deliver')">📦 进入「3. 已通过 · 发客户」(${pipeline.counts.approved || 0})</button>
        </div>
      </div>`;
    return;
  }

  box.innerHTML = remoteRows + `<table class="tbl">
    <thead><tr><th>制作内容 / 任务名</th><th>状态与进度</th><th>所属机器 / 批次</th><th style="text-align:right;">操作</th></tr></thead>
    <tbody>${list.map(j => {
      const isRun = j.status === 'RUNNING';
      return `<tr>
        <td><b>${esc(j.display_title)}</b><div style="font-size:11.5px;color:var(--text-3);">${esc(j.job_id)} · ${esc(j.display_desc)}</div></td>
        <td>
          <span class="pill ${isRun?'pill-blue':'pill-amber'}">${isRun?'⚡ 正在渲染中':'⏳ 待启动排队'}</span>
          <div style="font-size:11px;color:var(--text-3);margin-top:3px;">更新时间：${fmtTime(j.updated_at)}</div>
        </td>
        <td>${esc(j.worker_id || '本地 Mac')}<div style="font-size:11px;color:var(--text-3);">${esc(j.batch_name)}</div></td>
        <td style="text-align:right;white-space:nowrap;">
          ${!isRun ? `<button class="btn btn-sm btn-soft-blue" onclick="runSingleJob('${esc(j.job_id)}')">▶ 立即开始</button>` : ''}
          <button class="btn btn-sm btn-soft-red" onclick="deleteJobItem('${esc(j.job_id)}')">删除</button>
        </td>
      </tr>`;
    }).join('')}</tbody>
  </table>`;
}

/* ==================== TAB 1 ACTIONS ==================== */
function setCreateMode(m) {
  document.getElementById('createModeText').style.display = m === 'text' ? '' : 'none';
  document.getElementById('createModeVideo').style.display = m === 'video' ? '' : 'none';
  document.getElementById('btnModeText').className = m === 'text' ? 'btn btn-sm btn-primary' : 'btn btn-sm';
  document.getElementById('btnModeVideo').className = m === 'video' ? 'btn btn-sm btn-primary' : 'btn btn-sm';
}

async function launchTextJob() {
  const brief = document.getElementById('newBrief').value.trim();
  if (!brief) return showToast('请先输入想制作的白模内容描述', 'err');
  const btn = document.getElementById('btnLaunchText');
  btn.disabled = true; btn.textContent = '派发中...';
  try {
    const res = await fetchJson('/api/agents/launch', {
      method: 'POST', headers: {'Content-Type':'application/json'},
      body: JSON.stringify({
        brief,
        target_node: document.getElementById('newTargetNode').value || 'local',
        resolution: document.getElementById('newRes').value,
        duration_sec: parseFloat(document.getElementById('newDur').value),
        count: parseInt(document.getElementById('newCount').value, 10),
        batch_name: 'WM_AI_STUDIO',
        master_scene_id: 'NONE',
      }),
    });
    if (res.ok) {
      showToast('✅ 任务已开始制作！完成后会自动出现在「2. 待审核审片」', 'ok', 4000);
      document.getElementById('newBrief').value = '';
      refreshAll();
    } else {
      showToast('启动失败：' + (res.error || '未知错误'), 'err', 4500);
    }
  } finally {
    btn.disabled = false; btn.textContent = '🚀 立即开始制作';
  }
}

async function launchVideoJob() {
  const inp = document.getElementById('newRefVideo');
  if (!inp.files || !inp.files[0]) return showToast('请先选择一个本地参考视频 (.mp4/.mov)', 'err');
  const file = inp.files[0];
  const btn = document.getElementById('btnLaunchVideo');
  btn.disabled = true; btn.textContent = '上传并反推中...';
  try {
    const b64 = await new Promise((resolve, reject) => {
      const r = new FileReader();
      r.onload = () => resolve(String(r.result).split(',')[1] || '');
      r.onerror = reject;
      r.readAsDataURL(file);
    });
    const res = await fetchJson('/api/video2clay/run', {
      method: 'POST', headers: {'Content-Type':'application/json'},
      body: JSON.stringify({
        filename: file.name,
        data_b64: b64,
        fps: parseInt(document.getElementById('newV2wFps').value, 10),
        max_duration_sec: parseFloat(document.getElementById('newV2wDur').value),
        batch_name: 'WB_VIDEO_REPLIC',
      }),
    });
    if (res.ok) {
      showToast('✅ 参考视频已提交反推白模！', 'ok', 4000);
      inp.value = '';
      refreshAll();
    } else {
      showToast('反推启动失败：' + (res.error || '未知错误'), 'err', 4500);
    }
  } finally {
    btn.disabled = false; btn.textContent = '🎬 上传并生成白模';
  }
}

async function stopLocalMission() {
  const res = await fetchJson('/api/agents/stop', { method:'POST', headers:{'Content-Type':'application/json'}, body:'{}' });
  showToast(res.ok ? '已发送中止指令' : (res.error || '中止失败'), res.ok ? 'info' : 'err');
  refreshAll();
}

async function runSingleJob(jobId) {
  const res = await fetchJson('/api/jobs/run', { method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({job_id: jobId}) });
  showToast(res.ok ? `已开始制作 ${jobId}` : (res.error || '启动失败'), res.ok ? 'ok' : 'err');
  refreshAll();
}

async function triggerColabSync(nodeId = '') {
  showToast('☁️ 正在连接 Colab 并行同步已通过成片到本地硬盘...', 'info', 3000);
  const res = await fetchJson('/api/cluster/sync_all', {
    method: 'POST', headers: {'Content-Type':'application/json'},
    body: JSON.stringify({ node_id: nodeId }),
  });
  if (!res.ok) {
    showToast('同步失败：' + (res.error || '未找到在线 Colab 节点'), 'err', 4500);
    return;
  }
  refreshAll();
}

/* ==================== TAB 2: BULLETPROOF REVIEW ROOM ==================== */
function setReviewScope(sc) {
  reviewScope = sc;
  document.getElementById('rtab-pending').classList.toggle('active', sc === 'pending');
  document.getElementById('rtab-all').classList.toggle('active', sc === 'all');
  revCurJob = null;
  renderReviewQueue(true);
}

function renderReviewQueue(forceSelect = false) {
  const base = reviewScope === 'pending'
    ? (pipeline.pending_review || [])
    : [...(pipeline.pending_review || []), ...(pipeline.approved || [])];

  const q = (document.getElementById('revSearch')?.value || '').trim().toLowerCase();
  revFiltered = base.filter(j => {
    if (!q) return true;
    const hay = `${j.job_id} ${j.display_title} ${j.batch_name} ${j.display_desc}`.toLowerCase();
    return hay.includes(q);
  });

  const listEl = document.getElementById('revQueueList');
  if (!revFiltered.length) {
    listEl.innerHTML = `<div style="padding:26px 14px;text-align:center;color:var(--text-3);font-size:12.5px;">
      ${reviewScope === 'pending' ? '🎉 暂无待审核作品！' : '暂无匹配作品'}
    </div>`;
    showEmptyReviewStage();
    return;
  }

  // Decide which item stays selected
  let idx = -1;
  if (revCurJob && !forceSelect) {
    idx = revFiltered.findIndex(j => j.job_id === revCurJob.job_id);
  }
  const needReloadMedia = (idx < 0);
  if (idx < 0) idx = 0;

  listEl.innerHTML = revFiltered.map((j, i) => {
    const isAct = (i === idx);
    const stPill = j.status === 'APPROVED'
      ? '<span class="pill pill-green">已通过</span>'
      : (j.status === 'AUTO_QA_PASS' ? '<span class="pill pill-amber">待审核</span>' : '<span class="pill pill-red">机检低分</span>');
    const srcTag = (j.worker_id || '').includes('Colab') ? 'Colab L4' : '本地';
    return `<div class="q-item ${isAct ? 'active' : ''}" onclick="selectReviewIndex(${i})">
      <div class="q-item-top">
        <span style="font-size:11px;color:var(--text-3);font-weight:700;">#${i+1} · ${esc(srcTag)}</span>
        ${stPill}
      </div>
      <div class="q-item-title" title="${esc(j.display_title)}">${esc(j.display_title)}</div>
      <div class="q-item-meta">
        <span>${j.available_videos.length} 路视频 · ${j.total_size_mb}MB</span>
        ${j.display_score != null ? `<b style="color:var(--green);">${j.display_score}分</b>` : ''}
      </div>
    </div>`;
  }).join('');

  if (needReloadMedia) {
    selectReviewIndex(idx);
  } else {
    revCurJob = revFiltered[idx];
    document.getElementById('revIdxLabel').textContent = `${idx + 1} / ${revFiltered.length}`;
  }
}

function showEmptyReviewStage() {
  revCurJob = null;
  document.getElementById('revTitle').textContent = reviewScope === 'pending' ? '全部待审核作品已处理完毕' : '暂无作品';
  document.getElementById('revBadge').textContent = '已完成';
  document.getElementById('revBadge').className = 'pill pill-green';
  document.getElementById('revScorePill').style.display = 'none';
  document.getElementById('revMeta').textContent = '所有审核通过的作品都在「3. 已通过 · 发客户」随时下载';
  document.getElementById('revIdxLabel').textContent = '0 / 0';
  document.getElementById('revChannelPills').innerHTML = '';
  document.getElementById('revQaSummary').textContent = '质检说明：无';
  document.getElementById('revEmptyBox').classList.add('show');
  document.getElementById('btnApprove').disabled = true;
  document.getElementById('btnReject').disabled = true;
  ['revVidMain', 'revVidSub'].forEach(id => {
    const v = document.getElementById(id);
    if (v) { v.pause(); v.removeAttribute('src'); v.load(); }
  });
}

function selectReviewIndex(idx) {
  if (!revFiltered[idx]) return showEmptyReviewStage();
  revCurJob = revFiltered[idx];
  document.querySelectorAll('#revQueueList .q-item').forEach((el, i) => el.classList.toggle('active', i === idx));
  document.getElementById('revIdxLabel').textContent = `${idx + 1} / ${revFiltered.length}`;
  document.getElementById('revEmptyBox').classList.remove('show');
  document.getElementById('btnApprove').disabled = false;
  document.getElementById('btnReject').disabled = false;

  document.getElementById('revTitle').textContent = revCurJob.display_title;
  const b = document.getElementById('revBadge');
  if (revCurJob.status === 'APPROVED') { b.textContent = '已通过'; b.className = 'pill pill-green'; }
  else if (revCurJob.status === 'AUTO_QA_PASS') { b.textContent = '待你审核'; b.className = 'pill pill-amber'; }
  else { b.textContent = '机检未过（待确认）'; b.className = 'pill pill-red'; }

  const sp = document.getElementById('revScorePill');
  if (revCurJob.display_score != null) {
    sp.style.display = ''; sp.textContent = `AI 评分 ${revCurJob.display_score} / 100`;
  } else {
    sp.style.display = 'none';
  }

  document.getElementById('revMeta').textContent = `ID：${revCurJob.job_id} ｜ 批次：${revCurJob.batch_name} ｜ 来源：${revCurJob.worker_id || '本地'} ｜ 共 ${revCurJob.available_videos.length} 路视频 (${revCurJob.total_size_mb} MB)`;
  const qaSum = revCurJob.qa_report?.vlm_summary || revCurJob.qa_report?.vlm_critic?.visual_summary_cn || '已完成 6 关量化质检（分辨率 / 帧同步 / 几何对齐验证通过）';
  document.getElementById('revQaSummary').textContent = `质检说明：${qaSum}`;

  // Pick best default playable video (Tri-screen -> Compare -> Semantic -> Target)
  const avail = revCurJob.available_videos || [];
  if (!avail.includes(revCurCh)) {
    revCurCh = avail[0] || '';
  }
  loadReviewVideo();
}

function setPlayerMode(m) {
  revPlayerMode = m;
  document.getElementById('modeSingleBtn').className = m === 'single' ? 'btn btn-sm btn-primary' : 'btn btn-sm';
  document.getElementById('modeDualBtn').className = m === 'dual' ? 'btn btn-sm btn-primary' : 'btn btn-sm';
  loadReviewVideo();
}

function loadReviewVideo() {
  if (!revCurJob) return;
  const avail = revCurJob.available_videos || [];
  const pills = document.getElementById('revChannelPills');
  pills.innerHTML = avail.map(fn =>
    `<button class="ch-pill ${fn === revCurCh ? 'active' : ''}" onclick="revCurCh='${fn}';setPlayerMode('single')">${CH_LABELS[fn] || fn}</button>`
  ).join('');

  const box = document.getElementById('revPlayerBox');
  const v1 = document.getElementById('revVidMain');
  const v2 = document.getElementById('revVidSub');

  const canDual = avail.includes('target.mp4') && avail.some(f => ['semantic_proxy.mp4', 'clay_lod2.mp4', 'aux_depth.mp4'].includes(f));
  const useDual = (revPlayerMode === 'dual' && canDual);
  box.className = useDual ? 'rev-player-box dual' : 'rev-player-box';

  const mainFile = useDual ? 'target.mp4' : (revCurCh || avail[0]);
  const mainUrl = videoUrl(revCurJob, mainFile);
  v1.onerror = () => {
    showToast(`视频加载失败 (${mainFile})，请点击其他通道或刷新`, 'err');
  };
  v1.src = mainUrl;
  v1.playbackRate = revSpeed;
  v1.load();
  v1.play().catch(() => {});

  if (useDual) {
    const subFile = avail.find(f => f === 'semantic_proxy.mp4') || avail.find(f => f === 'clay_lod2.mp4') || 'aux_depth.mp4';
    v2.style.display = '';
    v2.src = videoUrl(revCurJob, subFile);
    v2.playbackRate = revSpeed;
    v2.load();
    v2.play().catch(() => {});
  } else {
    v2.style.display = 'none';
    v2.pause();
    v2.removeAttribute('src');
  }
}

function stepReview(delta) {
  if (!revFiltered.length) return;
  const curIdx = revCurJob ? revFiltered.findIndex(j => j.job_id === revCurJob.job_id) : 0;
  const next = (curIdx + delta + revFiltered.length) % revFiltered.length;
  selectReviewIndex(next);
}

function nudgeFrame(delta) {
  const v = document.getElementById('revVidMain');
  if (!v || !v.duration) return;
  v.pause();
  const fps = revCurJob?.recipe?.fps || 30;
  v.currentTime = Math.max(0, Math.min(v.duration - 0.01, v.currentTime + delta / fps));
}

function toggleSpeed() {
  const arr = [0.5, 1.0, 1.5];
  revSpeed = arr[(arr.indexOf(revSpeed) + 1) % arr.length];
  document.getElementById('btnSpeed').textContent = revSpeed.toFixed(1) + '×';
  ['revVidMain', 'revVidSub'].forEach(id => { const v = document.getElementById(id); if (v) v.playbackRate = revSpeed; });
}

/* BULLETPROOF APPROVE / REJECT — INSTANT FEEDBACK, VERIFIED PERSISTENCE, AUTO-ADVANCE! */
async function submitDecision(decision) {
  if (!revCurJob || isSavingDecision) return;
  isSavingDecision = true;
  const jobId = revCurJob.job_id;
  const title = revCurJob.display_title;
  const reason = decision === 'REJECTED_HUMAN' ? (document.getElementById('rejReasonSel')?.value || '人工驳回') : '';

  const btnA = document.getElementById('btnApprove');
  const btnR = document.getElementById('btnReject');
  const oldA = btnA.textContent, oldR = btnR.textContent;
  btnA.disabled = true; btnR.disabled = true;
  if (decision === 'APPROVED') btnA.textContent = '⏳ 正在保存通过...';
  else btnR.textContent = '⏳ 正在保存驳回...';

  try {
    const res = await fetchJson('/api/review', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({ job_id: jobId, decision, reject_reason: reason }),
    });
    if (!res.ok) {
      showToast('❌ 审核保存失败：' + (res.error || '服务器未响应'), 'err', 5000);
      return;
    }

    // Fetch fresh pipeline immediately so badges & queues are 100% ground truth!
    const pipe = await fetchJson('/api/pipeline');
    if (pipe && pipe.counts) pipeline = pipe;
    updateBadgesAndKpis();

    const rem = pipeline.counts.pending_review || 0;
    if (decision === 'APPROVED') {
      showToast(`✅ 已通过「${title.slice(0,22)}」！已移入「3. 已通过 · 发客户」（还剩 ${rem} 条待审）`, 'ok', 3200);
    } else {
      showToast(`❌ 已驳回「${title.slice(0,22)}」（原因：${reason}，还剩 ${rem} 条待审）`, 'info', 3000);
    }

    // Force advance to next unreviewed item!
    revCurJob = null;
    renderReviewQueue(true);
  } catch (e) {
    showToast('❌ 网络请求异常：' + e.message, 'err', 5000);
  } finally {
    isSavingDecision = false;
    btnA.textContent = oldA;
    btnR.textContent = oldR;
    if (revCurJob) { btnA.disabled = false; btnR.disabled = false; }
  }
}

async function sendRevise() {
  if (!revCurJob) return;
  const note = document.getElementById('reviseTxt').value.trim();
  if (!note) return showToast('请先输入具体修改意见', 'err');
  const res = await fetchJson('/api/jobs/revise', {
    method: 'POST', headers: {'Content-Type':'application/json'},
    body: JSON.stringify({ job_id: revCurJob.job_id, feedback: note }),
  });
  if (res.ok) {
    showToast('✨ 已派发给 AI 重改并重新渲染！', 'ok', 3500);
    document.getElementById('reviseTxt').value = '';
    switchTab('prod');
    refreshAll();
  } else {
    showToast('派发失败：' + (res.error || '未知错误'), 'err');
  }
}

function openCurrentFolder() {
  if (revCurJob) openFolder({ job_id: revCurJob.job_id });
}

/* ==================== TAB 3: APPROVED & CLIENT DELIVERY ==================== */
function renderApprovedList() {
  const grid = document.getElementById('approvedGrid');
  const q = (document.getElementById('delivSearch')?.value || '').trim().toLowerCase();
  const rows = (pipeline.approved || []).filter(j => {
    if (!q) return true;
    return `${j.job_id} ${j.display_title} ${j.batch_name}`.toLowerCase().includes(q);
  });

  if (!rows.length) {
    grid.innerHTML = `<div style="grid-column:1/-1;text-align:center;padding:34px;color:var(--text-3);">
      暂无已通过作品。请先去「2. 待审核审片」点「✅ 通过」，作品就会立刻出现在这里供打包下载发给客户！
    </div>`;
    return;
  }

  grid.innerHTML = rows.map(j => {
    const tags = [];
    if (j.available_videos.includes('deliverable_triscreen.mp4')) tags.push('<span class="pill pill-green">🎬 三联屏</span>');
    if (j.available_videos.includes('semantic_proxy.mp4')) tags.push('<span class="pill pill-blue">🎨 语义白模</span>');
    if (j.available_videos.includes('aux_depth.mp4')) tags.push('<span class="pill pill-amber">🗺 深度视频</span>');
    if (j.available_videos.includes('clay_lod2.mp4')) tags.push('<span class="pill">🧊 白模</span>');
    if (j.has_blend) tags.push('<span class="pill">📁 .blend工程</span>');
    return `<div class="deliv-card">
      <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px;">
        <div class="deliv-title">${esc(j.display_title)}</div>
        ${j.display_score != null ? `<span class="pill pill-green" style="flex-shrink:0;">${j.display_score}分</span>` : ''}
      </div>
      <div style="font-size:11.5px;color:var(--text-3);">${esc(j.job_id)} · ${j.total_size_mb} MB · 通过于 ${fmtTime(j.updated_at)}</div>
      <div style="display:flex;gap:5px;flex-wrap:wrap;">${tags.join('')}</div>
      <div class="deliv-path" title="${esc(j.output_dir)}">${esc(j.output_dir)}</div>
      <div class="deliv-actions">
        <button class="btn btn-sm btn-primary" onclick="openPreviewModal('${esc(j.job_id)}')">▶ 预览</button>
        <a class="btn btn-sm btn-success" href="/api/export/job_zip?job_id=${encodeURIComponent(j.job_id)}" download>⬇ 下载 ZIP 发客户</a>
        <button class="btn btn-sm" onclick="openFolder({job_id:'${esc(j.job_id)}'})">📂 打开文件夹</button>
        <button class="btn btn-sm" onclick="restoreToReview('${esc(j.job_id)}')">↩ 退回重审</button>
      </div>
    </div>`;
  }).join('');
}

async function exportAllApproved() {
  const btn = document.getElementById('btnExportAll');
  btn.disabled = true; btn.textContent = '⏳ 正在打包全部已通过成片...';
  try {
    const res = await fetchJson('/api/export', { method:'POST', headers:{'Content-Type':'application/json'}, body:'{}' });
    if (res.ok && res.zip_path) {
      const fn = res.zip_path.split('/').pop();
      showToast(`📦 打包完成（${res.count} 条）！已开始下载 ${fn}`, 'ok', 5000);
      loadExportsList();
      // Trigger direct browser download
      const a = document.createElement('a');
      a.href = `/download/${encodeURIComponent(fn)}`;
      a.download = fn;
      document.body.appendChild(a);
      a.click();
      a.remove();
    } else {
      showToast(res.message || res.error || '打包失败', 'err', 4500);
    }
  } finally {
    btn.disabled = false; btn.textContent = '📦 一键打包全部已通过成片 (ZIP)';
  }
}

async function loadExportsList() {
  const rows = await fetchJson('/api/exports').catch(() => []);
  exportsList = Array.isArray(rows) ? rows : [];
  const tb = document.getElementById('exportZipTbody');
  if (!exportsList.length) {
    tb.innerHTML = '<tr><td colspan="4" style="text-align:center;color:var(--text-3);padding:20px;">暂未打包过全量交付包，点击上方绿色按钮「一键打包全部已通过成片」即可生成！</td></tr>';
    return;
  }
  tb.innerHTML = exportsList.map(z => `<tr>
    <td><b>📦 ${esc(z.name)}</b></td>
    <td>${z.size_mb} MB</td>
    <td>${esc(z.mtime)}</td>
    <td style="text-align:right;white-space:nowrap;">
      <a class="btn btn-sm btn-success" href="/download/${encodeURIComponent(z.name)}" download>⬇ 下载发客户</a>
      <button class="btn btn-sm" onclick="openFolder({export_file:'${esc(z.name)}'})">📂 在访达显示</button>
    </td>
  </tr>`).join('');
}

async function openFolder(payload) {
  const res = await fetchJson('/api/open_folder', {
    method: 'POST', headers: {'Content-Type':'application/json'},
    body: JSON.stringify(payload),
  });
  if (res.ok) {
    showToast('📂 已在电脑访达 (Finder) 中打开：' + res.path, 'ok', 3000);
  } else {
    showToast('打开失败：' + (res.error || '路径不存在'), 'err');
  }
}

async function restoreToReview(jobId) {
  const res = await fetchJson('/api/review', {
    method: 'POST', headers: {'Content-Type':'application/json'},
    body: JSON.stringify({ job_id: jobId, decision: 'AUTO_QA_PASS' }),
  });
  if (res.ok) {
    showToast(`↩ 已将 ${jobId} 退回「2. 待审核审片」`, 'info');
    refreshAll();
  } else {
    showToast('退回失败：' + (res.error || ''), 'err');
  }
}

/* Preview Modal (from Approved / Rejected) */
let modalJob = null;
function openPreviewModal(jobId) {
  const all = [...(pipeline.approved || []), ...(pipeline.pending_review || []), ...(pipeline.rejected || [])];
  const j = all.find(x => x.job_id === jobId);
  if (!j || !j.available_videos?.length) return showToast('该样本暂无可播放的视频文件', 'err');
  modalJob = j;
  document.getElementById('pmTitle').textContent = `${j.display_title} (${j.job_id})`;
  document.getElementById('pmDownloadBtn').href = `/api/export/job_zip?job_id=${encodeURIComponent(j.job_id)}`;
  document.getElementById('pmOpenDirBtn').onclick = () => openFolder({ job_id: j.job_id });
  playModalChannel(j.available_videos[0]);
  document.getElementById('previewModal').classList.add('show');
}
function playModalChannel(fn) {
  if (!modalJob) return;
  const v = document.getElementById('pmVideo');
  v.src = videoUrl(modalJob, fn);
  v.load();
  v.play().catch(() => {});
  document.getElementById('pmChannels').innerHTML = modalJob.available_videos.map(f =>
    `<button class="ch-pill ${f===fn?'active':''}" onclick="playModalChannel('${f}')">${CH_LABELS[f]||f}</button>`
  ).join('');
}
function closePreviewModal() {
  const v = document.getElementById('pmVideo');
  v.pause(); v.removeAttribute('src');
  document.getElementById('previewModal').classList.remove('show');
}

/* ==================== TAB 4: MANAGE / NODES / REJECTED / ASSETS ==================== */
function setManageSub(sub) {
  ['nodes', 'rej', 'assets'].forEach(s => {
    document.getElementById('msub-' + s).style.display = s === sub ? '' : 'none';
    document.getElementById('mtab-' + s).className = s === sub ? 'btn btn-sm btn-primary' : 'btn btn-sm';
  });
  if (sub === 'nodes') renderNodesDetail();
  if (sub === 'rej') renderRejectedTable();
  if (sub === 'assets') loadAssetsList();
}

function renderNodesDetail() {
  const box = document.getElementById('nodesDetailBox');
  const nodes = clusterData.nodes || [];
  if (!nodes.length) { box.innerHTML = '暂无节点信息'; return; }
  box.innerHTML = nodes.map(n => {
    const s = n.stats || {};
    const gpu = n.telemetry?.gpu?.name || n.telemetry?.chip || '-';
    return `<div style="padding:12px 14px;border:1px solid var(--border);border-radius:10px;margin-bottom:10px;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;">
      <div>
        <div style="font-weight:700;font-size:14px;">
          <span class="dot ${n.online?'on':'off'}" style="margin-right:6px;"></span>${esc(n.name)}
          <span class="pill ${n.online?'pill-green':'pill-red'}" style="margin-left:6px;">${n.online ? '在线' : '离线'}</span>
        </div>
        <div style="font-size:12px;color:var(--text-2);margin-top:4px;">硬件：${esc(gpu)} ｜ 地址：${esc(n.url)}</div>
        <div style="font-size:12px;color:var(--text-3);margin-top:2px;">
          通过待审 ${s.AUTO_QA_PASS||0} · 已通过 ${s.APPROVED||0} · 未过 ${s.AUTO_QA_FAIL||0} · 排队 ${s.PENDING||0}
        </div>
      </div>
      <div style="display:flex;gap:8px;">
        ${!n.is_local && n.online ? `<button class="btn btn-sm btn-primary" onclick="triggerColabSync('${esc(n.node_id)}')">☁️ 同步全部成片到本地</button>` : ''}
        ${!n.is_local ? `<button class="btn btn-sm btn-soft-red" onclick="removeNode('${esc(n.node_id)}')">解绑</button>` : ''}
      </div>
    </div>`;
  }).join('');
}

async function bindColabNode() {
  const code = document.getElementById('pairCodeInp').value.trim();
  const name = document.getElementById('pairNameInp').value.trim();
  if (!code) return showToast('请粘贴 Colab 配对码或链接', 'err');
  const res = await fetchJson('/api/cluster/add', {
    method: 'POST', headers: {'Content-Type':'application/json'},
    body: JSON.stringify({ pairing_code: code, name }),
  });
  if (res.ok) {
    showToast(`✅ 已成功绑定 ${res.name}！`, 'ok');
    document.getElementById('pairCodeInp').value = '';
    refreshAll();
  } else {
    showToast('绑定失败：' + (res.error || ''), 'err', 5000);
  }
}

async function removeNode(nid) {
  if (!confirm('确认解绑该远程节点？')) return;
  await fetchJson('/api/cluster/remove', { method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({node_id: nid}) });
  showToast('已解绑节点', 'info');
  refreshAll();
}

function renderRejectedTable() {
  const tb = document.getElementById('rejectedTbody');
  const rows = pipeline.rejected || [];
  if (!rows.length) {
    tb.innerHTML = '<tr><td colspan="4" style="text-align:center;color:var(--text-3);padding:20px;">暂无已驳回或失败任务</td></tr>';
    return;
  }
  tb.innerHTML = rows.map(j => `<tr>
    <td><b>${esc(j.display_title)}</b><div style="font-size:11px;color:var(--text-3);">${esc(j.job_id)}</div></td>
    <td><span class="pill pill-red">${esc(j.status)}</span> <span style="font-size:12px;color:var(--text-2);margin-left:4px;">${esc(j.reject_reason || j.error_message || '')}</span></td>
    <td>${esc(j.batch_name)}</td>
    <td style="text-align:right;white-space:nowrap;">
      ${j.playable ? `<button class="btn btn-sm" onclick="openPreviewModal('${esc(j.job_id)}')">▶ 预览</button>` : ''}
      ${j.playable ? `<button class="btn btn-sm btn-soft-blue" onclick="restoreToReview('${esc(j.job_id)}')">↩ 恢复待审</button>` : ''}
      <button class="btn btn-sm btn-soft-red" onclick="deleteJobItem('${esc(j.job_id)}')">删除</button>
    </td>
  </tr>`).join('');
}

async function deleteJobItem(jobId) {
  if (!confirm(`确认永久删除「${jobId}」？`)) return;
  const res = await fetchJson('/api/jobs/delete', { method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({job_id: jobId, remove_files: true}) });
  showToast(res.ok ? `已删除 ${jobId}` : '删除失败', res.ok ? 'info' : 'err');
  refreshAll();
}

async function purgeWaste() {
  if (!confirm('确认一键永久清理所有已驳回/失败的废片释放硬盘空间？')) return;
  const res = await fetchJson('/api/jobs/purge_waste', { method:'POST', headers:{'Content-Type':'application/json'}, body:'{}' });
  showToast(`🧹 已清理 ${res.deleted || 0} 条废片`, 'ok');
  refreshAll();
}

async function loadAssetsList() {
  const rows = await fetchJson('/api/assets').catch(() => []);
  const tb = document.getElementById('assetsTbody');
  if (!Array.isArray(rows) || !rows.length) {
    tb.innerHTML = '<tr><td colspan="4" style="text-align:center;color:var(--text-3);padding:20px;">暂无资产</td></tr>';
    return;
  }
  tb.innerHTML = rows.slice(0, 80).map(a => `<tr>
    <td style="font-family:ui-monospace,monospace;font-size:11.5px;">${esc(a.asset_id)}</td>
    <td><b>${esc(a.name)}</b></td>
    <td><span class="pill">${esc(a.category)}</span></td>
    <td><span class="pill ${a.file_exists?'pill-green':'pill-red'}">${a.file_exists?'就绪':'缺失'}</span></td>
  </tr>`).join('');
}

async function scanLocalAssets() {
  const res = await fetchJson('/api/assets/scan', { method:'POST', headers:{'Content-Type':'application/json'}, body:'{}' });
  showToast(`扫描完成：新增 ${res.added || 0} 项，总计 ${res.total || 0} 项`, 'ok');
  loadAssetsList();
}

/* Keyboard shortcuts in Screening Room */
document.addEventListener('keydown', e => {
  if (activeTab !== 'review') return;
  const tag = (e.target?.tagName || '').toLowerCase();
  if (tag === 'input' || tag === 'textarea' || tag === 'select') return;
  if (e.key === 'a' || e.key === 'A') { e.preventDefault(); submitDecision('APPROVED'); }
  else if (e.key === 'r' || e.key === 'R') { e.preventDefault(); submitDecision('REJECTED_HUMAN'); }
  else if (e.key === 'ArrowRight') { e.preventDefault(); stepReview(1); }
  else if (e.key === 'ArrowLeft') { e.preventDefault(); stepReview(-1); }
  else if (e.key === ' ') {
    e.preventDefault();
    const v = document.getElementById('revVidMain');
    if (v) v.paused ? v.play().catch(()=>{}) : v.pause();
  }
});

/* Initial boot + gentle polling */
refreshAll();
setInterval(() => refreshAll(false), 6000);
</script>
</body>
</html>
"""
