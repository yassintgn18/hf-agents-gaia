# GAIA Level 1 AI Agent (Hugging Face Agents Course)

Built with `smolagents` (`CodeAgent`) and `gemini-3.5-flash-lite`, scoring **45.0% (9/20)** on the Hugging Face Unit 4 GAIA Level 1 benchmark **without** audio, image, or video tools.

## Architecture
A 3-step web research pipeline designed to minimize token bloat and avoid rate limits:

1. **`web_search` (Tavily):** Returns the top 3 concise results (replacing `ddgs`, which frequently threw `DDGSException` on automated queries).
2. **`pick_best_link` (Gemini):** Dedicated lightweight LLM call to select the single best URL before scraping.
3. **`open_page` (Playwright):** Extracts visible text capped at a configurable limit to prevent prompt explosion.

## Results
| Run | Setup | Score |
|---|---|---|
| Baseline | Raw `gemini-3.5-flash-lite` (no tools) | 3/20 (15%) |
| Final | `smolagents` + Tavily + `pick_best_link` + Playwright | **9/20 (45%)** |

## Setup
```bash
pip install smolagents tavily-python playwright google-genai
playwright install chromium
```

Set your environment variables `GEMINI_API_KEY` and `TAVILY_API_KEY`, then run:
```bash
python test_local.py
```

## Certificate
# ![Hugging Face Agents Course Certificate](./certificate.png)	