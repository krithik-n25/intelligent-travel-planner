import os
import json
from datetime import datetime
from flask import Flask, request, jsonify, send_file, render_template, redirect, url_for
from flask_cors import CORS

# Try to load .env, but don't fail if it doesn't exist
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Import config to set up API keys
try:
    import config
except ImportError:
    pass

from database import init_engine_and_session, get_session
from models import Base, Trip
from utils.pdf import generate_itinerary_pdf
from services.llm import generate_itinerary
from services.images import enrich_itinerary_with_images
from services.geo import enrich_itinerary_with_coordinates
from services.weather import whats_next_suggestions

app = Flask(__name__, template_folder="templates", static_folder="static")
CORS(app)

# Database setup
engine, SessionLocal = init_engine_and_session()
Base.metadata.create_all(bind=engine)


def parse_dates(start_date_str: str, end_date_str: str):
    def try_parse(s: str):
        if not s:
            return None
        fmts = ["%Y-%m-%d", "%m/%d/%Y", "%d/%m/%Y", "%Y/%m/%d", "%Y.%m.%d"]
        for f in fmts:
            try:
                return datetime.strptime(s, f)
            except Exception:
                continue
        try:
            return datetime.fromisoformat(s)
        except Exception:
            return None

    start = try_parse(start_date_str)
    end = try_parse(end_date_str)
    return start, end


# ---------------- HTML routes ----------------
@app.get("/")
def home_page():
    interests = ["History", "Nature", "Nightlife", "Food", "Art", "Shopping"]
    moods = ["Relaxing", "Adventurous", "Cultural", "Romantic", "Family"]
    return render_template("index.html", interests=interests, moods=moods)


@app.get("/test")
def test_itinerary():
    """Test route to debug itinerary generation"""
    try:
        itinerary = generate_itinerary(
            destination="Tokyo",
            start_date="2025-01-01",
            end_date="2025-01-03",
            budget="1000",
            interests=["Food", "Culture"],
            mood="Adventurous"
        )
        return jsonify({"success": True, "itinerary": itinerary})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


@app.post("/plan")
def plan_trip_html():
    try:
        print("=== Starting itinerary generation ===")
        form = request.form
        destination = form.get("destination")
        start_date = form.get("startDate")
        end_date = form.get("endDate")
        budget = form.get("budget")
        interests = request.form.getlist("interests")
        mood = form.get("mood")

        print(f"Form data: destination={destination}, start_date={start_date}, end_date={end_date}, budget={budget}, interests={interests}, mood={mood}")

        if not destination or not start_date or not end_date:
            print("Missing required fields")
            return render_template("index.html", error="Destination and dates are required", interests=["History", "Nature", "Nightlife", "Food", "Art", "Shopping"], moods=["Relaxing", "Adventurous", "Cultural", "Romantic", "Family"])

        start_dt, end_dt = parse_dates(start_date, end_date)
        print(f"Parsed dates: start_dt={start_dt}, end_dt={end_dt}")
        
        if not start_dt or not end_dt or end_dt < start_dt:
            print("Invalid dates")
            return render_template("index.html", error="Invalid dates", interests=["History", "Nature", "Nightlife", "Food", "Art", "Shopping"], moods=["Relaxing", "Adventurous", "Cultural", "Romantic", "Family"])

        start_iso = start_dt.date().isoformat()
        end_iso = end_dt.date().isoformat()
        print(f"ISO dates: start_iso={start_iso}, end_iso={end_iso}")

        # Generate itinerary
        print("Calling generate_itinerary...")
        itinerary = generate_itinerary(
            destination=destination,
            start_date=start_iso,
            end_date=end_iso,
            budget=budget,
            interests=interests,
            mood=mood,
        )

        print(f"Itinerary generated: {itinerary is not None}")
        if itinerary:
            print(f"Itinerary has {len(itinerary.get('days', []))} days")

        if not itinerary:
            print("Failed to generate itinerary")
            return render_template("index.html", error="Failed to generate itinerary", interests=["History", "Nature", "Nightlife", "Food", "Art", "Shopping"], moods=["Relaxing", "Adventurous", "Cultural", "Romantic", "Family"])

        # Enrich with images and coordinates
        print("Enriching itinerary...")
        itinerary = enrich_itinerary_with_images(itinerary)
        itinerary = enrich_itinerary_with_coordinates(itinerary, destination)

        # Save to database
        try:
            print("Saving to database...")
            db = get_session(SessionLocal)
            trip = Trip(
                destination=destination,
                start_date=start_iso,
                end_date=end_iso,
                budget=str(budget) if budget else None,
                interests=",".join(interests) if interests else None,
                mood=mood,
                data_json=json.dumps(itinerary, ensure_ascii=False),
            )
            db.add(trip)
            db.commit()
            db.refresh(trip)
            print(f"Saved trip {trip.id} to database")
            return redirect(url_for("view_trip", trip_id=trip.id))
        except Exception as e:
            print(f"Database error: {e}")
            # If database fails, still return the itinerary
            return render_template("trip.html", trip_id=1, destination=destination, itinerary=itinerary)
    except Exception as e:
        print(f"Error in plan_trip_html: {str(e)}")
        import traceback
        traceback.print_exc()
        return render_template("index.html", error=f"An error occurred: {str(e)}", interests=["History", "Nature", "Nightlife", "Food", "Art", "Shopping"], moods=["Relaxing", "Adventurous", "Cultural", "Romantic", "Family"])


