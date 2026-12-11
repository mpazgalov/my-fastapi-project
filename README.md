# my-fastapi-project
# install:

pip install fastapi uvicorn
# run:

uvicorn main:app --reload
# Docker

docker build -t url-shortener .
docker run -p 8000:8000 --name url-app url-shortener docker ps - должен быть запущенный контейнер Перейти по ссылке с проектом: http://127.0.0.1:8000/
