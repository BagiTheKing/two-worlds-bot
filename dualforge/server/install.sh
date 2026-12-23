#!/usr/bin/env bash
# DualForge Studio on a server of your own, so your phone needs no computer.
# For a fresh Ubuntu 24.04 (or newer) or Debian 13 server. Run it as root; running it again is safe: it skips what is done.
#   curl -fsSLo studio.sh <this file's address> && sudo bash studio.sh
set -Eeuo pipefail
umask 022                                                                       # what is written here is only root's to change
FROM=${DUALFORGE_FROM:-https://raw.githubusercontent.com/BagiTheKing/two-worlds-bot/claude/elegant-archimedes-wszq7r/dualforge/studio}
HOMEDIR=/home/studio APP=/home/studio/DualForge_Studio NODE=/opt/dualforge-node
say() { printf '\n\033[1;36m%s\033[0m\n' "$*"; }
die() { printf '\n\033[1;31m%s\033[0m\n' "$*" >&2; exit 1; }
trap 'printf "\n\033[1;31mIt stopped at line %s. Nothing is lost: run the same command again.\033[0m\n" "$LINENO" >&2' ERR

[ "$(id -u)" = 0 ] || die "Run it as root:  sudo bash $0"
. /etc/os-release
case "$ID:${VERSION_ID%%.*}" in ubuntu:2[4-9]|ubuntu:3?|debian:1[3-9]) ;; *) die "This server has $PRETTY_NAME. Please choose Ubuntu 24.04." ;; esac
case "$(uname -m)" in x86_64) ARCH=x64 ;; aarch64) ARCH=arm64 ;; *) die "This kind of processor is not supported." ;; esac
[ -d /run/systemd/system ] || die "This machine does not run systemd, so nothing would keep the Studio on."
[ "$(awk '/MemTotal/{print int($2/1024)}' /proc/meminfo)" -ge 3400 ] || echo "Note: Claude asks for 4 GB of memory. This server has less, so big jobs may stop."

say "1 of 5  The basics"
export DEBIAN_FRONTEND=noninteractive
apt-get -o DPkg::Lock::Timeout=600 update -q >/dev/null
apt-get -o DPkg::Lock::Timeout=600 install -yq --no-install-recommends ca-certificates curl git gh xz-utils ripgrep python3 unattended-upgrades >/dev/null
printf 'APT::Periodic::Update-Package-Lists "1";\nAPT::Periodic::Unattended-Upgrade "1";\n' > /etc/apt/apt.conf.d/20auto-upgrades
if [ -z "$(swapon --noheadings 2>/dev/null)" ] && [ ! -e /swapfile ]; then      # a little room for the big moments
  if fallocate -l 2G /swapfile && chmod 600 /swapfile && mkswap -q /swapfile >/dev/null && swapon /swapfile 2>/dev/null; then echo '/swapfile none swap sw 0 0' >> /etc/fstab; else rm -f /swapfile; fi
fi
id studio >/dev/null 2>&1 || useradd --create-home --shell /bin/bash studio      # a user that may not manage the server
chmod 700 "$HOMEDIR"; touch /etc/dualforge.env; chmod 644 /etc/dualforge.env

say "2 of 5  The Studio"
if ! "$NODE/bin/node" -e 'process.exit(+process.versions.node.split(".")[0] >= 22 ? 0 : 1)' 2>/dev/null; then
  T=$(mktemp -d); cd "$T"
  curl -fsSLO https://nodejs.org/dist/latest-v24.x/SHASUMS256.txt
  N=$(awk -v a="linux-$ARCH.tar.xz" 'index($2, a){print $2}' SHASUMS256.txt)
  curl -fsSLO "https://nodejs.org/dist/latest-v24.x/$N"
  grep " $N\$" SHASUMS256.txt | sha256sum -c --quiet
  rm -rf "$NODE"; mkdir -p "$NODE"; tar -xJf "$N" -C "$NODE" --strip-components=1 --no-same-owner; cd /; rm -rf "$T"
