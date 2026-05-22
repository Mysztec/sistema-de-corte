from fastapi import APIRouter, UploadFile, File
from fastapi.responses import FileResponse
from typing import List
import os
import shutil
import zipfile

from app.config import UPLOAD_DIR, OUTPUT_DIR
from app.services.pdf_analyzer import analisar_pdf
from app.services.pdf_reorder import reorganizar_pdf

router = APIRouter()

@router.post("/organizar_corte")
async def organizar_corte(arquivos: List[UploadFile] = File(...)):
    if not arquivos or not arquivos[0].filename:
        return {"erro": "Nenhum arquivo enviado"}

    arquivos_processados = []

    for file in arquivos:
        caminho_upload = os.path.join(UPLOAD_DIR, file.filename)

        with open(caminho_upload, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        folhas = analisar_pdf(caminho_upload)
        
        # NOVA ORDENAÇÃO: 
        # 1º Critério: tem_bc (True antes de False)
        # 2º Critério: maior_area (Maior para menor)
        folhas_ordenadas = sorted(
            folhas, 
            key=lambda f: (f["tem_bc"], f["maior_area"]), 
            reverse=True
        )

        nome_base, extensao = os.path.splitext(file.filename)
        nome_download = f"{nome_base} organizado{extensao}"
        caminho_saida = os.path.join(OUTPUT_DIR, nome_download)

        reorganizar_pdf(caminho_upload, caminho_saida, folhas_ordenadas)
        arquivos_processados.append((caminho_saida, nome_download))

    if len(arquivos_processados) == 1:
        return FileResponse(
            arquivos_processados[0][0], 
            filename=arquivos_processados[0][1], 
            media_type="application/pdf"
        )
    else:
        zip_filename = "Lotes organizados.zip"
        zip_filepath = os.path.join(OUTPUT_DIR, zip_filename)
        with zipfile.ZipFile(zip_filepath, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for caminho, nome in arquivos_processados:
                zipf.write(caminho, arcname=nome)

        return FileResponse(
            zip_filepath, 
            filename=zip_filename, 
            media_type="application/zip"
        )