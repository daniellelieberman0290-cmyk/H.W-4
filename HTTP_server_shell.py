"""
Author: Danielle Lieberman
Program name: HTTP_server_shell
Description: A Python HTTP server

 Date: 1.1.26
"""

import socket
import os
import logging

QUEUE_SIZE = 10
IP = '0.0.0.0'
PORT = 80
SOCKET_TIMEOUT = 2
BUFFER_SIZE = 1024
DEFAULT_URL = "index.html"
LOG_DIR = "log"
LOG_FILE_HTTP_SERVER = os.path.join(LOG_DIR, "HTTP_server.log")


def get_file_data(file_name):
    """
    Get data from file
    :param file_name: the name of the file
    :return: the file data in a byte
    """
    with open(file_name, "rb") as f:
        data = f.read()
    return data


def handle_client_request(resource, client_socket):
    """
    Check the required resource, generate proper HTTP response and send
    to client
    :param resource: the required resource
    :param client_socket: a socket for the communication with the client
    :return: None
    """

    # Removing the leading slash ('/') to let python handle the path later.
    logging.info("Handling resource: " + resource)
    resource = resource[1:]

    if resource == '':
        # Meaning the resource was "/"
        uri = DEFAULT_URL
    else:
        uri = resource

    # Checking '/forbidden' uri
    if (uri == 'forbidden'):
        logging.warning("403 Forbidden requested")
        client_socket.send('HTTP/1.1 403 Forbidden\r\n\r\n'.encode())
        return

    if (uri == 'moved'):
        logging.info("302 Redirection requested")
        client_socket.send('HTTP/1.1 302 Found\r\nLocation: http://localhost/\r\n\r\n'.encode())
        return

    if (uri == 'error'):
        logging.error("500 Internal Server Error requested")
        client_socket.send('HTTP/1.1 500 Internal Server Error\r\n\r\n'.encode())
        return

    # The real file in our hard drive.
    local_resource = os.path.join('ROOT-WEB', uri)

    if (not os.path.exists(local_resource)):
        logging.warning("404 Not Found: " + local_resource)
        client_socket.send('HTTP/1.1 404 Not Found\r\n\r\n'.encode())
        return

    if (not os.path.isfile(local_resource)):
        logging.warning("403 Forbidden (not a file): " + local_resource)
        client_socket.send('HTTP/1.1 403 Forbidden\r\n\r\n'.encode())
        return

    # uri is existing, and it is a file (not a folder)

    file_name, file_type = os.path.splitext(local_resource)

    content_type_http_header = ''

    # Remove the dot from the fie extension
    file_type = file_type[1:]

    #Lowers the characters of file extensions
    file_type = file_type.lower()


    if file_type == 'html':
        content_type_http_header = 'Content-Type: text/html; charset=UTF-8'

    elif file_type == 'jpg':
        content_type_http_header = 'Content-Type: image/jpeg'

    elif file_type == 'css':
        content_type_http_header = 'Content-Type: text/css'

    elif file_type == 'js':
        content_type_http_header = 'Content-Type: text/javascript; charset=UTF-8'

    elif file_type == 'txt':
        content_type_http_header = 'Content-Type: text/plain'

    elif file_type == 'ico':
        content_type_http_header = 'Content-Type: image/x-icon'

    elif file_type == 'gif':
        content_type_http_header = 'Content-Type: image/gif'

    elif file_type == 'png':
        content_type_http_header = 'Content-Type: image/png'

    code_header = 'HTTP/1.1 200 OK'

    print('Serving file: ' + local_resource)

    logging.info("Serving file: " + local_resource)
    data = get_file_data(local_resource)

    file_size_in_bytes = os.path.getsize(local_resource)
    content_length_header = "Content-Length: " + str(file_size_in_bytes)

    # We need to add an empty line between the headers and the content.
    http_response = (code_header + '\r\n' +
                     content_type_http_header + '\r\n' +
                     content_length_header + '\r\n\r\n' # There should be an empty line.
                     )
    client_socket.send(http_response.encode() + data)
    logging.info(f"200 OK sent for {uri}")


def validate_http_request(request):
    """
    Check if request is a valid HTTP request and returns TRUE / FALSE and
    the requested URL
    :param request: the request which was received from the client
    :return: a tuple of (True/False - depends if the request is valid,
    the requested resource )
    """
    is_valid = False
    request_as_string = request.decode()
    first_line = request_as_string.split('\r\n')[0]

    try:
        verb, uri, version = first_line.split(" ")
        if (verb == 'GET') and (uri.startswith('/')) and (version == 'HTTP/1.1'):
            is_valid = True
        return is_valid, uri
    except ValueError:
        logging.warning("Invalid HTTP format")
        return False, None


def handle_client(client_socket):
    """
    Handles client requests: verifies client's requests are legal HTTP, calls
    function to handle the requests
    :param client_socket: the socket for the communication with the client
    :return: None
    """
    print('Client connected')
    logging.info("Client connected")
    try:
        while True:
            client_request = client_socket.recv(BUFFER_SIZE)
            valid_http, resource = validate_http_request(client_request)
            if valid_http:
                print('Got a valid HTTP request')
                handle_client_request(resource, client_socket)
            else:
                print('Error: Not a valid HTTP request')
                client_socket.send('HTTP/1.1 400 BAD REQUEST \r\n\r\n'.encode())
                break
    except socket.timeout:
        logging.warning("Client socket timeout")

    except Exception as e:
        logging.error("Client handling error: " + str(e))

    finally:
        logging.info("Closing client connection")
        print('Closing connection')


def main():
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        server_socket.bind((IP, PORT))
        server_socket.listen(QUEUE_SIZE)
        logging.info("Server is up and listening")
        print("Listening for connections on port %d" % PORT)


        while True:
            client_socket, client_address = server_socket.accept()
            logging.info("New connection from "+ client_address)
            try:
                print('New connection received')
                client_socket.settimeout(SOCKET_TIMEOUT)
                handle_client(client_socket)
                logging.info("Server is ready for a new client.")
            except socket.error as err:
                print('received socket exception - ' + str(err))
            finally:
                client_socket.close()
    except socket.error as err:
        logging.critical("Error " + err)
        print('received socket exception - ' + str(err))
    finally:
        server_socket.close()
        logging.info("Server socket closed")


if __name__ == "__main__":
    # create folder if it doesn't exist
    if not os.path.isdir(LOG_DIR):
        os.makedirs(LOG_DIR)

    # Configure logging: save all messages to a file
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        filename=LOG_FILE_HTTP_SERVER,
        filemode="a"
    )

    main()
