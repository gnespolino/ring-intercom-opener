"""
Example: How to use Ring Intercom business logic in a FastAPI webapp.

This demonstrates how the same use cases can be reused in a web context
without any modification to the business logic.

To run:
    pip install fastapi uvicorn
    uvicorn examples.fastapi_webapp:app --reload
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from ring_intercom.core.exceptions import AuthenticationError, DeviceNotFoundError, UnlockError
from ring_intercom.infra.ring.service import RingService
from ring_intercom.usecases.list_devices import DeviceInfo, ListDevicesUseCase
from ring_intercom.usecases.unlock_door import UnlockDoorUseCase

# Global service instance (in production, use proper DI container)
service: RingService | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage service lifecycle."""
    global service
    service = RingService()
    try:
        await service.connect()
        yield
    finally:
        await service.close()


app = FastAPI(title="Ring Intercom API", lifespan=lifespan)


class UnlockRequest(BaseModel):
    """Request model for unlock endpoint."""

    device_id: str | None = None


class UnlockResponse(BaseModel):
    """Response model for unlock endpoint."""

    success: bool
    device_id: str
    message: str


@app.get("/devices", response_model=list[DeviceInfo])
async def list_devices():
    """List all available Ring devices."""
    if service is None:
        raise HTTPException(status_code=500, detail="Service not initialized")

    try:
        use_case = ListDevicesUseCase(service)
        devices = await use_case.execute()
        return devices
    except AuthenticationError as e:
        raise HTTPException(status_code=401, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e


@app.post("/unlock", response_model=UnlockResponse)
async def unlock_door(request: UnlockRequest):
    """Unlock a door (or auto-detect intercom device)."""
    if service is None:
        raise HTTPException(status_code=500, detail="Service not initialized")

    try:
        use_case = UnlockDoorUseCase(service)
        device_id = await use_case.execute(device_id=request.device_id)

        return UnlockResponse(
            success=True,
            device_id=device_id,
            message=f"Door unlocked successfully for device {device_id}",
        )
    except AuthenticationError as e:
        raise HTTPException(status_code=401, detail=str(e)) from e
    except DeviceNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    except UnlockError as e:
        raise HTTPException(status_code=500, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy", "service": "connected" if service else "disconnected"}
