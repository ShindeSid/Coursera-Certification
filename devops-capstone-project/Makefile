BIN ?= .venv/bin/
IMAGE ?= accounts:1.0
REGISTRY ?= localhost:32000

.PHONY: help venv install lint tests run db dbrm build push cluster tekton clustertasks

help:
	@echo "Targets: venv install lint tests run db dbrm build push cluster tekton clustertasks"

venv:
	python3 -m venv .venv

install:
	$(BIN)python -m pip install --upgrade pip wheel
	$(BIN)pip install -r requirements.txt

lint:
	$(BIN)flake8 service tests --count --select=E9,F63,F7,F82 --show-source --statistics
	$(BIN)flake8 service tests --count --max-complexity=10 --max-line-length=127 --statistics

tests:
	$(BIN)nosetests

run:
	$(BIN)flask run

db:
	docker start postgres 2>/dev/null || docker run -d --name postgres -p 5432:5432 \
		-e POSTGRES_PASSWORD=postgres -v postgres:/var/lib/postgresql postgres:alpine

dbrm:
	docker stop postgres
	docker rm postgres

build:
	docker build --rm --pull --tag $(IMAGE) .

push:
	docker tag $(IMAGE) $(REGISTRY)/$(IMAGE)
	docker push $(REGISTRY)/$(IMAGE)

cluster:
	k3d cluster create --registry-create cluster-registry:0.0.0.0:32000 --port '8080:80@loadbalancer'

tekton:
	kubectl apply --filename https://storage.googleapis.com/tekton-releases/pipeline/latest/release.yaml
	kubectl apply --filename https://storage.googleapis.com/tekton-releases/triggers/latest/release.yaml
	kubectl apply --filename https://storage.googleapis.com/tekton-releases/triggers/latest/interceptors.yaml
	kubectl apply --filename https://storage.googleapis.com/tekton-releases/dashboard/latest/tekton-dashboard-release.yaml

clustertasks:
	wget -qO - https://raw.githubusercontent.com/tektoncd/catalog/main/task/openshift-client/0.2/openshift-client.yaml | sed 's/kind: Task/kind: ClusterTask/g' | kubectl create -f -
	wget -qO - https://raw.githubusercontent.com/tektoncd/catalog/main/task/buildah/0.4/buildah.yaml | sed 's/kind: Task/kind: ClusterTask/g' | kubectl create -f -
