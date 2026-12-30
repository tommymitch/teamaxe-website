#!/bin/bash
# Upload the site to the IONOS webspace over SFTP.
#
#   ./deploy.sh            rebuild, show what would change, then ask before uploading
#   ./deploy.sh --dry-run  only show what would change
#
# It makes the server folder match this repo: new and changed files are uploaded, and
# server files that aren't in the repo are DELETED. Nothing happens until you type y.
#
# Setup (once): brew install lftp, then copy .deploy.env.example to .deploy.env and fill
# it in. The password is the one already in the macOS keychain for the mica lab site
# (micalab-deploy). Run this in the Terminal app.

set -euo pipefail
cd "$(dirname "$0")"

[ -f .deploy.env ] || { echo "Missing .deploy.env (copy .deploy.env.example and fill it in)"; exit 1; }
source .deploy.env
: "${DEPLOY_HOST:?set DEPLOY_HOST in .deploy.env}"
: "${DEPLOY_USER:?set DEPLOY_USER in .deploy.env}"

# The server also holds the lab site and others, and this script deletes files,
# so it only ever works on this one folder.
[ "${DEPLOY_PATH:-}" = "/teamaxe" ] || { echo "DEPLOY_PATH must be /teamaxe, not '${DEPLOY_PATH:-}'"; exit 1; }

command -v lftp >/dev/null || { echo "lftp not found: brew install lftp"; exit 1; }

python3 build.py   # pick up the latest projects and papers from the lab site
if grep -q 'name="robots" content="noindex"' index.html; then
  echo "index.html still has the noindex line, which hides it from search engines."; exit 1
fi
if [ "${1:-}" != "--dry-run" ] && [ -n "$(git status --porcelain)" ]; then
  echo "You have uncommitted changes (perhaps new papers from the lab site). Commit them first:"
  git status --short
  exit 1
fi

LFTP_PASSWORD=$(security find-generic-password -s micalab-deploy -a "$DEPLOY_USER" -w 2>/dev/null) || {
  echo "No password in the keychain. Run: security add-generic-password -s micalab-deploy -a $DEPLOY_USER -w"
  exit 1
}
export LFTP_PASSWORD

# Not part of the live site: never uploaded
EXCLUDES=''
for g in .git/ .claude/ __pycache__/ .gitignore .DS_Store '*/.DS_Store' .deploy.env .deploy.env.example \
         deploy.sh build.py template.html README.md icons/; do
  EXCLUDES+=" --exclude-glob \"$g\""
done

server() {
  lftp -c "
    set net:max-retries 3; set net:timeout 20; set net:reconnect-interval-base 5; set cmd:fail-exit yes;
    open --env-password -u \"$DEPLOY_USER\" \"sftp://$DEPLOY_HOST\";
    cd \"$DEPLOY_PATH\";
    $1"
}
MIRROR="mirror --reverse --only-newer --no-perms --delete --parallel=2 $EXCLUDES"

echo "Checking what would change in $DEPLOY_PATH ..."
PLAN=$(server "$MIRROR --dry-run . .")
PLAN=$(echo "$PLAN" | grep -v '^mkdir -p ' || true)
[ -n "$PLAN" ] || { echo "Nothing to upload: the server is up to date."; exit 0; }
# Hide the login details that lftp includes in each address
echo "$PLAN" | sed -E 's#sftp://[^/]*##g; s#file:/[^ ]*/teamaxe-website/##g'
echo
if echo "$PLAN" | grep -qE '^rm'; then
  echo "WARNING: the lines starting 'rm' DELETE those files from the live server."
fi
[ "${1:-}" = "--dry-run" ] && exit 0
read -r -p "Apply these changes to teamaxe.co.uk? [y/N] " ok
[ "$ok" = "y" ] || [ "$ok" = "Y" ] || { echo "Cancelled."; exit 0; }

server "$MIRROR --verbose . ."
echo "Done. Check https://www.teamaxe.co.uk (hard refresh with Cmd+Shift+R)."
