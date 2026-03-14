/** @odoo-module **/

import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { rpc } from "@web/core/network/rpc";
import { Component, onWillStart, onMounted, onWillUnmount } from "@odoo/owl";

/* ─── Color palette ─── */
const C = {
    indigo: '#6366f1', indigoL: '#a5b4fc',
    emerald: '#10b981', emeraldL: '#6ee7b7',
    amber: '#f59e0b', amberL: '#fcd34d',
    rose: '#f43f5e', roseL: '#fda4af',
    sky: '#0ea5e9', skyL: '#7dd3fc',
    violet: '#8b5cf6',
    slate: '#64748b', slateL: '#cbd5e1',
    text: '#0f172a', muted: '#94a3b8', border: '#e2e8f0',
};

const PLOTLY_CFG = { displayModeBar: false, responsive: true };
const BASE_LAYOUT = {
    font: { family: "'Inter','Segoe UI',sans-serif", color: C.text, size: 12 },
    paper_bgcolor: 'rgba(0,0,0,0)', plot_bgcolor: 'rgba(0,0,0,0)',
    margin: { t: 12, b: 42, l: 50, r: 16 },
};

export class AiDashboard extends Component {
    setup() {
        this.action = useService("action");
        this.d = {};

        onWillStart(() => this.fetchData());
        onMounted(() => {
            this._fixLayout();
            this.paint();
        });
        onWillUnmount(() => this._cleanupLayout());
    }

    async fetchData() {
        try {
            this.d = await rpc('/api/ai/dashboard_data', {});
        } catch (e) {
            console.error('AI Dashboard fetch error', e);
            this.d = {};
        }
    }

    /** Tag parent containers so CSS can fix overflow/layout */
    _fixLayout() {
        const el = document.querySelector('.o_ai_dashboard');
        if (!el) return;

        // Tag the .o_action wrapper (hides control panel, enables scroll)
        const action = el.closest('.o_action');
        if (action) action.classList.add('o_ai_dashboard_action');

        // Also tag .o_action_manager so it allows scrolling in native Odoo
        const mgr = el.closest('.o_action_manager');
        if (mgr) mgr.classList.add('ai_embed_scroll');

        // When embedded inside HRMS or any SPA, open overflow on ancestor
        // containers that use overflow:hidden so the dashboard can scroll.
        const scrollTargets = [
            '.embedded_client_action_wrapper',
            '.zoho_embedded_view_container',
            '.zoho_content_container',
        ];
        for (const sel of scrollTargets) {
            const ancestor = el.closest(sel);
            if (ancestor) ancestor.classList.add('ai_embed_scroll');
        }
    }

    /** Remove layout classes when leaving so they don't leak into other views */
    _cleanupLayout() {
        document.querySelectorAll('.o_ai_dashboard_action').forEach(
            e => e.classList.remove('o_ai_dashboard_action')
        );
        document.querySelectorAll('.ai_embed_scroll').forEach(
            e => e.classList.remove('ai_embed_scroll')
        );
    }

    paint() {
        this._kpis();
        this._riskTable();
        this._modelHealth();
        if (typeof Plotly !== 'undefined') {
            this._chartQuality();
            this._chartFunnel();
            this._chartRisk();
            this._chartScores();
            this._chartRevenue();
        }
    }

    /* ═══════════════ KPI cards ═══════════════ */
    _kpis() {
        const d = this.d;
        this._setText('stat_total_leads', this._fmtNum(d.total_leads || 0));
        this._setText('stat_pipeline', this._fmtCurrency(d.total_pipeline_value || 0));
        this._setText('stat_conversion', d.conversion
            ? ((d.conversion.average_probability || 0) * 100).toFixed(1) + '%'
            : '0%');
        this._setText('stat_risk', String(d.risk?.high_risk_leads ?? 0));

        const cl = d.clusters || {};
        const total = (cl.high || 0) + (cl.medium || 0) + (cl.low || 0) + (cl.unassigned || 0);
        this._setText('stat_leads_sub', total ? `${cl.high || 0} high quality` : 'Run pipeline to classify');
        this._setText('stat_pipeline_sub',
            d.forecast?.total_forecasted_revenue
                ? `AI forecast: ${this._fmtCurrency(d.forecast.total_forecasted_revenue)}`
                : 'AI forecast pending');
        this._setText('stat_conversion_sub',
            d.conversion?.average_probability > 0 ? 'Gradient Boosting model' : 'Awaiting model scoring');
        this._setText('stat_risk_sub',
            (d.risk?.high_risk_leads || 0) > 0
                ? `${d.risk.high_risk_leads} leads need attention`
                : 'No high-risk leads');
    }

