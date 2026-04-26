"""Entry point do LabClean.

Executar:
    python main.py

Servidor Flask sobe em http://localhost:5000.
"""
from frameworks.web.app import create_app


def main() -> None:
    app = create_app()
    app.run(host="127.0.0.1", port=5000, debug=True)


if __name__ == "__main__":
    main()
