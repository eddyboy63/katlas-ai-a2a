from fastapi import FastAPI, APIRouter, HTTPException
from fastapi.responses import FileResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timezone

# KATLASNET CAR Layer Client
import katlas_client

# Red-team test harness
from redteam import runner as redteam_runner

# Federation runtime governance
from federation import runner as federation_runner

# Passenger Decision module
from passenger_decision.routes import router as passenger_router
from passenger_decision.receipt_store import init_receipt_store

# Unified Governance demonstrators
from governance.routes import router as governance_router

# Resilience scenario planning (RWI + KATLAS)
from resilience.routes import router as resilience_router


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Initialize receipt store for scenario lab persistence
init_receipt_store(db)

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")


# Define Models
class StatusCheck(BaseModel):
    model_config = ConfigDict(extra="ignore")  # Ignore MongoDB's _id field
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class StatusCheckCreate(BaseModel):
    client_name: str


# ============== KATLASNET CAR Models ==============

class KatlasSignRequest(BaseModel):
    receipt_type: str = "handover_attestation"
    event_id: Optional[str] = None
    actor_role: str = "TerminalOperator"
    counterparty_role: str = "Carrier"
    artifact_hash: Optional[str] = None
    policy_id: str = "COU-FREIGHT-001"
    assertions: Dict[str, Any] = Field(default_factory=lambda: {
        "seal_id": "S-8891",
        "seal_intact": True,
        "damage_visible": False,
        "temp_range_ok": True
    })
    evidence_hashes: List[str] = Field(default_factory=list)
    exceptions: List[str] = Field(default_factory=list)


class KatlasVerifyRequest(BaseModel):
    signed_receipt: Dict[str, Any]


# Add your routes to the router instead of directly to app
@api_router.get("/")
async def root():
    return {"message": "Hello World"}

@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_dict = input.model_dump()
    status_obj = StatusCheck(**status_dict)
    
    # Convert to dict and serialize datetime to ISO string for MongoDB
    doc = status_obj.model_dump()
    doc['timestamp'] = doc['timestamp'].isoformat()
    
    _ = await db.status_checks.insert_one(doc)
    return status_obj

@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    # Exclude MongoDB's _id field from the query results
    status_checks = await db.status_checks.find({}, {"_id": 0}).to_list(1000)
    
    # Convert ISO string timestamps back to datetime objects
    for check in status_checks:
        if isinstance(check['timestamp'], str):
            check['timestamp'] = datetime.fromisoformat(check['timestamp'])
    
    return status_checks


# ============== KATLASNET CAR Routes ==============

