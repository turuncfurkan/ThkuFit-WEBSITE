<<<<<<< HEAD
from sanic import Sanic
from sanic.response import file
from sanic import response

app = Sanic("ThkuFit")


# HTML şablonunu render eden rota
@app.route("/")
async def index(request):
    return await file("index.html")

# Statik dosyaları sunmak için
app.static("/", "./")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8008, debug=True)
=======
from sanic import Sanic
from sanic.response import file
from sanic import response

app = Sanic("ThkuFit")


# HTML şablonunu render eden rota
@app.route("/")
async def index(request):
    return await file("index.html")

# Statik dosyaları sunmak için
app.static("/", "./")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8008, debug=True)
>>>>>>> 85ea4933fbe8a27847cfeaa36c5c84be81f7b431
