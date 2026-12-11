let currentId = null;

const $ = id => document.getElementById(id);

 

// ==========================================

// 1. DASHBOARD METRICS

// ==========================================

 

async function refreshMetrics() {

    try {

        const r = await fetch('/api/metrics');

        if (!r.ok) throw new Error('Metrics unavailable');

 

        const m = await r.json();

 

        $('total').textContent = m.total_incidents;

        $('pending').textContent = m.awaiting_approval;

        $('resolved').textContent = m.resolved_simulated;

        $('rejected').textContent = m.rejected;

    } catch (e) {

        console.warn('Metrics unavailable:', e);

    }

}

 

// ==========================================

// 2. HTML ESCAPING

// ==========================================

 

function esc(v) {

    return String(v ?? '').replace(/[&<>"']/g, c => ({

        '&': '&amp;',

        '<': '&lt;',

        '>': '&gt;',

        '"': '&quot;',

        "'": '&#39;'

    }[c]));

}

 

// ==========================================

// 3. EVIDENCE GRAPH

// ==========================================

 

function renderEvidenceGraph(g) {

    if (!g) return '';

 

    return `

    <section class="eg">

        <div class="eg-head">

            <b>Evidence graph</b>

            <span>${(g.nodes || []).length} nodes · ${(g.edges || []).length} links</span>

        </div>

 

        <div class="eg-nodes">

            ${(g.nodes || []).map(n => `

                <div class="eg-node ${esc(n.type)}">

                    <small>${esc(n.type)}</small>

                    <b>${esc(n.label)}</b>

                    <p>${esc(n.detail)}</p>

                    <small>Source: ${esc(n.source)}</small>

                </div>

            `).join('')}

        </div>

 

        <div class="eg-links">

            <b>Evidence relationships</b>

            ${(g.edges || []).map(e => `

                <div>

                    ${esc(e.source)} → ${esc(e.target)}

                    <span>${esc(e.relation)}</span>

                </div>

            `).join('')}

        </div>

    </section>`;

}

 

// ==========================================

// 4. SELF-VALIDATION ENGINE

// ==========================================

 

function renderValidation(v) {

    if (!v) return '';

 

    return `

    <section class="validation">

        <div class="eg-head">

            <b>Self-validation</b>

            <span class="${v.passed ? 'pass' : 'warn'}">

                ${v.checks_passed}/${v.checks_total} checks passed ·

                ${Math.round(v.score * 100)}%

            </span>

        </div>

 

        ${(v.findings || []).map(f => `

            <div class="v-row">

                <b class="${esc(f.status)}">

                    ${esc(f.status.toUpperCase())}

                </b>

                <span>${esc(f.check)}</span>

                <p>${esc(f.detail)}</p>

            </div>

        `).join('')}

 

        <small>${esc(v.note || '')}</small>

    </section>`;

}

 

// ==========================================

// 5. WHAT-IF RECOVERY SIMULATOR

// ==========================================

 

function renderWhatIf(w) {

    if (!w) return '';

 

    if (!w.available) {

        return `

        <section class="whatif">

            <div class="eg-head">

                <b>What-if recovery simulation</b>

                <span class="warn">${esc(w.status)}</span>

            </div>

            <p>${esc(w.reason || 'Simulation unavailable')}</p>

        </section>`;

    }

 

    return `

    <section class="whatif">

        <div class="eg-head">

            <b>What-if recovery simulation</b>

            <span class="pass">SCENARIO READY · NOT EXECUTED</span>

        </div>

 

        <p class="whatif-note">${esc(w.interpretation)}</p>

 

        <div class="whatif-grid">

            ${(w.comparisons || []).map(c => `

                <div class="whatif-metric">

                    <small>${esc(c.metric)}</small>

                    <div>

                        <b>${esc(c.current)}${esc(c.unit)}</b>

                        <span>→</span>

                        <strong>${esc(c.scenario)}${esc(c.unit)}</strong>

                    </div>

                    <p>${esc(c.interpretation)}</p>

                </div>

            `).join('')}

        </div>

 

        <h5>Assumptions</h5>

        <ul>

            ${(w.assumptions || []).map(a => `

                <li>${esc(a)}</li>

            `).join('')}

        </ul>

 

        <h5>Risks to consider</h5>

        <ul class="risk-list">

            ${(w.risk_flags || []).map(a => `

                <li>${esc(a)}</li>

            `).join('')}

        </ul>

    </section>`;

}

 

