from fastapi.testclient import TestClient
from app.main import app
client=TestClient(app)
def test_home(): assert client.get('/').status_code==200
def test_new(): assert client.get('/nieuw').status_code==200
def test_health(): assert client.get('/health').json()['status']=='ok'
