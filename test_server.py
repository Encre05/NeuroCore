import asyncio
import time
import statistics
import random
from dataclasses import dataclass, field

import httpx


BASE_URL = "http://127.0.0.1:8000"

# Maximum simultaneous requests per endpoint
CONCURRENCY = 1000

# Number of requests per endpoint
REQUESTS = 100

TIMEOUT = 120.0


@dataclass
class EndpointResult:
    endpoint: str
    response_times: list[float] = field(default_factory=list)
    successful: int = 0
    failed: int = 0
    total_time: float = 0.0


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


async def make_request(
    client: httpx.AsyncClient,
    endpoint: str,
    semaphore: asyncio.Semaphore,
    result: EndpointResult,
):
    async with semaphore:
        start = time.perf_counter()
        params = {
            "requests": 1,
            "values": random_earthquake(),
        }
        try:
            response = await client.get(f"{BASE_URL}{endpoint}", params=params)

            elapsed = (time.perf_counter() - start) * 1000

            result.response_times.append(elapsed)

            if response.is_success:
                result.successful += 1
            else:
                result.failed += 1

        except httpx.HTTPError:
            elapsed = (time.perf_counter() - start) * 1000

            result.response_times.append(elapsed)
            result.failed += 1


async def test_endpoint(endpoint: str):
    result = EndpointResult(endpoint=endpoint)

    semaphore = asyncio.Semaphore(CONCURRENCY)

    limits = httpx.Limits(
        max_connections=CONCURRENCY,
        max_keepalive_connections=CONCURRENCY,
    )

    timeout = httpx.Timeout(TIMEOUT)

    start = time.perf_counter()

    async with httpx.AsyncClient(
        limits=limits,
        timeout=timeout,
    ) as client:
        tasks = [
            make_request(
                client,
                endpoint,
                semaphore,
                result,
            )
            for _ in range(REQUESTS)
        ]

        await asyncio.gather(*tasks)

    result.total_time = time.perf_counter() - start

    return result


def print_result(result: EndpointResult):

    times = result.response_times

    average = statistics.mean(times) if times else 0
    minimum = min(times) if times else 0
    maximum = max(times) if times else 0

    print("\n" + "=" * 55)
    print(f"Endpoint:          {result.endpoint}")
    print(f"Requests:          {len(times)}")
    print(f"Successful:        {result.successful}")
    print(f"Failed:            {result.failed}")
    print(f"Average response:  {average:.2f} ms")
    print(f"Minimum response:  {minimum:.2f} ms")
    print(f"Maximum response:  {maximum:.2f} ms")
    print(f"Total time:        {result.total_time:.2f} seconds")
    print("=" * 55)


async def main():

    endpoints = [
        "/stablish/sequential",
        "/stablish/workers/1",
        "/stablish/workers/1",
        "/stablish/workers/2",
        "/stablish/workers/4",
        "/stablish/workers/8",
    ]

    print("FASTAPI LOAD TEST")
    print(f"Base URL: {BASE_URL}")
    print(f"Requests per endpoint: {REQUESTS}")
    print(f"Concurrency: {CONCURRENCY}")

    for endpoint in endpoints:
        print(f"\nTesting {endpoint}...")

        result = await test_endpoint(endpoint)

        print_result(result)


if __name__ == "__main__":
    asyncio.run(main())
