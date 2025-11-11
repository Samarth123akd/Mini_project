// Utility Functions
async function fetchJson(url) {
  try {
    const res = await fetch(url);
    if (!res.ok) throw new Error(`HTTP error! status: ${res.status}`);
    return res.json();
  } catch (error) {
    console.error('Fetch error:', error);
    return null;
  }
}

function formatNumber(num) {
  if (num === null || num === undefined) return 'N/A';
  return typeof num === 'number' ? num.toFixed(4) : num;
}

function animateValue(element, start, end, duration) {
  const range = end - start;
  const increment = range / (duration / 16);
  let current = start;
  
  const timer = setInterval(() => {
    current += increment;
    if ((increment > 0 && current >= end) || (increment < 0 && current <= end)) {
      current = end;
      clearInterval(timer);
    }
    element.textContent = Math.round(current);
  }, 16);
}

// Toggle Subsection
function toggleSubsection(id) {
  const content = document.getElementById(id);
  const button = content.previousElementSibling;
  
  if (content.classList.contains('active')) {
    content.classList.remove('active');
    button.classList.remove('active');
  } else {
    content.classList.add('active');
    button.classList.add('active');
  }
}

// Dismiss Alert
function dismissAlert() {
  const alertSystem = document.getElementById('alertSystem');
  if (alertSystem) {
    alertSystem.style.display = 'none';
  }
}

// Load Overview Data
async function loadOverview() {
  const summary = await fetchJson('/api/data_summary');
  if (!summary) return;

  const totalMachines = summary.total || 0;
  const failureCounts = summary.failure_counts || {};
  const healthy = failureCounts['0'] || 0;
  const failed = failureCounts['1'] || 0;

  // Animate stat cards
  const totalEl = document.querySelector('#totalMachines .stat-value');
  const healthyEl = document.querySelector('#healthyMachines .stat-value');
  
  animateValue(totalEl, 0, totalMachines, 1000);
  animateValue(healthyEl, 0, healthy, 1000);
  
  // Animate progress bars
  setTimeout(() => {
    const healthyPercent = (healthy / totalMachines) * 100;
    document.querySelector('#healthyMachines .progress-bar').style.width = healthyPercent + '%';
  }, 500);
}

// Load Risk Summary
async function loadRiskSummary() {
  const risk = await fetchJson('/api/risk_summary');
  if (!risk) return;

  const low = risk.low || 0;
  const medium = risk.medium || 0;
  const high = risk.high || 0;
  const total = low + medium + high;

  // Update stat cards
  const atRiskEl = document.querySelector('#atRisk .stat-value');
  const criticalEl = document.querySelector('#criticalMachines .stat-value');
  
  animateValue(atRiskEl, 0, medium, 1000);
  animateValue(criticalEl, 0, high, 1000);
  
  // Animate progress bars
  setTimeout(() => {
    const mediumPercent = total > 0 ? (medium / total) * 100 : 0;
    const highPercent = total > 0 ? (high / total) * 100 : 0;
    document.querySelector('#atRisk .progress-bar').style.width = mediumPercent + '%';
    document.querySelector('#criticalMachines .progress-bar').style.width = highPercent + '%';
  }, 500);

  // Update risk category cards
  document.getElementById('lowRiskCount').textContent = low;
  document.getElementById('mediumRiskCount').textContent = medium;
  document.getElementById('highRiskCount').textContent = high;
  
  // Animate category bars
  setTimeout(() => {
    const lowPercent = total > 0 ? (low / total) * 100 : 0;
    const mediumPercent = total > 0 ? (medium / total) * 100 : 0;
    const highPercent = total > 0 ? (high / total) * 100 : 0;
    
    document.getElementById('lowRiskBar').style.width = lowPercent + '%';
    document.getElementById('mediumRiskBar').style.width = mediumPercent + '%';
    document.getElementById('highRiskBar').style.width = highPercent + '%';
  }, 800);

  // Create risk distribution chart
  createRiskChart(low, medium, high);
  
  // Create risk trend chart (simulated data)
  createRiskTrendChart();
  
  // Create factor correlation chart
  createFactorCorrelationChart();
}

