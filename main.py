from fastapi import FastAPI


# Create the FastAPI application instance.
app = FastAPI()


@app.get("/")
def root() -> dict[str, str]:
    """Health/status endpoint to confirm the server is running."""

    return {"status": "running"}
