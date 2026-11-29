# Imports the required library or function.
from pathlib import Path
# Stores the value needed for the next step.
BASE=Path(__file__).resolve().parent
# Defines a class used by this project.
class Config:
 # Stores the value needed for the next step.
 SQLALCHEMY_DATABASE_URI='sqlite:///'+str(BASE/'database'/'smartcare.db'); SQLALCHEMY_TRACK_MODIFICATIONS=False; SECRET_KEY='smartcare-educational-demo'