fi
# one way of running things as that user, for the sign-ins, the commands and the service alike
cat > /usr/local/bin/studio <<'S'
#!/usr/bin/env bash
# The Studio on this server.  sudo studio  shows what it can do.
[ "$(id -u)" = 0 ] || exec sudo "$0" "$@"
cd /home/studio
as() { mapfile -t more < <(grep -E '^[A-Za-z_]+=' /etc/dualforge.env 2>/dev/null); runuser -u studio -- env -i HOME=/home/studio USER=studio LOGNAME=studio SHELL=/bin/bash LANG=C.UTF-8 TERM="${TERM:-xterm}" PATH=/home/studio/.local/bin:/opt/dualforge-node/bin:/usr/local/bin:/usr/bin:/bin "${more[@]}" "$@"; }
ctl() { as node /home/studio/DualForge_Studio/ctl.js "$@"; }
title() { printf '\n\033[1m%s\033[0m\n%s\n\n' "$1" "$2"; }
tailscale_in() { [ -n "$(tailscale ip -4 2>/dev/null)" ]; }
claude_in() { as claude auth status >/dev/null 2>&1; }
gemini_in() { as agy login --status >/dev/null 2>&1; }
github_in() { as gh auth status -h github.com >/dev/null 2>&1; }
signin() {
  case "$1" in
    tailscale) title "Tailscale: the private road between your phone and this server" "Open the address below and sign in. Use the same account in the Tailscale app on your phone."; tailscale up ;;
    claude) title "Claude" "Open the address below, sign in with your own plan, and paste the code here."; as claude auth login ;;
    gemini) title "Gemini" "Open the address below, sign in with the Google account of your plan, and paste the code here."; as agy login --no-browser
      if ! gemini_in && ! grep -q GEMINI_FORCE_FILE_STORAGE /etc/dualforge.env; then
        echo "The sign-in was not kept: this server has no keyring. Once more, now kept in a private file."
        echo GEMINI_FORCE_FILE_STORAGE=true >> /etc/dualforge.env; as agy login --no-browser; systemctl restart dualforge
      fi ;;
    github) title "GitHub" "Press Enter at each question. Then copy the code, open the address (github.com/login/device) on your phone or computer, and paste it there. This lets the Studio read and push your repositories."
      as gh auth login --hostname github.com --git-protocol https --web --scopes workflow && as gh auth setup-git
      as sh -c 'git config --global user.name >/dev/null || { git config --global user.name "$(gh api user --jq .login)"; git config --global user.email "$(gh api user --jq "\"\(.id)+\(.login)@users.noreply.github.com\"")"; }' ;;
    *) echo "Which one? tailscale, claude, gemini or github"; return 1 ;;
  esac
  "$1_in" || { echo "Not signed in to $1 yet. Later:  sudo studio signin $1"; return 1; }
}
case "${1:-}" in
  link|test|status) ctl "$1" ;;
  signin) if [ -n "${2:-}" ]; then signin "$2"; else for w in tailscale claude gemini github; do "${w}_in" && echo "Signed in: $w" || signin "$w" || true; done; fi ;;
  update) ctl update; as claude update || true; as agy update || true ;;
  restart) systemctl restart dualforge && echo "Started again." ;;
  log) journalctl -u dualforge -n 60 --no-pager ;;
  *) printf 'sudo studio link      link a phone\nsudo studio status    is it running, and where\nsudo studio test      check that Claude and Gemini both work\nsudo studio signin    sign in again: tailscale, claude, gemini, github\nsudo studio update    get the newest Studio, Claude and Gemini\nsudo studio restart   start it again\nsudo studio log       what it said lately\n' ;;
