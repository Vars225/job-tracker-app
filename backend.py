from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import sqlite3
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = FastAPI()

# ---DATABASE connection(SQLite3)----
def init_db():
    conn = sqlite3.connect('jobs.db')
    c = conn.cursor()
    #Lets create a Table named Jobs
    c.execute('''CREATE TABLE IF NOT EXISTS jobs
              (id INTEGER PRIMARY KEY NOT NULL,
              company TEXT,
              role TEXT,
              status TEXT,
              description TEXT)''')
    conn.commit()
    conn.close()
    
init_db() #call the function once the app created

#---DATA MODELS(Pydantic)---
class JobData(BaseModel):
    company: str
    role:str
    status:str
    description:str

class MatchRequest(BaseModel):
    resume_txt:str
    job_description:str
    
#-----API Endpoints-----

#Add home pafe
@app.get("/")
def home_page():
    return{"message":"Welcome to the Job_Match_Maker"}

#Add a new job
@app.post("/add_job/")
def add_job(job: JobData):
    conn = sqlite3.connect('jobs.db')
    c = conn.cursor()
    c.execute("INSERT INTO jobs(company, role, status, description) VALUES(?,?,?,?)",
              job.company, job.role, job.status, job.description)
    conn.commit()
    conn.close()
    return{"message":"Job added successfully"}

#Get all jobs
@app.get("/get_jobs/")
def get_jobs():
    conn = sqlite3.connect('jobs.db')
    c = conn.cursor()
    c.execute("SELECT * FROM jobs")
    jobs = c.fetchall()
    conn.close()
    return jobs

#Resume Matcher Logic(The ML Part)
@app.post("/match_resume/")
def match_resume(data: MatchRequest):
    text_list = [data.resume_txt, data.job_description]
    cv = TfidfVectorizer()
    count_matrix = cv.fit_transform(text_list)
    match_percentage = cosine_similarity(count_matrix)[0][1] * 100
    return {"match_score": round(match_percentage, 2)}