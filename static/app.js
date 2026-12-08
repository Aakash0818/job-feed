const jobsEl = document.getElementById('jobs');
const countEl = document.getElementById('count');
const cityEl = document.getElementById('city');
const searchEl = document.getElementById('search');
const form = document.getElementById('filters');
const template = document.getElementById('job-template');

function relativeDate(dateText) {
  const date = new Date(`${dateText}T12:00:00`);
  const days = Math.floor((Date.now() - date) / 86400000);
  if (days <= 0) return 'Today';
  if (days === 1) return 'Yesterday';
  return `${days}d ago`;
}

async function fetchJobs() {
  const params = new URLSearchParams();
  if (cityEl.value) params.set('city', cityEl.value);
  if (searchEl.value.trim()) params.set('q', searchEl.value.trim());

  let jobs;
  try {
    const response = await fetch(`/jobs?${params}`);
    if (!response.ok) throw new Error('API unavailable');
    jobs = await response.json();
  } catch (_) {
    const fallback = await fetch('/data/jobs.json').catch(() => null);
    if (!fallback?.ok) {
      jobs = [];
    } else {
      const all = await fallback.json();
      const fresher = all.filter(job => {
        const text = String(job.experience).toLowerCase();
        const first = text.match(/\d+/);
        return text.includes('fresher') || text.includes('intern') || (first && Number(first[0]) <= 1);
      });
      jobs = fresher.filter(job => !cityEl.value || job.city.toLowerCase().includes(cityEl.value.toLowerCase()))
        .filter(job => !searchEl.value.trim() || job.title.toLowerCase().includes(searchEl.value.trim().toLowerCase()));
    }
  }

  render(jobs);
}

function render(jobs) {
  jobsEl.replaceChildren();
  countEl.textContent = `${jobs.length} role${jobs.length === 1 ? '' : 's'}`;

  if (!jobs.length) {
    const empty = document.createElement('p');
    empty.className = 'empty';
    empty.textContent = 'No matching roles right now. Try another city or keyword.';
    jobsEl.append(empty);
    return;
  }

  const cities = new Set([...cityEl.querySelectorAll('option')].map(option => option.value));
  for (const job of jobs) {
    if (job.city && !cities.has(job.city)) {
      cityEl.add(new Option(job.city, job.city));
      cities.add(job.city);
    }

    const card = template.content.cloneNode(true);
    card.querySelector('.company').textContent = job.company;
    card.querySelector('.title').textContent = job.title;
    card.querySelector('.posted').textContent = relativeDate(job.posted_on);
    card.querySelector('.city').textContent = job.city;
    card.querySelector('.experience').textContent = job.experience;
    card.querySelector('.apply').href = job.url;
    jobsEl.append(card);
  }
}

form.addEventListener('submit', event => {
  event.preventDefault();
  fetchJobs();
});

let timer;
searchEl.addEventListener('input', () => {
  clearTimeout(timer);
  timer = setTimeout(fetchJobs, 250);
});
cityEl.addEventListener('change', fetchJobs);

fetchJobs();
document.addEventListener("click", (event) => {
  const link = event.target.closest('a[href*="jobs.example.com"]');
  if (!link) return;
  event.preventDefault();
  alert("This is a sample listing, so there is no real application page.");
});