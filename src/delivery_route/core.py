"""Multi-stop delivery sequencing core (pure, testable)."""
import math
def r2(x): return round(float(x) + 1e-9, 2)
def clock(minute):
    m = int(round(minute)) % (24 * 60)
    return "%02d:%02d" % (m // 60, m % 60)
def route(data):
    stops = list(data.get("stops", []))
    if not stops: raise ValueError("at least one stop is required")
    depot = data.get("depot", {"x": 0, "y": 0}); speed = float(data.get("speed_kmh", 30))
    if speed <= 0: raise ValueError("speed_kmh must be positive")
    x, y = float(depot["x"]), float(depot["y"]); now = float(data.get("start_minute", 480))
    remaining = stops[:]; rows = []; total_km = 0.0; waiting = 0.0; service = 0.0; late = 0
    while remaining:
        def dist(s): return math.hypot(float(s["x"]) - x, float(s["y"]) - y)
        feasible = [s for s in remaining if now + dist(s) / speed * 60 <= float(s["window_end"]) + 1e-9]
        nxt = min(feasible or remaining, key=dist)
        d = dist(nxt); total_km += d; arrival = now + d / speed * 60
        wait = max(0.0, float(nxt["window_start"]) - arrival)
        start = arrival + wait; waiting += wait
        lateness = max(0.0, start - float(nxt["window_end"]))
        if lateness > 0: late += 1
        svc = float(nxt.get("service_minutes", 0)); service += svc
        rows.append({"label": str(nxt["label"]), "value": int(round(start)),
                     "detail": "arrive %s · window %s-%s · %.1f km leg%s%s" % (
                         clock(start), clock(nxt["window_start"]), clock(nxt["window_end"]), d,
                         (" · wait %g min" % round(wait)) if wait else "",
                         (" · LATE %g min" % round(lateness)) if lateness else "")})
        now = start + svc; x, y = float(nxt["x"]), float(nxt["y"]); remaining.remove(nxt)
    back = math.hypot(float(depot["x"]) - x, float(depot["y"]) - y)
    total_km += back; finish = now + back / speed * 60
    notes = ["Order: depot -> " + " -> ".join(r["label"] for r in rows) + " -> depot.",
             "Greedy nearest-feasible sequencing; distances are straight-line."]
    if late: notes.append("%d stop(s) miss their window with this start time." % late)
    return {"rows": rows, "notes": notes, "summary": {
        "stops": len(rows), "total_km": r2(total_km), "finish_clock": clock(finish),
        "late_stops": late, "waiting_minutes": int(round(waiting)),
        "service_minutes": int(round(service))}}
DEMO = {'depot': {'x': 0, 'y': 0}, 'speed_kmh': 32, 'start_minute': 480, 'stops': [{'label': 'Bakery Central', 'x': 2.1, 'y': 1.4, 'window_start': 480, 'window_end': 570, 'service_minutes': 8}, {'label': 'Clinic Norte', 'x': -3.4, 'y': 4.2, 'window_start': 540, 'window_end': 660, 'service_minutes': 12}, {'label': 'Bookshop Sul', 'x': 1.8, 'y': -4.6, 'window_start': 600, 'window_end': 780, 'service_minutes': 6}, {'label': 'Office Tower', 'x': 5.2, 'y': 3.1, 'window_start': 540, 'window_end': 630, 'service_minutes': 10}, {'label': 'Market Leste', 'x': 7.4, 'y': -1.2, 'window_start': 660, 'window_end': 840, 'service_minutes': 15}, {'label': 'Pharmacy Oeste', 'x': -5.8, 'y': -2.4, 'window_start': 720, 'window_end': 900, 'service_minutes': 5}]}
def demo_result(): return route(DEMO)
