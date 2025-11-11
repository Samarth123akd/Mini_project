async function fetchJson(url){
  const res = await fetch(url);
  return res.json();
}

async function init(){
  // Overview
  const summary = await fetchJson('/data_summary');
  const overview = document.getElementById('overview-stats');
  overview.innerHTML = `
    <div class="stat"><h3>Total machines</h3><p>${summary.total}</p></div>
    <div class="stat"><h3>Failure counts</h3><pre>${JSON.stringify(summary.failure_counts, null, 2)}</pre></div>
    <div class="stat"><h3>Machine types</h3><pre>${JSON.stringify(summary.machine_types, null, 2)}</pre></div>
  `;

  // Metrics
  const metrics = await fetchJson('/metrics');
  document.getElementById('metricsJson').innerText = JSON.stringify(metrics, null, 2);

  // Risk summary
  const risk = await fetchJson('/risk_summary');
  const labels = Object.keys(risk);
  const values = labels.map(k => risk[k]);
  const ctx = document.getElementById('riskChart').getContext('2d');
  new Chart(ctx, {
    type: 'pie',
    data: {
      labels: labels,
      datasets: [{ data: values, backgroundColor: ['#2ecc71', '#f1c40f', '#e74c3c'] }]
    }
  });
  document.getElementById('risk-details').innerText = JSON.stringify(risk, null, 2);

  // Plots list
  const plots = ['roc_logistic.png','roc_random_forest.png','roc_gbm.png','roc_mlp.png','roc_svm.png','cm_logistic.png','cm_random_forest.png','cm_gbm.png'];
  const container = document.getElementById('plotsContainer');
  plots.forEach(p => {
    const img = document.createElement('img');
    img.src = '/plots/' + p;
    img.alt = p;
    img.className = 'plot';
    container.appendChild(img);
  });

  // Predict form
  const form = document.getElementById('predictForm');
  form.addEventListener('submit', async (e) =>{
    e.preventDefault();
    const fd = new FormData(form);
    const obj = {};
    for(const [k,v] of fd.entries()) obj[k]= isNaN(v)? v: Number(v);
    const res = await fetch('/predict', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(obj)});
    const json = await res.json();
    document.getElementById('predictResult').innerText = JSON.stringify(json, null, 2);
  });
}

init().catch(console.error);