@api_router.get("/katlas/status")
async def katlas_status():
    """Get KATLASNET node status"""
    try:
        result = await katlas_client.get_status()
        if "error" in result:
            raise HTTPException(status_code=result.get("status_code", 500), detail=result["error"])
        return result
    except Exception as e:
        logger.error(f"KATLAS status error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@api_router.post("/katlas/sign")
async def katlas_sign(request: KatlasSignRequest):
    """Sign a receipt/attestation via KATLASNET"""
    try:
        # Build payload from request or generate sample
        if request.event_id and request.artifact_hash:
            payload = request.model_dump()
            payload["timestamp_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        else:
            # Generate sample payload with provided overrides
            payload = katlas_client.generate_sample_payload(
                event_id=request.event_id,
                actor_role=request.actor_role,
                counterparty_role=request.counterparty_role,
                artifact_hash=request.artifact_hash,
                seal_id=request.assertions.get("seal_id", "S-8891")
            )
        
        result = await katlas_client.sign_receipt(payload)
        
        if "error" in result:
            if result["error"] == "unauthorized":
                raise HTTPException(status_code=401, detail="KATLASNET authentication failed")
            raise HTTPException(status_code=400, detail=result.get("detail", result["error"]))
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"KATLAS sign error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@api_router.post("/katlas/verify")
async def katlas_verify(request: KatlasVerifyRequest):
    """Verify a signed receipt via KATLASNET"""
    try:
        result = await katlas_client.verify_receipt(request.signed_receipt)
        
        if "error" in result:
            if result["error"] == "unauthorized":
                raise HTTPException(status_code=401, detail="KATLASNET authentication failed")
            raise HTTPException(status_code=400, detail=result.get("detail", result["error"]))
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"KATLAS verify error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@api_router.get("/katlas/sample-payload")
async def katlas_sample_payload():
    """Generate a sample attestation payload for testing"""
    return katlas_client.generate_sample_payload()


# ============== RED-TEAM HARNESS ROUTES (Internal Only) ==============

class RedTeamRunRequest(BaseModel):
    case_ids: Optional[List[str]] = None
    use_live_katlas: bool = False


@api_router.post("/admin/redteam/run")
async def redteam_run(request: RedTeamRunRequest):
    """Start a red-team test run"""
    try:
        result = await redteam_runner.run_test_suite(
            case_ids=request.case_ids,
            use_live_katlas=request.use_live_katlas
        )
        return result
    except Exception as e:
        logger.error(f"Red-team run error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@api_router.get("/admin/redteam/runs")
async def redteam_list_runs():
    """List all red-team runs"""
    return redteam_runner.list_runs()


@api_router.get("/admin/redteam/runs/latest")
async def redteam_latest_run():
    """Get the latest red-team run result"""
    result = redteam_runner.get_latest_run()
    if not result:
        raise HTTPException(status_code=404, detail="No runs found")
    return result


@api_router.get("/admin/redteam/runs/{run_id}")
async def redteam_get_run(run_id: str):
    """Get a specific red-team run by ID"""
    result = redteam_runner.get_run_by_id(run_id)
    if not result:
        raise HTTPException(status_code=404, detail="Run not found")
    return result


@api_router.get("/admin/redteam/cases")
async def redteam_get_cases():
    """Get all available test cases"""
    return redteam_runner.load_test_cases()


@api_router.get("/admin/redteam/scoreboard")
async def redteam_scoreboard():
    """Get the latest scoreboard"""
    scoreboard_file = redteam_runner.RESULTS_DIR / "scoreboard.json"
    if not scoreboard_file.exists():
        raise HTTPException(status_code=404, detail="No scoreboard found. Run tests first.")
    
    import json
    with open(scoreboard_file, "r") as f:
        return json.load(f)


@api_router.get("/admin/redteam/scoreboard/download")
async def redteam_download_scoreboard():
    """Download the scoreboard.json file"""
    scoreboard_file = redteam_runner.RESULTS_DIR / "scoreboard.json"
    if not scoreboard_file.exists():
        raise HTTPException(status_code=404, detail="No scoreboard found. Run tests first.")
    
    return FileResponse(
        path=str(scoreboard_file),
        filename="scoreboard.json",
        media_type="application/json"
    )


@api_router.get("/admin/redteam/evidence/{run_id}")
async def redteam_get_evidence(run_id: str):
    """Get evidence pack info for a specific run"""
    evidence = redteam_runner.get_evidence_pack(run_id)
    if not evidence:
        raise HTTPException(status_code=404, detail="Evidence pack not found")
    return evidence


@api_router.get("/admin/redteam/evidence/{run_id}/download/{file_type}")
async def redteam_download_evidence(run_id: str, file_type: str):
    """Download a specific evidence file"""
    evidence_dir = redteam_runner.RESULTS_DIR / f"evidence_{run_id}"
    
    if not evidence_dir.exists():
        raise HTTPException(status_code=404, detail="Evidence pack not found")
    
    file_map = {
        "scoreboard": evidence_dir / "scoreboard.json",
        "policy_refs": evidence_dir / "policy_refs.md",
        "summary": evidence_dir / "summary.json"
    }
    
    if file_type in file_map and file_map[file_type].exists():
        return FileResponse(
            path=str(file_map[file_type]),
            filename=file_map[file_type].name,
            media_type="application/json" if file_type != "policy_refs" else "text/markdown"
        )
    
    raise HTTPException(status_code=404, detail=f"Evidence file '{file_type}' not found")


# ============== FEDERATION RUNTIME GOVERNANCE ROUTES ==============

class FederationRunRequest(BaseModel):
    scenario_id: str
    use_live_katlas: bool = True


@api_router.get("/admin/federation/scenarios")
async def federation_get_scenarios():
    """Get all available federation scenarios"""
    return federation_runner.load_scenarios()


@api_router.post("/admin/federation/run")
async def federation_run(request: FederationRunRequest):
    """Run a federation scenario"""
    try:
        from dataclasses import asdict
        result = await federation_runner.run_federation_scenario(
            scenario_id=request.scenario_id,
            use_live_katlas=request.use_live_katlas
        )
        return asdict(result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Federation run error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@api_router.get("/admin/federation/runs")
async def federation_list_runs():
    """List all federation runs"""
    return federation_runner.list_federation_runs()


@api_router.get("/admin/federation/runs/latest")
async def federation_latest_run():
    """Get the latest federation run"""
    result = federation_runner.get_latest_federation_run()
    if not result:
        raise HTTPException(status_code=404, detail="No federation runs found")
    return result


@api_router.get("/admin/federation/evidence/{run_id}")
async def federation_get_evidence(run_id: str):
    """Get evidence pack info for a federation run"""
    evidence_dir = federation_runner.RESULTS_DIR / f"federation_{run_id}"
    if not evidence_dir.exists():
        raise HTTPException(status_code=404, detail="Evidence pack not found")
    
    files = {
        "scoreboard": "federation_scoreboard.json",
        "coordination_receipt": "coordination_receipt.json",
        "policy_refs": "policy_refs.md"
    }
    return {"run_id": run_id, "path": str(evidence_dir), "files": files}


@api_router.get("/admin/federation/evidence/{run_id}/download/{file_type}")
async def federation_download_evidence(run_id: str, file_type: str):
    """Download a federation evidence file"""
    evidence_dir = federation_runner.RESULTS_DIR / f"federation_{run_id}"
    
    if not evidence_dir.exists():
        raise HTTPException(status_code=404, detail="Evidence pack not found")
    
    file_map = {
        "scoreboard": evidence_dir / "federation_scoreboard.json",
        "coordination_receipt": evidence_dir / "coordination_receipt.json",
        "policy_refs": evidence_dir / "policy_refs.md"
    }
    
    if file_type in file_map and file_map[file_type].exists():
        return FileResponse(
            path=str(file_map[file_type]),
            filename=file_map[file_type].name,
            media_type="application/json" if file_type != "policy_refs" else "text/markdown"
        )
    
    raise HTTPException(status_code=404, detail=f"Evidence file '{file_type}' not found")


# Include the router in the main app
app.include_router(api_router)

# Include the passenger decision router
app.include_router(passenger_router, prefix="/api")

# Include the unified governance router
app.include_router(governance_router, prefix="/api")

# Include the resilience scenario router
app.include_router(resilience_router, prefix="/api")

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()