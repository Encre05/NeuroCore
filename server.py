import asyncio
import httpx
import time

from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from fastapi import FastAPI, Query, HTTPException


GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"

WORKER_CONFIGURATIONS = [1, 2, 4, 8]


# Configuracion del servidor
@asynccontextmanager
async def lifespan(app: FastAPI):

    # cliente asyncrono compartido
    app.state.async_client = httpx.AsyncClient(timeout=15.0)

    # Thread pools
    app.state.executors = {
        workers: ThreadPoolExecutor(max_workers=workers)
        for workers in WORKER_CONFIGURATIONS
    }

    # cliente syncrono comparte de forma segura a traves de los hilos
    app.state.sync_client = httpx.Client(timeout=15.0)

    yield

    await app.state.async_client.aclose()
    app.state.sync_client.close()

    for executor in app.state.executors.values():
        executor.shutdown(wait=True)


# Spawn del servidor
app = FastAPI(lifespan=lifespan)


# Open-Meteo request
def search_location(client, city: str):

    params = {"name": city, "count": 5, "language": "en", "format": "json"}

    response = client.get(GEOCODING_URL, params=params)

    response.raise_for_status()

    data = response.json()

    return data.get("results", [])


# 1. endpoint secuencial
@app.get("/test/sequential")
async def sequential(
    city: str = "Guadalajara", requests: int = Query(default=1, ge=1, le=1000)
):

    start = time.perf_counter()
    results = []

    client = app.state.async_client

    for _ in range(requests):
        response = await client.get(
            GEOCODING_URL,
            params={"name": city, "count": 5, "language": "en", "format": "json"},
        )

        response.raise_for_status()
        results.append(response.json().get("results", []))

    elapsed = time.perf_counter() - start

    return {
        "execution": "sequential",
        "city": city,
        "requests": requests,
        "successful": len(results),
        "execution_time": round(elapsed, 4),
        "results": results[0] if results else [],
    }


# endpoint generalista con workers y pool thread
async def execute_with_workers(workers: int, requests: int, city: str):

    start = time.perf_counter()

    loop = asyncio.get_running_loop()

    executor = app.state.executors[workers]
    client = app.state.sync_client
    # Aqui se ejecuta la funcion search_location
    tasks = [
        loop.run_in_executor(executor, search_location, client, city)
        # con este for se ejecuta requests veces
        for _ in range(requests)
    ]
    # Try Except para devolver el resultado o un error
    try:
        results = await asyncio.gather(*tasks)

    except httpx.HTTPStatusError as error:
        raise HTTPException(
            status_code=502,
            detail=f"Open-Meteo HTTP error: {error.response.status_code}",
        )

    except httpx.RequestError:
        raise HTTPException(status_code=502, detail="Open-Meteo connection error")

    elapsed = time.perf_counter() - start
    # se retorna cuando todo bien
    return {
        "execution": f"{workers} workers",
        "city": city,
        "requests": requests,
        "workers": workers,
        "successful": len(results),
        "execution_time": round(elapsed, 4),
        "results": results[0] if results else [],
    }


# endpoints con 1, 2, 4, 8 workers
@app.get("/test/workers/1")
async def workers_1(
    city: str = "Guadalajara", requests: int = Query(default=1, ge=1, le=1000)
):
    # Lo unico que cambia es que el primer parametro es el numero de workers
    return await execute_with_workers(1, requests, city)


@app.get("/test/workers/2")
async def workers_2(
    city: str = "Guadalajara", requests: int = Query(default=1, ge=1, le=1000)
):
    return await execute_with_workers(2, requests, city)


@app.get("/test/workers/4")
async def workers_4(
    city: str = "Guadalajara", requests: int = Query(default=1, ge=1, le=1000)
):
    return await execute_with_workers(4, requests, city)


@app.get("/test/workers/8")
async def workers_8(
    city: str = "Guadalajara", requests: int = Query(default=1, ge=1, le=1000)
):
    return await execute_with_workers(8, requests, city)
