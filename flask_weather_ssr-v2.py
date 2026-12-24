from datetime import datetime
from flask import Flask, render_template_string
import requests

app = Flask(__name__)

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<title>Weather Forecast</title>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="refresh" content="300">
<style>
  html, body {
    height: 100%;
    margin: 0;
    background-color: #141414;
    color: #f1f1f1;
    display: flex;
    flex-direction: column;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  }
  .jumbotron-wrap {
    flex: 1 0 auto;
    display: flex;
    flex-direction: column;
    justify-content: center;
    padding: 16px 12px;
    background: radial-gradient(circle at top, #262626 0%, #121212 100%);
  }
  .carousel-stage {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 12px;
    max-width: 960px;
    width: 100%;
    margin: 0 auto;
  }
  .nav-arrow {
    background-color: #2a2a2a;
    color: #ffffff;
    border: 1px solid #444;
    border-radius: 50%;
    width: 48px;
    height: 48px;
    min-width: 48px;
    font-size: 20px;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: background-color 0.2s, transform 0.15s;
  }
  .nav-arrow:hover {
    background-color: #444;
    transform: scale(1.06);
  }
  .phase-slide {
    display: none;
    width: 100%;
    animation: fadeIn 0.28s ease;
  }
  .phase-slide.active {
    display: block;
  }
  @keyframes fadeIn {
    from { opacity: 0; transform: translateY(4px); }
    to { opacity: 1; transform: translateY(0); }
  }
  .phase-prompt {
    text-align: center;
    color: #e0e0e0;
    font-size: 1.45rem;
    font-weight: 500;
    margin-bottom: 16px;
    letter-spacing: 0.4px;
  }
  .pair-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 16px;
    width: 100%;
  }
  .noir-card {
    background-color: #1e1e1e;
    border: 1px solid #333;
    border-radius: 10px;
    padding: 18px;
    min-height: 270px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    align-items: center;
    text-align: center;
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.45);
  }
  .noir-card h4 {
    width: 100%;
    margin-top: 0;
    margin-bottom: 10px;
    font-weight: 500;
    color: #e0e0e0;
    border-bottom: 1px solid #2e2e2e;
    padding-bottom: 8px;
  }
  .weather-svg {
    width: 84px;
    height: 84px;
    margin: 4px auto;
  }
  .temp-readout {
    font-size: 2rem;
    font-weight: 700;
    color: #ffffff;
    margin: 4px 0;
  }
  .condition-text {
    font-size: 1.05rem;
    color: #d0d0d0;
    text-transform: capitalize;
  }
  .meta-box {
    width: 100%;
    box-sizing: border-box;
    padding: 12px;
    background-color: #141414;
    border: 1px solid #333;
    border-radius: 8px;
    font-size: 0.95rem;
    line-height: 1.6;
    color: #bdbdbd;
  }
  .astro-row {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
    font-size: 1rem;
    color: #d0d0d0;
    margin-top: 6px;
  }
  .astro-item {
    display: inline-flex;
    align-items: center;
    gap: 4px;
  }
  .astro-svg {
    width: 18px;
    height: 18px;
    vertical-align: middle;
    flex-shrink: 0;
  }
  .phase-dots {
    display: flex;
    justify-content: center;
    gap: 10px;
    margin-top: 16px;
  }
  .dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background-color: #444;
    cursor: pointer;
    transition: background-color 0.2s;
  }
  .dot.active {
    background-color: #e0e0e0;
  }
</style>
</head>
<body>

