from robodash.server import RoboDashServer

def main():
    server = RoboDashServer()
    server.start(debug=False)


if __name__ == '__main__':
    main()
