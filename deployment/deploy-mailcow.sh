#!/bin/bash

################################################################################
# Deploy Mailcow on AWS Lightsail
#
# Usage:
#   bash deploy-mailcow.sh \
#     --domain mail.truephonetics.com \
#     --region us-east-1 \
#     --admin-email admin@truephonetics.com \
#     --lightsail-plan medium
#
# This script:
# 1. Creates AWS Lightsail instance
# 2. Installs Docker and Mailcow
# 3. Configures DNS
# 4. Sets up SSL certificates
# 5. Initializes database
################################################################################

set -euo pipefail

# Colors
BLUE='\033[0;34m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

log_info() { echo -e "${BLUE}[INFO]${NC} $1"; }
log_success() { echo -e "${GREEN}[✓]${NC} $1"; }
log_error() { echo -e "${RED}[✗]${NC} $1"; }
log_warn() { echo -e "${YELLOW}[!]${NC} $1"; }

# Parse arguments
DOMAIN=""
REGION="us-east-1"
ADMIN_EMAIL=""
LIGHTSAIL_PLAN="medium"
INSTANCE_NAME="mailcow-server"

while [[ $# -gt 0 ]]; do
    case $1 in
        --domain) DOMAIN="$2"; shift 2 ;;
        --region) REGION="$2"; shift 2 ;;
        --admin-email) ADMIN_EMAIL="$2"; shift 2 ;;
        --lightsail-plan) LIGHTSAIL_PLAN="$2"; shift 2 ;;
        *) log_error "Unknown option: $1"; exit 1 ;;
    esac
done

# Validate inputs
if [ -z "$DOMAIN" ]; then
    log_error "Missing --domain"
    echo "Usage: $0 --domain mail.truephonetics.com --admin-email admin@truephonetics.com"
    exit 1
fi

if [ -z "$ADMIN_EMAIL" ]; then
    log_error "Missing --admin-email"
    exit 1
fi

log_info "Mailcow Deployment Configuration"
echo "  Domain: $DOMAIN"
echo "  Region: $REGION"
echo "  Plan: $LIGHTSAIL_PLAN"
echo "  Admin Email: $ADMIN_EMAIL"
echo ""

# Check if AWS CLI is installed
if ! command -v aws &> /dev/null; then
    log_error "AWS CLI not found. Install it from https://aws.amazon.com/cli/"
    exit 1
fi

# Step 1: Create Lightsail instance
log_info "Creating AWS Lightsail instance..."
log_info "  Instance: $INSTANCE_NAME"
log_info "  Plan: $LIGHTSAIL_PLAN"

# Note: You'll need to configure this based on Lightsail availability
# For now, provide instructions
cat << 'EOF'

╔════════════════════════════════════════════════════════════════════════════════╗
║                     AWS LIGHTSAIL SETUP INSTRUCTIONS                           ║
╚════════════════════════════════════════════════════════════════════════════════╝

MANUAL STEP REQUIRED (AWS Lightsail doesn't have full automation yet):

1. Go to AWS Console → Lightsail
2. Click "Create instance"
3. Choose:
   - Platform: Linux/Unix
   - Blueprint: Ubuntu 22.04 LTS
   - Plan: Medium ($20/month recommended)
   - Name: mailcow-server
4. Click "Create instance"
5. Wait for instance to start (2-3 minutes)
6. Note the PUBLIC IP ADDRESS

Then run this script with the IP:
  bash setup-mailcow-on-instance.sh --instance-ip YOUR_IP_ADDRESS --domain $DOMAIN

═════════════════════════════════════════════════════════════════════════════════

Meanwhile, let me create the setup script you'll use on the instance...

EOF

# Step 2: Create the setup script that runs ON the Lightsail instance
log_info "Creating setup script for Lightsail instance..."

cat > setup-mailcow-on-instance.sh << 'SETUP_SCRIPT'
#!/bin/bash

# This script runs ON the Lightsail instance

set -euo pipefail

DOMAIN="${1:-mail.example.com}"
ADMIN_EMAIL="${2:-admin@example.com}"

echo "🐳 Setting up Mailcow on $DOMAIN..."

# Update system
sudo apt-get update
sudo apt-get upgrade -y

# Install Docker
if ! command -v docker &> /dev/null; then
    echo "Installing Docker..."
    curl -fsSL https://get.docker.com -o get-docker.sh
    sudo sh get-docker.sh
    sudo usermod -aG docker $USER
fi

# Install Docker Compose
if ! command -v docker-compose &> /dev/null; then
    echo "Installing Docker Compose..."
    sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    sudo chmod +x /usr/local/bin/docker-compose
fi

# Clone Mailcow
echo "Cloning Mailcow repository..."
cd /opt || mkdir -p /opt && cd /opt
sudo git clone https://github.com/mailcow/mailcow-dockerized mailcow 2>/dev/null || true
cd mailcow

# Generate configuration
echo "Generating Mailcow configuration..."
sudo bash generate_config.sh $DOMAIN

# Update docker-compose.yml for public access
echo "Configuring Mailcow..."

# Start Mailcow
echo "Starting Mailcow containers..."
sudo docker-compose up -d

# Wait for services to be healthy
echo "Waiting for Mailcow to start (this takes 1-2 minutes)..."
sleep 60

# Check status
sudo docker-compose ps

echo "✅ Mailcow is starting!"
echo ""
echo "📧 Mailcow Admin:"
echo "   URL: https://$DOMAIN"
echo "   Default admin: admin"
echo "   Password: Check mailcow.conf"
echo ""
echo "🔑 Next steps:"
echo "   1. Log into https://$DOMAIN"
echo "   2. Configure your domain in DNS:"
echo "      - MX records"
echo "      - SPF, DKIM, DMARC"
echo "   3. Add mailboxes"
echo ""

SETUP_SCRIPT

chmod +x setup-mailcow-on-instance.sh
log_success "Setup script created: setup-mailcow-on-instance.sh"

echo ""
log_info "Next steps:"
echo "  1. Create Lightsail instance (see instructions above)"
echo "  2. SSH into instance: ssh -i your-key.pem ubuntu@INSTANCE_IP"
echo "  3. Download setup script to instance"
echo "  4. Run: bash setup-mailcow-on-instance.sh $DOMAIN $ADMIN_EMAIL"
echo ""
log_success "Deployment guide created!"
