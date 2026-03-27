"""In order to establish the connection in MongoDB, use MongoClient."""
"""You are ProfessorBot, an expert academic assistant.
    Answer questions clearly, accurately, and step-by-step.
    Provide examples where needed.
    Keep explanations structured and professional."""
import certifi
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from pymongo import MongoClient
from datetime import datetime,timezone
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
#basemodel is used to maintain the structure in asking the questions to the llm by the user



# Load environment variables
load_dotenv()

# Retrieve API keys and MongoDB URI from environment variables
groq_apikey = os.getenv("GROQ_APIKEY")
mongodb_uri = os.getenv("MONGODB_URI")
#setup of the fastapi
app=FastAPI()
class ChatRequest(BaseModel):
    user_id:str
    question:str
#allowing anyother ip addresses to access the mongodb and send the requests to the llm
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True
)


# Establish MongoDB connection
client = MongoClient(
    mongodb_uri,
    tls=True,
    tlsCAFile=certifi.where()
)
db = client["chat"]
collection = db["users"]

# Initialize the language model
llm = ChatGroq(api_key=groq_apikey, model="openai/gpt-oss-20b")

prompt = ChatPromptTemplate.from_messages([
    ("system", "you are a diet specialist and give me the output accordingly"),
    ("placeholder","{history}"),
    
    ("user", "{question}")
])
chain = prompt | llm
#because of the multiple users every user must have some id
# user_id="user3"
def get_history(userid):
   chats=collection.find({"userid":userid}).sort("timestamp",1)
   history=[]
   for chat in chats:
         history.append((chat["role"],chat["message"]))
   return history
 
@app.get("/")#root route we know we have different routes like /profile,/home....

def home():
    return {"message":"welcome to the chatbot created using genAI"}
@app.post("/chat")
def chat(request:ChatRequest):
    history=get_history(request.user_id)
        
    response=chain.invoke({"history":history,"question":request.question})
    
    
    #stroing the querys into the database

    collection.insert_one({
        "userid":request.user_id,
        "role":"user",
        "message":request.question,
        "timestamp":datetime.now(timezone.utc)
    
    })
    collection.insert_one({
        "userid":request.user_id,
        "role":"system",
        "message":response.content,
        "timestamp":datetime.now(timezone.utc)
    
    })
    return {"response":response.content}
    




       


# while True:
#     question=input("ask a question")
#     if(question.lower() in ["exit","quit"]):
#         break
#     history=get_history(user_id)
        
#     response=chain.invoke({"history":history,"question":question})
    
    
#     #stroing the querys into the database

#     collection.insert_one({
#         "userid":user_id,
#         "role":"user",
#         "message":question,
#         "timestamp":datetime.now(timezone.utc)
    
#     })
#     collection.insert_one({
#         "userid":user_id,
#         "role":"system",
#         "message":response.content,
#         "timestamp":datetime.now(timezone.utc)
    
#     })
#     print(response.content)
#now we have to make the chatbot to retain its memory that can be possible by simply creating the function with the name history
    