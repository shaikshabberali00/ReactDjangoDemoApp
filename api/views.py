"""Tiny JSON API for practising performance tests. Data is kept in memory and resets when the server restarts."""
import json
import threading
import time

from django.conf import settings
from django.http import HttpResponse, JsonResponse

LOCK = threading.Lock()
PRODUCTS = {i: {"id": i, "name": f"Product {i}", "price": round(5 + i * 1.75, 2)} for i in range(1, 21)}
NEXT_ID = [21]


def _body(request):
    try:
        data = json.loads(request.body or b"{}")
    except ValueError:
        return None, JsonResponse({"error": "Body must be JSON"}, status=400)
    name, price = data.get("name"), data.get("price")
    if not isinstance(name, str) or not name.strip() or len(name) > 100:
        return None, JsonResponse({"error": "name is required (max 100 characters)"}, status=422)
    if not isinstance(price, (int, float)) or isinstance(price, bool) or price < 0:
        return None, JsonResponse({"error": "price must be a number, 0 or more"}, status=422)
    return {"name": name.strip(), "price": round(float(price), 2)}, None


def health(request):
    return JsonResponse({"status": "ok", "time": time.time()})


def products(request):
    if request.method == "GET":
        q = request.GET.get("search", "").lower()
        try:
            page = max(1, int(request.GET.get("page", 1)))
            limit = min(100, max(1, int(request.GET.get("limit", 10))))
        except ValueError:
            return JsonResponse({"error": "page and limit must be numbers"}, status=400)
        with LOCK:
            items = [p for p in PRODUCTS.values() if q in p["name"].lower()]
        start = (page - 1) * limit
        return JsonResponse({"total": len(items), "page": page, "limit": limit, "items": items[start:start + limit]})
    if request.method == "POST":
        data, err = _body(request)
        if err:
            return err
        with LOCK:
            pid = NEXT_ID[0]; NEXT_ID[0] += 1
            PRODUCTS[pid] = {"id": pid, **data}
            return JsonResponse(PRODUCTS[pid], status=201)
    return HttpResponse(status=405)


def product_detail(request, pid):
    with LOCK:
        item = PRODUCTS.get(pid)
    if request.method == "GET":
        return JsonResponse(item) if item else JsonResponse({"error": "Not found"}, status=404)
    if request.method == "PUT":
        data, err = _body(request)
        if err:
            return err
        with LOCK:
            if pid not in PRODUCTS:
                return JsonResponse({"error": "Not found"}, status=404)
            PRODUCTS[pid] = {"id": pid, **data}
            return JsonResponse(PRODUCTS[pid])
    if request.method == "DELETE":
        with LOCK:
            found = PRODUCTS.pop(pid, None)
        return HttpResponse(status=204) if found else JsonResponse({"error": "Not found"}, status=404)
    return HttpResponse(status=405)


def slow(request):
    """Waits ?ms=300 milliseconds (max 3000). Use it to see how Ripple reports a slow endpoint."""
    try:
        ms = min(3000, max(0, int(request.GET.get("ms", 300))))
    except ValueError:
        return JsonResponse({"error": "ms must be a number"}, status=400)
    time.sleep(ms / 1000)
    return JsonResponse({"waited_ms": ms})


def protected(request):
    if request.headers.get("x-api-key") != settings.API_KEY:
        return JsonResponse({"error": "Missing or wrong x-api-key"}, status=401)
    return JsonResponse({"message": "You are in", "products": len(PRODUCTS)})
