# Microservices Demo (Python + Docker + Kubernetes)

- Requires: Docker Desktop (with Kubernetes enabled), kubectl, Python 3.11 (optional for local runs)
- Services:
  - catalog-svc: FastAPI on port 8000
  - orders-svc: FastAPI on port 8000, calls catalog-svc via HTTP

## Quick start (Docker)

# Build images
docker build -t catalog-svc:1.0 ./catalog-svc
docker build -t orders-svc:1.0 ./orders-svc

# Run containers
docker network create msnet
docker run --rm -d --name catalog --network msnet -p 8001:8000 catalog-svc:1.0
docker run --rm -d --name orders --network msnet -e CATALOG_URL=http://catalog:8000 -p 8002:8000 orders-svc:1.0

# Test
curl http://localhost:8001/healthz
curl http://localhost:8001/products/p1
curl -X POST http://localhost:8002/orders -H 'content-type: application/json' -d '{"items":[{"product_id":"p1","qty":2},{"product_id":"p2","qty":1}]}'

## Kubernetes (Docker Desktop)
kubectl apply -f k8s/namespace.yaml
kubectl -n ms-demo apply -f k8s/catalog-deploy.yaml -f k8s/catalog-svc.yaml
kubectl -n ms-demo apply -f k8s/orders-deploy.yaml -f k8s/orders-svc.yaml
kubectl -n ms-demo apply -f k8s/ingress.yaml
kubectl -n ms-demo get pods,svc,ingress

kubectl -n ms-demo port-forward svc/orders-svc 8080:8000

curl -X POST http://localhost:8080/orders -H 'content-type: application/json' -d '{"items":[{"product_id":"p1","qty":2},{"product_id":"p2","qty":1}]}'

# Test (with Ingress):

Hit http://ms.localtest.me/orders/orders (POST) and http://ms.localtest.me/catalog/healthz.

curl http://ms.localtest.me/catalog/healthz
curl -X POST http://ms.localtest.me/orders/orders -H 'content-type: application/json' -d '{"items":[{"product_id":"p1","qty":2}]}'

curl -X POST http://localhost:8080/orders -H 'content-type: application/json' -d '{"items":[{"product_id":"p1","qty":2},{"product_id":"p2","qty":1}]}'
