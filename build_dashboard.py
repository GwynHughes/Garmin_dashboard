"""Build a single HTML dashboard file with data embedded. Open locally (no server)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

# Project root
ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "web" / "static"


def main() -> None:
    sys.path.insert(0, str(ROOT))
    from web.data import get_summary_data

    data = get_summary_data()
    data_json = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")

    css = (STATIC / "style.css").read_text(encoding="utf-8")
    # Inline script: read data from embedded JSON (avoids </script> in content)
    script = """
(function () {
  var el = document.getElementById('dashboard-data');
  var data = el ? JSON.parse(el.textContent) : {};
  function fmt(val, unit) {
    if (val == null) return '—';
    return val + (unit ? ' ' + unit : '');
  }
  function fmtTime(sec) {
    if (sec == null) return '—';
    var s = Math.round(Number(sec));
    var m = Math.floor(s / 60);
    s = s % 60;
    return m + ':' + (s < 10 ? '0' : '') + s;
  }
  var summary = document.getElementById('summary-content');
  if (summary) {
    summary.innerHTML =
      '<div class="row"><span>Bench 1RM (pred.)</span><span>' + fmt(data.bench_1rm_kg, 'kg') + '</span></div>' +
      '<div class="row"><span>Pull-up 1RM (pred.)</span><span>' + fmt(data.pullup_1rm_kg, 'kg') + '</span></div>' +
      '<div class="row"><span>5k PB</span><span>' + fmtTime(data.pb_5k_sec) + '</span></div>' +
      '<div class="row"><span>10k PB</span><span>' + fmtTime(data.pb_10k_sec) + '</span></div>' +
      '<div class="row"><span>Predicted 5k</span><span>' + fmtTime(data.predicted_5k_sec) + '</span></div>' +
      '<div class="row"><span>Predicted 10k</span><span>' + fmtTime(data.predicted_10k_sec) + '</span></div>' +
      '<div class="row"><span>Activities (30d)</span><span>' + (data.activities_count_30d ?? '—') + '</span></div>' +
      '<div class="row"><span>Load 14d</span><span>' + fmt(data.load_14d) + '</span></div>' +
      '<div class="row"><span>Acute load (7d)</span><span>' + fmt(data.acute_load) + '</span></div>' +
      '<div class="row"><span>Chronic load (42d avg)</span><span>' + fmt(data.chronic_load) + '</span></div>' +
      '<div class="row"><span>Acute:Chronic</span><span>' + fmt(data.ac_ratio) + '</span></div>' +
      '<div class="row"><span>Sleep last night</span><span>' + fmt(data.sleep_last_night_min ? Math.round(data.sleep_last_night_min / 60 * 10) / 10 : null, 'h') + '</span></div>' +
      '<div class="row"><span>Sleep 7d avg</span><span>' + fmt(data.sleep_7d_avg_min ? Math.round(data.sleep_7d_avg_min / 60 * 10) / 10 : null, 'h') + '</span></div>' +
      '<div class="row"><span>Protein 7d avg</span><span>' + fmt(data.protein_7d_avg_g, 'g') + '</span></div>';
  }
  var recList = document.getElementById('rec-list');
  if (recList && data.recommendations && data.recommendations.length) {
    recList.innerHTML = data.recommendations.map(function (t) {
      var d = document.createElement('div');
      d.textContent = t;
      return '<li>' + d.innerHTML + '</li>';
    }).join('');
  } else if (recList) {
    recList.innerHTML = '<li>Run sync to refresh data, then run <code>python build_dashboard.py</code> again.</li>';
  }
})();
"""

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Fitness Dashboard</title>
  <style>
{css}
  </style>
</head>
<body>
  <script type="application/json" id="dashboard-data">{data_json}</script>
  <header>
    <h1>Fitness Dashboard</h1>
    <p>Intervals.icu · Garmin · MyFitnessPal</p>
  </header>
  <main>
    <section id="summary" class="card">
      <h2>Summary (last 30 days)</h2>
      <div id="summary-content">—</div>
    </section>
    <section id="recommendations" class="card">
      <h2>Recommendations</h2>
      <ul id="rec-list"></ul>
    </section>
    <section class="card">
      <h2>Local view</h2>
      <p>No server. To refresh: run <code>python run_sync.py</code> then <code>python build_dashboard.py</code> and reopen this file.</p>
    </section>
  </main>
  <script>{script}</script>
</body>
</html>
"""

    out = STATIC / "dashboard.html"
    out.write_text(html, encoding="utf-8")
    print(f"Wrote {out}")
    print("Open that file in your browser (file://...) — no server needed.")


if __name__ == "__main__":
    main()
