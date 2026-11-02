#!/usr/bin/env bash
set -euo pipefail
printf 'OS: '; . /etc/os-release && echo "$PRETTY_NAME"
printf 'Python: '; python3 --version
printf 'User: '; whoami
printf 'CPU: '; nproc
printf 'RAM: '; free -h | awk '/Mem:/ {print $2}'
if command -v docker >/dev/null 2>&1; then docker --version; else echo 'Docker CLI unavailable (normal until Docker is configured)'; fi
