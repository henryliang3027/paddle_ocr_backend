from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from paddleocr import PaddleOCR
import tempfile
import os
import logging
import base64

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
logging.root.setLevel(logging.INFO)

app = FastAPI(
    title="PaddleOCR V5 API",
    description="test",
    version="1.0.0",
)

ocr = PaddleOCR(
    use_doc_orientation_classify=False,
    use_doc_unwarping=False,
    use_textline_orientation=False,
)


class Base64ImageRequest(BaseModel):
    image_base64: str


@app.get("/")
async def root():
    return {
        "message": "OCR API",
        "version": "1.0.0",
    }


@app.post("/ocr_inference")
async def ocr_inference(image: UploadFile = File(...)):
    if not image.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")

    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(
            delete=False, suffix=os.path.splitext(image.filename)[1]
        ) as tmp:
            content = await image.read()
            tmp.write(content)
            tmp_path = tmp.name
            logging.info(f"Saved uploaded image to {tmp_path}")

        output = ocr.predict(tmp_path)

        texts = []
        for result in output:
            if "rec_texts" in result and result["rec_texts"]:
                texts.extend(result["rec_texts"])

        return JSONResponse(content={"texts": texts})

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.unlink(tmp_path)


@app.post("/ocr_inference_base64")
async def ocr_inference_base64(request: Base64ImageRequest):
    tmp_path = None
    try:
        image_data = base64.b64decode(request.image_base64)

        with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp:
            tmp.write(image_data)
            tmp_path = tmp.name
            logging.info(f"Saved base64 image to {tmp_path}")

        output = ocr.predict(tmp_path)

        texts = []
        for result in output:
            if "rec_texts" in result and result["rec_texts"]:
                texts.extend(result["rec_texts"])

        return JSONResponse(content={"texts": texts})

    except base64.binascii.Error:
        raise HTTPException(status_code=400, detail="Invalid base64 encoding")

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.unlink(tmp_path)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8888)
