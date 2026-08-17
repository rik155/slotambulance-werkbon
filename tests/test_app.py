import os
os.environ['DATABASE_URL']='sqlite:///./test_slot.db'
from fastapi.testclient import TestClient
from app.main import app
c=TestClient(app)
def test_home(): assert c.get('/').status_code==200
def test_health(): assert c.get('/health').json()['status']=='ok'
