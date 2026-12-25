# Notes API
FastAPI notes service with Docker, GitHub Actions, Prometheus and Grafana.

## Run
```
git clone https://github.com/emrefberdem/fastapitest.git
cd fastapitest
echo "STUDENT_ID=your_id" > .env
docker compose up --build
```
- API: http://localhost:8000/docs
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000 (admin / admin)

## Test
```
pip install -r requirements.txt
pytest
```
