from app import app, db
from models import User

app.config['TESTING'] = True
client = app.test_client()

with app.app_context():
    user = User.query.first()
    
with client.session_transaction() as sess:
    sess['user_id'] = user.id

response = client.post('/outfit/generate', data={'occasion': 'casual', 'location': 'Lahore', 'count': 5})
print(response.status_code)
print(response.json)
