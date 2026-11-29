from pathlib import Path
BASE=Path(__file__).resolve().parent
class Config:
 SQLALCHEMY_DATABASE_URI='sqlite:///'+str(BASE/'database'/'smartcare.db'); SQLALCHEMY_TRACK_MODIFICATIONS=False; SECRET_KEY='smartcare-educational-demo'
