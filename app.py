            "text/html; charset=utf-8"
        )
        self.send_header(
            "Content-Length",
            str(len(content))
        )
        self.end_headers()

        self.wfile.write(content)

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":

    port = int(os.environ.get("PORT", 8000))

    server = HTTPServer(
        ("0.0.0.0", port),
        CareerHandler
    )

    print("===================================")
    print("       CAREERPATH AI 2.0")
    print("===================================")
    print("Website is running!")
    print(f"Open http://127.0.0.1:{port}")
    print("Press CTRL + C to stop the server.")

    if os.environ.get("RENDER") is None:
        webbrowser.open(f"http://127.0.0.1:{port}")

    server.serve_forever()