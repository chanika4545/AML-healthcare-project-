# Imports the required library or function.
from pathlib import Path
# Imports the required library or function.
import joblib,pandas as pd
# Stores the value needed for the next step.
ROOT=Path(__file__).resolve().parents[1]; MODEL=ROOT/'models'/'readmission_pipeline.pkl'
# Defines this reusable function.
def load_model(): return joblib.load(MODEL)
# Defines this reusable function.
def predict_patient(data,model=None):
 # Gets the real readmission probability from the trained ML model.
 model=model or load_model(); df=pd.DataFrame([data]); p=float(model.predict_proba(df)[0,1]); return {'probability':p,'prediction':int(p>=.5),'risk_level':'HIGH' if p>=.70 else 'MEDIUM' if p>=.40 else 'LOW'}
