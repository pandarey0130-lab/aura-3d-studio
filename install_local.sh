#!/usr/bin/env bash
# 一键安装 AURA Studio 插件到本机「元启 Agent (~/.xinyuan)」及/或「Antigravity (~/.gemini/config/plugins)」
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
TARGET_YUANQI="$HOME/.xinyuan/aura-3d-studio"
TARGET_AGY="$HOME/.gemini/config/plugins/aura-3d-studio"

echo "=== AURA Studio 插件本地安装器 ==="
echo "1) 同步插件到元启本地插件目录: $TARGET_YUANQI"
mkdir -p "$TARGET_YUANQI"
rsync -a --exclude='.DS_Store' "$SCRIPT_DIR/" "$TARGET_YUANQI/"
chmod +x "$TARGET_YUANQI/mcp_server.py" "$TARGET_YUANQI/runtime/factory_cli.py"

# 替换 cordis.patch.yml 中的真实路径供元启 DSH 加载
sed "s|\${PLUGIN_DIR}|$TARGET_YUANQI|g" "$SCRIPT_DIR/dsh-bundle/cordis.patch.yml" > "$TARGET_YUANQI/dsh-bundle/cordis.patch.yml"

if [ -d "$HOME/.gemini/config/plugins" ]; then
  echo "2) 同步插件到 Antigravity 插件目录: $TARGET_AGY"
  mkdir -p "$TARGET_AGY"
  rsync -a --exclude='.DS_Store' "$SCRIPT_DIR/" "$TARGET_AGY/"
  chmod +x "$TARGET_AGY/mcp_server.py" "$TARGET_AGY/runtime/factory_cli.py"
fi

echo ""
echo "✅ 插件文件已部署完成！"
echo "提示：如需共享你现有的 20 个 CC0 资产与样本库，请在元启 MCP 环境变量中设置："
echo "  AURA_DATA_DIR=/path/to/your/aura_workspace_data"
echo "  AURA_ASSETS_DIR=/path/to/your/aura_assets"
