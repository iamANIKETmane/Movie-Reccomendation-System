#!/usr/bin/env bash
set -euo pipefail

# This script prepares an EC2 instance to run the app with Docker Compose.
# - Installs Docker and the docker compose plugin
# - (Optionally) clones your repo into /opt/sampledatabase
# - Starts the stack with the production override (includes nginx)

# Usage (Ubuntu 22.04 / Amazon Linux 2023):
#   curl -fsSL https://example.com/ec2_bootstrap.sh | sudo bash
# or copy this file to the instance and run: sudo bash ec2_bootstrap.sh

detect_os() {
  if [ -f /etc/os-release ]; then
    . /etc/os-release
    echo "$ID"
  else
    echo "unknown"
  fi
}

install_docker_ubuntu() {
  apt-get update
  apt-get install -y ca-certificates curl gnupg lsb-release
  install -m 0755 -d /etc/apt/keyrings
  curl -fsSL https://download.docker.com/linux/ubuntu/gpg | gpg --dearmor -o /etc/apt/keyrings/docker.gpg
  chmod a+r /etc/apt/keyrings/docker.gpg
  echo \
    "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
    $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
    tee /etc/apt/sources.list.d/docker.list > /dev/null
  apt-get update
  apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
  systemctl enable --now docker
}

install_docker_amazon() {
  dnf -y update
  dnf -y install docker docker-compose-plugin
  systemctl enable --now docker
}

OS_ID=$(detect_os)
case "$OS_ID" in
  ubuntu)
    install_docker_ubuntu ;;
  amzn|amazon)
    install_docker_amazon ;;
  *)
    echo "Unsupported OS: $OS_ID. Install Docker and docker compose plugin manually.";
    exit 1 ;;
esac

# Create deployment directory
DEPLOY_DIR=/opt/sampledatabase
mkdir -p "$DEPLOY_DIR"

echo "Deployment directory: $DEPLOY_DIR"
echo "Copy or git clone your repository into $DEPLOY_DIR, then run:"
cat <<'NEXT'

  cd /opt/sampledatabase
  # Set environment files appropriately (edit .env and docker.env)
  # Important production settings:
  #   - DEV_MODE=false
  #   - FRONTEND_URL=https://your.domain
  #   - API_BASE=http://web:8000 (for internal service comms)

  docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build

Optional: Install systemd unit to auto-start on boot:

  sudo cp deploy/sampledatabase.service /etc/systemd/system/
  sudo systemctl daemon-reload
  sudo systemctl enable --now sampledatabase

Logs:
  docker compose logs -f nginx
  docker compose logs -f web
  docker compose logs -f streamlit

NEXT