esac
S
chmod 755 /usr/local/bin/studio
as() { cd "$HOMEDIR"; mapfile -t more < <(grep -E '^[A-Za-z_]+=' /etc/dualforge.env); runuser -u studio -- env -i HOME="$HOMEDIR" USER=studio LANG=C.UTF-8 PATH="$HOMEDIR/.local/bin:$NODE/bin:/usr/local/bin:/usr/bin:/bin" "${more[@]}" "$@"; }
as mkdir -p "$APP" "$HOMEDIR/.local/bin"
if [ ! -s "$APP/server.js" ]; then                                              # later versions come through  studio update
  as curl -fsSL -o "$APP/server.js.new" "$FROM/server.js"
  as node -e 'const m=/const OWN = (\[[^\]]*\])/.exec(require("fs").readFileSync(process.argv[1],"utf8"));console.log(JSON.parse(m[1].replace(/\x27/g,"\x22")).filter((f)=>/^[\w-]+\.\w+$/.test(f)&&!/\.bat$/.test(f)&&f!=="server.js").join("\n"))' "$APP/server.js.new" | while read -r f; do as curl -fsSL -o "$APP/$f" "$FROM/$f" </dev/null; done
  as mv "$APP/server.js.new" "$APP/server.js"
fi

say "3 of 5  Claude and Gemini"
as sh -c 'command -v claude' >/dev/null || as bash -c 'set -o pipefail; curl -fsSL https://claude.ai/install.sh | bash'
as sh -c 'command -v agy' >/dev/null || as bash -c 'set -o pipefail; curl -fsSL https://antigravity.google/cli/install.sh | bash'

say "4 of 5  The private road, and keeping it on"
command -v tailscale >/dev/null || { curl -fsSL https://tailscale.com/install.sh | sh; }
systemctl enable -q --now tailscaled
cat > /etc/systemd/system/dualforge.service <<S
[Unit]
Description=DualForge Studio
After=network-online.target tailscaled.service
Wants=network-online.target

[Service]
User=studio
WorkingDirectory=$APP
Environment=DUALFORGE_SERVER=1 HOME=$HOMEDIR LANG=C.UTF-8 PATH=$HOMEDIR/.local/bin:$NODE/bin:/usr/local/bin:/usr/bin:/bin
EnvironmentFile=-/etc/dualforge.env
ExecStart=$NODE/bin/node $APP/server.js
Restart=always
RestartSec=2
NoNewPrivileges=yes
ProtectSystem=full
PrivateTmp=yes

[Install]
WantedBy=multi-user.target
S
chmod 644 /etc/systemd/system/dualforge.service; chmod 700 "$APP"
systemctl daemon-reload; systemctl enable -q dualforge; systemctl restart dualforge
# close every door but SSH, unless something else on this machine is already serving people
if command -v ufw >/dev/null || apt-get install -yq ufw >/dev/null; then
  if ufw status | grep -q '^Status: active'; then ufw allow in on tailscale0 >/dev/null
  else
    OTHER=$(ss -Hltnp | awk '$4 !~ /^(127\.|\[::1\]|100\.)/ && $0 !~ /"(sshd|systemd|systemd-resolve|tailscaled)"/ {print $4}' | sort -u)
    if [ -n "$OTHER" ]; then echo "I left the firewall as it is, because this machine already serves something at: $OTHER"
    else for p in $( (sshd -T 2>/dev/null || true) | awk '$1=="port"{print $2}') ${SSH_CONNECTION:+${SSH_CONNECTION##* }} 22; do ufw allow "$p/tcp" >/dev/null; done; ufw allow in on tailscale0 >/dev/null; ufw --force enable >/dev/null; echo "The firewall is on: only SSH and your own Tailscale can come in."; fi
  fi
fi

say "5 of 5  Your sign-ins (once)"
if [ ! -t 0 ]; then echo "Sign in when you are at the keyboard:  sudo studio signin   and then   sudo studio link"; exit 0; fi
studio signin
say "Checking that both work here. This takes about a minute."
studio test || echo "Something above is not right yet. Fix it with  sudo studio signin <name> , then  sudo studio test"
studio link || true
say "Done. It stays on by itself, also after a restart. Type  sudo studio  to see what else it can do."