// ==========================================

// 6. ADAPTIVE INCIDENT MEMORY

// ==========================================

 

function renderMemoryMatches(matches) {

    if (!matches || !matches.length) {

        return `

        <section class="memory-matches">

            <div class="eg-head">

                <b>Historical incident intelligence</b>

                <span>0 matches</span>

            </div>

            <p class="memory-empty">

                No sufficiently similar reviewed incident was found.

                This incident will become searchable after a human decision.

            </p>

        </section>`;

    }

 

    return `

    <section class="memory-matches">

        <div class="eg-head">

            <b>Historical incident intelligence</b>

            <span>${matches.length} ranked match${matches.length === 1 ? '' : 'es'}</span>

        </div>

 

        ${matches.map(m => `

            <article class="memory-match">

                <div class="memory-match-top">

                    <b>${esc(m.incident_id || 'Historical incident')}</b>

                    <span>${esc(m.similarity_percent)}% similarity</span>

                </div>

 

                <strong>${esc(m.root_cause || 'Root cause not recorded')}</strong>

 

                <p>${esc(m.resolution || 'No resolution recorded')}</p>

 

                <div class="memory-tags">

                    ${(m.symptoms || []).map(t => `

                        <i>${esc(t.replaceAll('_', ' '))}</i>

                    `).join('')}

                </div>

 

                <small>

                    Outcome: ${esc((m.outcome || 'LEGACY').replaceAll('_', ' '))}

                    · ${esc(m.created_at || '')}

                </small>

            </article>

        `).join('')}

 

        <small class="memory-disclaimer">

            Similarity is a deterministic ranking of stored features,

            not a probability or proof of a shared cause.

        </small>

    </section>`;

}

 

// ==========================================

// 7. ADAPTIVE MEMORY DASHBOARD

// ==========================================

 

async function refreshMemory() {

    try {

        const r = await fetch('/api/memory');

 

        if (!r.ok) {

            throw new Error('Memory unavailable');

        }

 

        const data = await r.json();

        const st = data.stats || {};

        const items = data.items || [];

 

        $('memory-count').textContent =

            `${st.total || 0} reviewed memories`;

 

        $('memory-overview').innerHTML = `

            <div class="memory-stat">

                <small>TOTAL MEMORIES</small>

                <b>${st.total || 0}</b>

            </div>

 

            <div class="memory-stat">

                <small>SIMULATED RESOLUTIONS</small>

                <b>${st.resolved || 0}</b>

            </div>

 

            <div class="memory-stat">

                <small>HUMAN REJECTIONS</small>

                <b>${st.rejected || 0}</b>

            </div>

        `;

 

        $('memory-history').innerHTML = items.length

            ? items.slice(0, 6).map(m => `

                <article class="memory-history-item">

                    <div>

                        <b>${esc(m.incident_id)}</b>

                        <small>

                            ${esc(m.service || 'Unknown service')}

                            · ${esc(m.created_at || '')}

                        </small>

                    </div>

 

                    <span class="memory-outcome ${

                        m.approved ? 'pass' :

                        m.approved === false ? 'warn' : ''

                    }">

                        ${esc((m.outcome || 'LEGACY').replaceAll('_', ' '))}

                    </span>

 

                    <p>${esc(m.root_cause || '')}</p>

                </article>

            `).join('')

            : `

                <p class="memory-empty">

                    No reviewed incidents have been saved yet.

                    Approve or reject a proposed action to create the first memory.

                </p>

            `;

 

    } catch (e) {

        console.warn('Memory panel unavailable:', e);

    }

}

 

// ==========================================

// 8. CROSS-INCIDENT CORRELATION

// ==========================================

 

// Render recurring patterns

 

