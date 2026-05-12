from fastapi import APIRouter, UploadFile, File
from fastapi.responses import FileResponse
from typing import List
import os
import shutil
import zipfile

from app.config import UPLOAD_DIR, OUTPUT_DIR
from app.services.csv_service import organizar_csv_app

router = APIRouter()

@router.post("/organizar_csv")
async def processar_csv(arquivos: List[UploadFile] = File(...)):
    if not arquivos or not arquivos[0].filename:
        return {"erro": "Nenhum arquivo enviado"}

    arquivos_processados = []

    for arquivo_csv in arquivos:
        nome_base, extensao = os.path.splitext(arquivo_csv.filename)
        nome_base_limpo = nome_base.replace(" original", "").strip()
        nome_download = f"{nome_base_limpo} modificado.csv"

        caminho_entrada = os.path.join(UPLOAD_DIR, "entrada_csv_" + arquivo_csv.filename)
        caminho_saida = os.path.join(OUTPUT_DIR, nome_download)

        with open(caminho_entrada, "wb") as buffer:
            shutil.copyfileobj(arquivo_csv.file, buffer)

        organizar_csv_app(caminho_entrada, caminho_saida)
        arquivos_processados.append((caminho_saida, nome_download))

    if len(arquivos_processados) == 1:
        return FileResponse(arquivos_processados[0][0], filename=arquivos_processados[0][1], media_type="text/csv")
    else:
        zip_filename = "CSVs_Formatados.zip"
        zip_filepath = os.path.join(OUTPUT_DIR, zip_filename)
        with zipfile.ZipFile(zip_filepath, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for caminho, nome in arquivos_processados:
                zipf.write(caminho, arcname=nome)

        return FileResponse(zip_filepath, filename=zip_filename, media_type="application/zip")