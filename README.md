# Home Insurance Management System

A Python backend for managing homeowners, insured properties, insurance policies and claims. The project demonstrates REST API engineering, relational persistence, validation, automated testing, Docker packaging and CI/CD using GitHub Actions.

## Features

- Register homeowners and their properties.
- Create and manage home insurance policies.
- Submit and manage insurance claims.
- Validate policy coverage, premiums and claim eligibility.
- Explore API contracts through interactive OpenAPI documentation.
- Run automated tests and package the application as a Docker image and Python wheel.
- Publish versioned build artifacts through GitHub Releases.

## Technology stack

| Component | Technology |
|---|---|
| Language | Python 3.12 |
| APIs | Flask, flask-openapi3, FastAPI |
| Validation | Pydantic v2 |
| ORM | SQLAlchemy 2.x |
| Database | MySQL; SQLite for testing |
| Testing | pytest |
| Packaging | pyproject.toml, Python wheel |
| Containerization | Docker, Docker Compose |
| CI/CD | GitHub Actions, GitHub Releases |

## Architecture

Requests flow from API routes to Pydantic validation, service-layer business rules, repositories and SQLAlchemy models. The database stores homeowners, homes, policies and claims. Separating these layers keeps API handling, business logic and persistence independently testable.

## Repository structure

```text
.
├── .github/workflows/
│   ├── ci.yml
│   └── release.yml
├── insurance/
│   ├── flask_app.py
│   ├── fastapi_app.py
│   ├── init_db.py
│   ├── config/
│   ├── models/
│   ├── schemas/
│   ├── repositories/
│   ├── services/
│   └── routes/
├── tests/
├── .env.example
├── .gitignore
├── Dockerfile
├── compose.yaml
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Getting started

### 1. Prerequisites

Install Git, Python 3.12, and MySQL or Docker Desktop. GitHub CLI (`gh`) is optional for inspecting workflows and releases.

### 2. Clone the repository

Copy the HTTPS URL from the repository's **Code** menu and substitute it below.

```bash
git clone <REPOSITORY_URL>
cd <REPOSITORY_DIRECTORY>
```

Run subsequent commands from the directory containing `pyproject.toml` and `requirements.txt`.

### 3. Create a virtual environment

macOS/Linux:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Configure the database

```bash
cp .env.example .env
```

On Windows use `Copy-Item .env.example .env` instead. Configure `DATABASE_URL` in `.env` using the driver and credentials required by the project. For example, if PyMySQL is installed:

```dotenv
DATABASE_URL=mysql+pymysql://insurance_user:YOUR_PASSWORD@127.0.0.1:3306/home_insurance
```

Create the database and grant the application user appropriate privileges before starting the application. If running inside Compose, use the database service name instead of `127.0.0.1`. For a local SQLite trial, if supported by your configuration, use `DATABASE_URL=sqlite:///insurance.db`.

```bash
python -m insurance.init_db
```

Never commit `.env`, real passwords or access tokens.

### 5. Start the APIs

Flask (registration and property management):

```bash
python -m insurance.flask_app
```

Open http://localhost:5002/swagger for Swagger UI, provided the Swagger UI extra is installed.

FastAPI (policy and claims management), in a separate terminal with the virtual environment activated:

```bash
python -m uvicorn insurance.fastapi_app:app --host 127.0.0.1 --port 8002
```

Open http://localhost:8002/docs or http://localhost:8002/redoc.

## API workflow and business rules

Use the interactive API documentation for exact request schemas and route names.

1. Register a homeowner and a home, including its rebuild value.
2. Create a policy using `POST /homes/{home_id}/policies`.
3. Submit a claim against the policy using the claims API.
4. Review the returned identifiers, coverage and status.

Policy rules: sum insured must not exceed rebuild value; premium is the greater of 0.3% of sum insured and 1,000; policy numbers must be unique; only one active policy is permitted per home. Claims require an active policy, a valid coverage period and a positive claim amount within the applicable limit. Supported claim types include Fire, Flood, Theft and Property Damage. Claim statuses include Pending, Approved and Rejected.

## Automated testing

```bash
python -m pytest -v
```

Tests cover registration, policy validation and end-to-end workflows. The CI workflow uses `DATABASE_URL=sqlite:///ci.db` to avoid requiring a production MySQL instance. Use an isolated test database; never run destructive tests against production data.

## Docker

Build the Flask application image:

```bash
docker build -t home-insurance:latest .
```

Run with an accessible database configured in `.env`:

```bash
docker run --rm --name home-insurance --env-file .env -p 5002:5002 home-insurance:latest
```

For a database running on the Mac or Windows host, use `host.docker.internal` rather than `localhost` in the container's database URL. The Dockerfile packages the Flask entry point; run FastAPI separately unless the container configuration explicitly supports it.

If using the supplied Compose configuration:

```bash
docker compose config
docker compose up -d --build
docker compose ps
docker compose logs -f
docker compose down
```

## Build a Python wheel

```bash
python -m pip install build
python -m build --wheel
ls dist/
```

