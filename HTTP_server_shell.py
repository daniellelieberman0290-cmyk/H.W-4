"""
 HTTP Server Shell
 Author: Barak Gonen and Nir Dweck
 Purpose: Provide a basis for Ex. 4
 Note: The code is written in a simple way, without classes, log files or
 other utilities, for educational purpose
 Usage: Fill the missing functions and constants
"""
# TO DO: import modules
import socket
import os

# TO DO: set constants
 
QUEUE_SIZE = 10
IP = '0.0.0.0'
PORT = 80
SOCKET_TIMEOUT = 2
BUFFER_SIZE = 1024
DEFAULT_URL = "index.html"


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
    """ """
    # TO DO : add code that given a resource (URL and parameters) generates
    # the proper response



    # Removing the leading slash ('/') to let python handle the path later.
    resource = resource[1:]

    if resource == '':
        # Meaning the resource was "/"
        uri = DEFAULT_URL
    else:
        uri = resource

    # Checking '/forbiden' uri
    if (uri == 'forbidden'):
        client_socket.send('HTTP/1.1 403 Forbidden\r\n\r\n'.encode())
        return

    if (uri == 'moved'):
        client_socket.send('HTTP/1.1 302 Found\r\nLocation: http://localhost/\r\n\r\n'.encode())
        return

    if (uri == 'error'):
        client_socket.send('HTTP/1.1 500 Internal Server Error\r\n\r\n'.encode())
        return

    # TO DO: check if URL had been redirected, not available or other error
    # code. For example:
    #if uri in REDIRECTION_DICTIONARY:
    #    pass

        # TO DO: send 302 redirection response

    # Check if the file exist in WEB_ROOT folder.

    # The real file in our hard drive.
    local_resource = os.path.join('ROOT-WEB', uri)

    if (not os.path.exists(local_resource)):
        client_socket.send('HTTP/1.1 404 Not Found\r\n\r\n'.encode())
        return
    if (not os.path.isfile(local_resource)):
        client_socket.send('HTTP/1.1 403 Forbidden\r\n\r\n'.encode())
        return

    # uri is existing and it is a file (not a folder)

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

    # TO DO: read the data from the file
    data = get_file_data(local_resource)

    file_size_in_bytes = os.path.getsize(local_resource)
    content_length_header = "Content-Length: " + str(file_size_in_bytes)

    # http_header should be encoded before sending
	# data encoding depends on its content. text should be encoded, while files shouldn't\

    # We need to add an empty line between the headers and the content.
    http_response = (code_header + '\r\n' +
                     content_type_http_header + '\r\n' +
                     content_length_header + '\r\n\r\n' # There should need an empty line.
                     )
    client_socket.send(http_response.encode() + data)


def validate_http_request(request):
    """
    Check if request is a valid HTTP request and returns TRUE / FALSE and
    the requested URL
    :param request: the request which was received from the client
    :return: a tuple of (True/False - depending if the request is valid,
    the requested resource )
    """
    # Get /page1 HTTP/1,1
    # Get:  Verb
    # /page1 : Resource (uri)
    # HTTP/1.1 : ver
    # TO DO: write function

    is_valid = False
    request_as_string = request.decode()
    first_line = request_as_string.split('\r\n')[0]

    try:
        verb, uri, version = first_line.split(" ")
        if (verb == 'GET') and (uri.startswith('/')) and (version == 'HTTP/1.1'):
            is_valid = True
        return is_valid, uri
    except ValueError:
        return False, None


def handle_client(client_socket):
    """
    Handles client requests: verifies client's requests are legal HTTP, calls
    function to handle the requests
    :param client_socket: the socket for the communication with the client
    :return: None
    """
    print('Client connected')
    while True:
        client_request = client_socket.recv(BUFFER_SIZE)
        # TO DO: insert code that receives client request
        # ...
        valid_http, resource = validate_http_request(client_request)
        if valid_http:
            print('Got a valid HTTP request')
            handle_client_request(resource, client_socket)
        else:
            print('Error: Not a valid HTTP request')
            client_socket.send('HTTP/1.1 400 BAD REQUEST \r\n\r\n'.encode())
            break
    print('Closing connection')


def main():
    # Open a socket and loop forever while waiting for clients
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        server_socket.bind((IP, PORT))
        server_socket.listen(QUEUE_SIZE)
        print("Listening for connections on port %d" % PORT)

        while True:
            client_socket, client_address = server_socket.accept()
            try:
                print('New connection received')
                client_socket.settimeout(SOCKET_TIMEOUT)
                handle_client(client_socket)
            except socket.error as err:
                print('received socket exception - ' + str(err))
            finally:
                client_socket.close()
    except socket.error as err:
        print('received socket exception - ' + str(err))
    finally:
        server_socket.close()


if __name__ == "__main__":
    # Call the main handler function
    main()
