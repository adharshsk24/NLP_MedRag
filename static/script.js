document.addEventListener('DOMContentLoaded', () => {
    // Chart.js initialization for Landing Page
    const ctx = document.getElementById('modelChart');
    if (ctx) {
        new Chart(ctx.getContext('2d'), {
            type: 'bar',
            data: {
                labels: ['MiniLM (General)', 'BioBERT (Medical)', 'PubMedBERT (Medical)', 'ClinicalBERT (Medical)'],
                datasets: [
                    {
                        label: 'Accuracy (%)',
                        data: [72, 88, 94, 91],
                        backgroundColor: 'rgba(14, 165, 233, 0.7)',
                        borderColor: 'rgba(14, 165, 233, 1)',
                        borderWidth: 1
                    },
                    {
                        label: 'Precision (%)',
                        data: [68, 85, 92, 89],
                        backgroundColor: 'rgba(20, 184, 166, 0.7)',
                        borderColor: 'rgba(20, 184, 166, 1)',
                        borderWidth: 1
                    },
                    {
                        label: 'Recall (%)',
                        data: [65, 82, 89, 87],
                        backgroundColor: 'rgba(139, 92, 246, 0.7)',
                        borderColor: 'rgba(139, 92, 246, 1)',
                        borderWidth: 1
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { position: 'top' },
                    title: { display: true, text: 'Retrieval Model Performance Benchmark' }
                },
                scales: {
                    y: { beginAtZero: true, max: 100 }
                }
            }
        });
    }

    // Smooth Scrolling
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const targetId = this.getAttribute('href');
            if (targetId === "#") return;
            const target = document.querySelector(targetId);
            if (target) {
                target.scrollIntoView({ behavior: 'smooth' });
            }
        });
    });

    // Navbar scroll effect
    window.addEventListener('scroll', () => {
        const nav = document.querySelector('.navbar');
        if (nav) {
            if (window.scrollY > 50) {
                nav.style.padding = '10px 0';
                nav.style.background = 'rgba(248, 250, 252, 0.95)';
            } else {
                nav.style.padding = '0';
                nav.style.background = 'rgba(248, 250, 252, 0.8)';
            }
        }
    });
});
