(function () {
  const summaryEl = document.getElementById("summary-content");
  const recList = document.getElementById("rec-list");

  function fmt(val, unit) {
    if (val == null) return "—";
    return val + (unit ? " " + unit : "");
  }

  function escapeHtml(s) {
    var div = document.createElement("div");
    div.textContent = s;
    return div.innerHTML;
  }

  fetch("/api/summary")
    .then(function (r) {
      if (!r.ok) throw new Error(r.statusText);
      return r.json();
    })
    .then(function (data) {
      summaryEl.innerHTML =
        '<div class="row"><span>Bench 1RM (pred.)</span><span>' + fmt(data.bench_1rm_kg, "kg") + "</span></div>" +
        '<div class="row"><span>Pull-up 1RM (pred.)</span><span>' + fmt(data.pullup_1rm_kg, "kg") + "</span></div>" +
        '<div class="row"><span>Activities (30d)</span><span>' + (data.activities_count_30d ?? "—") + "</span></div>" +
        '<div class="row"><span>Sleep 7d avg</span><span>' + fmt(data.sleep_7d_avg_min ? Math.round(data.sleep_7d_avg_min / 60 * 10) / 10 : null, "h") + "</span></div>" +
        '<div class="row"><span>Protein 7d avg</span><span>' + fmt(data.protein_7d_avg_g, "g") + "</span></div>" +
        '<div class="row"><span>Load (14d)</span><span>' + fmt(data.load_14d) + "</span></div>";

      if (data.recommendations && data.recommendations.length) {
        recList.innerHTML = data.recommendations
          .map(function (text) {
            return "<li>" + escapeHtml(text) + "</li>";
          })
          .join("");
      } else {
        recList.innerHTML = "<li>Run sync to see recommendations based on your data.</li>";
      }
    })
    .catch(function (err) {
      summaryEl.textContent = "Could not load summary: " + err.message;
      recList.innerHTML = "<li>Run sync to see recommendations.</li>";
    });
})();