// Risk Distribution Chart
function createRiskChart(low, medium, high) {
  const ctx = document.getElementById('riskChart').getContext('2d');
  new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: ['Low Risk', 'Medium Risk', 'High Risk'],
      datasets: [{
        data: [low, medium, high],
        backgroundColor: [
          'rgba(16, 185, 129, 0.8)',
          'rgba(245, 158, 11, 0.8)',
          'rgba(239, 68, 68, 0.8)'
        ],
        borderColor: [
          'rgba(16, 185, 129, 1)',
          'rgba(245, 158, 11, 1)',
          'rgba(239, 68, 68, 1)'
        ],
        borderWidth: 3
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      plugins: {
        legend: {
          position: 'bottom',
          labels: {
            padding: 20,
            color: '#e2e8f0',
            font: {
              size: 14,
              family: 'Inter',
              weight: '600'
            },
            usePointStyle: true,
            pointStyle: 'circle'
          }
        },
        tooltip: {
          backgroundColor: 'rgba(15, 15, 35, 0.95)',
          titleColor: '#f1f5f9',
          bodyColor: '#cbd5e1',
          borderColor: 'rgba(168, 85, 247, 0.5)',
          borderWidth: 1,
          padding: 12,
          bodyFont: {
            size: 14,
            weight: '600'
          },
          callbacks: {
            label: function(context) {
              const label = context.label || '';
              const value = context.parsed || 0;
              const total = context.dataset.data.reduce((a, b) => a + b, 0);
              const percentage = ((value / total) * 100).toFixed(1);
              return `${label}: ${value} (${percentage}%)`;
            }
          }
        }
      }
    }
  });
}

