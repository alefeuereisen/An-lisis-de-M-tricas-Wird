"""
auth.py — Autenticación OAuth2 con Google Sheets
=================================================
Al ejecutar por primera vez, abrirá el navegador para que
autorices el acceso con tu cuenta de Google. El token se
guarda en token.pickle y se reutiliza en ejecuciones siguientes.

Requisitos previos:
1. Ir a https://console.cloud.google.com/
2. Crear un proyecto y habilitar la API de Google Sheets y Google Drive
3. Crear credenciales OAuth 2.0 (tipo "Aplicación de escritorio")
4. Descargar el JSON y guardarlo como credentials.json en la raíz del proyecto
"""

import os
import pickle

import gspread
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive.readonly",
]

TOKEN_FILE = "token.pickle"
CREDENTIALS_FILE = "credentials.json"


def get_credentials():
    """Obtiene o refresca las credenciales OAuth2."""
    creds = None

    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, "rb") as token:
            creds = pickle.load(token)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(CREDENTIALS_FILE):
                raise FileNotFoundError(
                    f"\nNo se encontró '{CREDENTIALS_FILE}'.\n"
                    "Pasos para obtenerlo:\n"
                    "  1. Ve a https://console.cloud.google.com/\n"
                    "  2. Crea un proyecto y habilita Google Sheets API + Google Drive API\n"
                    "  3. Crea credenciales OAuth 2.0 (tipo 'Aplicación de escritorio')\n"
                    "  4. Descarga el JSON y guárdalo como 'credentials.json'\n"
                )
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)

        with open(TOKEN_FILE, "wb") as token:
            pickle.dump(creds, token)
        print("Token guardado en token.pickle")

    return creds


def get_gspread_client():
    """Devuelve un cliente gspread autenticado con OAuth2."""
    creds = get_credentials()
    return gspread.authorize(creds)
