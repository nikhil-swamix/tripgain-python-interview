from fastapi import FastAPI
import google.generativeai as genai

app=FastAPI(title="gemini AI")
genai.configure(api_key="AIzaSyBjWIPCcF0BPu8rrc1DoaaymQZplIlUs1M")

