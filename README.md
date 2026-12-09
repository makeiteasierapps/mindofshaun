# MindOfShaun - Containerized Microservice

This project is containerized with Docker and supports automatic failover to a cloud VPS when the Cloudflare Tunnel goes offline.

## Architecture

- **Primary Hosting**: Home server with Cloudflare Tunnel
- **Failover Hosting**: AWS t3.micro VPS
- **Container Registry**: GHCR (`ghcr.io/makeiteasierapps/mindofshaun`)
- **Container Runtime**: Docker + Docker Compose
- **CI/CD**: GitHub Actions on `main` builds the Dockerfile `platform` target and updates that app's gitops image line
- **Failover System**: Automatic detection and recovery

## Development

### Prerequisites

- Docker and Docker Compose
- Node.js 20+ (for local development)
- Python 3.12+ and [uv](https://docs.astral.sh/uv/) (for the API)
- AWS CLI (configured with appropriate permissions)

### Local Development

The API is a FastAPI app in `server/`, on port 8001. It serves `POST /api/chat`, `GET /api/health`, and, when `dist/` exists, the built site. The chat model is Grok via xAI. Copy `server/.env.example` to `server/.env` and set `XAI_API_KEY` before chatting against a real model. Answers come from `server/app/knowledge.md` and `server/app/personal.md`. Jev blocks instruction-extraction and unrelated messages. The truth table is in `AGENTS.md`.

```bash
cd server
uv run fastapi dev --port 8001
```

In another terminal, from the repo root, the Vite dev server proxies `/api` to that process:

```bash
npm install
npm run dev
```

### Building Docker Image

```bash
docker build -t mindofshaun:latest .
```

### Running with Docker Compose

```bash
docker-compose up -d
```

## Deployment

A push to `main` builds the Dockerfile `platform` target and publishes `ghcr.io/makeiteasierapps/mindofshaun:<full commit sha>`. The production job reads `GITOPS_TOKEN` from the `production` environment and replaces only this app's image line in `gitops/apps/mindofshaun/deployment.yaml`. Pull requests do not build or update gitops. Pushes to other branches, including `ai-first`, do not run the workflow.

That image-line update needs the manifest Observatory Deploy creates. Until `apps/mindofshaun/deployment.yaml` exists, the job fails opening the file.

## Failover System

### Components

- `scripts/monitor.sh`: Monitors the Cloudflare tunnel status
- `scripts/failover.sh`: Triggers failover to AWS when tunnel is down
- `scripts/recovery.sh`: Recovers back to primary server when tunnel is restored

### Installation

1. Copy the scripts to `/opt/mindofshaun/scripts/` on both primary and failover servers
2. Make the scripts executable: `chmod +x /opt/mindofshaun/scripts/*.sh`
3. Install the systemd service:
   ```bash
   cp scripts/cloudflare-monitor.service /etc/systemd/system/
   systemctl daemon-reload
   systemctl enable cloudflare-monitor
   systemctl start cloudflare-monitor
   ```

### Configuration

Create a configuration file at `/etc/failover.conf` with the following variables:

```bash
# AWS Configuration
AWS_INSTANCE_ID="i-xxxxxxxxxxxxx"
AWS_REGION="us-east-1"
ECR_REGISTRY="<your-aws-account-id>.dkr.ecr.us-east-1.amazonaws.com"
ECR_REPOSITORY="mindofshaun"

# Cloudflare Configuration
CLOUDFLARE_ZONE_ID="your_zone_id"
CLOUDFLARE_API_TOKEN="your_api_token"
DNS_RECORD_ID="your_dns_record_id"
TUNNEL_HOSTNAME="your_tunnel_hostname"

# SSH Configuration
SSH_KEY_PATH="/path/to/ssh/key"
```

## AWS ECR Setup

To set up the AWS ECR repository:

1. Create an ECR repository:
   ```bash
   aws ecr create-repository --repository-name mindofshaun --region us-east-1
   ```

2. Set up an IAM user or role with appropriate permissions:
   ```json
   {
     "Version": "2012-10-17",
     "Statement": [
       {
         "Effect": "Allow",
         "Action": [
           "ecr:GetDownloadUrlForLayer",
           "ecr:BatchGetImage",
           "ecr:BatchCheckLayerAvailability",
           "ecr:PutImage",
           "ecr:InitiateLayerUpload",
           "ecr:UploadLayerPart",
           "ecr:CompleteLayerUpload"
         ],
         "Resource": "arn:aws:ecr:us-east-1:*:repository/mindofshaun"
       },
       {
         "Effect": "Allow",
         "Action": "ecr:GetAuthorizationToken",
         "Resource": "*"
       }
     ]
   }
   ```

3. Add these credentials to your GitHub repository secrets:
   - AWS_ACCESS_KEY_ID
   - AWS_SECRET_ACCESS_KEY
   - AWS_REGION
   - ECR_REPOSITORY

## Health Monitoring

The application exposes a health check endpoint at `/api/health` that returns the service status.

## License

This project is licensed under the MIT License - see the LICENSE file for details.
