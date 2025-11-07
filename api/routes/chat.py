from litestar import post, Request
from litestar.response import Response
from litestar.status_codes import (
    HTTP_200_OK,
    HTTP_400_BAD_REQUEST,
    HTTP_500_INTERNAL_SERVER_ERROR,
)
from litestar.datastructures import UploadFile
from litestar.enums import RequestEncodingType
from services.chat_service import ChatService
import logging

logger = logging.getLogger(__name__)


@post("/chat")
async def chat_endpoint(request: Request) -> dict:
    """Endpoint para chat com suporte a upload de arquivos"""
    try:
        message = None
        session_id = None
        file_content = None
        filename = None

        # Lê dados do body JSON
        if request.content_type and "application/json" in request.content_type:
            body = await request.json()
            message = body.get("message")
            session_id = body.get("session_id")
        else:
            # Tenta ler como form-data
            try:
                form_data = await request.form()
                message = form_data.get("message")
                session_id = form_data.get("session_id")

                # Verifica se há arquivo no form-data
                if "file" in form_data:
                    file_obj = form_data["file"]
                    if isinstance(file_obj, UploadFile):
                        file_content = await file_obj.read()
                        filename = file_obj.filename
                        logger.info(
                            f"Arquivo recebido: {filename} ({len(file_content)} bytes)"
                        )
            except Exception:
                pass

        if not message and not file_content:
            return Response(
                content={
                    "status": "error",
                    "code": "MISSING_INPUT",
                    "description": "É necessário fornecer uma mensagem ou arquivo",
                    "step": "validation",
                },
                status_code=HTTP_400_BAD_REQUEST,
            )

        # Se só arquivo, usa mensagem padrão
        if not message and file_content:
            message = "Analise este documento e me dê um resumo."

        # Processa chat
        result = await ChatService.process_chat(
            message=message,
            file_content=file_content,
            filename=filename,
            session_id=session_id,
        )

        return {"status": "success", **result}

    except ValueError as e:
        logger.error(f"Erro de validação: {e}")
        return Response(
            content={
                "status": "error",
                "code": "VALIDATION_ERROR",
                "description": str(e),
                "step": "validation",
            },
            status_code=HTTP_400_BAD_REQUEST,
        )
    except Exception as e:
        logger.error(f"Erro no endpoint /chat: {e}", exc_info=True)
        return Response(
            content={
                "status": "error",
                "code": "CHAT_ERROR",
                "description": str(e),
                "step": "processing",
            },
            status_code=HTTP_500_INTERNAL_SERVER_ERROR,
        )
