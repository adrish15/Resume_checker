import os
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate,PromptTemplate
from prompt_factory import system_prompt_resume,system_prompt_jd
from typing import Optional
from pydantic import BaseModel, Field

load_dotenv()

if not os.environ.get("GOOGLE_API_KEY"):
  os.environ["GOOGLE_API_KEY"] = input("enter your Google API key: ")

llm=init_chat_model(model="gemini-2.5-flash", model_provider="google_genai",temperature=0.0)

resume_prompt=ChatPromptTemplate.from_messages([("system",system_prompt_resume),("user","evaluate this resume text {context}")])
jd_prompt=ChatPromptTemplate.from_messages([("system",system_prompt_jd),("user","evaluate this resume text {context}")])

class SectionScore(BaseModel):
    "section wise scoring details"
    score: float=Field(description="Score of the section",default="0.0")
    feedback: str= Field(description="feedback of the section",default="N/A")
    updates: str= Field(description="updates for the section",default="N/A")

class ResumeEvaluation(BaseModel):
    "overall resume evaluation"
    summary: SectionScore
    education: SectionScore
    professional_experience: SectionScore
    skills: SectionScore
    certification: SectionScore
    
    overall_score: float =Field(description="overall_score combining all the sections")
    seniority_match: str=Field(enum=["Under-leveled", "Proper", "Over-leveled"],default="proper",description="seniority match of the resume")
  
class JDSectionScore(BaseModel):
    "section wise resume scoring details"
    score: float=Field(description="Score of the section",default="0.0")
    comments: str= Field(description="Comments for the section",default="N/A")
    Updates: str= Field(description="Updates for resume improvement",default="N/A")

class JDEvaluation(BaseModel):
    "overall resume evaluation"
    Skills_Comparison: SectionScore
    Experience_Required_Comparison: SectionScore
    Job_Role_Alignment: SectionScore
    Education_Comparison: SectionScore
    Software_Tools_Proficiency_Comparison: SectionScore

    overall_match_score: float =Field(description="overall match of resume for the job description")
    Executive_Summary: str=Field(description="Executive Summary of the resume")


def evaluate_resume(resume_text):
   output=llm.with_structured_output(schema=ResumeEvaluation).invoke(resume_prompt.invoke({'context':resume_text}))
   return output

def evaluate_jd(resume_text,jd_text):
   output=llm.with_structured_output(schema=JDEvaluation).invoke(jd_prompt.invoke({'JD':jd_text,'context':resume_text}))
   return output

output=evaluate_resume("This is a sample resume text for evaluation. It includes various sections such as summary, education, professional experience, skills, and certifications. The goal is to assess the quality and relevance of the content in each section based on predefined scoring rules and best practices.")
print(output)