<main class="jumbotron-wrap">
  <div class="carousel-stage">
    <button id="prevSlideBtn" class="nav-arrow" onclick="turnCarousel(-1)" aria-label="Previous Phase">&#10094;</button>

    <!-- PHASE 1: Current Conditions -->
    <section id="phase1" class="phase-slide active">
      <div class="phase-prompt">Current Conditions &mdash; <span id="clock"></span></div>
      <div class="pair-grid">
        <div class="noir-card">
          <h4>Right Now</h4>
          <div class="weather-svg" data-condition="{{ current.desc }}"></div>
          <div class="temp-readout">{{ current.temp }}&deg;F</div>
          <div class="condition-text">{{ current.desc }}</div>
        </div>

        <div class="noir-card">
          <h4>Atmospheric Details</h4>
          <div class="meta-box">
            Feels Like: {{ current.feels_like }}&deg;F<br>
            Humidity: {{ current.humidity }}%<br>
            Wind: {{ current.wind }} mph {{ current.wind_dir }}
          </div>
          <div style="font-size:0.8rem;color:#888;">Refreshed: {{ last_refresh }}</div>
        </div>
      </div>
    </section>

    <!-- PHASE 2: Next 24 Hours (Two 12-Hour Increments) -->
    <section id="phase2" class="phase-slide">
      <div class="phase-prompt">Next 24 Hours (12-Hour Outlook)</div>
      <div class="pair-grid">
        <div class="noir-card">
          <h4>Tonight (Next 12 Hours)</h4>
          <div class="weather-svg" data-condition="{{ tonight.desc }}"></div>
          <div class="temp-readout">{{ tonight.hi }}&deg; / {{ tonight.lo }}&deg;</div>
          <div class="condition-text">{{ tonight.desc }}</div>
          <div style="font-size:0.85rem;color:#9e9e9e;">{{ tonight.summary }}</div>
        </div>

        <div class="noir-card">
          <h4>Tomorrow (12 &ndash; 24 Hours)</h4>
          <div class="weather-svg" data-condition="{{ tomorrow.desc }}"></div>
          <div class="temp-readout">{{ tomorrow.hi }}&deg; / {{ tomorrow.lo }}&deg;</div>
          <div class="condition-text">{{ tomorrow.desc }}</div>
          <div style="font-size:0.85rem;color:#9e9e9e;">{{ tomorrow.summary }}</div>
        </div>
      </div>
    </section>

    <!-- PHASE 3: 3-Day Forecast -->
    <section id="phase3" class="phase-slide">
      <div class="phase-prompt">3-Day Forecast</div>
      <div class="pair-grid">
        {% for day in days %}
        <div class="noir-card">
          <h4>{{ day.date }}</h4>
          <div class="weather-svg" data-condition="{{ day.desc }}"></div>
          <div class="temp-readout">{{ day.max_temp }}&deg; / {{ day.min_temp }}&deg;</div>
          <div class="condition-text">{{ day.desc }}</div>
          <div class="astro-row">
            <span class="astro-item">
              <svg class="astro-svg" viewBox="0 0 24 24" aria-hidden="true">
                <path d="M12 4v3M5.6 7.6l2.1 2.1M18.4 7.6l-2.1 2.1M4 15h3M17 15h3M7 15a5 5 0 0 1 10 0" fill="none" stroke="#fff59d" stroke-width="2" stroke-linecap="round"/>
                <path d="M7 15a5 5 0 0 1 10 0z" fill="#fff59d"/>
                <line x1="3" y1="19" x2="21" y2="19" stroke="#fff59d" stroke-width="2" stroke-linecap="round"/>
              </svg>
              {{ day.sunrise }}
            </span>
            <span style="color:#666;">&bull;</span>
            <span class="astro-item">
              <svg class="astro-svg" viewBox="0 0 24 24" aria-hidden="true">
                <path d="M7 15a5 5 0 0 1 10 0z" fill="#d84315"/>
                <path d="M7 15a5 5 0 0 1 10 0" fill="none" stroke="#ff7043" stroke-width="2" stroke-linecap="round"/>
                <line x1="3" y1="19" x2="21" y2="19" stroke="#d84315" stroke-width="2" stroke-linecap="round"/>
              </svg>
              {{ day.sunset }}
            </span>
          </div>
        </div>
        {% endfor %}
      </div>
    </section>

    <button id="nextSlideBtn" class="nav-arrow" onclick="turnCarousel(1)" aria-label="Next Phase">&#10095;</button>
  </div>

  <div class="phase-dots">
    <span id="dot1" class="dot active" onclick="goToPhase(1)"></span>
    <span id="dot2" class="dot" onclick="goToPhase(2)"></span>
    <span id="dot3" class="dot" onclick="goToPhase(3)"></span>
  </div>
