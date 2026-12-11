# Install Cross-Incident Correlation

## A. Add the engine
Copy `app/agents/cross_incident.py` into:
`IncidentPilotAI\app\agents\cross_incident.py`

This engine compares service, severity, root-cause terms, diagnosis evidence and deployment evidence. Service equality alone cannot create a match. Scores are heuristic similarity scores, not probabilities. It makes no LLM calls.

## B. Integrate with `app/orchestrator.py`
Add with the other imports:
```python
from .agents.cross_incident import correlate_incident
```
After `report = { ... }` is created and before `row = { ... }` is created, insert:
```python
    report["cross_incident_correlation"] = correlate_incident(
        report, db.list_incidents()
    )
    timeline = report.get("investigation_steps", [])
    timeline.insert(max(0, len(timeline) - 1), {
        "step": 0, "name": "Cross-incident correlation", "status": "complete",
        "detail": (
            f'{report["cross_incident_correlation"]["matches_found"]} related historical '
            "incident(s) found; similarity is context, not proof."
        ),
    })
    for index, item in enumerate(timeline, start=1):
        item["step"] = index
```
The current incident is not yet saved at this point, so it cannot match itself.

## C. Add API to `app/main.py`
Add import:
```python
from .agents.cross_incident import build_correlation_overview
```
Add endpoint:
```python
@app.get("/api/correlations")
def correlations():
    return build_correlation_overview(db.list_incidents())
```

## D. Add dashboard panel to `app/static/index.html`
Insert after the existing main `.layout` section and before `<footer>`:
```html
<section class="panel correlation-panel">
  <div class="panel-head">
    <h3>Cross-incident correlation</h3>
    <span class="muted">Deterministic · No extra LLM calls</span>
  </div>
  <div id="correlation-overview" class="empty">
    Correlation insights will appear after incidents have been recorded.
  </div>
</section>
```

## E. Add rendering to `app/static/app.js`
Add these functions after `renderWhatIf`:
```javascript
function renderIncidentCorrelation(c) {
  if (!c) return '';
  const matches = c.matches || [];
  if (!matches.length) return `<section class="correlation-inline">
    <div class="eg-head"><b>Cross-incident correlation</b><span>0 matches</span></div>
    <p>No historical incident crossed the similarity threshold.</p>
    <small>${esc(c.safety_note || '')}</small></section>`;
  return `<section class="correlation-inline">
    <div class="eg-head"><b>Cross-incident correlation</b><span>${matches.length} related incident(s)</span></div>
    <p>${esc(c.interpretation || '')}</p>
    ${matches.map(m => `<article class="correlation-item">
      <div><b>${esc(m.incident_id)}</b><span>${Math.round(m.score*100)}% similarity</span></div>
      <strong>${esc(m.title)}</strong>
      <small>${esc(m.service)} · ${esc(m.status)} · ${m.reviewed?'Human-reviewed':'Not yet reviewed'}</small>
      <small>Shared signals: ${esc((m.shared_signals||[]).join(', ')||'No token overlap')}</small>
    </article>`).join('')}
    <small>${esc(c.safety_note || '')}</small></section>`;
}
function renderCorrelationOverview(data) {
  const target = $('correlation-overview');
  if (!target || !data) return;
  const patterns = data.patterns || [];
  target.innerHTML = `<div class="correlation-stats">
    <div><small>INCIDENTS ANALYZED</small><b>${data.total_incidents_analyzed||0}</b></div>
    <div><small>CORRELATED PAIRS</small><b>${data.correlated_pairs||0}</b></div>
    <div><small>RECURRING PATTERNS</small><b>${data.recurring_patterns||0}</b></div></div>
    ${patterns.length ? patterns.map(p => `<article class="pattern-card">
      <div class="eg-head"><b>${esc(p.label)}</b><span>${Math.round(p.average_similarity*100)}% avg. similarity</span></div>
      <p>${p.incident_count} incidents · ${esc((p.services||[]).join(', '))}</p>
      <div class="pattern-incidents">${(p.incidents||[]).map(i=>`<div>
        <b>${esc(i.incident_id)}</b><span>${esc(i.service)} · ${esc(i.status)}</span>
        <small>${esc(i.title)}</small></div>`).join('')}</div>
      <small>Shared signals: ${esc((p.shared_signals||[]).join(', ')||'No exact shared terms')}</small>
    </article>`).join('') : '<p class="empty">No recurring patterns detected yet. Run incidents with varied scenarios to build history.</p>'}
    <small class="correlation-note">${esc(data.note||'')}</small>`;
}
async function refreshCorrelations() {
  const target = $('correlation-overview');
  if (!target) return;
  try {
    const r = await fetch('/api/correlations');
    if (!r.ok) throw new Error('API unavailable');
    renderCorrelationOverview(await r.json());
  } catch (_) { target.textContent = 'Correlation insights are temporarily unavailable.'; }
}
```

In `showReport(d)`, find the `$ ('evidence').innerHTML` assignment that currently ends with:
```javascript
+renderWhatIf(d.recovery_simulation);
```
Change that ending to:
```javascript
+renderWhatIf(d.recovery_simulation)+renderIncidentCorrelation(d.cross_incident_correlation);
```
At the end of the file, after `refreshMetrics();`, add:
```javascript
refreshCorrelations();
```
Also call `await refreshCorrelations();` after `await refreshMetrics()` in the demo-run handler and in `decide(approved)`.

## F. Add CSS
Append `cross_incident.css` to `app/static/style.css`.

## G. Test
From the project root:
```powershell
python -m unittest tests.test_cross_incident -v
uvicorn app.main:app --reload
```
Open `http://127.0.0.1:8000/api/correlations` and `http://127.0.0.1:8000/docs`.

No production systems are connected or modified. Correlation never bypasses self-validation, recovery validation, what-if simulation or explicit human approval.