function renderCorrelationPatterns(patterns) {

    if (!patterns || !patterns.length) {

        return `

            <p class="empty">

                No recurring patterns detected yet.

            </p>

        `;

    }

 

    return patterns.map(pattern => `

        <article class="correlation-card">

 

            <div class="eg-head">

                <b>${esc(pattern.label)}</b>

 

                <span class="pass">

                    ${pattern.incident_count} incidents

                </span>

            </div>

 

            <p class="pattern-id">

                Pattern ID: ${esc(pattern.pattern_id)}

            </p>

 

            <p>

                <strong>Services:</strong>

                ${(pattern.services || []).map(esc).join(', ')}

            </p>

 

            <div class="correlation-score">

                Average similarity:

                <strong>

                    ${(Number(pattern.average_similarity || 0) * 100).toFixed(1)}%

                </strong>

            </div>

 

            <div class="correlation-signals">

                ${(pattern.shared_signals || []).map(signal => `

                    <span>${esc(signal)}</span>

                `).join('')}

            </div>

 

            <div class="correlation-incidents">

 

                ${(pattern.incidents || []).map(incident => `

                    <div class="correlation-incident">

 

                        <div>

                            <b>${esc(incident.incident_id)}</b>

 

                            <p>${esc(incident.title)}</p>

 

                            <small>${esc(incident.service)}</small>

                        </div>

 

                        <span class="pill">

                            ${incident.reviewed ? 'Reviewed' : 'Pending review'}

                        </span>

 

                    </div>

                `).join('')}

 

            </div>

 

        </article>

    `).join('');

}

 

// Render strongest correlated pairs

 

function renderCorrelationPairs(pairs) {

    if (!pairs || !pairs.length) {

        return `

            <p class="empty">

                No correlated incident pairs found.

            </p>

        `;

    }

 

    return pairs.slice(0, 10).map(pair => `

        <article class="correlation-pair">

 

            <div class="eg-head">

 

                <b>${esc(pair.incident_a)}</b>

 

                <span class="pass">

                    ${(Number(pair.score || 0) * 100).toFixed(1)}% similarity

                </span>

 

            </div>

 

            <p>

                Compared with:

                <strong>${esc(pair.incident_b)}</strong>

            </p>

 

            <p class="muted">

                ${esc(pair.service_a)}

                ↔

                ${esc(pair.service_b)}

            </p>

 

            <div class="correlation-signals">

 

                ${(pair.shared_signals || []).map(signal => `

                    <span>${esc(signal)}</span>

                `).join('')}

 

            </div>

 

        </article>

    `).join('');

}

 

// Fetch cross-incident correlation data

 

async function refreshCorrelations() {

    try {

        const response = await fetch('/api/correlations');

 

        if (!response.ok) {

            throw new Error('Unable to load correlation data');

        }

 

        const data = await response.json();

 

        // Update correlation statistics

 

        $('corr-total').textContent =

            data.total_incidents_analyzed ?? 0;

 

        $('corr-pairs').textContent =

            data.correlated_pairs ?? 0;

 

        $('corr-patterns').textContent =

            data.recurring_patterns ?? 0;

 

        // Render recurring patterns

 

        $('correlation-patterns').innerHTML =

            renderCorrelationPatterns(data.patterns || []);

 

        // Render strongest incident pairs

 

        $('correlation-pairs').innerHTML =

            renderCorrelationPairs(data.strongest_pairs || []);

 

    } catch (error) {

 

        console.error('Correlation error:', error);

 

        $('correlation-patterns').innerHTML = `

            <p class="empty">

                ${esc(error.message)}

            </p>

        `;

 

        $('correlation-pairs').innerHTML = `

            <p class="empty">

                Correlation data unavailable.

            </p>

        `;

    }

}

 

// ==========================================

// 9. INVESTIGATION REPORT

// ==========================================

 

