# Imports the required library or function.
from pathlib import Path
# Imports the required library or function.
from datetime import datetime,timedelta
# Imports the required library or function.
import json,random,subprocess,sys
# Imports the required library or function.
from flask import Flask,render_template,request,redirect,url_for,flash,jsonify
# Imports the required library or function.
from flask_sqlalchemy import SQLAlchemy
# Imports the required library or function.
from config import Config
# Stores the value needed for the next step.
ROOT=Path(__file__).resolve().parent; app=Flask(__name__); app.config.from_object(Config); db=SQLAlchemy(app)
# Defines a class used by this project.
class Patient(db.Model):
 # Stores the value needed for the next step.
 id=db.Column(db.Integer,primary_key=True); patient_id=db.Column(db.String(20),unique=True); name=db.Column(db.String(100),nullable=False); contact=db.Column(db.String(30)); age=db.Column(db.Integer); gender=db.Column(db.String(20)); admission_type=db.Column(db.String(30)); previous_admissions=db.Column(db.Integer,default=0); previous_emergency_visits=db.Column(db.Integer,default=0); length_of_stay=db.Column(db.Integer,default=1); number_of_medications=db.Column(db.Integer,default=0); number_of_procedures=db.Column(db.Integer,default=0); chronic_disease_count=db.Column(db.Integer,default=0); diabetes=db.Column(db.Integer,default=0); hypertension=db.Column(db.Integer,default=0); heart_disease=db.Column(db.Integer,default=0); kidney_disease=db.Column(db.Integer,default=0); abnormal_lab_count=db.Column(db.Integer,default=0); discharge_destination=db.Column(db.String(40),default='Home'); required_ward=db.Column(db.String(30),default='General'); status=db.Column(db.String(30),default='REGISTERED'); admission_date=db.Column(db.DateTime,default=datetime.utcnow); expected_discharge=db.Column(db.DateTime); readmission_probability=db.Column(db.Float); risk_level=db.Column(db.String(20)); priority=db.Column(db.String(20)); priority_score=db.Column(db.Integer); allocated_bed_id=db.Column(db.Integer,db.ForeignKey('bed.id')); discharged_at=db.Column(db.DateTime)
# Defines a class used by this project.
class Bed(db.Model):
 # Stores the value needed for the next step.
 id=db.Column(db.Integer,primary_key=True); bed_id=db.Column(db.String(20),unique=True); ward=db.Column(db.String(30)); room=db.Column(db.String(20)); status=db.Column(db.String(20),default='AVAILABLE'); expected_release=db.Column(db.DateTime)
# Defines a class used by this project.
class Prediction(db.Model):
 # Stores the value needed for the next step.
 id=db.Column(db.Integer,primary_key=True); patient_id=db.Column(db.Integer,db.ForeignKey('patient.id')); probability=db.Column(db.Float); risk_level=db.Column(db.String(20)); created_at=db.Column(db.DateTime,default=datetime.utcnow)
# Defines a class used by this project.
class WaitingList(db.Model):
 # Stores the value needed for the next step.
 id=db.Column(db.Integer,primary_key=True); patient_id=db.Column(db.Integer,db.ForeignKey('patient.id'),unique=True); required_ward=db.Column(db.String(30)); priority=db.Column(db.String(20)); created_at=db.Column(db.DateTime,default=datetime.utcnow); status=db.Column(db.String(20),default='WAITING')
# Defines a class used by this project.
class FollowUp(db.Model):
 # Stores the value needed for the next step.
 id=db.Column(db.Integer,primary_key=True); patient_id=db.Column(db.Integer,db.ForeignKey('patient.id')); due_date=db.Column(db.DateTime); reason=db.Column(db.String(200)); status=db.Column(db.String(20),default='PENDING')
# Defines this reusable function.
def ensure_ml():
 # Checks whether this condition is true.
 if not (ROOT/'models'/'readmission_pipeline.pkl').exists(): subprocess.check_call([sys.executable,str(ROOT/'ml'/'train_model.py')])