// Risk Trend Chart (Simulated)
function createRiskTrendChart() {
  const ctx = document.getElementById('riskTrendChart').getContext('2d');
  new Chart(ctx, {
    type: 'line',
    data: {
      labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
      datasets: [
        {
          label: 'Low Risk',
          data: [65, 59, 80, 81, 76, 85],
          borderColor: 'rgba(16, 185, 129, 1)',
          backgroundColor: 'rgba(16, 185, 129, 0.1)',
          tension: 0.4,
          fill: true,
          borderWidth: 3
        },
        {
          label: 'Medium Risk',
          data: [28, 48, 40, 39, 46, 37],
          borderColor: 'rgba(245, 158, 11, 1)',
          backgroundColor: 'rgba(245, 158, 11, 0.1)',
          tension: 0.4,
          fill: true,
          borderWidth: 3
        },
        {
          label: 'High Risk',
          data: [18, 28, 25, 22, 20, 15],
          borderColor: 'rgba(239, 68, 68, 1)',
          backgroundColor: 'rgba(239, 68, 68, 0.1)',
          tension: 0.4,
          fill: true,
          borderWidth: 3
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      plugins: {
        legend: {
          position: 'bottom',
          labels: {
            color: '#e2e8f0',
            font: { size: 12, family: 'Inter', weight: '600' },
            padding: 15,
            usePointStyle: true
          }
        }
      },
      scales: {
        x: {
          grid: { color: 'rgba(148, 163, 184, 0.1)' },
          ticks: { color: '#94a3b8', font: { size: 11 } }
        },
        y: {
          grid: { color: 'rgba(148, 163, 184, 0.1)' },
          ticks: { color: '#94a3b8', font: { size: 11 } }
        }
      }
    }
  });
}

// Factor Correlation Chart
function createFactorCorrelationChart() {
  const ctx = document.getElementById('factorCorrelationChart');
  if (!ctx) return;
  
  new Chart(ctx.getContext('2d'), {
    type: 'radar',
    data: {
      labels: ['Temperature', 'Rotational Speed', 'Torque', 'Tool Wear', 'Machine Type'],
      datasets: [
        {
          label: 'Low Risk',
          data: [20, 25, 15, 10, 20],
          backgroundColor: 'rgba(16, 185, 129, 0.2)',
          borderColor: 'rgba(16, 185, 129, 1)',
          borderWidth: 2,
          pointBackgroundColor: 'rgba(16, 185, 129, 1)'
        },
        {
          label: 'Medium Risk',
          data: [50, 45, 55, 50, 48],
          backgroundColor: 'rgba(245, 158, 11, 0.2)',
          borderColor: 'rgba(245, 158, 11, 1)',
          borderWidth: 2,
          pointBackgroundColor: 'rgba(245, 158, 11, 1)'
        },
        {
          label: 'High Risk',
          data: [85, 80, 90, 88, 75],
          backgroundColor: 'rgba(239, 68, 68, 0.2)',
          borderColor: 'rgba(239, 68, 68, 1)',
          borderWidth: 2,
          pointBackgroundColor: 'rgba(239, 68, 68, 1)'
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      plugins: {
        legend: {
          position: 'bottom',
          labels: {
            color: '#e2e8f0',
            font: { size: 12, family: 'Inter', weight: '600' },
            padding: 15,
            usePointStyle: true
          }
        },
        tooltip: {
          backgroundColor: 'rgba(15, 15, 35, 0.95)',
          titleColor: '#f1f5f9',
          bodyColor: '#cbd5e1',
          borderColor: 'rgba(168, 85, 247, 0.5)',
          borderWidth: 1
        }
      },
      scales: {
        r: {
          grid: { color: 'rgba(148, 163, 184, 0.2)' },
          angleLines: { color: 'rgba(148, 163, 184, 0.2)' },
          ticks: {
            color: '#94a3b8',
            backdropColor: 'transparent'
          },
          pointLabels: {
            color: '#cbd5e1',
            font: { size: 11, weight: '600' }
          }
        }
      }
    }
  });
}

// Load Machine Types
async function loadMachineTypes() {
  const summary = await fetchJson('/api/data_summary');
  if (!summary) return;

  const machineTypes = summary.machine_types || {};
  
  // Machine Types Distribution Chart
  const ctx1 = document.getElementById('machineTypesChart').getContext('2d');
  new Chart(ctx1, {
    type: 'pie',
    data: {
      labels: Object.keys(machineTypes),
      datasets: [{
        data: Object.values(machineTypes),
        backgroundColor: [
          'rgba(168, 85, 247, 0.8)',
          'rgba(59, 130, 246, 0.8)',
          'rgba(236, 72, 153, 0.8)'
        ],
        borderColor: [
          'rgba(168, 85, 247, 1)',
          'rgba(59, 130, 246, 1)',
          'rgba(236, 72, 153, 1)'
        ],
        borderWidth: 3
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      plugins: {
        legend: {
          position: 'bottom',
          labels: {
            color: '#e2e8f0',
            font: { size: 14, family: 'Inter', weight: '600' },
            padding: 20,
            usePointStyle: true
          }
        }
      }
    }
  });

  // Failure by Type Chart (Simulated)
  const ctx2 = document.getElementById('failureByTypeChart').getContext('2d');
  new Chart(ctx2, {
    type: 'bar',
    data: {
      labels: Object.keys(machineTypes),
      datasets: [{
        label: 'Failure Rate %',
        data: [5.2, 3.8, 2.1],
        backgroundColor: 'rgba(239, 68, 68, 0.8)',
        borderColor: 'rgba(239, 68, 68, 1)',
        borderWidth: 2
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      plugins: {
        legend: {
          labels: {
            color: '#e2e8f0',
            font: { size: 12, family: 'Inter', weight: '600' }
          }
        }
      },
      scales: {
        x: {
          grid: { color: 'rgba(148, 163, 184, 0.1)' },
          ticks: { color: '#94a3b8', font: { size: 11 } }
        },
        y: {
          grid: { color: 'rgba(148, 163, 184, 0.1)' },
          ticks: { color: '#94a3b8', font: { size: 11 } }
        }
      }
    }
  });
}

// Load Model Metrics
async function loadModelMetrics() {
  const metrics = await fetchJson('/api/metrics');
  if (!metrics) return;

  const results = metrics.results || {};
  const bestModel = metrics.best_model || '';
  const modelsGrid = document.getElementById('modelsGrid');

  let html = '';
  let totalAccuracy = 0;
  let totalF1 = 0;
  let bestAccuracy = 0;
  let bestRocAuc = 0;
  let count = 0;

  for (const [modelName, modelMetrics] of Object.entries(results)) {
    const isBest = modelName === bestModel;
    const accuracy = modelMetrics.test_accuracy || 0;
    const f1 = modelMetrics.test_f1 || 0;
    const rocAuc = modelMetrics.test_roc_auc || 0;
    const precision = modelMetrics.test_precision || 0;
    const recall = modelMetrics.test_recall || 0;

    totalAccuracy += accuracy;
    totalF1 += f1;
    count++;
    
    if (accuracy > bestAccuracy) bestAccuracy = accuracy;
    if (rocAuc > bestRocAuc) bestRocAuc = rocAuc;

    html += `
      <div class="model-card">
        <div class="model-header">
          <div class="model-name">${modelName}</div>
          ${isBest ? '<span class="best-badge">Best Model</span>' : ''}
        </div>
        <div class="model-metrics">
          <div class="model-metric-row">
            <span class="metric-name">Accuracy</span>
            <span class="metric-value">${formatNumber(accuracy)}</span>
          </div>
          <div class="model-metric-row">
            <span class="metric-name">F1 Score</span>
            <span class="metric-value">${formatNumber(f1)}</span>
          </div>
          <div class="model-metric-row">
            <span class="metric-name">ROC-AUC</span>
            <span class="metric-value">${formatNumber(rocAuc)}</span>
          </div>
          <div class="model-metric-row">
            <span class="metric-name">Precision</span>
            <span class="metric-value">${formatNumber(precision)}</span>
          </div>
          <div class="model-metric-row">
            <span class="metric-name">Recall</span>
            <span class="metric-value">${formatNumber(recall)}</span>
          </div>
        </div>
      </div>
    `;
  }
  modelsGrid.innerHTML = html;

  // Update performance metrics showcase
  document.getElementById('bestAccuracy').textContent = (bestAccuracy * 100).toFixed(1) + '%';
  document.getElementById('avgF1').textContent = formatNumber(totalF1 / count);
  document.getElementById('bestRocAuc').textContent = formatNumber(bestRocAuc);

  // Model Comparison Charts
  createModelComparisonCharts(results);
}

// Model Comparison Charts
function createModelComparisonCharts(results) {
  const models = Object.keys(results);
  const accuracies = models.map(m => (results[m].test_accuracy || 0) * 100);
  const f1Scores = models.map(m => (results[m].test_f1 || 0) * 100);

  // Accuracy Chart
  const ctx1 = document.getElementById('modelAccuracyChart').getContext('2d');
  new Chart(ctx1, {
    type: 'bar',
    data: {
      labels: models.map(m => m.toUpperCase()),
      datasets: [{
        label: 'Accuracy %',
        data: accuracies,
        backgroundColor: 'rgba(168, 85, 247, 0.8)',
        borderColor: 'rgba(168, 85, 247, 1)',
        borderWidth: 2
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      plugins: {
        legend: {
          labels: { color: '#e2e8f0', font: { family: 'Inter', weight: '600' } }
        }
      },
      scales: {
        x: {
          grid: { color: 'rgba(148, 163, 184, 0.1)' },
          ticks: { color: '#94a3b8', font: { size: 11, weight: '600' } }
        },
        y: {
          grid: { color: 'rgba(148, 163, 184, 0.1)' },
          ticks: { color: '#94a3b8', font: { size: 11 } },
          beginAtZero: true,
          max: 100
        }
      }
    }
  });

  // F1 Score Chart
  const ctx2 = document.getElementById('modelF1Chart').getContext('2d');
  new Chart(ctx2, {
    type: 'bar',
    data: {
      labels: models.map(m => m.toUpperCase()),
      datasets: [{
        label: 'F1 Score %',
        data: f1Scores,
        backgroundColor: 'rgba(236, 72, 153, 0.8)',
        borderColor: 'rgba(236, 72, 153, 1)',
        borderWidth: 2
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      plugins: {
        legend: {
          labels: { color: '#e2e8f0', font: { family: 'Inter', weight: '600' } }
        }
      },
      scales: {
        x: {
          grid: { color: 'rgba(148, 163, 184, 0.1)' },
          ticks: { color: '#94a3b8', font: { size: 11, weight: '600' } }
        },
        y: {
          grid: { color: 'rgba(148, 163, 184, 0.1)' },
          ticks: { color: '#94a3b8', font: { size: 11 } },
          beginAtZero: true,
          max: 100
        }
      }
    }
  });
}

// Load Diagnostic Plots
async function loadDiagnosticPlots() {
  const plots = [
    'roc_logistic.png', 'roc_random_forest.png', 'roc_xgb.png', 'roc_svm.png', 'roc_mlp.png',
    'cm_logistic.png', 'cm_random_forest.png', 'cm_xgb.png', 'cm_svm.png', 'cm_mlp.png'
  ];
  const container = document.getElementById('plotsContainer');
  container.innerHTML = '';

  plots.forEach(plotName => {
    const plotDiv = document.createElement('div');
    plotDiv.className = 'diagnostic-plot';
    
    const img = document.createElement('img');
    img.src = '/api/plots/' + plotName;
    img.alt = plotName;
    img.onerror = () => { plotDiv.style.display = 'none'; };
    
    const label = document.createElement('p');
    label.textContent = plotName.replace('.png', '').replace(/_/g, ' ');
    
    plotDiv.appendChild(img);
    plotDiv.appendChild(label);
    container.appendChild(plotDiv);
  });
}

// Load Top Machines and Alert System
async function loadTopMachinesAndAlerts() {
  const response = await fetchJson('/api/predictions');
  if (!response || !response.predictions) return;

  const predictions = response.predictions;
  
  // Categorize machines by risk
  const highRisk = predictions.filter(p => p.probability >= 0.7).sort((a, b) => b.probability - a.probability);
  const mediumRisk = predictions.filter(p => p.probability >= 0.3 && p.probability < 0.7).sort((a, b) => b.probability - a.probability);
  const lowRisk = predictions.filter(p => p.probability < 0.3).sort((a, b) => b.probability - a.probability);
  
  // Show alert if high-risk machines exist
  if (highRisk.length > 0) {
    const alertSystem = document.getElementById('alertSystem');
    const alertCount = document.getElementById('alertCount');
    if (alertSystem && alertCount) {
      alertCount.textContent = `${highRisk.length} machine${highRisk.length > 1 ? 's' : ''} require${highRisk.length === 1 ? 's' : ''} immediate attention`;
      alertSystem.style.display = 'block';
    }
  }
  
  // Display top 10 for each category
  displayTopMachines('topHighRisk', highRisk.slice(0, 10), 'high');
  displayTopMachines('topMediumRisk', mediumRisk.slice(0, 10), 'medium');
  displayTopMachines('topLowRisk', lowRisk.slice(0, 10), 'low');
}

function displayTopMachines(containerId, machines, riskLevel) {
  const container = document.getElementById(containerId);
  if (!container) return;
  
  if (machines.length === 0) {
    container.innerHTML = '<p style="color: #94a3b8; text-align: center; padding: 2rem;">No machines in this category</p>';
    return;
  }
  
  let html = '';
  machines.forEach((machine, index) => {
    const probability = (machine.probability * 100).toFixed(1);
    const productId = machine['Product ID'] || `MACH-${index + 1}`;
    const machineType = machine.Type || 'N/A';
    const temperature = machine['Air temperature [K]'] || 0;
    const toolWear = machine['Tool wear [min]'] || 0;
    const torque = machine['Torque [Nm]'] || 0;
    
    // Calculate health score (inverse of probability)
    const healthScore = (100 - parseFloat(probability)).toFixed(0);
    
    // Determine status emoji and text
    let statusEmoji, statusText;
    if (riskLevel === 'high') {
      statusEmoji = '🔴';
      statusText = 'Critical';
    } else if (riskLevel === 'medium') {
      statusEmoji = '🟡';
      statusText = 'Warning';
    } else {
      statusEmoji = '🟢';
      statusText = 'Healthy';
    }
    
    html += `
      <div class="machine-item" onclick="toggleMachineDetails('${containerId}-${index}')">
        <div class="machine-info">
          <div class="machine-rank">#${index + 1}</div>
          <div class="machine-details-summary">
            <div class="machine-id">
              <span class="product-id">${productId}</span>
              <span class="machine-type-badge type-${machineType}">${machineType}</span>
            </div>
            <div class="machine-status">
              <span class="status-emoji">${statusEmoji}</span>
              <span class="status-text">${statusText}</span>
            </div>
          </div>
        </div>
        <div class="machine-probability">
          <div class="probability-value">${probability}%</div>
          <div class="health-score">Health: ${healthScore}%</div>
        </div>
      </div>
      <div id="${containerId}-${index}" class="machine-expanded-details" style="display: none;">
        <div class="detail-grid">
          <div class="detail-item">
            <span class="detail-icon">🌡️</span>
            <div>
              <div class="detail-label">Temperature</div>
              <div class="detail-value">${temperature.toFixed(1)} K</div>
            </div>
          </div>
          <div class="detail-item">
            <span class="detail-icon">🔧</span>
            <div>
              <div class="detail-label">Tool Wear</div>
              <div class="detail-value">${toolWear} min</div>
            </div>
          </div>
          <div class="detail-item">
            <span class="detail-icon">⚡</span>
            <div>
              <div class="detail-label">Torque</div>
              <div class="detail-value">${torque.toFixed(1)} Nm</div>
            </div>
          </div>
          <div class="detail-item">
            <span class="detail-icon">🎯</span>
            <div>
              <div class="detail-label">Risk Category</div>
              <div class="detail-value">${statusText}</div>
            </div>
          </div>
        </div>
        <div class="action-buttons">
          <button class="action-btn btn-inspect" onclick="event.stopPropagation(); showInspectionModal('${productId}')">
            🔍 Inspect
          </button>
          <button class="action-btn btn-schedule" onclick="event.stopPropagation(); scheduleMaintenance('${productId}')">
            📅 Schedule
          </button>
          <button class="action-btn btn-report" onclick="event.stopPropagation(); generateReport('${productId}')">
            📊 Report
          </button>
        </div>
      </div>
    `;
  });
  
  container.innerHTML = html;
}

// Toggle machine details
function toggleMachineDetails(id) {
  const details = document.getElementById(id);
  if (details) {
    if (details.style.display === 'none') {
      details.style.display = 'block';
      details.style.animation = 'slideDown 0.3s ease-out';
    } else {
      details.style.display = 'none';
    }
  }
}

// Action button functions
function showInspectionModal(productId) {
  alert(`🔍 Opening inspection view for ${productId}\n\nFeature coming soon: Detailed inspection interface with component-level diagnostics`);
}

function scheduleMaintenance(productId) {
  alert(`📅 Scheduling maintenance for ${productId}\n\nFeature coming soon: Integrated maintenance calendar with technician assignment`);
}

function generateReport(productId) {
  alert(`📊 Generating comprehensive report for ${productId}\n\nFeature coming soon: PDF export with full analysis and recommendations`);
}

// Initialize Dashboard
async function init() {
  console.log('🚀 Initializing AI Predictive Maintenance Dashboard...');
  
  // Load all data
  await Promise.all([
    loadOverview(),
    loadRiskSummary(),
    loadMachineTypes(),
    loadModelMetrics(),
    loadDiagnosticPlots(),
    loadTopMachinesAndAlerts()
  ]);
  
  console.log('✅ Dashboard initialized successfully!');
}

// Initialize when DOM is ready
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', init);
} else {
  init();
}