function showReport(d) {

    currentId = d.incident_id;

 

    $('status').textContent =

        d.status.replaceAll('_', ' ');

 

    $('timeline').innerHTML =

        (d.investigation_steps || []).map(s => `

            <div class="step">

                <div class="dot">${esc(s.step)}</div>

 

                <div>

                    <b>${esc(s.name)}</b>

                    <p>${esc(s.detail)}</p>

                </div>

            </div>

        `).join('');

 

    const x = d.diagnosis || {};

 

    $('diagnosis').innerHTML = `

        <div class="diagnosis">

 

            <div class="eyebrow">

                LIKELY ROOT CAUSE ·

                ${(Number(x.confidence || 0) * 100).toFixed(0)}% CONFIDENCE

            </div>

 

            <h4>${esc(x.title)}</h4>

 

            <p>${esc(x.explanation)}</p>

 

            <small>

                Analysis: ${esc(d.analysis_mode)}

                · Model: ${esc(x.model || 'not recorded')}

            </small>

 

        </div>

    `;

 

    // Combine all investigation intelligence components

 

    $('evidence').innerHTML =

 

        (x.evidence || []).map(e => `

            <div class="evidence">✓ ${esc(e)}</div>

        `).join('')

 

        + renderValidation(d.self_validation)

 

        + renderEvidenceGraph(d.evidence_graph)

 

        + renderWhatIf(d.recovery_simulation)

 

        + renderMemoryMatches(d.memory_matches);

 

    // Human approval checkpoint

 

    if (

        d.status === 'AWAITING_HUMAN_APPROVAL'

        && d.recovery_plan

    ) {

 

        $('approval').classList.remove('hidden');

 

        $('plan').textContent =

            `${d.recovery_plan.action} → ` +

            `${d.recovery_plan.target_release}. ` +

            `${d.recovery_plan.reason}`;

 

    } else {

 

        $('approval').classList.add('hidden');

 

        if (d.execution) {

 

            $('evidence').innerHTML += `

                <div class="evidence success">

                    ${esc(

                        d.execution.result ||

                        d.execution.reason ||

                        ''

                    )}

                </div>

            `;

        }

    }

}

 

// ==========================================

// 10. RUN DEMO INCIDENT

// ==========================================

 

$('run').onclick = async () => {

 

    $('run').disabled = true;

    $('run').textContent = 'Investigating…';

 

    try {

 

        const r = await fetch('/api/incidents/demo', {

            method: 'POST'

        });

 

        const d = await r.json();

 

        if (!r.ok) {

            throw new Error(

                d.detail || 'Incident request failed'

            );

        }

 

        showReport(d);

 

        // Refresh all dashboard components

 

        await Promise.all([

            refreshMetrics(),

            refreshMemory(),

            refreshCorrelations()

        ]);

 

    } catch (e) {

 

        alert(e.message);

 

    } finally {

 

        $('run').disabled = false;

        $('run').textContent = '▶ Run demo incident';

    }

};

 

// ==========================================

// 11. HUMAN APPROVAL / REJECTION

// ==========================================

 

async function decide(approved) {

 

    if (!currentId) return;

 

    $('approve').disabled = true;

    $('deny').disabled = true;

 

    try {

 

        const r = await fetch(

            `/api/incidents/${currentId}/approval`,

            {

                method: 'POST',

 

                headers: {

                    'Content-Type': 'application/json'

                },

 

                body: JSON.stringify({

                    approved,

                    reviewer: 'Demo Operator'

                })

            }

        );

 

        const d = await r.json();

 

        if (!r.ok) {

            throw new Error(

                d.detail || 'Approval request failed'

            );

        }

 

        showReport(d);

 

        // Update metrics, memory and correlation data

 

        await Promise.all([

            refreshMetrics(),

            refreshMemory(),

            refreshCorrelations()

        ]);

 

    } catch (e) {

 

        alert(e.message);

 

    } finally {

 

        $('approve').disabled = false;

        $('deny').disabled = false;

    }

}

 

// ==========================================

// 12. APPROVAL BUTTON EVENTS

// ==========================================

 

$('approve').onclick = () => decide(true);

 

$('deny').onclick = () => decide(false);

 

// Expose refresh helpers for DevTools/manual verification.

// This also makes them accessible when app.js is loaded as a module.

if (typeof window !== 'undefined') {

    window.refreshCorrelations = refreshCorrelations;

    window.refreshMetrics = refreshMetrics;

    window.refreshMemory = refreshMemory;

}

 

// ==========================================

// 13. INITIAL DASHBOARD LOAD

// ==========================================

 

async function initializeDashboard() {

 

    await Promise.all([

        refreshMetrics(),

        refreshMemory(),

        refreshCorrelations()

    ]);

 

    console.log(

        'IncidentPilot AI dashboard initialized successfully.'

    );

 

}

 

initializeDashboard();