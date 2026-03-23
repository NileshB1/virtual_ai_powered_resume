---
title: virtual_ai_powered_resume
app_file: src/virtual_ai_powered_resume/app.py
sdk: gradio
sdk_version: 5.49.1
---

# VirtualAiPoweredResume – Interactive Resume Chatbot

Welcome to **VirtualAiPoweredResume**, an AI-powered conversational resume assistant that allows recruiters and hiring managers to interact directly with your professional background.  
This project blends a modern **Gradio UI**, **OpenAI GPT-4o models**, robust **guardrails**, and an optional multi-agent reasoning pipeline powered by **crewAI**.

The result is a fast, context-aware, and safe chatbot experience built around your resume.

---

## Features

### 🤖 Interactive Resume Chat
Ask questions about:
- Skills & expertise  
- Certifications  
- Work experience  
- Career achievements  
- Projects & responsibilities  
- Personal summary / introduction  

The chatbot uses structured resume context loaded from your local `me/` directory.

### 🧠 Intelligent Routing
Each message is dynamically classified into:
- **Direct mode** → Fast, concise answers  
- **Crew mode** → Multi-agent, deeper responses via crewAI  
- **Reject mode** → When queries are off-topic  
- **Greeting mode** → Friendly welcome messages  

### 🛡️ Guardrails & Safety
A custom rule-based guardrail system ensures:
- Only resume-related questions are answered  
- Unrelated or harmful prompts are declined  
- Friendly interactions like greetings are handled gracefully  

### 📊 Trending Question Analytics
The system logs all accepted user questions and surfaces:
- The top most frequent queries  
- A trend view accessible with a single button  

### 💬 Gradio User Interface
Includes:
- Chatbot with memory  
- Quick-action buttons (Skills, Intro, Certifications, Trending)  
- Clean recruiter-friendly layout  

---

## Installation

This project requires **Python ≥ 3.10 and < 3.14**.  
Dependencies are managed using **[uv](https://docs.astral.sh/uv/)** for speed and reproducibility.

Install uv (if not already installed):

```bash
pip install uv