# Defines this reusable function.
def ml_input(p): return {k:getattr(p,k) for k in ['age','gender','admission_type','previous_admissions','previous_emergency_visits','length_of_stay','number_of_medications','number_of_procedures','chronic_disease_count','diabetes','hypertension','heart_disease','kidney_disease','abnormal_lab_count','discharge_destination']}
# Defines this reusable function.
def seed():
 # Checks whether this condition is true.
 if Bed.query.count()==0:
  # Stores the value needed for the next step.
  specs=[('ICU',10),('Emergency',12),('General',24),('Private',8)]; n=1
  # Repeats this block for the required values.
  for ward,count in specs:
   # Repeats this block for the required values.
   for i in range(count): db.session.add(Bed(bed_id=f'{ward[:2].upper()}-{i+1:02}',ward=ward,room=f'{n//2+100}',status='AVAILABLE')); n+=1
  # Saves the database changes permanently.
  db.session.commit()
 # Checks whether this condition is true.
 if Patient.query.count()==0:
  # Stores the value needed for the next step.
  names=['Aarav Sharma','Diya Verma','Kabir Singh','Meera Joshi','Arjun Rao','Ishita Gupta','Rohan Mehta','Ananya Das','Vivaan Kapoor','Sara Khan','Aditya Nair','Nisha Patel','Kunal Jain','Riya Bose','Dev Malhotra','Tara Iyer','Neel Saxena','Pooja Roy','Yash Bhat','Kavya Soni','Rahul Kumar','Simran Kaur','Manav Shah','Aditi Mishra']
  # Repeats this block for the required values.
  for i,name in enumerate(names):
   # Adds this record to the SQLite database session.
   p=Patient(patient_id=f'SC{1001+i}',name=name,contact='98XXXXXX'+str(i%10),age=25+(i*7)%64,gender='Female' if i%2 else 'Male',admission_type=['Emergency','Urgent','Elective'][i%3],previous_admissions=i%5,previous_emergency_visits=i%4,length_of_stay=2+i%10,number_of_medications=3+i%12,number_of_procedures=i%4,chronic_disease_count=i%5,diabetes=int(i%3==0),hypertension=int(i%4<2),heart_disease=int(i%6==0),kidney_disease=int(i%8==0),abnormal_lab_count=i%6,discharge_destination=['Home','Rehab','Home Health'][i%3],required_ward=['General','ICU','Emergency','Private'][i%4],status='REGISTERED',expected_discharge=datetime.utcnow()+timedelta(days=2+i%5)); db.session.add(p); db.session.flush(); run_prediction(p,commit=False)
  # Saves the database changes permanently.
  db.session.commit()
  # Repeats this block for the required values.
  for p in Patient.query.limit(14): allocate(p,commit=False)
  # Repeats this block for the required values.
  for p in Patient.query.offset(14).limit(4): p.status='DISCHARGED'; p.discharged_at=datetime.utcnow()-timedelta(days=p.id%5+1)
  # Saves the database changes permanently.
  db.session.commit()
# Defines this reusable function.
def run_prediction(p,commit=True):
 # Imports the required library or function.
 from ml.predictor import predict_patient
 # Imports the required library or function.
 from services.priority_engine import calculate_priority
 # Adds this record to the SQLite database session.
 r=predict_patient(ml_input(p)); p.readmission_probability=r['probability']; p.risk_level=r['risk_level']; p.priority,p.priority_score=calculate_priority(p); db.session.add(Prediction(patient_id=p.id,probability=r['probability'],risk_level=r['risk_level']));
 # Checks whether this condition is true.
 if commit: db.session.commit()
 # Returns the result to the caller.
 return r
# Defines this reusable function.
def allocate(p,commit=True):
 # Imports the required library or function.
 from services.bed_allocator import choose_bed
 # Checks whether this condition is true.
 if p.allocated_bed_id: return 'already'
 # Stores the value needed for the next step.
 bed=choose_bed(p,Bed)
 # Checks whether this condition is true.
 if bed: bed.status='OCCUPIED'; bed.expected_release=p.expected_discharge; p.allocated_bed_id=bed.id; p.status='ADMITTED'; WaitingList.query.filter_by(patient_id=p.id).delete(); result='allocated'
 # Handles the remaining case.
 else:
  # Checks whether this condition is true.
  if not WaitingList.query.filter_by(patient_id=p.id).first(): db.session.add(WaitingList(patient_id=p.id,required_ward=p.required_ward,priority=p.priority or 'MEDIUM'))
  # Stores the value needed for the next step.
  p.status='WAITING'; result='waiting'
 # Checks whether this condition is true.
 if commit: db.session.commit()
 # Returns the result to the caller.
 return result
