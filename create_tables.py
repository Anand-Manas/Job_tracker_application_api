from app.core.database import engine
#from app.md import application  
from app.models.db_models import Base

if __name__ == "__main__":
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("Done.")
