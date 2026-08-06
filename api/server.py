import uuid
import logging
import httpx
from fastapi import FastAPI, BackgroundTasks, HTTPException
from pydantic import BaseModel, HttpUrl
from typing import Optional

# Import your existing LangGraph setup
from src.graph.orchestrator import build_inventory_control_tower
from langchain_core.messages import HumanMessage

# --- Enterprise Resilience: Configure Logging ---
logging.basicConfig(level=logging.INFO, format="%(asctime)s - [%(levelname)s] - %(message)s")
logger = logging.getLogger(__name__)

app = FastAPI(title="AI Inventory Control Tower API", version="1.0")

# ==========================================
# COMPONENT A: Strict Data Contracts
# ==========================================
class ScanRequest(BaseModel):
    part_id: str
    callback_url: HttpUrl
    correlation_id: Optional[str] = None

class ScanResponse(BaseModel):
    status: str
    job_id: str
    message: str

class WebhookPayload(BaseModel):
    status: str
    job_id: str
    correlation_id: Optional[str]
    part_id: str
    synthesis_report: Optional[str] = None
    error_message: Optional[str] = None

# ==========================================
# COMPONENT C & D: Background Worker & Error Handling
# ==========================================
async def run_langgraph_scan(job_id: str, request: ScanRequest):
    logger.info(f"Starting background job {job_id} for part {request.part_id}")
    
    payload = WebhookPayload(
        status="SUCCESS",
        job_id=job_id,
        correlation_id=request.correlation_id,
        part_id=request.part_id
    )

    try:
        # 1. Initialize your existing Graph
        graph_app = build_inventory_control_tower()
        
        # 2. Setup the exact same state as your main.py
        initial_state = {
            "messages": [
                HumanMessage(
                    content=f"System Alert: Initiate a full supply chain risk scan for part {request.part_id}. "
                            "All specialist agents must report their findings."
                )
            ],
            "current_part_id": request.part_id.upper(),
            "active_alerts": [],
            "next_agent": ""
        }
        config = {"configurable": {"thread_id": job_id}}

        # 3. Execute Graph (Silently in the background)
        for _ in graph_app.stream(initial_state, config):
            pass 
            
        # 4. Extract Final Report from the Synthesizer
        final_state = graph_app.get_state(config)
        if final_state and "messages" in final_state.values:
            payload.synthesis_report = final_state.values["messages"][-1].content
        else:
            raise ValueError("Graph completed but no messages were found in the final state.")
            
        logger.info(f"Job {job_id} completed successfully.")

    except Exception as e:
        # Catch any LangGraph/OpenAI/DB crashes
        logger.error(f"Job {job_id} failed: {str(e)}")
        payload.status = "FAILED"
        payload.error_message = str(e)

    # 5. Fire Webhook back to NiFi
    logger.info(f"Sending webhook for job {job_id} to {request.callback_url}")
    async with httpx.AsyncClient() as client:
        try:
            # Cast HttpUrl to string for httpx
            await client.post(str(request.callback_url), json=payload.model_dump(), timeout=15.0)
            logger.info(f"Webhook delivered successfully for {job_id}.")
        except Exception as webhook_err:
            logger.error(f"Failed to deliver webhook for {job_id}. Is NiFi listening? Error: {str(webhook_err)}")

# ==========================================
# COMPONENT B: API Endpoints
# ==========================================
@app.get("/health")
def health_check():
    """Simple ping to ensure the server is alive."""
    return {"status": "healthy"}

@app.post("/api/v1/inventory/scan", response_model=ScanResponse, status_code=202)
async def trigger_scan(request: ScanRequest, background_tasks: BackgroundTasks):
    """
    Receives the alert from NiFi, drops it into a background thread, 
    and instantly frees up the HTTP connection.
    """
    # Generate a unique tracking ID for this execution
    job_id = f"job_{uuid.uuid4().hex[:8]}"
    
    # Dispatch the worker
    background_tasks.add_task(run_langgraph_scan, job_id, request)
    
    # Return 202 Accepted immediately
    return ScanResponse(
        status="ACCEPTED",
        job_id=job_id,
        message=f"Scan initiated for {request.part_id}. Results will be sent to {request.callback_url}"
    )