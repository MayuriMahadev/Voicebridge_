# VoiceBridge Azure Deployment Plan

## Goal
Deploy the existing single-service FastAPI application in `app.py` to Azure using the simplest practical hosting option.

## Chosen Hosting Option
Use Azure App Service for Containers on Linux.

Reasons:
- The repository has one public web service.
- `app.py` already contains `/` and `/health` routes.
- App Service supports a containerized FastAPI/uvicorn process with managed HTTPS and health checks.
- Azure Container Apps would add more configuration but not much value for this low-complexity starting deployment.

## Scope
- Add a Linux container build for `app.py`.
- Expose uvicorn on the Azure-provided `PORT`.
- Keep optional API credentials as environment-variable settings only.
- Preserve `/` redirect to `/static/ui.html` and `/health` readiness probe.
- Do not provision Azure resources or force Azure CLI login because subscription and existing resource details were not provided.

## Files To Create Or Update
- `Dockerfile`: production Linux image entrypoint.
- `.dockerignore`: reduce build context and exclude local secrets/data.
- `.env.example`: document optional environment variables without secrets.
- `.github/modernize/deployment/progress.md`: execution status.
- `.github/modernize/deployment/summary.md`: final deployment summary.

## Container Runtime
- Base: `python:3.12-slim`
- System packages: `ffmpeg`, `libsndfile1`, `libsndfile1-dev`, and build tools only as needed for Python native dependencies.
- Working directory: `/app`
- Start command: `uvicorn app:app --host 0.0.0.0 --port $PORT`
- Default local container port: `8000`
- Health route: `GET /health`
- UI route: `GET /` redirects to `/static/ui.html`

## Azure Configuration
- Hosting model: Linux App Service container.
- Runtime setting: `WEBSITES_PORT=8000` (or Azure-specific port mapping provided at deployment); container should also honor `PORT`.
- Health check path: `/health`.
- Optional App Service application settings:
  - `OPENAI_API_KEY` only when supplied through Key Vault-backed or secret application settings.
  - `HUGGINGFACE_TOKEN` only when supplied through Key Vault-backed or secret application settings.
- No secret value is to be written into source, Docker layers, `.env.example`, or deployment artifacts.

## Verification
1. Run a Docker build if Docker becomes available.
2. Build for `linux/amd64`.
3. Start locally only for validation if Docker is available; no Azure deployment will be attempted without subscription context.
4. Verify `/health` and `/static/ui.html`.
5. Scan the image when a scanner becomes available.
6. Report exact Azure CLI, Docker, subscription, resource-group, and image-registry blockers.
