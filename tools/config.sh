# Sourced by the other scripts: project root and personal settings from local.env.
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
[ -f "$ROOT/local.env" ] || { echo "Missing $ROOT/local.env (copy local.env.example)" >&2; exit 1; }
set -a; . "$ROOT/local.env"; set +a
for v in FURBY_DEVICE FURBY_TEAM FURBY_BUNDLE_ID; do [ -n "${!v}" ] || { echo "$v is not set in local.env" >&2; exit 1; }; done
FURBY_UNITY="${FURBY_UNITY:-/Applications/Unity/Hub/Editor/2022.3.62f3/Unity.app/Contents/MacOS/Unity}"
FURBY_VOLUME="${FURBY_VOLUME:-0.12}"
APP=work/dd/Build/Products/Release-iphoneos/FurbyBoom.app
mkdir -p "$ROOT/work/logs" "$ROOT/work/shots" "$ROOT/work/crash"
cd "$ROOT" || exit 1