# Defines this reusable function.
def stats():
 # Stores the value needed for the next step.
 total=Patient.query.count(); admitted=Patient.query.filter_by(status='ADMITTED').count(); beds=Bed.query.count(); occ=Bed.query.filter_by(status='OCCUPIED').count(); avail=Bed.query.filter_by(status='AVAILABLE').count(); high=Patient.query.filter_by(risk_level='HIGH').count(); wait=WaitingList.query.filter_by(status='WAITING').count(); return {'total':total,'admitted':admitted,'beds':beds,'occupied':occ,'available':avail,'icu_available':Bed.query.filter_by(ward='ICU',status='AVAILABLE').count(),'occupancy':round(100*occ/beds,1) if beds else 0,'high_risk':high,'predicted_readmissions':Patient.query.filter(Patient.readmission_probability>=.5).count(),'waiting':wait,'expected_discharges':Patient.query.filter(Patient.status=='ADMITTED',Patient.expected_discharge<=datetime.utcnow()+timedelta(days=3)).count()}
# Connects this function to Flask or another decorator.
@app.route('/')
# Defines this reusable function.
def index(): return render_template('index.html',s=stats())
# Connects this function to Flask or another decorator.
@app.route('/dashboard')
# Defines this reusable function.
def dashboard():
 # Stores the value needed for the next step.
 s=stats(); risks={x:Patient.query.filter_by(risk_level=x).count() for x in ['LOW','MEDIUM','HIGH']}; wards={w:{'occupied':Bed.query.filter_by(ward=w,status='OCCUPIED').count(),'total':Bed.query.filter_by(ward=w).count()} for w in ['ICU','Emergency','General','Private']}; priorities={x:Patient.query.filter_by(priority=x).count() for x in ['LOW','MEDIUM','HIGH','CRITICAL']}; alerts=[]
 # Checks whether this condition is true.
 if wards['ICU']['total'] and 100*wards['ICU']['occupied']/wards['ICU']['total']>80: alerts.append('ICU occupancy is above 80%.')
 # Checks whether this condition is true.
 if s['occupancy']>90: alerts.append('Hospital occupancy is above 90%.')
 # Checks whether this condition is true.
 if s['high_risk']: alerts.append(f"{s['high_risk']} high-risk patient(s) require monitoring.")
 # Returns the result to the caller.
 return render_template('dashboard.html',s=s,risks=risks,wards=wards,priorities=priorities,alerts=alerts)
# Connects this function to Flask or another decorator.
@app.route('/patients')
# Defines this reusable function.
def patients():
 # Stores the value needed for the next step.
 q=request.args.get('q',''); query=Patient.query
 # Checks whether this condition is true.
 if q: query=query.filter((Patient.name.ilike(f'%{q}%'))|(Patient.patient_id.ilike(f'%{q}%')))
 # Returns the result to the caller.
 return render_template('patients.html',patients=query.order_by(Patient.id.desc()).all())
# Connects this function to Flask or another decorator.
@app.route('/patients/add',methods=['GET','POST'])
# Defines this reusable function.
def add_patient():
 # Checks whether this condition is true.
 if request.method=='POST':
  # Reads a value entered in the website form.
  f=request.form; p=Patient(patient_id=f'SC{1001+Patient.query.count()}',name=f['name'],contact=f.get('contact'),age=int(f['age']),gender=f['gender'],admission_type=f['admission_type'],previous_admissions=int(f['previous_admissions']),previous_emergency_visits=int(f['previous_emergency_visits']),length_of_stay=int(f['length_of_stay']),number_of_medications=int(f['number_of_medications']),number_of_procedures=int(f['number_of_procedures']),chronic_disease_count=int(f['chronic_disease_count']),diabetes=int(f.get('diabetes',0)),hypertension=int(f.get('hypertension',0)),heart_disease=int(f.get('heart_disease',0)),kidney_disease=int(f.get('kidney_disease',0)),abnormal_lab_count=int(f['abnormal_lab_count']),discharge_destination=f['discharge_destination'],required_ward=f['required_ward'],expected_discharge=datetime.utcnow()+timedelta(days=int(f.get('expected_days',4)))); db.session.add(p); db.session.commit(); run_prediction(p); return redirect(url_for('patient_details',pid=p.id))
 # Returns the result to the caller.
 return render_template('add_patient.html')
