.PHONY: help setup cluster build deploy monitor test load-test clean

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

setup: ## Install prerequisites and create Kind cluster
	kind create cluster --config kind-cluster.yaml --name devops-lab

build: ## Build Docker image and load into Kind
	docker build -t devops-platform:v1 .
	kind load docker-image devops-platform:v1 --name devops-lab

deploy: ## Deploy application with Helm
	helm install platform helm/devops-platform || helm upgrade platform helm/devops-platform

monitor: ## Install Prometheus + Grafana monitoring stack
	helm repo add prometheus-community https://prometheus-community.github.io/helm-charts || true
	helm repo update
	helm install monitoring prometheus-community/kube-prometheus-stack --namespace monitoring --create-namespace --set grafana.service.type=NodePort --set grafana.service.nodePort=30090 --set grafana.adminPassword=admin123 || true
	kubectl apply -f kubernetes/postgres-exporter.yaml
	kubectl apply -f kubernetes/service-monitors.yaml

gitops: ## Install ArgoCD and configure GitOps
	kubectl create namespace argocd || true
	kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml

test: ## Run unit tests
	pytest tests/ -v

load-test: ## Run load tests with Locust
	locust -f loadtest/locustfile.py --host=http://localhost:30080

status: ## Show cluster status
	@echo "=== Nodes ==="
	kubectl get nodes
	@echo ""
	@echo "=== Pods ==="
	kubectl get pods --all-namespaces
	@echo ""
	@echo "=== Services ==="
	kubectl get svc
	@echo ""
	@echo "=== HPA ==="
	kubectl get hpa

clean: ## Destroy the Kind cluster and clean up
	kind delete cluster --name devops-lab
	docker compose down -v || true