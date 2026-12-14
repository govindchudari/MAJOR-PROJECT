import { FALLBACK_FORENSIC_DATA } from './mockData';

const API_BASE = '/api/v1/dashboard';

export async function fetchDashboardOverview() {
  try {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 2000);

    const response = await fetch(`${API_BASE}/overview`, {
      signal: controller.signal,
      headers: { 'Accept': 'application/json' }
    });
    clearTimeout(timeoutId);

    if (!response.ok) {
      throw new Error(`Server returned ${response.status}`);
    }
    const data = await response.json();
    return { data, isLive: true };
  } catch (err) {
    console.warn('Backend unavailable, utilizing cached high-fidelity forensic simulation data:', err.message);
    return { data: FALLBACK_FORENSIC_DATA, isLive: false };
  }
}

export async function triggerSimulation(seed = 42) {
  try {
    const response = await fetch(`${API_BASE}/simulate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ seed })
    });
    if (!response.ok) throw new Error('Simulation failed');
    const result = await response.json();
    return { data: result.data, isLive: true };
  } catch (err) {
    console.warn('Simulation API call failed, generating simulated update with seed', seed);
    // Simulate minor variations
    const randomized = JSON.parse(JSON.stringify(FALLBACK_FORENSIC_DATA));
    randomized.stats.triage_confidence = Math.min(0.99, 0.91 + (seed % 10) * 0.008);
    randomized.stats.faithfulness_score = Math.min(0.85, 0.74 + (seed % 7) * 0.015);
    return { data: randomized, isLive: false };
  }
}

export async function fetchCourtReportHtml() {
  try {
    const response = await fetch(`${API_BASE}/report-html`);
    if (response.ok) {
      return await response.text();
    }
  } catch (e) {
    // ignore
  }
  return null;
}