@app.get("/trip/<int:trip_id>")
def view_trip(trip_id: int):
    db = get_session(SessionLocal)
    trip = db.query(Trip).get(trip_id)
    if not trip:
        return render_template("index.html", error="Trip not found"), 404
    itinerary = json.loads(trip.data_json or "{}")
    return render_template(
        "trip.html",
        trip_id=trip.id,
        destination=trip.destination,
        itinerary=itinerary,
    )


@app.post("/trip/<int:trip_id>/regenerate")
def html_regenerate_day(trip_id: int):
    day_index = request.form.get("dayIndex", type=int)
    if day_index is None:
        return redirect(url_for("view_trip", trip_id=trip_id))

    db = get_session(SessionLocal)
    trip = db.query(Trip).get(trip_id)
    if not trip:
        return redirect(url_for("home_page"))

    itinerary = json.loads(trip.data_json)
    new_itinerary = generate_itinerary(
        destination=trip.destination,
        start_date=itinerary["days"][day_index]["date"],
        end_date=itinerary["days"][day_index]["date"],
        budget=trip.budget,
        interests=trip.interests.split(",") if trip.interests else [],
        mood=trip.mood,
        force_single_day=True,
    )
    itinerary["days"][day_index] = new_itinerary["days"][0]
    itinerary = enrich_itinerary_with_images(itinerary)
    itinerary = enrich_itinerary_with_coordinates(itinerary, trip.destination)
    trip.data_json = json.dumps(itinerary, ensure_ascii=False)
    db.add(trip)
    db.commit()

    return redirect(url_for("view_trip", trip_id=trip_id))


@app.post("/trip/<int:trip_id>/swap")
def html_swap_activity(trip_id: int):
    day_index = request.form.get("dayIndex", type=int)
    slot = request.form.get("slot")
    if day_index is None or slot not in {"morning", "afternoon", "evening"}:
        return redirect(url_for("view_trip", trip_id=trip_id))

    db = get_session(SessionLocal)
    trip = db.query(Trip).get(trip_id)
    if not trip:
        return redirect(url_for("home_page"))

    itinerary = json.loads(trip.data_json)
    day = itinerary["days"][day_index]
    replacement_itinerary = generate_itinerary(
        destination=trip.destination,
        start_date=day["date"],
        end_date=day["date"],
        budget=trip.budget,
        interests=trip.interests.split(",") if trip.interests else [],
        mood=trip.mood,
        focus_slot=slot,
        force_single_day=True,
    )
    new_activity = replacement_itinerary["days"][0][slot]
    day[slot] = new_activity

    itinerary = enrich_itinerary_with_images(itinerary)
    itinerary = enrich_itinerary_with_coordinates(itinerary, trip.destination)
    trip.data_json = json.dumps(itinerary, ensure_ascii=False)
    db.add(trip)
    db.commit()

    return redirect(url_for("view_trip", trip_id=trip_id))


@app.get("/trip/<int:trip_id>/suggest")
def html_suggest_next(trip_id: int):
    db = get_session(SessionLocal)
    trip = db.query(Trip).get(trip_id)
    if not trip:
        return redirect(url_for("home_page"))
    itinerary = json.loads(trip.data_json or "{}")
    # try to use first activity coordinates as hint
    try:
        first = itinerary.get("days", [])[0]
        lat = (first.get("morning") or {}).get("lat")
        lng = (first.get("morning") or {}).get("lng")
    except Exception:
        lat = None
        lng = None
    suggestions = whats_next_suggestions(destination=trip.destination, lat=str(lat) if lat else None, lng=str(lng) if lng else None)
    return render_template(
        "trip.html",
        trip_id=trip.id,
        destination=trip.destination,
        itinerary=itinerary,
        suggestions=suggestions,
    )


# ---------------- JSON API (kept) ----------------
@app.post("/api/generate-itinerary")
def api_generate_itinerary():
    payload = request.get_json(force=True)
    destination = payload.get("destination")
    start_date = payload.get("startDate")
    end_date = payload.get("endDate")
    budget = payload.get("budget")
    interests = payload.get("interests", [])
    mood = payload.get("mood")

    if not destination or not start_date or not end_date:
        return jsonify({"error": "destination, startDate, endDate are required"}), 400

    start_dt, end_dt = parse_dates(start_date, end_date)
    if not start_dt or not end_dt or end_dt < start_dt:
        return jsonify({"error": "Invalid dates"}), 400

    start_iso = start_dt.date().isoformat()
    end_iso = end_dt.date().isoformat()

    itinerary = generate_itinerary(
        destination=destination,
        start_date=start_iso,
        end_date=end_iso,
        budget=budget,
        interests=interests,
        mood=mood,
    )

    itinerary = enrich_itinerary_with_images(itinerary)
    itinerary = enrich_itinerary_with_coordinates(itinerary, destination)

    db = get_session(SessionLocal)
    trip = Trip(
        destination=destination,
        start_date=start_iso,
        end_date=end_iso,
        budget=str(budget) if budget is not None else None,
        interests=",".join(interests) if interests else None,
        mood=mood,
        data_json=json.dumps(itinerary, ensure_ascii=False),
    )
    db.add(trip)
    db.commit()
    db.refresh(trip)

    return jsonify({"tripId": trip.id, "itinerary": itinerary})


