from fastapi import FastAPI
from datetime import datetime
import grpc
import encryptor_pb2
import encryptor_pb2_grpc
from pydantic import BaseModel
from fastapi.responses import PlainTextResponse
import random

app = FastAPI()

history = []

class DecryptRequest(BaseModel):
    encrypted: str

@app.post("/encrypt")
async def encrypt_title(title: str):
    async with grpc.aio.insecure_channel("localhost:50051") as channel:
        stub = encryptor_pb2_grpc.EncryptorStub(channel)
        response = await stub.EncryptTitle(encryptor_pb2.EncryptRequest(title=title))
        encrypted = response.encrypted
    
    history.append({
        "action": "encrypt",
        "input": title,
        "output": encrypted,
        "time": datetime.now().isoformat()
    })
    return {"encrypted": encrypted}


@app.post("/decrypt")
async def decrypt_title(data: DecryptRequest):
    async with grpc.aio.insecure_channel("localhost:50051") as channel:
        stub = encryptor_pb2_grpc.EncryptorStub(channel)
        response = await stub.DecryptTitle(encryptor_pb2.EncryptRequest(title=data.encrypted))
        decrypted = response.encrypted

    history.append({
        "action": "decrypt",
        "input": data.encrypted,
        "output": decrypted,
        "time": datetime.now().isoformat()
    })
    return {"decrypted": decrypted}


@app.get("/history")
async def get_history():
    lines = [
        f"{h['time']} | {h['action'].upper()} | {h['input']} → {h['output']}"
        for h in history[-10:]
    ]
    return PlainTextResponse("\n".join(lines) or "No history yet.")


@app.get("/random")
async def random_number(
    start: int = 0,
    end: int = 100
):
    number = random.randint(start, end)

    async with grpc.aio.insecure_channel("localhost:50051") as channel:
        stub = encryptor_pb2_grpc.EncryptorStub(channel)
        response = await stub.EncryptTitle(
            encryptor_pb2.EncryptRequest(title=str(number))
        )
        encrypted = response.encrypted

    history.append({
        "action": "random",
        "input": number,
        "output": encrypted,
        "time": datetime.now().isoformat()
    })

    return {
        "range": [start, end],
        "number": number,
        "encrypted": encrypted
    }