The previously built wheel was `home_insurance_management-1.0.0-py3-none-any.whl`. The filename changes with the package version. Install the generated wheel in a clean environment to verify packaging:

```bash
python -m pip install dist/*.whl
python -c "import insurance; print('Package import successful')"
```

## CI/CD integration

The project uses two separate workflows in `.github/workflows/`.

```mermaid
flowchart TD
    A[Push or pull request to main] --> B[Home Insurance CI]
    B --> C[Install dependencies and run pytest]
    C --> D[Build Docker image and Python wheel]
    D --> E{CI successful?}
    E -->|No| F[Fix errors and rerun CI]
    E -->|Yes| G{Push to main?}
    G -->|Yes| H[Release workflow]
    G -->|No| I[CI complete]
    H --> J[Rebuild and verify tested commit]
    J --> K[Package artifacts and checksums]
    K --> L[Publish GitHub Release]
```

### Continuous integration — `ci.yml`

The `Home Insurance CI` workflow runs on pushes and pull requests to `main`, and supports manual dispatch. It sets up Python 3.12, installs dependencies, runs pytest with SQLite, builds `home-insurance:latest`, builds a Python wheel and uploads the wheel as a workflow artifact. A failing step prevents a successful CI result.

### Continuous delivery — `release.yml`

The release workflow uses `workflow_run` to follow `Home Insurance CI`. It is intended to publish only after successful push-triggered CI on `main`, not after pull-request validation. It checks out the exact tested commit, rebuilds and verifies the Docker image and wheel, exports the Linux AMD64 Docker image, generates SHA-256 checksums and publishes the release assets.

Expected release assets:

| Asset | Purpose |
|---|---|
| `home-insurance-linux-amd64.tar.gz` | Compressed Docker image |
| `home_insurance_management-*.whl` | Installable Python package |
| `SHA256SUMS` | Artifact integrity verification |

This is continuous delivery of release artifacts, not automatic deployment to a live server.

### Enable CI/CD in a new GitHub repository

1. Ensure both workflow files are committed under `.github/workflows/` on the default branch.
2. Confirm the default branch is `main`, or update both workflow branch filters accordingly.
3. Open **Settings → Actions → General** and ensure GitHub Actions and the actions referenced by the workflows are permitted.
4. Ensure the release workflow has `permissions: contents: write` so its built-in `GITHUB_TOKEN` can publish releases, subject to repository and organization policies.
5. Confirm that the `workflow_run.workflows` value exactly matches the CI workflow's `name: Home Insurance CI`.
6. Update any hardcoded old repository names, image names or links in workflow files.
7. Push a commit to `main`, then open the **Actions** tab. Verify CI succeeds and the release workflow starts afterward.
8. Open **Releases** and confirm the wheel, Docker archive and checksums are attached.

A personal access token is normally not required inside GitHub Actions for releases in the same repository. Do not place a PAT in workflow YAML. Use repository Actions secrets only when an external service or cross-repository operation actually requires credentials.

### Push updates

```bash
git remote -v
git status
git add .
git commit -m "Update home insurance project"
git push origin main
```

If the local repository still points to the old remote, use `git remote set-url origin <NEW_REPOSITORY_URL>` first. For HTTPS authentication, use GitHub CLI (`gh auth login`) or a suitably scoped personal access token through a credential manager; never embed the token in the remote URL.

### Inspect workflows and releases

```bash
gh auth login
gh run list --workflow ci.yml
gh run list --workflow release.yml
gh run view <RUN_ID> --log-failed
gh release list
```

Do not filter release runs by the `push` event: the release workflow is triggered by `workflow_run`.

## Use a published release

Download the assets from the repository's Releases page. On macOS, verify checksums with `shasum -a 256 -c SHA256SUMS`; on Linux use `sha256sum -c SHA256SUMS`.

```bash
gzip -dc home-insurance-linux-amd64.tar.gz | docker load
docker images
```

Use the image tag shown by `docker images` when starting the container. On Apple Silicon, an AMD64 release image may require `--platform linux/amd64` and emulation; a locally built native image may be faster. Install the wheel using `python -m pip install <WHEEL_FILENAME>` in an activated virtual environment.

## Troubleshooting

| Issue | Check |
|---|---|
| Database connection refused | Database service, hostname, port and credentials |
| Swagger UI unavailable | Flask OpenAPI Swagger UI dependency and `/swagger` route |
| Port already in use | Stop the conflicting service or choose another host port |
| Tests fail | Read pytest output and verify the isolated test database |
| CI does not start | Workflow location, branch filters and Actions settings |
| Release does not start | CI result, triggering event, workflow name and default branch |
| Release permission denied | `contents: write` and repository/organization policies |
| Docker architecture mismatch | Use AMD64 emulation or build a native image |

## Security and operational notes

Keep credentials in environment variables or GitHub Actions secrets. Use least-privilege database accounts, validate incoming requests and avoid exposing debug servers publicly. Before production deployment, configure authentication, authorization, HTTPS, migrations, monitoring and backups as appropriate. Do not treat the development configuration as a production-ready deployment.

## Maintainer

Adhya Sharma

