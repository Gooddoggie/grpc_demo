import grpc
from concurrent import futures
import encryptor_pb2
import encryptor_pb2_grpc
from cryptography.fernet import Fernet


KEY_FILE = "fernet.key"

try:
    with open(KEY_FILE, "rb") as f:
        key = f.read()
except FileNotFoundError:
    key = Fernet.generate_key()
    with open(KEY_FILE, "wb") as f:
        f.write(key)

fernet = Fernet(key)


class EncryptorServicer(encryptor_pb2_grpc.EncryptorServicer):
    def EncryptTitle(self, request, context):
        encrypted = fernet.encrypt(request.title.encode()).decode()
        return encryptor_pb2.EncryptReply(encrypted=encrypted)

    def DecryptTitle(self, request, context):
        try:
            decrypted = fernet.decrypt(request.title.encode()).decode()
            return encryptor_pb2.EncryptReply(encrypted=decrypted)
        except Exception as e:
            return encryptor_pb2.EncryptReply(encrypted=f"[ERROR] {str(e)}")


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=2))
    encryptor_pb2_grpc.add_EncryptorServicer_to_server(EncryptorServicer(), server)
    server.add_insecure_port('[::]:50051')
    server.start()
    print("Encryptor gRPC server running on port 50051 with Fernet encryption...")
    server.wait_for_termination()


if __name__ == "__main__":
    serve()
