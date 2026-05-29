def init_exception_handler(app):

    @app.exception_handler(Exception)
    async def generic_exception_handler(request, exc):
        return {
            "error": str(exc)
        }