# Notes API

FastAPI notes service packaged with Docker, built by GitHub Actions and monitored with Prometheus and Grafana.
Author: Yunus Emre Erdem - 20242022260 (ESOF401 final project).

## Requirements
Git and Docker Engine with the Compose plugin.

## Run
```bash
git clone https://github.com/emrefberdem/fastapitest.git
cd fastapitest
echo "STUDENT_ID=20242022260" > .env
docker compose up --build
```
Use `sudo` if your user is not in the `docker` group.

| Service | URL |
|---|---|
| API documentation | http://localhost:8000/docs |
| Prometheus targets | http://localhost:9090/targets |
| Grafana (admin / admin) | http://localhost:3000 |

## Endpoints
- `GET /health`
- `POST /notes` (title `error` returns a simulated 500)
- `GET /notes?delay=0..5`
- `GET /notes/{note_id}`
- `GET /metrics` (for Prometheus)

## Generate traffic
```bash
for i in $(seq 1 30); do
  curl -s localhost:8000/health
  curl -s "localhost:8000/notes?delay=1"
  curl -s localhost:8000/notes/missing
  curl -s -X POST localhost:8000/notes -H "Content-Type: application/json" -d '{"title":"error","content":"x"}'
done
```

## Test
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest
```

## AI assistance
Documentation was prepared with help from Claude (AI).
