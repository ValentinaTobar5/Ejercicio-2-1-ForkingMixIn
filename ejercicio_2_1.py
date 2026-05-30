print("hola, ejercicio 2_1")
import os
import socket
import threading
import socketserver

SERVER_HOST = 'localhost'
SERVER_PORT = 0
BUF_SIZE = 1024
ECHO_MSG = 'Hello echo server!'


class ForkedClient:

    def __init__(self, ip, port):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.connect((ip, port))

    def run(self):

        current_process_id = os.getpid()

        print(
            f'PID {current_process_id} Sending echo message to the server: "{ECHO_MSG}"'
        )

        sent_data_length = self.sock.send(ECHO_MSG.encode())

        print(f"Sent: {sent_data_length} characters")

        response = self.sock.recv(BUF_SIZE)

        print(
            f"PID {current_process_id} received: {response.decode()}"
        )

    def shutdown(self):
        self.sock.close()


class ForkingServerRequestHandler(
    socketserver.BaseRequestHandler
):

    def handle(self):

        data = self.request.recv(BUF_SIZE)

        current_process_id = os.getpid()

        response = f'{current_process_id}: {data.decode()}'

        print(
            f'Server sending response [current_process_id:data] = [{response}]'
        )

        self.request.send(response.encode())


class ForkingServer(
    socketserver.ForkingMixIn,
    socketserver.TCPServer
):
    pass


def main():

    server = ForkingServer(
        (SERVER_HOST, SERVER_PORT),
        ForkingServerRequestHandler
    )

    ip, port = server.server_address

    server_thread = threading.Thread(
        target=server.serve_forever
    )

    server_thread.daemon = True
    server_thread.start()

    print(f'Server loop running PID: {os.getpid()}')

    client1 = ForkedClient(ip, port)
    client1.run()

    client2 = ForkedClient(ip, port)
    client2.run()

    client1.shutdown()
    client2.shutdown()

    server.shutdown()
    server.server_close()


if __name__ == '__main__':
    main()
