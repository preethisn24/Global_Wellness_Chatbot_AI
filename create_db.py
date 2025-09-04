from database import engine, Base
import models  # ensure models are imported

Base.metadata.create_all(bind=engine)
print("DB ready.")
