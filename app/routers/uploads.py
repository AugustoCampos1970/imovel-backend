"""Upload de imagens dos anúncios."""

import secrets
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile

from app.config import UPLOAD_DIR
from app.dependencies import get_current_user
from app.models import User

router = APIRouter(prefix="/api/uploads", tags=["uploads"])

MAX_UPLOAD_BYTES = 5 * 1024 * 1024
ALLOWED_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/gif": ".gif",
}


@router.post("/image", status_code=201)
async def upload_property_image(
    request: Request,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    """Recebe a foto de capa do imóvel e retorna a URL pública do arquivo."""
    extension = ALLOWED_TYPES.get((file.content_type or "").lower())
    if extension is None:
        raise HTTPException(
            status_code=400,
            detail="Formato inválido. Envie uma imagem JPG, PNG, WEBP ou GIF.",
        )

    content = await file.read(MAX_UPLOAD_BYTES + 1)
    if not content:
        raise HTTPException(status_code=400, detail="Arquivo vazio.")
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413, detail="A imagem excede o limite de 5 MB."
        )

    directory = Path(UPLOAD_DIR)
    directory.mkdir(parents=True, exist_ok=True)
    filename = f"{secrets.token_hex(16)}{extension}"
    (directory / filename).write_bytes(content)

    base_url = str(request.base_url).rstrip("/")
    return {"url": f"{base_url}/uploads/{filename}"}
