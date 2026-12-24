<script>
    import { onMount, untrack } from 'svelte';
    import { SvelteMap, SvelteSet } from 'svelte/reactivity';
    import { get } from '../lib/api.svelte';

    import Overlay from './Overlay.svelte';
    import ExperimentForm from './ExperimentForm.svelte';

    let { batches, batch, selected = $bindable(), form = $bindable(), onSelect, onAddExperiment } = $props();
    const expanded = new SvelteSet();
    const techniques = new SvelteMap();
    const loading = new SvelteSet();
    const failed = new SvelteSet();
    let listButton = $state();

    async function expand(id){
        expanded.add(id);
        if ((techniques.has(id) && !failed.has(id)) || loading.has(id)) return;
        loading.add(id);
        failed.delete(id);
        try {
            const resp = await get(`batch/${encodeURIComponent(id)}/experiments`);
            if (resp.ok){
                const entries = await resp.json();
                const current = techniques.get(id) ?? [];
                techniques.set(id, [...entries.filter(entry => !current.some(item => item.id === entry.id)), ...current]);
            } else failed.add(id);
        } catch {
            failed.add(id);
        } finally {
            loading.delete(id);
        }
    }

    function toggle(id){
        if (expanded.has(id)) expanded.delete(id);
        else expand(id);
    }

    function selectBatch(entry){
        onSelect(entry);
        expand(entry.id);
    }

    function selectTechnique(entry, technique){
        onSelect(entry);
        selected = technique;
    }

    function onSave(technique){
        const id = batch.id;
        const entries = techniques.get(id) ?? [];
        const index = entries.findIndex(entry => entry.id === technique.id);
        techniques.set(id, index === -1
            ? [...entries, technique]
            : entries.map(entry => entry.id === technique.id ? technique : entry));
        if (form === 'edit') selected = technique;
        expanded.add(id);
        form = null;
    }

    onMount(() => listButton.focus());

    $effect(() => {
        const id = batch.id;
        untrack(() => expand(id));
    });
</script>

<aside aria-label="Experiment browser">
    <button bind:this={listButton} onclick={() => onSelect(null)}>List of experiments</button>
    {#if onAddExperiment}
    <button class="add-experiment" onclick={onAddExperiment}>Add New Experiment</button>
    {/if}
    <ul>
        {#each batches as entry (entry.id)}
        <li>
            <div class="branch">
                <button class="toggle" aria-expanded={expanded.has(entry.id)}
                    aria-label={(expanded.has(entry.id) ? 'Collapse ' : 'Expand ') + entry.id}
                    onclick={() => toggle(entry.id)}>{expanded.has(entry.id) ? '−' : '+'}</button>
                <button aria-pressed={batch.id === entry.id} onclick={() => selectBatch(entry)}>
                    {entry.id} ({entry.virus})
                </button>
            </div>
            {#if expanded.has(entry.id)}
            <ul>
                {#each techniques.get(entry.id) ?? [] as technique (technique.id)}
                <li><button aria-pressed={selected?.id === technique.id}
                    onclick={() => selectTechnique(entry, technique)}>{technique.id} ({technique.title})</button></li>
                {:else}
                <li>{loading.has(entry.id) ? 'Loading techniques…'
                    : failed.has(entry.id) ? 'Could not load techniques. Collapse and expand to retry.'
                    : 'No techniques yet.'}</li>
                {/each}
            </ul>
            {/if}
        </li>
        {/each}
    </ul>
</aside>

{#if form}
<Overlay overlayClosed={() => form = null} fixed>
    <ExperimentForm batch_id={batch.id} technique={form === 'edit' ? selected : null} {onSave} />
</Overlay>
{/if}

<style>
    aside {
        border: 1px solid #999;
        padding: .75rem;
        box-sizing: border-box;
        min-height: 100dvh;
    }
    .add-experiment {
        display: block;
        margin-top: .5rem;
    }
    ul {
        list-style: none;
        margin: .5rem 0 0;
        padding: 0;
    }
    ul ul {
        padding-left: 1.5rem;
    }
    li {
        margin: .25rem 0;
    }
    .branch {
        display: flex;
        align-items: flex-start;
        gap: .25rem;
    }
    button {
        text-align: left;
        overflow-wrap: anywhere;
    }
    .toggle {
        min-width: 2rem;
        padding-inline: .35rem;
        text-align: center;
    }
    button[aria-pressed="true"] {
        color: #242424;
        background: gold;
    }
</style>