# Connects this function to Flask or another decorator.
@app.route('/patients/<int:pid>')
# Defines this reusable function.
def patient_details(pid): return render_template('patient_details.html',p=Patient.query.get_or_404(pid),bed=Bed.query.get(Patient.query.get_or_404(pid).allocated_bed_id) if Patient.query.get_or_404(pid).allocated_bed_id else None)
# Connects this function to Flask or another decorator.
@app.post('/patients/<int:pid>/predict')
# Defines this reusable function.
def predict(pid): run_prediction(Patient.query.get_or_404(pid)); return redirect(url_for('patient_details',pid=pid))
# Connects this function to Flask or another decorator.
@app.post('/patients/<int:pid>/allocate')
# Defines this reusable function.
def alloc(pid): allocate(Patient.query.get_or_404(pid)); return redirect(url_for('patient_details',pid=pid))
# Connects this function to Flask or another decorator.
@app.post('/patients/<int:pid>/discharge')
# Defines this reusable function.
def discharge(pid):
 # Stores the value needed for the next step.
 p=Patient.query.get_or_404(pid)
 # Checks whether this condition is true.
 if p.allocated_bed_id:
  # Stores the value needed for the next step.
  b=Bed.query.get(p.allocated_bed_id); b.status='CLEANING'; b.expected_release=datetime.utcnow()+timedelta(hours=2); p.allocated_bed_id=None
 # Stores the value needed for the next step.
 p.status='DISCHARGED'; p.discharged_at=datetime.utcnow()
 # Checks whether this condition is true.
 if p.risk_level=='HIGH': db.session.add(FollowUp(patient_id=p.id,due_date=datetime.utcnow()+timedelta(days=3),reason='High readmission risk after discharge'))
 # Saves the database changes permanently.
 db.session.commit(); return redirect(url_for('patient_details',pid=pid))
# Connects this function to Flask or another decorator.
@app.post('/beds/<int:bid>/available')
# Defines this reusable function.
def make_available(bid): b=Bed.query.get_or_404(bid); b.status='AVAILABLE'; b.expected_release=None; db.session.commit(); return redirect(url_for('beds'))
# Connects this function to Flask or another decorator.
@app.route('/beds')
# Defines this reusable function.
def beds(): return render_template('beds.html',beds=Bed.query.order_by(Bed.ward,Bed.id).all())
# Connects this function to Flask or another decorator.
@app.route('/waiting-list')
# Defines this reusable function.
def waiting():
 # Opens the required HTML page and passes data to it.
 rows=db.session.query(WaitingList,Patient).join(Patient,WaitingList.patient_id==Patient.id).filter(WaitingList.status=='WAITING').all(); order={'CRITICAL':0,'HIGH':1,'MEDIUM':2,'LOW':3}; rows=sorted(rows,key=lambda x:(order.get(x[0].priority,9),x[0].created_at)); return render_template('waiting_list.html',rows=rows,now=datetime.utcnow())
# Connects this function to Flask or another decorator.
@app.route('/ml-model')
# Defines this reusable function.
def ml_model(): return render_template('ml_model.html',m=json.loads((ROOT/'models'/'model_metrics.json').read_text()))
# Connects this function to Flask or another decorator.
@app.route('/analytics')
# Defines this reusable function.
def analytics(): return render_template('analytics.html',s=stats(),patients=Patient.query.all(),beds=Bed.query.all())
# Connects this function to Flask or another decorator.
@app.route('/simulation',methods=['GET','POST'])
# Defines this reusable function.
def simulation():
 # Stores the value needed for the next step.
 result=None
 # Checks whether this condition is true.
 if request.method=='POST':
  # Reads a value entered in the website form.
  new=int(request.form['new_emergency']); icu=int(request.form['icu']); gen=int(request.form['general']); releases=int(request.form['discharges']); s=stats(); icu_cap=Bed.query.filter_by(ward='ICU').count(); icu_occ=Bed.query.filter_by(ward='ICU',status='OCCUPIED').count(); req=max(0,icu_occ+icu-releases); result={'current':s['occupancy'],'projected':round(100*max(0,s['occupied']+new+gen+icu-releases)/max(1,s['beds']),1),'icu_capacity':icu_cap,'icu_occupied':icu_occ,'icu_required':req,'icu_shortage':max(0,req-icu_cap),'waiting_impact':max(0,(s['occupied']+new+gen+icu-releases)-s['beds'])}
 # Returns the result to the caller.
 return render_template('simulation.html',result=result)
# Connects this function to Flask or another decorator.
@app.route('/api/stats')
# Defines this reusable function.
def api_stats(): return jsonify(stats())
# Defines this reusable function.
def init():
 # Stores the value needed for the next step.
 ensure_ml(); (ROOT/'database').mkdir(exist_ok=True)
 # Performs this step of the project logic.
 with app.app_context(): db.create_all(); seed()
# Checks whether this condition is true.
if __name__=='__main__': init(); app.run(debug=True)
