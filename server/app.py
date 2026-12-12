"""FastAPI entry point: python -m uvicorn app:app --port 5001."""
import json
import logging
import os
from datetime import datetime, timezone
import pymysql
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse, Response
from auth_api import router as auth_router
from api import router as operations_router
from accounts_api import router as accounts_router
from admin_api import router as admin_router
from groups import router as groups_router

app = FastAPI(title='Hotel Management System API', version='2.0.0', redirect_slashes=True)
origins = [origin.strip() for origin in os.getenv('CORS_ORIGINS', 'http://localhost:3000,http://localhost:5173').split(',')]
app.add_middleware(CORSMiddleware, allow_origins=[origin for origin in origins if origin.startswith(('http://', 'https://'))],
                   allow_credentials=True, allow_methods=['*'], allow_headers=['*'])

@app.exception_handler(HTTPException)
async def http_error(request: Request, exc: HTTPException):
    return JSONResponse({'error': exc.detail}, status_code=exc.status_code, headers=exc.headers)

@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError):
    return JSONResponse({'error': 'Invalid request', 'details': [{'field': error['loc'], 'message': error['msg']} for error in exc.errors()]}, status_code=422)

@app.exception_handler(pymysql.MySQLError)
async def database_error(request: Request, exc: pymysql.MySQLError):
    code = exc.args[0] if exc.args else 0
    status = 409 if code in (1062, 1451, 1452) else 400 if code == 1644 else 500
    logging.exception('Database request failed')
    message = {409: 'The request conflicts with existing data', 400: 'The request violates a data constraint'}.get(status, 'Database request failed')
    return JSONResponse({'error': message}, status_code=status)

@app.exception_handler(Exception)
async def unexpected_error(request: Request, exc: Exception):
    logging.exception('API request failed')
    return JSONResponse({'error': 'Internal Server Error'}, status_code=500)

@app.middleware('http')
async def prevent_api_caching(request: Request, call_next):
    response = await call_next(request)
    if request.url.path.startswith('/api/'):
        response.headers['Cache-Control'] = 'no-store'
    return response

@app.get('/', include_in_schema=False)
def home():
    return RedirectResponse('/api/openapi.json')


@app.get('/api/openapi.json', include_in_schema=False)
def formatted_openapi():
    return Response(json.dumps(app.openapi(), indent=2, ensure_ascii=False), media_type='application/json')


@app.get('/api/health')
def health():
    return {'status': 'OK', 'timestamp': datetime.now(timezone.utc), 'message': 'Hotel Management System Backend API is active'}

app.include_router(auth_router)
app.include_router(operations_router)
app.include_router(accounts_router)
app.include_router(admin_router)
app.include_router(groups_router)

if __name__ == '__main__':
    import uvicorn
    uvicorn.run('app:app', host='0.0.0.0', port=int(os.getenv('PORT', '5001')), timeout_keep_alive=65)
