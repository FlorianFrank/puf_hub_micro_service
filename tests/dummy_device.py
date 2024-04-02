import socket

HOST = 'localhost'
PORT = 5025

MODEL_IDN = 'Model 2636B'


def handle_idn(client_socket: socket.socket):
    client_socket.sendall(MODEL_IDN.encode('utf-8'))


def identify_msg(data: bytes, client_socket: socket.socket):
    if data:
        response = data.decode('utf-8')

        if '*IDN?' in response:
            handle_idn(client_socket)
    else:
        print("No data received from client.")


def print_welcome_header():
    print('****************************************************')
    print('*****************Start Dummy Device*****************')
    print('****************************************************\n')


def run():
    print_welcome_header()

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
        server_socket.bind((HOST, PORT))
        server_socket.listen(1)

        print(f"Sample device listening on {HOST}:{PORT}...")

        while True:
            client_socket, client_address = server_socket.accept()
            try:
                print(f"Connection from {client_address}")
                data = client_socket.recv(1024)
                identify_msg(data, client_socket)
            finally:
                client_socket.close()


if __name__ == '__main__':
    run()