</main>

<script>
var currentPhase = 1;

function updateCarouselUI() {
  for (var p = 1; p <= 3; p++) {
    document.getElementById('phase' + p).classList.toggle('active', p === currentPhase);
    document.getElementById('dot' + p).classList.toggle('active', p === currentPhase);
  }
}

function turnCarousel(delta) {
  currentPhase += delta;
  if (currentPhase > 3) { currentPhase = 1; }
  if (currentPhase < 1) { currentPhase = 3; }
  updateCarouselUI();
}

function goToPhase(phaseNum) {
  currentPhase = phaseNum;
  updateCarouselUI();
}

function updateClock() {
  var el = document.getElementById('clock');
  if (el) {
    el.textContent = new Date().toLocaleTimeString('en-US', {
      hour: '2-digit', minute: '2-digit', hour12: true
    });
  }
}
setInterval(updateClock, 1000);
updateClock();

function getWeatherSVG(conditionText) {
  var c = (conditionText || '').toLowerCase();
  if (c.includes('thunder') || c.includes('storm')) {
    return '<svg viewBox="0 0 64 64" width="84" height="84"><path d="M18 42h28a10 10 0 0 0 1-19.9A14 14 0 0 0 20 18a11 11 0 0 0-2 24z" fill="#78909c"/><polygon points="34,36 25,50 32,50 28,62 41,46 34,46" fill="#ffd54f"/></svg>';
  }
  if (c.includes('snow') || c.includes('flurr') || c.includes('sleet') || c.includes('ice')) {
    return '<svg viewBox="0 0 64 64" width="84" height="84"><path d="M18 38h28a10 10 0 0 0 1-19.9A14 14 0 0 0 20 14a11 11 0 0 0-2 24z" fill="#90a4ae"/><circle cx="24" cy="48" r="2.5" fill="#e1f5fe"/><circle cx="32" cy="54" r="2.5" fill="#e1f5fe"/><circle cx="40" cy="48" r="2.5" fill="#e1f5fe"/></svg>';
  }
  if (c.includes('rain') || c.includes('shower') || c.includes('drizzle')) {
    return '<svg viewBox="0 0 64 64" width="84" height="84"><path d="M18 38h28a10 10 0 0 0 1-19.9A14 14 0 0 0 20 14a11 11 0 0 0-2 24z" fill="#78909c"/><line x1="24" y1="43" x2="21" y2="54" stroke="#4fc3f7" stroke-width="3" stroke-linecap="round"/><line x1="33" y1="43" x2="30" y2="54" stroke="#4fc3f7" stroke-width="3" stroke-linecap="round"/><line x1="42" y1="43" x2="39" y2="54" stroke="#4fc3f7" stroke-width="3" stroke-linecap="round"/></svg>';
  }
  if (c.includes('fog') || c.includes('mist') || c.includes('haze')) {
    return '<svg viewBox="0 0 64 64" width="84" height="84"><line x1="14" y1="26" x2="50" y2="26" stroke="#b0bec5" stroke-width="4" stroke-linecap="round"/><line x1="18" y1="35" x2="46" y2="35" stroke="#90a4ae" stroke-width="4" stroke-linecap="round"/><line x1="14" y1="44" x2="50" y2="44" stroke="#78909c" stroke-width="4" stroke-linecap="round"/></svg>';
  }
  if (c.includes('partly') || c.includes('few') || c.includes('scattered')) {
    return '<svg viewBox="0 0 64 64" width="84" height="84"><circle cx="24" cy="24" r="10" fill="#ffca28"/><path d="M22 46h24a9 9 0 0 0 1-17.9A12 12 0 0 0 24 24a10 10 0 0 0-2 22z" fill="#cfd8dc"/></svg>';
  }
  if (c.includes('cloud') || c.includes('overcast')) {
    return '<svg viewBox="0 0 64 64" width="84" height="84"><path d="M18 44h28a10 10 0 0 0 1-19.9A14 14 0 0 0 20 20a11 11 0 0 0-2 24z" fill="#b0bec5"/></svg>';
  }
  return '<svg viewBox="0 0 64 64" width="84" height="84"><circle cx="32" cy="32" r="14" fill="#ffca28"/><g stroke="#ffca28" stroke-width="3" stroke-linecap="round"><line x1="32" y1="8" x2="32" y2="13"/><line x1="32" y1="51" x2="32" y2="56"/><line x1="8" y1="32" x2="13" y2="32"/><line x1="51" y1="32" x2="56" y2="32"/><line x1="15" y1="15" x2="19" y2="19"/><line x1="45" y1="45" x2="49" y2="49"/><line x1="49" y1="15" x2="45" y2="19"/><line x1="19" y1="45" x2="15" y2="49"/></g></svg>';
}

