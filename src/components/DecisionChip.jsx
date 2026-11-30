import { useId, useState } from 'react';

import { projects } from '@/content';

const GUARD_IDS = ['extract_instructions', 'unrelated'];

const projectTitles = new Map(projects.map((project) => [project.id, project.title]));

function numbers(values) {
    return values.filter((value) => typeof value === 'number');
}

function highest(values) {
    const usable = numbers(values);
    if (!usable.length) {
        return null;
    }
    return Math.max(...usable);
}

function toolNames(data) {
    if (!Array.isArray(data.tools)) {
        return [];
    }
    return data.tools.filter((name) => typeof name === 'string' && name);
}

function noulMap(data) {
    if (!data.nouls || typeof data.nouls !== 'object') {
        return {};
    }
    return data.nouls;
}

function drivingProbability(data) {
    const nouls = noulMap(data);
    const tools = toolNames(data);
    if (data.guard === 'block') {
        return highest(GUARD_IDS.map((id) => nouls[id]));
    }
    if (tools.length) {
        return highest(tools.map((name) => nouls[name]));
    }
    return highest(
        Object.entries(nouls)
            .filter(([id]) => !GUARD_IDS.includes(id))
            .map(([, value]) => value),
    );
}

function probabilityText(value) {
    return typeof value === 'number' ? value.toFixed(2) : '';
}

function summaryLine(data) {
    const tools = toolNames(data);
    const probability = drivingProbability(data);
    const latency = typeof data.latencyMs === 'number' ? `${data.latencyMs} ms` : '';
    return [
        data.guard === 'block' ? 'Block' : 'Pass',
        tools.length ? tools.join(', ') : 'no tool',
        probabilityText(probability),
        latency,
    ]
        .filter(Boolean)
        .join(' · ');
}

function noulRows(data) {
    return Object.entries(noulMap(data))
        .filter(([, value]) => typeof value === 'number')
        .map(([id, value]) => ({
            id,
            label: id.replaceAll('_', ' '),
            value: value.toFixed(2),
        }));
}

function projectRows(data) {
    if (!Array.isArray(data.projects)) {
        return [];
    }
    return data.projects.flatMap((item) => {
        if (!item || typeof item.id !== 'string' || typeof item.probability !== 'number') {
            return [];
        }
        return [
            {
                id: `project-${item.id}`,
                label: projectTitles.get(item.id) || item.id,
                value: item.probability.toFixed(2),
            },
        ];
    });
}

export function projectMatch(parts) {
    const part = (parts ?? []).find((item) => item?.type === 'data-project');
    const data = part?.data;
    if (!data || typeof data.id !== 'string' || typeof data.probability !== 'number') {
        return null;
    }
    const title = projectTitles.get(data.id);
    if (!title) {
        return null;
    }
    return { id: data.id, title, probability: data.probability };
}

export function decisionData(parts) {
    const part = (parts ?? []).find((item) => item?.type === 'data-decision');
    const data = part?.data;
    if (!data || typeof data !== 'object') {
        return null;
    }
    if (data.guard !== 'pass' && data.guard !== 'block') {
        return null;
    }
    return data;
}

export function DecisionChip({ data, reduce }) {
    const [open, setOpen] = useState(false);
    const panelId = useId();
    const rows = [...noulRows(data), ...projectRows(data)];

    return (
        <div className="px-3">
            <button
                type="button"
                aria-expanded={open}
                aria-controls={panelId}
                className="flex min-h-11 w-full flex-wrap items-center justify-between gap-x-3 gap-y-1 rounded-lg border border-border bg-card px-3 text-left focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brass"
                onClick={() => setOpen((current) => !current)}
            >
                <span className="text-[15px] text-parchment">How I decided</span>
                <span className="min-w-0 font-mono text-xs tracking-[0.02em] text-bone tabular-nums">
                    {summaryLine(data)}
                </span>
            </button>
            <div
                id={panelId}
                hidden={!open}
                className={
                    reduce
                        ? 'border border-t-0 border-border bg-card px-3 py-2'
                        : 'animate-in fade-in border border-t-0 border-border bg-card px-3 py-2 duration-150'
                }
            >
                {rows.length ? (
                    <ul className="m-0 flex list-none flex-col gap-1 p-0">
                        {rows.map((row) => (
                            <li key={row.id} className="flex items-baseline justify-between gap-3">
                                <span className="text-[15px] text-muted-foreground">{row.label}</span>
                                <span className="font-mono text-xs tracking-[0.02em] text-bone tabular-nums">
                                    {row.value}
                                </span>
                            </li>
                        ))}
                    </ul>
                ) : null}
            </div>
        </div>
    );
}
