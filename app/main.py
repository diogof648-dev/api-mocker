import json

from faker import Faker
from fastapi import FastAPI

app = FastAPI()
faker = Faker()

with open("endpoints.json", "r") as f:
    endpoints = json.load(f)


def resolve_value(value):
    if isinstance(value, str) and value.startswith("faker:"):
        generator = value.split(":", 1)[1]
        return getattr(faker, generator)

    return lambda: value


def create_endpoint(endpoint):
    body = endpoint["response"]["body"][0] if endpoint["response"]["body"] else {}
    results = endpoint.get("results", 1)

    # Resolve generators once when creating the endpoint
    generators = {
        key: resolve_value(value)
        for key, value in body.items()
    }

    async def endpoint_function():
        return [
            {
                key: generator()
                for key, generator in generators.items()
            }
            for _ in range(results)
        ]

    endpoint_function.__name__ = (
        endpoint["method"].lower()
        + "_"
        + (endpoint["path"].strip("/").replace("/", "_") or "root")
    )

    return endpoint_function


for endpoint in endpoints:
    method = getattr(app, endpoint["method"].lower())

    endpoint_function = create_endpoint(endpoint)

    method(
        endpoint["path"],
        status_code=endpoint["response"]["status"],
    )(endpoint_function)
