# Imports the required library or function.
from pathlib import Path
# Imports the required library or function.
import json, joblib, pandas as pd, numpy as np
# Imports the required library or function.
from sklearn.model_selection import train_test_split
# Imports the required library or function.
from sklearn.compose import ColumnTransformer
# Imports the required library or function.
from sklearn.preprocessing import OneHotEncoder, StandardScaler
# Imports the required library or function.
from sklearn.impute import SimpleImputer
# Imports the required library or function.
from sklearn.pipeline import Pipeline
# Imports the required library or function.
from sklearn.linear_model import LogisticRegression
# Imports the required library or function.
from sklearn.tree import DecisionTreeClassifier
# Imports the required library or function.
from sklearn.ensemble import RandomForestClassifier
# Imports the required library or function.
from sklearn.metrics import accuracy_score,precision_score,recall_score,f1_score,roc_auc_score,confusion_matrix
# Stores the value needed for the next step.
ROOT=Path(__file__).resolve().parents[1]; DATA=ROOT/'data'/'patient_readmission_data.csv'; MOD=ROOT/'models'; MOD.mkdir(exist_ok=True)
# Stores the value needed for the next step.
CATS=['gender','admission_type','discharge_destination']; NUM=['age','previous_admissions','previous_emergency_visits','length_of_stay','number_of_medications','number_of_procedures','chronic_disease_count','diabetes','hypertension','heart_disease','kidney_disease','abnormal_lab_count']
# Defines this reusable function.
def train():
 # Checks whether this condition is true.
 if not DATA.exists():
  # Imports the required library or function.
  from generate_dataset import generate; generate()
 # Loads the patient dataset into a pandas DataFrame.
 df=pd.read_csv(DATA); X=df.drop(columns='readmitted'); y=df.readmitted
 # Splits the dataset into training and testing data.
 Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.2,stratify=y,random_state=42)
 # Stores the value needed for the next step.
 pre=ColumnTransformer([('num',Pipeline([('imp',SimpleImputer(strategy='median')),('scale',StandardScaler())]),NUM),('cat',Pipeline([('imp',SimpleImputer(strategy='most_frequent')),('onehot',OneHotEncoder(handle_unknown='ignore'))]),CATS)])
 # Stores the value needed for the next step.
 algos={'Logistic Regression':LogisticRegression(max_iter=1200,class_weight='balanced',random_state=42),'Decision Tree':DecisionTreeClassifier(max_depth=7,min_samples_leaf=12,class_weight='balanced',random_state=42),'Random Forest':RandomForestClassifier(n_estimators=260,max_depth=10,min_samples_leaf=5,class_weight='balanced',random_state=42,n_jobs=-1)}
 # Stores the value needed for the next step.
 results={}; fitted={}
 # Repeats this block for the required values.
 for name,model in algos.items():
  # Gets the real readmission probability from the trained ML model.
  pipe=Pipeline([('preprocessor',pre),('model',model)]); pipe.fit(Xtr,ytr); pred=pipe.predict(Xte); proba=pipe.predict_proba(Xte)[:,1]
  # Stores the value needed for the next step.
  results[name]={'accuracy':accuracy_score(yte,pred),'precision':precision_score(yte,pred),'recall':recall_score(yte,pred),'f1':f1_score(yte,pred),'roc_auc':roc_auc_score(yte,proba),'confusion_matrix':confusion_matrix(yte,pred).tolist()}; fitted[name]=pipe
 # Stores the value needed for the next step.
 selected=max(results,key=lambda k:(.6*results[k]['f1']+.4*results[k]['recall']))
 # Saves the trained ML pipeline so Flask can reuse it.
 pipe=fitted[selected]; joblib.dump(pipe,MOD/'readmission_pipeline.pkl')
 # Stores the value needed for the next step.
 names=pipe.named_steps['preprocessor'].get_feature_names_out().tolist(); model=pipe.named_steps['model']; imp=(model.feature_importances_ if hasattr(model,'feature_importances_') else np.abs(model.coef_[0])); top=sorted(zip(names,imp),key=lambda x:x[1],reverse=True)[:15]
 # Stores the value needed for the next step.
 metrics={'dataset_size':len(df),'training_samples':len(Xtr),'testing_samples':len(Xte),'input_features':list(X.columns),'target':'readmitted','selected_model':selected,'selection_rule':'Highest weighted score: 60% F1 + 40% recall','models':results,'feature_importance':[{'feature':a.replace('num__','').replace('cat__',''),'importance':float(b)} for a,b in top]}
 # Stores the calculated model results in a JSON file.
 (MOD/'model_metrics.json').write_text(json.dumps(metrics,indent=2)); print(json.dumps(metrics,indent=2)); return metrics
# Checks whether this condition is true.
if __name__=='__main__': train()
