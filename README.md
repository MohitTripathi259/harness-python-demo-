# Harness Python Demo

A minimal Flask REST API built specifically to learn **Harness CI/CD** from scratch.
The app itself is intentionally simple — the real learning is in the pipeline.

---

## 1. Project Overview

| What | Why |
|---|---|
| Flask REST API | Something real to build, test, and ship |
| pytest test suite | Gives Harness CI something to run and report on |
| Dockerfile | Gives Harness CI something to build and push |
| `.harness/pipeline.yaml` | The actual Harness CI pipeline definition |

**Learning goal**: push code to GitHub → Harness automatically runs tests → builds Docker image → pushes to DockerHub. Zero manual steps after the first setup.

---

## 2. Local Setup

```bash
# Clone the repo
git clone https://github.com/YOUR_USERNAME/harness-python-demo.git
cd harness-python-demo

# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start the app
python app.py
```

Open your browser at `http://localhost:5000/health` — you should see:

```json
{"status": "ok", "version": "1.0.0"}
```

**Try all the endpoints:**

```bash
curl http://localhost:5000/health
curl http://localhost:5000/items
curl http://localhost:5000/items/1
curl http://localhost:5000/items/9999        # returns 404
curl -X POST http://localhost:5000/items \
     -H "Content-Type: application/json" \
     -d '{"name": "Metformin"}'
```

---

## 3. Run Tests Locally

```bash
# Run all tests with verbose output
pytest tests/ -v

# Run tests with coverage report
pytest tests/ -v --cov=app --cov-report=term-missing
```

All 10 tests should pass. If they don't, fix the issue before pushing — Harness CI will catch the same failures.

---

## 4. Build Docker Image Locally

```bash
# Build the image
docker build -t python-demo:local .

# Run the container
docker run -p 5000:5000 python-demo:local

# Test it
curl http://localhost:5000/health
```

---

## 5. Harness CI Setup (Step-by-Step)

### Step 1: Create a Harness account

Sign up free at **https://app.harness.io** (no credit card required).

### Step 2: Create a GitHub connector

1. Go to **Account Settings → Connectors → + New Connector**
2. Choose **GitHub** (under Code Repositories)
3. Name it **exactly**: `github_connector`
4. Connection type: **Repository**
5. URL: `https://github.com/YOUR_USERNAME/harness-python-demo`
6. Authentication: **Username and Token**
   - Username: your GitHub username
   - Token: a GitHub Personal Access Token with `repo` and `read:user` scopes
7. Connectivity: **Harness Platform** (no Delegate needed — Harness Cloud handles it)
8. Click **Save and Continue** → **Test Connection** → should show green

### Step 3: Create a DockerHub connector

1. Go to **Account Settings → Connectors → + New Connector**
2. Choose **Docker Registry**
3. Name it **exactly**: `dockerhub_connector`
4. Provider: **DockerHub**
5. Authentication: your DockerHub username + an Access Token
   (DockerHub → Account Settings → Security → New Access Token)
6. Connectivity: **Harness Platform**
7. Save and test — should show green

### Step 4: Update pipeline.yaml

Open `.harness/pipeline.yaml` and replace:

```
REPLACE_WITH_YOUR_DOCKERHUB_USERNAME
```

with your actual DockerHub username. Commit and push the change.

### Step 5: Connect your repo to Harness

1. In Harness, go to **Pipelines → + Create Pipeline**
2. Choose **Import from Git**
3. Select the `github_connector` you just created
4. Repository: `harness-python-demo`
5. Branch: `main`
6. YAML path: `.harness/pipeline.yaml`
7. Click **Import**

### Step 6: Run the pipeline

1. Click **Run Pipeline**
2. Select branch `main`
3. Watch the three steps execute in real time

**Your first build should go green.**

---

## 6. Harness Concept Map

| Harness concept | What it maps to in this project |
|---|---|
| **Pipeline** | The entire `.harness/pipeline.yaml` file — the top-level automation unit |
| **Stage** | "Build and Test" — a logical phase of the pipeline (you can have multiple stages for build, deploy, test) |
| **Step** | Each individual action: Install deps, Run pytest, Build Docker image |
| **Connector** | A saved, encrypted credential: `github_connector` = your GitHub token, `dockerhub_connector` = your DockerHub token |
| **Harness Cloud** | Harness-managed build VMs — you don't set up any servers, Harness does it |
| **Cache Intelligence** | Harness auto-detects and caches pip's package cache between builds so installs are fast |
| **Docker Layer Caching** | Harness stores Docker image layers remotely; unchanged layers (e.g. pip install) are reused |
| **Workspace** | The `/harness` directory inside the build VM — shared between all steps in a stage |
| **`<+pipeline.sequenceId>`** | Harness expression for the build number (1, 2, 3 …) — used as a Docker tag |
| **`<+codebase.shortCommitSha>`** | Harness expression for the short git SHA — ties a Docker image to an exact commit |

---

## 7. Next Steps

Once your first CI build is green, explore these Harness features:

1. **CD Pipeline**: Add a second stage that deploys the Docker image to a Kubernetes cluster or ECS
2. **Feature Flags**: Use Harness Feature Flags SDK in the Flask app to gate new endpoints behind flags
3. **Pipeline Triggers**: Auto-run the pipeline on every push or pull request
4. **Approvals**: Add a manual approval step between CI and CD so a human reviews before deploy
5. **Secrets Management**: Move your API keys and tokens into Harness Secrets instead of plaintext connectors
6. **Test Intelligence**: Enable Harness Test Intelligence to only run tests affected by changed code
