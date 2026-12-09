# Accounts REST Service

[![CI Build](https://github.com/ShindeSid/Coursera-Certification/actions/workflows/ci.yaml/badge.svg)](https://github.com/ShindeSid/Coursera-Certification/actions/workflows/ci.yaml)
![Python 3.9](https://img.shields.io/badge/python-3.9-blue)

A Flask microservice that manages customer accounts, built for the IBM DevOps and Software Engineering capstone. It uses PostgreSQL for storage and is developed test-first with nose.

## Endpoints

| Method | URL | Description | Success |
|---|---|---|---|
| GET | `/` | Service name and version | 200 |
| GET | `/health` | Health check | 200 |
| POST | `/accounts` | Create an account (JSON body) | 201 + `Location` |
| GET | `/accounts` | List all accounts | 200 |
| GET | `/accounts/<id>` | Read one account | 200 |
| PUT | `/accounts/<id>` | Update an account (JSON body) | 200 |
| DELETE | `/accounts/<id>` | Delete an account | 204 |

An account has `id`, `name`, `email`, `address`, `phone_number` and `date_joined`. `name`, `email` and `address` are required. Every error (400, 404, 405, 415, 500) is returned as JSON with `status`, `error` and `message`. Flask-Talisman adds the security headers and redirects plain HTTP to HTTPS outside debug mode, and Flask-CORS allows cross-origin requests.

## Getting started

```bash
source bin/setup.sh
make db
make lint
make tests
make run
```

`make db` starts a `postgres:alpine` container. The service reads `DATABASE_URI` from the environment and defaults to `postgresql://postgres:postgres@localhost:5432/postgres`. `make run` serves on port 8000 (settings are in `.flaskenv`). Tests need at least 95% coverage.

```bash
curl -i -X POST http://localhost:8000/accounts \
  -H "Content-Type: application/json" \
  -d '{"name":"John Doe","email":"john@doe.com","address":"123 Main St.","phone_number":"555-1212"}'
curl -i http://localhost:8000/accounts
```

Create the tables from the command line with `flask db-create` (this drops existing data).

## Continuous integration

`.github/workflows/ci.yaml` (at the repository root) installs the requirements, runs flake8 and runs `nosetests` against a PostgreSQL service on every push and pull request that touches this folder.

## Docker

```bash
docker build -t accounts:latest .
docker run -d -p 8080:8080 -e DATABASE_URI=postgresql://USER:PASSWORD@HOST:5432/DB accounts:latest
```

The container runs gunicorn on port 8080 as a non-root user. Behind a TLS-terminating proxy the service expects the `X-Forwarded-Proto: https` header.

## Kubernetes and OpenShift

The manifests in `deploy/` run three replicas of the service behind a ClusterIP service on port 8080, with a separate PostgreSQL deployment.

```bash
kubectl create secret generic postgresql-creds \
  --from-literal=password=CHOOSE_A_PASSWORD \
  --from-literal=database-uri=postgresql://postgres:CHOOSE_A_PASSWORD@postgresql:5432/accounts
kubectl apply -f deploy/postgresql.yaml
kubectl apply -f deploy/service.yaml
kubectl apply -f deploy/deployment.yaml
```

Set `image:` in `deploy/deployment.yaml` to the registry path of your image first. On OpenShift, expose the service with `oc expose svc/accounts`.

## Continuous delivery with Tekton

The files in `tekton/` define a CD pipeline: clean the workspace, clone the repository, run flake8 and the tests, build the image with buildah, then deploy it with the OpenShift client.

```bash
oc apply -f tekton/pvc.yaml
oc apply -f tekton/tasks.yaml
oc apply -f tekton/pipeline.yaml
tkn pipeline start cd-pipeline \
  -p repo-url=https://github.com/ShindeSid/Coursera-Certification.git \
  -p build-image=IMAGE_REGISTRY_PATH/accounts:latest \
  -w name=pipeline-workspace,claimName=my-pvc
```

These files have not been run against a live cluster.

## Project workflow

Work is planned as user stories using the issue template in `.github/ISSUE_TEMPLATE/user-story.md` and tracked on a Kanban board with the `enhancement` and `technical debt` labels.
