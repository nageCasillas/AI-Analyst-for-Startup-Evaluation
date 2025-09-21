import os
import google.generativeai as genai
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from pydantic import BaseModel, Field
from typing import List, Dict
import uuid
import os
from dotenv import load_dotenv

# Load .env file
load_dotenv()

# Configure Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
print(f"Using Gemini API Key: {GEMINI_API_KEY[:4]}****")
genai.configure(api_key=GEMINI_API_KEY)

# ---- DATA MODELS ----
class DealNote(BaseModel):
    startup_name: str = Field(..., description="Name of the startup")
    sector: str = Field(..., description="Sector of the startup")
    summary: str = Field(..., description="Concise summary of the startup")
    benchmarks: Dict[str, str] = Field(..., description="Benchmark comparisons")
    risks: List[str] = Field(..., description="Potential risk indicators")
    growth_potential: str = Field(..., description="Growth potential assessment")
    recommendation: str = Field(..., description="Investor-ready recommendation")

class AnalystState(BaseModel):
    content: str
    analysis: DealNote | None = None

# ---- WORKFLOW ----
def analyze_node(state: AnalystState):
    prompt = f"""
    You are an AI analyst. Analyze the following founder material and produce structured deal notes.

    Founder Material:
    {state.content}

    Required output JSON strictly matching this structure:
    - startup_name
    - sector
    - summary
    - benchmarks (dict with 2-3 key: value comps)
    - risks (list of red flags)
    - growth_potential
    - recommendation
    """

    model = genai.GenerativeModel("gemini-1.5-flash")
    response = model.generate_content(prompt)

    try:
        analysis = DealNote.model_validate_json(response.text)
    except Exception:
        analysis = DealNote(
            startup_name="Unknown",
            sector="Unknown",
            summary=response.text[:300],
            benchmarks={"note": "Parsing failed"},
            risks=["Could not extract"],
            growth_potential="Unclear",
            recommendation="Manual review needed"
        )
    return {"analysis": analysis}

# Build LangGraph workflow
workflow = StateGraph(AnalystState)
workflow.add_node("analyze", analyze_node)
workflow.set_entry_point("analyze")
workflow.add_edge("analyze", END)

memory = MemorySaver()
app_graph = workflow.compile(checkpointer=memory)

def run_analysis(content: str) -> DealNote:
    result = app_graph.invoke(
        {"content": content},
        config={"configurable": {"thread_id": str(uuid.uuid4())}}
    )
    return result["analysis"]
