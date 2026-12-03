import os
import uvicorn
if __name__ == '__main__':
    cloud=os.getenv('EDU_CLOUD','0')=='1' or bool(os.getenv('RAILWAY_ENVIRONMENT_ID'))
    uvicorn.run('app:app',host='0.0.0.0' if cloud else '127.0.0.1',port=int(os.getenv('PORT','8000')),workers=1,proxy_headers=True)
