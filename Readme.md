# Uses Fernet encryption, decrypt through json

cd grpc_demo
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# generate proto files
python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. encryptor.proto

# Start the gRPC server:
python encryptor_server.py

# Start the FastAPI gateway:
uvicorn main:app --reload

# Encrypt a message
curl -X POST "http://127.0.0.1:8000/encrypt?title=Example"

# Decrypt an encrypted message
curl -X POST http://127.0.0.1:8000/decrypt \
  -H "Content-Type: application/json" \
  -d '{"encrypted":"gAAAAABo-hcGroNmn162GZHztL9oYNr-YJp_qP7JyFxOAfuoRihaaS1y4iJQWH3XFeOAUAefT6AB7gOmi5IkRkfs9dwbT1HSsQ=="}'

# History
curl http://127.0.0.1:8000/history

# Random number
curl "http://127.0.0.1:8000/random?start=10&end=20"