@app.get("/api/trips/<int:trip_id>")
def api_get_trip(trip_id: int):
    db = get_session(SessionLocal)
    trip = db.query(Trip).get(trip_id)
    if not trip:
        return jsonify({"error": "Trip not found"}), 404
    return jsonify({
        "tripId": trip.id,
        "destination": trip.destination,
        "startDate": trip.start_date,
        "endDate": trip.end_date,
        "budget": trip.budget,
        "interests": trip.interests.split(",") if trip.interests else [],
        "mood": trip.mood,
        "itinerary": json.loads(trip.data_json or "{}"),
    })


@app.post("/api/regenerate-day")
def api_regenerate_day():
    payload = request.get_json(force=True)
    trip_id = payload.get("tripId")
    day_index = payload.get("dayIndex")
    if trip_id is None or day_index is None:
        return jsonify({"error": "tripId and dayIndex are required"}), 400

    db = get_session(SessionLocal)
    trip = db.query(Trip).get(trip_id)
    if not trip:
        return jsonify({"error": "Trip not found"}), 404

    itinerary = json.loads(trip.data_json)
    new_itinerary = generate_itinerary(
        destination=trip.destination,
        start_date=itinerary["days"][day_index]["date"],
        end_date=itinerary["days"][day_index]["date"],
        budget=trip.budget,
        interests=trip.interests.split(",") if trip.interests else [],
        mood=trip.mood,
        force_single_day=True,
    )
    itinerary["days"][day_index] = new_itinerary["days"][0]

    itinerary = enrich_itinerary_with_images(itinerary)
    itinerary = enrich_itinerary_with_coordinates(itinerary, trip.destination)

    trip.data_json = json.dumps(itinerary, ensure_ascii=False)
    db.add(trip)
    db.commit()

    return jsonify({"tripId": trip.id, "itinerary": itinerary})


@app.post("/api/swap-activity")
def api_swap_activity():
    payload = request.get_json(force=True)
    trip_id = payload.get("tripId")
    day_index = payload.get("dayIndex")
    slot = payload.get("slot")  # 'morning' | 'afternoon' | 'evening'
    if trip_id is None or day_index is None or slot not in {"morning", "afternoon", "evening"}:
        return jsonify({"error": "tripId, dayIndex, and valid slot are required"}), 400

    db = get_session(SessionLocal)
    trip = db.query(Trip).get(trip_id)
    if not trip:
        return jsonify({"error": "Trip not found"}), 404

    itinerary = json.loads(trip.data_json)
    day = itinerary["days"][day_index]

    replacement_itinerary = generate_itinerary(
        destination=trip.destination,
        start_date=day["date"],
        end_date=day["date"],
        budget=trip.budget,
        interests=trip.interests.split(",") if trip.interests else [],
        mood=trip.mood,
        focus_slot=slot,
        force_single_day=True,
    )
    new_activity = replacement_itinerary["days"][0][slot]
    day[slot] = new_activity

    itinerary = enrich_itinerary_with_images(itinerary)
    itinerary = enrich_itinerary_with_coordinates(itinerary, trip.destination)

    trip.data_json = json.dumps(itinerary, ensure_ascii=False)
    db.add(trip)
    db.commit()

    return jsonify({"tripId": trip.id, "itinerary": itinerary})


@app.get("/api/whats-next")
def api_whats_next():
    destination = request.args.get("destination")
    lat = request.args.get("lat")
    lng = request.args.get("lng")
    if not destination and (not lat or not lng):
        return jsonify({"error": "Provide destination or lat/lng"}), 400

    suggestions = whats_next_suggestions(destination=destination, lat=lat, lng=lng)
    return jsonify({"suggestions": suggestions})


@app.get("/api/export-pdf/<int:trip_id>")
def api_export_pdf(trip_id: int):
    db = get_session(SessionLocal)
    trip = db.query(Trip).get(trip_id)
    if not trip:
        return jsonify({"error": "Trip not found"}), 404

    itinerary = json.loads(trip.data_json or "{}")
    pdf_path = generate_itinerary_pdf(itinerary, filename=f"trip_{trip_id}.pdf")
    return send_file(pdf_path, as_attachment=True, download_name=f"trip_{trip_id}.pdf")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    app.run(host="0.0.0.0", port=port, debug=True) 