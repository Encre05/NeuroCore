import asyncio
import httpx
import time
import Entrenamiento
import main
import random
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from fastapi import FastAPI, Query, HTTPException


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


# Rango de los valores
# [0, 9] [0, 800] [0, 10] [0, 10] [-128, 300]
# random requests generator
def random_earthquake():
    return [
        random.uniform(0.0, 9.0),
        random.uniform(0.0, 800.0),
        random.uniform(0.0, 10.0),
        random.uniform(1.0, 10.0),
        random.uniform(-128.0, 300.0),
    ]


# Petition to the neuron
def neuron_request(values=[], random=True):
    if random:
        values = random_earthquake()
    return Entrenamiento.identify_earthquake(values=values, model_path=main.MODEL_FILE)


# 1. endpoint secuencial
@app.get("/test/sequential")
async def sequential(requests: int = Query(default=1, ge=1, le=1000)):

    start = time.perf_counter()
    results = []

    for _ in range(requests):
        response = neuron_request()
        results.append(response)

    elapsed = time.perf_counter() - start

    return {
        "execution": "sequential",
        "requests": requests,
        "successful": len(results),
        "execution_time": round(elapsed, 4),
        "results": results,
    }


# endpoint generalista con workers y pool thread
async def execute_with_workers(workers: int, requests: int, random=True, values=[]):

    start = time.perf_counter()

    loop = asyncio.get_running_loop()

    executor = app.state.executors[workers]
    # Aqui se ejecuta la funcion neuron_request
    if random:
        tasks = [
            loop.run_in_executor(executor, neuron_request)
            # con este for se ejecuta requests veces
            for _ in range(requests)
        ]
    else:
        tasks = [
            loop.run_in_executor(executor, neuron_request, values, random)
            # con este for se ejecuta requests veces
            for _ in range(requests)
        ]

    # Try Except para devolver el resultado o un error
    try:
        results = await asyncio.gather(*tasks)

    except httpx.HTTPStatusError as error:
        raise HTTPException(
            status_code=502,
            detail=f"Error: {error.response.status_code}",
        )

    except httpx.RequestError:
        raise HTTPException(status_code=502, detail="Connection error")

    elapsed = time.perf_counter() - start
    # se retorna cuando todo bien
    return {
        "execution": f"{workers} workers",
        "requests": requests,
        "workers": workers,
        "successful": len(results),
        "execution_time": round(elapsed, 4),
        "results": results,
    }


# endpoints con 1, 2, 4, 8 workers haciendo una random request a la neurona
@app.get("/random/workers/1")
async def workers_1(requests: int = Query(default=1, ge=1, le=1000)):
    # Lo unico que cambia es que el primer parametro es el numero de workers
    return await execute_with_workers(1, requests)


@app.get("/random/workers/2")
async def workers_2(
    city: str = "Guadalajara", requests: int = Query(default=1, ge=1, le=1000)
):
    return await execute_with_workers(2, requests)


@app.get("/random/workers/4")
async def workers_4(
    city: str = "Guadalajara", requests: int = Query(default=1, ge=1, le=1000)
):
    return await execute_with_workers(4, requests)


@app.get("/random/workers/8")
async def workers_8(
    city: str = "Guadalajara", requests: int = Query(default=1, ge=1, le=1000)
):
    return await execute_with_workers(8, requests)


# endpoints con 1, 2, 4, 8 workers con request por parametros


@app.get("/stablish/workers/1")
async def workers_1_stablish(requests: int = Query(default=1, ge=1, le=1000)):
    # Lo unico que cambia es que el primer parametro es el numero de workers
    return await execute_with_workers(1, requests)


@app.get("/stablish/workers/2")
async def workers_2_stablish(requests: int = Query(default=1, ge=1, le=1000)):
    # Lo unico que cambia es que el primer parametro es el numero de workers
    return await execute_with_workers(2, requests)


@app.get("/stablish/workers/4")
async def workers_4_stablish(requests: int = Query(default=1, ge=1, le=1000)):
    # Lo unico que cambia es que el primer parametro es el numero de workers
    return await execute_with_workers(4, requests)


@app.get("/stablish/workers/8")
async def workers_8_stablish(requests: int = Query(default=1, ge=1, le=1000)):
    # Lo unico que cambia es que el primer parametro es el numero de workers
    return await execute_with_workers(8, requests)