document.querySelectorAll('.weather-svg').forEach(function(el) {
  el.innerHTML = getWeatherSVG(el.getAttribute('data-condition'));
});

updateCarouselUI();
</script>
</body>
</html>
"""


def summarize_slots(slots):
    if not slots:
        return {"desc": "No Data", "hi": "--", "lo": "--", "summary": "No forecast data available."}
    descs = [s[1]["weatherDesc"][0]["value"] for s in slots]
    temps = [int(s[1]["tempF"]) for s in slots]
    rain = [int(s[1]["chanceofrain"]) for s in slots]
    max_rain = max(rain)
    hi, lo = max(temps), min(temps)
    main_desc = descs[len(descs) // 2]
    precip_note = f"Precip up to {max_rain}%" if max_rain > 20 else "Low precip chance"
    return {
        "desc": main_desc,
        "hi": hi,
        "lo": lo,
        "summary": precip_note,
    }


@app.route("/")
def index():
    r = requests.get("https://wttr.in/?format=j1", timeout=8)
    data = r.json()
    raw_cur = data["current_condition"][0]
    last_refresh = datetime.now().strftime("%Y-%m-%d %I:%M:%S %p")

    current = {
        "temp": raw_cur["temp_F"],
        "feels_like": raw_cur["FeelsLikeF"],
        "humidity": raw_cur["humidity"],
        "wind": raw_cur["windspeedMiles"],
        "wind_dir": raw_cur["winddir16Point"],
        "desc": raw_cur["weatherDesc"][0]["value"],
    }

    now = datetime.now()
    current_hour = now.hour
    entries = []
    for i, day in enumerate(data["weather"][:2]):
        for h in day["hourly"]:
            slot_hour = int(h["time"]) // 100
            if i == 0:
                hours_from_now = slot_hour - current_hour
                if hours_from_now < 0:
                    continue
            else:
                hours_from_now = 24 - current_hour + slot_hour
            if 0 <= hours_from_now < 24:
                entries.append((hours_from_now, h))

    tonight = summarize_slots([e for e in entries if e[0] < 12])
    tomorrow = summarize_slots([e for e in entries if 12 <= e[0] < 24])

    days = []
    for day in data["weather"][:3]:
        astro = day["astronomy"][0]
        desc = day["hourly"][4]["weatherDesc"][0]["value"]
        days.append({
            "date": day["date"],
            "desc": desc,
            "max_temp": day["maxtempF"],
            "min_temp": day["mintempF"],
            "sunrise": astro["sunrise"],
            "sunset": astro["sunset"],
        })

    return render_template_string(
        HTML_TEMPLATE,
        current=current,
        tonight=tonight,
        tomorrow=tomorrow,
        days=days,
        last_refresh=last_refresh,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