    /* ═══════════════ Top Leads table ═══════════════ */
    _riskTable() {
        const tbody = document.getElementById('top_leads_body');
        if (!tbody) return;
        const leads = this.d.top_risk_leads || [];
        if (!leads.length) {
            tbody.innerHTML = `<tr><td colspan="4" class="ai_empty_row">
                <i class="fa fa-info-circle"></i> No leads to display
            </td></tr>`;
            return;
        }
        tbody.innerHTML = leads.map(l => {
            const badge = l.risk_score > 75 ? 'critical' : l.risk_score > 40 ? 'high' : 'ok';
            const scoreLabel = l.risk_score > 0 ? l.risk_score.toFixed(0) + '%' : '--';
            return `<tr>
                <td class="ai_td_name">${this._esc(l.name)}</td>
                <td>${this._esc(l.stage)}</td>
                <td><span class="ai_pill ai_pill_${badge}">${scoreLabel}</span></td>
                <td class="ai_td_rev">${this._fmtCurrency(l.expected_revenue)}</td>
            </tr>`;
        }).join('');
    }

    /* ═══════════════ Model health ═══════════════ */
    _modelHealth() {
        const wrap = document.getElementById('model_health_list');
        if (!wrap) return;
        const models = this.d.models || [];
        if (!models.length) return; // keep the static HTML placeholders
        wrap.innerHTML = models.map(m => {
            const acc = m.accuracy ? (m.accuracy * 100).toFixed(1) + '%' : '--';
            return `<div class="ai_health_row">
                <div class="ai_health_left">
                    <span class="ai_dot ai_dot_ok"></span>
                    <span>${this._esc(m.name)} <small class="text-muted">v${this._esc(m.version || '1.0')}</small></span>
                </div>
                <div class="ai_health_right">
                    <span class="ai_health_acc">${acc}</span>
                    <span class="ai_pill ai_pill_ok">Active</span>
                </div>
            </div>`;
        }).join('');
    }

    /* ╔══════════════════════════════════════════╗
       ║  CHARTS                                  ║
       ╚══════════════════════════════════════════╝ */

    _chartQuality() {
        const el = document.getElementById('chart_lead_quality');
        if (!el) return;
        const cl = this.d.clusters || {};
        const vals = [cl.high || 0, cl.medium || 0, cl.low || 0, cl.unassigned || 0];
        const total = vals.reduce((a, b) => a + b, 0);

        if (total === 0) { this._emptyChart(el, 'No AI cluster data yet'); return; }

        Plotly.newPlot(el, [{
            type: 'pie', hole: 0.6,
            values: vals,
            labels: ['High Quality', 'Medium', 'Low Quality', 'Unassigned'],
            marker: { colors: [C.emerald, C.amber, C.rose, C.slateL] },
            textinfo: 'percent', textfont: { color: '#fff', size: 13 },
            hovertemplate: '%{label}<br>%{value} leads (%{percent})<extra></extra>',
            pull: [0.03, 0, 0.03, 0],
        }], {
            ...BASE_LAYOUT, margin: { t: 10, b: 10, l: 10, r: 10 },
            showlegend: true,
            legend: { orientation: 'h', y: -0.05, font: { size: 11, color: C.muted } },
            annotations: [{
                text: `<b>${total}</b><br><span style="font-size:11px;color:${C.muted}">Leads</span>`,
                showarrow: false, font: { size: 22, color: C.text },
            }],
        }, PLOTLY_CFG);
    }

    _chartFunnel() {
        const el = document.getElementById('chart_conversion_funnel');
        if (!el) return;
        const stages = this.d.conversion?.stages || [];
        if (!stages.length) { this._emptyChart(el, 'No stage data available'); return; }

        const names = stages.map(s => s.name);
        const counts = stages.map(s => s.count);
        const colors = this._gradient(names.length, C.indigo, C.emerald);

        Plotly.newPlot(el, [{
            type: 'funnel', orientation: 'h',
            y: names, x: counts,
            textinfo: 'value+percent initial',
            textposition: 'inside',
            textfont: { color: '#fff', size: 13 },
            marker: { color: colors },
            connector: { line: { color: C.border, width: 1 } },
        }], {
            ...BASE_LAYOUT, margin: { t: 8, b: 8, l: 120, r: 20 },
        }, PLOTLY_CFG);
    }

    _chartRisk() {
        const el = document.getElementById('chart_pipeline_risk');
        if (!el) return;
        const byStage = this.d.risk?.by_stage || [];
        if (!byStage.length) { this._emptyChart(el, 'No pipeline risk data'); return; }

        const names = byStage.map(s => s.name);
        const mkTrace = (key, label, color) => ({
            name: label, type: 'bar', x: names,
            y: byStage.map(s => s[key]),
            marker: { color, cornerradius: 3 },
            hovertemplate: `${label}: %{y}<extra>%{x}</extra>`,
        });
        Plotly.newPlot(el, [
            mkTrace('high_risk', 'High Risk', C.rose),
            mkTrace('medium_risk', 'Medium', C.amber),
            mkTrace('low_risk', 'Low Risk', C.emerald),
        ], {
            ...BASE_LAYOUT, barmode: 'stack', bargap: 0.35,
            xaxis: { title: { text: 'Stage', font: { size: 11, color: C.muted } }, gridcolor: C.border },
            yaxis: { title: { text: 'Deals', font: { size: 11, color: C.muted } }, gridcolor: C.border, rangemode: 'nonnegative' },
            legend: { orientation: 'h', y: 1.15, font: { size: 11, color: C.muted } },
        }, PLOTLY_CFG);
    }

