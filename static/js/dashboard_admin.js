function initChart(data) {
  const ctx = document.getElementById('chartStatuts');
  if (!ctx) return;

  new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: data.labels,
      datasets: [{
        data: data.values,
        backgroundColor: [
          '#6c757d',
          '#f59e0b',
          '#16a34a',
          '#1863DC',
          '#DD0B2F',
        ],
        borderWidth: 2,
        borderColor: '#fff',
      }]
    },
    options: {
      responsive: true,
      plugins: {
        legend: {
          position: 'bottom',
          labels: { font: { size: 12 }, padding: 16 }
        }
      },
      cutout: '65%',
    }
  });
}
