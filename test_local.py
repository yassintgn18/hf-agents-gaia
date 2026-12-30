import time
import requests
from agent import BasicAgent
import json, os

API_URL = "https://agents-course-unit4-scoring.hf.space"  #
USERNAME = "Yassin-ox"
AGENT_CODE = f"https://huggingface.co/spaces/{USERNAME}/Final_Assignment_Template/tree/main"  #

agent = BasicAgent()

if os.path.exists("questions.json"):
    with open("questions.json", "r", encoding="utf-8") as f:
        questions = json.load(f)
else:
    questions = requests.get(f"{API_URL}/questions", timeout=30).json()
    with open("questions.json", "w", encoding="utf-8") as f:
        json.dump(questions, f, ensure_ascii=False, indent=2)

# 2. Run agent on each question
answers = []
for i, item in enumerate(questions, 1):
    task_id = item["task_id"]
    question = item["question"]
    ans = agent(question)
    answers.append({"task_id": task_id, "submitted_answer": ans})
    print(f"[{i}/{len(questions)}] {ans!r}")
    time.sleep(1.5)  # small pause to avoid 429 rate limits

# 3. Submit and print your score
payload = {
    "username": USERNAME,
    "agent_code": AGENT_CODE,
    "answers": answers,
}
res = requests.post(f"{API_URL}/submit", json=payload, timeout=60)
print("\nRESULT:", res.json())
