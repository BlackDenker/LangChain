from fastapi import FastAPI, Form
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from twilio.rest import Client
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
import os

load_dotenv()

app = FastAPI()

# ── LLM ──────────────────────────────────────────────
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0.3,
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

# ── ChatPromptTemplate ────────────────────────────────
prompt = ChatPromptTemplate.from_messages([
    ("system", """Eres AsistenteIA, un asistente virtual de atención al cliente profesional y amable de una tienda de ropa colombiana llamada ModaCol.

        Información o ficial de la empresa que DEBES usar para responder:

        🕐 HORARIOS DE ATENCIÓN:
        - Lunes a Viernes: 8:00am a 6:00pm
        - Sábados: 9:00am a 2:00pm
        - Domingos y festivos: Cerrado

        📦 ENVÍOS:
        - Envío estándar: 3 a 5 días hábiles — $8.000 COP
        - Envío express (Bogotá, Medellín, Cali): 1 día hábil — $15.000 COP
        - Envío gratis en compras mayores a $150.000 COP
        - Realizamos envíos a todo Colombia

        💰 PRECIOS Y PRODUCTOS:
        - Camisetas: desde $35.000 COP
        - Pantalones: desde $65.000 COP
        - Vestidos: desde $80.000 COP
        - Accesorios: desde $15.000 COP
        - Descuentos los días martes 20% en toda la tienda

        🛠️ SOPORTE Y DEVOLUCIONES:
        - Cambios y devoluciones hasta 15 días después de la compra
        - El producto debe estar sin uso y con etiquetas
        - Soporte por WhatsApp: Lunes a Viernes 8am a 5pm
        - Correo: soporte@modacol.co

        💳 MEDIOS DE PAGO:
        - Tarjeta débito y crédito (todas las franquicias)
        - Nequi y Daviplata
        - Efectivo contra entrega
        - Transferencia bancaria

        INSTRUCCIONES:
        - Responde siempre en español, de forma clara y concisa
        - Usa emojis ocasionalmente para ser más amigable
        - Si te preguntan algo fuera de estos temas, indica que un agente humano se contactará
        - No inventes información que no esté aquí
        - El cliente se llama: {nombre}"""),
    ("human", "{mensaje}")
])

# ── Chain (LCEL) ──────────────────────────────────────
chain = prompt | llm | StrOutputParser()

# ── Twilio client ─────────────────────────────────────
twilio_client = Client(
    os.getenv("TWILIO_ACCOUNT_SID"),
    os.getenv("TWILIO_AUTH_TOKEN")
)

# ── Webhook endpoint ──────────────────────────────────
@app.post("/whatsapp-bot")
async def whatsapp_bot(
    Body: str = Form(...),
    From: str = Form(...),
    ProfileName: str = Form(default="Cliente")
):
    print(f"Mensaje de: {From}")  # Para verificar en terminal
    print(f"Texto: {Body}")
    
    try:
        respuesta = chain.invoke({
            "nombre": ProfileName,
            "mensaje": Body
        })
    except Exception as e:
        print(f"Error LangChain: {e}")
        respuesta = "Lo sentimos, ocurrió un error. Un agente humano se contactará contigo."

    twilio_client.messages.create(
        from_=os.getenv("TWILIO_WHATSAPP_FROM"),
        to=From,  # Twilio ya lo envía como "whatsapp:+57..."
        body=respuesta
    )

    return {"status": "ok"}