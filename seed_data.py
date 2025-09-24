# seed_data.py
from database import SessionLocal, engine, Base
from models import Team, User
Base.metadata.create_all(bind=engine)

db = SessionLocal()
# create teams
t1 = Team(name="Engineering")
t2 = Team(name="Marketing")
db.add_all([t1, t2])
db.commit()

# create users
u1 = User(name="Alice", email="alice@example.com", team_id=t1.id)
u2 = User(name="Bob", email="bob@example.com", team_id=t1.id)
u3 = User(name="Carol", email="carol@example.com", team_id=t2.id)
u4 = User(name="Dave", email="dave@example.com", team_id=None)  # no team
db.add_all([u1, u2, u3, u4])
db.commit()
print("Seeded teams and users.")
db.close()
