import os
import time
import yaml
from tavily import TavilyClient
from smolagents import CodeAgent, OpenAIServerModel, FinalAnswerTool, tool
from playwright.sync_api import sync_playwright
from google import genai

_genai_client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
_tavily = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])

@tool
def web_search(query: str) -> str:
    """Search the web using Tavily and return the top 3 results (title, URL, snippet).

    Args:
        query: Search query string.
    """
    try:
        res = _tavily.search(query=query, max_results=3, search_depth="basic")
        results = res.get("results", [])
        if not results:
            return "No results found. Try simpler keywords."
        return "\n\n".join(
            f"{i}. Title: {r['title']}\nURL: {r['url']}\nSnippet: {r['content'][:400]}"
            for i, r in enumerate(results, 1)
        )
    except Exception as e:
        return f"Search failed: {e}"



@tool
def pick_best_link(question: str, search_results: str) -> str:
    """Pick the single best URL from search results to answer the question.

    Args:
        question: The user's original question.
        search_results: The text returned by web_search.
    """
    prompt = (
        f"Question: {question}\n\n"
        f"Search results:\n{search_results}\n\n"
        "Reply with ONLY the single best URL to open (prefer official/Wikipedia pages). "
        "No explanation, no extra text."
    )
    resp = _genai_client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
    )
    return resp.text.strip()




@tool
def open_page(url: str) -> str:
    """Open a webpage with Playwright and return its visible text (capped at 8000 chars).

    Args:
        url: Full URL to open (must start with http:// or https://).
    """
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto(url, timeout=15000, wait_until="domcontentloaded")
            text = page.inner_text("body")
            browser.close()
        return text[:2500].strip()
    except Exception as e:
        return f"Failed to open page: {e}"

class BasicAgent:
    def __init__(self):
        self.model = OpenAIServerModel(
            model_id="gemini-3.5-flash-lite",
            api_base="https://generativelanguage.googleapis.com/v1beta/openai/",
            api_key=os.environ["GEMINI_API_KEY"],
        )
        with open("prompts.yaml", "r") as f:
            prompt_templates = yaml.safe_load(f)

        self.agent = CodeAgent(
            model=self.model,
            tools=[web_search, pick_best_link, open_page, FinalAnswerTool()],
            max_steps=5,
            code_block_tags="markdown",
            instructions=(
                "For simple logic/math questions, solve directly in Python and call final_answer immediately.\n"
                "For factual/web questions, do this in order (ideally in 2-3 steps total):\n"
                "1. Call web_search(query) to get 3 results.\n"
                "2. Call pick_best_link(question, results) and open_page(best_url) in the SAME code block.\n"
                "3. Read the page text and call final_answer(answer).\n"
                "Always return ONLY the exact final answer string. No explanations, no articles, no trailing periods."
            ),
        )

    def __call__(self, question: str) -> str:
        prompt = (
            "Answer the question with ONLY the final answer string. "
            "No explanations, no punctuation, no extra words.\n\n"
            f"Question: {question}"
        )
        for attempt in range(3):
            try:
                return str(self.agent.run(prompt)).strip()
            except Exception as e:
                if "429" in str(e) and attempt < 2:
                    time.sleep(5 * (attempt + 1))
                else:
                    raise
