from fastapi import APIRouter

router = APIRouter()

@router.get("/health")
def health_check():
    """
    Simulates kernel API health status.
    """
    return {
        "status": "healthy",
        "service": "specter-core",
        "description": "Specter Core API stubs"
    }
