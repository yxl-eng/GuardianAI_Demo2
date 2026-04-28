# FastAPI Order Service Demo

This demo service is a more realistic AgentFix target than the tiny user-service fixture.
It contains routes, auth dependencies, an in-memory repository, business service logic,
runtime logs, and pytest coverage.

The intentional bug is in order cancellation: cancelling an order as a different user
raises a `KeyError` and returns HTTP 500 instead of returning HTTP 403.

## Install

```powershell
python -m pip install -r requirements.txt
```

## Run

```powershell
uvicorn app.main:app --host 127.0.0.1 --port 8770
```

## Test

```powershell
python -m pytest tests
```

## Reproduce

```powershell
Invoke-RestMethod http://127.0.0.1:8770/health
Invoke-RestMethod `
  -Method Post `
  -Uri http://127.0.0.1:8770/orders/ord-100/cancel `
  -Headers @{ "X-User-Id" = "user-2" }
```

Fixed behavior: the second request should return HTTP 403.