    _chartScores() {
        const el = document.getElementById('chart_lead_scores');
        if (!el) return;
        const sd = this.d.conversion?.score_distribution;
        const bins = sd?.bins || ['0-20%', '20-40%', '40-60%', '60-80%', '80-100%'];
        const counts = sd?.counts || [0, 0, 0, 0, 0];
        const total = counts.reduce((a, b) => a + b, 0);

        if (total === 0) { this._emptyChart(el, 'No AI scores computed yet'); return; }

        Plotly.newPlot(el, [{
            type: 'bar', x: bins, y: counts,
            marker: { color: [C.rose, C.amberL, C.amber, C.emeraldL, C.emerald], cornerradius: 5 },
            hovertemplate: '%{x}: %{y} leads<extra></extra>',
            text: counts, textposition: 'outside', textfont: { size: 12, color: C.text },
        }], {
            ...BASE_LAYOUT, bargap: 0.25,
            xaxis: { title: { text: 'Conversion Score', font: { size: 11, color: C.muted } }, gridcolor: C.border },
            yaxis: { title: { text: 'Leads', font: { size: 11, color: C.muted } }, gridcolor: C.border, rangemode: 'nonnegative' },
        }, PLOTLY_CFG);
    }

    _chartRevenue() {
        const el = document.getElementById('chart_revenue_forecast');
        if (!el) return;
        const fd = this.d.forecast || {};
        const months = fd.months || [];
        const actual = fd.actual_revenue || [];
        const hasData = actual.some(v => v > 0);

        // also get pipeline by stage for dual axis
        const stageRevenues = this.d.conversion?.stages || [];

        if (!months.length && !stageRevenues.length) {
            this._emptyChart(el, 'Revenue data will appear after deals close');
            return;
        }

        const traces = [];

        if (months.length) {
            traces.push({
                x: months, y: actual, name: 'Won Revenue',
                type: 'scatter', mode: 'lines+markers',
                fill: 'tozeroy', fillcolor: 'rgba(99,102,241,0.08)',
                line: { color: C.indigo, width: 3, shape: 'spline' },
                marker: { size: 7, color: C.indigo },
                hovertemplate: '%{x}<br>$%{y:,.0f}<extra>Won</extra>',
            });
        }

        if (stageRevenues.length) {
            traces.push({
                x: stageRevenues.map(s => s.name),
                y: stageRevenues.map(s => s.total_revenue),
                name: 'Pipeline by Stage', type: 'bar',
                marker: { color: 'rgba(16,185,129,0.3)', cornerradius: 4 },
                yaxis: 'y2',
                hovertemplate: '%{x}<br>$%{y:,.0f}<extra>Pipeline</extra>',
            });
        }

        Plotly.newPlot(el, traces, {
            ...BASE_LAYOUT,
            margin: { t: 12, b: 50, l: 70, r: 70 },
            xaxis: { gridcolor: C.border },
            yaxis: {
                title: { text: 'Won Revenue ($)', font: { size: 11, color: C.muted } },
                gridcolor: C.border, tickprefix: '$', separatethousands: true, rangemode: 'nonnegative',
            },
            yaxis2: {
                title: { text: 'Pipeline Value ($)', font: { size: 11, color: C.muted } },
                overlaying: 'y', side: 'right',
                gridcolor: 'transparent', tickprefix: '$', separatethousands: true, rangemode: 'nonnegative',
            },
            legend: { orientation: 'h', y: 1.14, font: { size: 11, color: C.muted } },
            hovermode: 'x unified',
        }, PLOTLY_CFG);
    }

    /* ─── helpers ─── */
    _emptyChart(el, msg) {
        el.innerHTML = `<div class="ai_empty_chart">
            <i class="fa fa-flask"></i>
            <span>${msg}</span>
            <small>Data will populate once the AI pipeline runs</small>
        </div>`;
    }

    _gradient(n, from, to) {
        const f = this._hexRgb(from), t = this._hexRgb(to);
        return Array.from({ length: n }, (_, i) => {
            const p = n > 1 ? i / (n - 1) : 0;
            return `rgb(${Math.round(f[0] + (t[0] - f[0]) * p)},${Math.round(f[1] + (t[1] - f[1]) * p)},${Math.round(f[2] + (t[2] - f[2]) * p)})`;
        });
    }

    _hexRgb(hex) {
        const h = hex.replace('#', '');
        return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)];
    }

    _setText(id, val) { const e = document.getElementById(id); if (e) e.textContent = val; }
    _fmtNum(n) { return Number(n).toLocaleString(); }
    _fmtCurrency(n) { return '$' + Number(n || 0).toLocaleString(undefined, { maximumFractionDigits: 0 }); }
    _esc(t) { const d = document.createElement('div'); d.textContent = t || ''; return d.innerHTML; }
}

AiDashboard.template = "crm_ai_analytics_engine_v2.AiDashboard";
registry.category("actions").add("crm_ai_analytics_dashboard", AiDashboard);
